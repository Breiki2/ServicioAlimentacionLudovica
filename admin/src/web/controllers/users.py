from flask import Blueprint, jsonify, request, current_app
from core.users.exceptions import EmailAlreadyExistsError
from core.users.services import (
    crear_user,
    modificar_user,
    obtener_listado_usuarios,
    soft_delete_user,
)
from core.users.queries import find_sector_id_by_user_id
from core.users import toggle_block_user
from web.decorators import admin_required, api_admin_required
import traceback


users_bp = Blueprint("users", __name__, url_prefix="/users")


@users_bp.get("")
@api_admin_required
def index_users():
    """Endpoint para listar usuarios registrados con filtros, ordenamiento y paginación.
    Formato esperado en el body de la petición (JSON):
    {                                                                                         
      "email": "jose",                                                                        
      "nombre": "Jose",                                                                       
      "dni": "12345678",                                                                      
      "activo": true,                                                                         
      "rol_id": 2,                                                                            
      "sector_id": 1,                                                                         
      "orden": "apellido_nombre",                                                             
      "dir": "asc",                                                                           
      "page": 1                                                                               
    } 
    - Todos los atributos del JSON son opcionales y combinables.                                              
    - Mantiene compatibilidad en caso de enviar la petición sin body utilizando fallback a query parameters para obtener datos desde la sección Params.
    """
    try:
        data = request.get_json(silent=True) or {}
        
        # Extraer filtros (buscando en el body JSON primero, con fallback a query params)
        email = data.get("email") if "email" in data else request.args.get("email")
        nombre = data.get("nombre") if "nombre" in data else request.args.get("nombre")
        dni = data.get("dni") if "dni" in data else request.args.get("dni")
        if dni is not None:
            dni = str(dni)
        
        # Parsear activo (puede venir como bool, int o str)
        activo_raw = data.get("activo") if "activo" in data else request.args.get("activo")
        activo = None
        if isinstance(activo_raw, bool):
            activo = activo_raw
        elif isinstance(activo_raw, int):
            activo = bool(activo_raw)
        elif isinstance(activo_raw, str):
            if activo_raw.lower() in ("true", "1", "activo"):
                activo = True
            elif activo_raw.lower() in ("false", "0", "inactivo"):
                activo = False

        # Parsear ids numéricos opcionales
        rol_id_raw = data.get("rol_id") if "rol_id" in data else request.args.get("rol_id")
        rol_id = None
        if rol_id_raw is not None:
            try:
                rol_id = int(rol_id_raw)
            except (ValueError, TypeError):
                rol_id = None

        sector_id_raw = data.get("sector_id") if "sector_id" in data else request.args.get("sector_id")
        sector_id = None
        if sector_id_raw is not None:
            try:
                sector_id = int(sector_id_raw)
            except (ValueError, TypeError):
                sector_id = None

        orden = data.get("orden") or request.args.get("orden", "fecha_creacion")
        
        dir_raw = data.get("dir") or data.get("direccion") or request.args.get("dir", "asc")
        direccion = str(dir_raw).lower()
        if direccion not in ("asc", "desc"):
            direccion = "asc"

        page_raw = data.get("page") or data.get("pagina") or request.args.get("page", 1)
        try:
            pagina = int(page_raw)
        except (ValueError, TypeError):
            pagina = 1

        filtros = {
            "email": email,
            "nombre": nombre,
            "dni": dni,
            "activo": activo,
            "rol_id": rol_id,
            "sector_id": sector_id,
            "orden": orden,
            "direccion": direccion,
        }

        resultado = obtener_listado_usuarios(filtros, pagina=pagina)
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error("Error en index_users: %s", e, exc_info=True)
        return jsonify({"error": "Error interno del servidor."}), 500



@users_bp.post("")
@api_admin_required
def create_user():
    """Endpoint para crear un nuevo usuario."""
    data = request.get_json() or {}
    dni = data.get("dni")
    email = data.get("email")
    password = data.get("password")
    nombre = data.get("nombre")
    apellido = data.get("apellido")
    rol_id = data.get("rol_id")

    try:
        user = crear_user(dni, email, password, nombre, apellido, rol_id)
        return jsonify({
            "message": "Usuario creado exitosamente.",
            "user": {
                "id": user.id,
                "email": user.email,
                "nombre": user.nombre,
                "apellido": user.apellido,
                "rol_id": user.rol_id
            }
        }), 201
    except EmailAlreadyExistsError as e:
        return jsonify({"error": str(e)}), 400


@users_bp.put("/<int:user_id>")
@api_admin_required
def update_user(user_id: int):
    """Modifica los datos de un usuario existente."""
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({"error": "El cuerpo debe ser un objeto JSON."}), 400

    usuario, errores = modificar_user(user_id, datos)
    if errores:
        general = errores.get("general")
        if general == "El usuario no existe.":
            return jsonify({"error": general}), 404
        if (
            errores.get("email") == "Ya existe un usuario con ese correo electrónico."
            or errores.get("dni") == "Ya existe un usuario con ese DNI."
            or general == "No se pudo guardar el cambio porque los datos cambiaron simultáneamente."
        ):
            return jsonify({"error": "No se pudo modificar el usuario.", "errors": errores}), 409
        return jsonify({"error": "Los datos del usuario no son válidos.", "errors": errores}), 400

    return jsonify({
        "message": "Usuario modificado exitosamente.",
        "user": {
            "id": usuario.id,
            "dni": usuario.dni,
            "email": usuario.email,
            "nombre": usuario.nombre,
            "apellido": usuario.apellido,
            "activo": usuario.activo,
            "rol": usuario.rol.nombre,
            "sector_id": find_sector_id_by_user_id(usuario.id),
            "fecha_modificacion": usuario.fecha_modificacion.isoformat(),
        },
    }), 200

@users_bp.put("/<int:user_id>/toggle-block")
@admin_required
def toggle_block_user_route(user_id: int):
    """Endpoint para bloquear o desbloquear un usuario por su ID.

    Retorna 404 si el usuario no existe, 409 si es Administrador,
    y 200 con los datos del usuario modificado en caso de éxito.
    """
    try:
        user, errors = toggle_block_user(user_id)
        if errors:
            msg = errors.get("general", "Error desconocido.")
            if "no existe" in msg:
                return jsonify({"error": msg}), 404
            return jsonify({"error": msg}), 409
        accion = "desbloqueado" if user.activo else "bloqueado"
        return jsonify({"message": f"El usuario {user.email} ha sido {accion} exitosamente."}), 200
    except Exception as e:
        current_app.logger.error("Error en toggle_block_user_route: %s", e, exc_info=True)
        return jsonify({"error": "Error interno del servidor."}), 500


@users_bp.delete("/<int:user_id>")
@admin_required
def soft_delete_user_route(user_id: int):  
    """Endpoint para eliminar lógicamente un usuario por su ID."""
    try:
        success, message = soft_delete_user(user_id)
        return jsonify({"success": success, "message": message}), 200
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception as e:
        current_app.logger.error("Error en soft_delete_user_route: %s", e, exc_info=True)
        return jsonify({"error": "Error interno del servidor."}), 500
