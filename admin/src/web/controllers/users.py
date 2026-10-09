from flask import Blueprint, jsonify, request, current_app
from core.users.exceptions import EmailAlreadyExistsError
from core.users.services import crear_user, soft_delete_user, obtener_listado_usuarios
from core.users import toggle_block_user
from web.decorators import admin_required, api_admin_required
import traceback


users_bp = Blueprint("users", __name__, url_prefix="/users")


@users_bp.get("")
@api_admin_required
def index_users():
    """Endpoint para listar usuarios registrados con filtros, ordenamiento y paginación."""
    try:
        # Extraer query params
        email = request.args.get("email")
        nombre = request.args.get("nombre")
        dni = request.args.get("dni")
        
        # Parsear activo si viene en request ("true"/"false", "1"/"0")
        activo_raw = request.args.get("activo")
        activo = None
        if activo_raw is not None:
            if activo_raw.lower() in ("true", "1", "activo"):
                activo = True
            elif activo_raw.lower() in ("false", "0", "inactivo"):
                activo = False

        # Parsear ids numéricos opcionales
        rol_id = request.args.get("rol_id", type=int)
        sector_id = request.args.get("sector_id", type=int)

        orden = request.args.get("orden", "fecha_creacion")
        direccion = request.args.get("dir", "asc").lower()
        if direccion not in ("asc", "desc"):
            direccion = "asc"

        pagina = request.args.get("page", 1, type=int)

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