from core.constants import (
    ROL_ADMINISTRADOR,
)
from core.personal.services import (
    ImportacionCsvError,
    MSG_DNI_DUPLICADO,
    crear_personal,
    importar_personal_csv,
    soft_delete_personal,
    obtener_listado_personal,
    modificar_personal,
)
from flask import Blueprint, current_app, jsonify, request, session
from web.decorators import login_required


personal_bp = Blueprint("personal", __name__, url_prefix="/personnel")


@personal_bp.get("")
@login_required
def index_personal():
    """Endpoint para buscar y listar personal registrado con filtros, ordenamiento y paginación.
        Recibe query params opcionales: dni, nombre, sector_id, tipo_personal_id, activo (true/false/todos), 
        orden (apellido_nombre/dni/fecha_creacion), direccion (asc/desc) y page (número de página). 
    """
    try:
        # Extraer filtros únicamente desde query params
        dni = request.args.get("dni")
        if dni is not None:
            dni = str(dni)


        nombre = request.args.get("nombre")

        # Parsear activo / estado (default True si no se indica)
        activo_raw = request.args.get("activo")
        activo = True  # por defecto solo activos
        if activo_raw is not None:
            if isinstance(activo_raw, bool):
                activo = activo_raw
            elif isinstance(activo_raw, int):
                activo = bool(activo_raw)
            elif isinstance(activo_raw, str):
                val = activo_raw.lower().strip()
                if val in ("true", "1", "activo"):
                    activo = True
                elif val in ("false", "0", "inactivo"):
                    activo = False
                elif val in ("todos", "all", "none"):
                    activo = None

        # Parsear ids numéricos opcionales
        sector_id_raw = request.args.get("sector_id")        
        sector_id = None
        if sector_id_raw is not None and str(sector_id_raw).strip() != "":
            try:
                sector_id = int(sector_id_raw)
            except (ValueError, TypeError):
                return jsonify({"error": "El filtro de sector debe ser un número entero válido."}), 400

        tipo_personal_id_raw = request.args.get("tipo_personal_id")    
        tipo_personal_id = None
        if tipo_personal_id_raw is not None and str(tipo_personal_id_raw).strip() != "":
            try:
                tipo_personal_id = int(tipo_personal_id_raw)
            except (ValueError, TypeError):
                return jsonify({"error": "El filtro de tipo de personal debe ser un número entero válido."}), 400

        orden = request.args.get("orden", "apellido_nombre")

        dir_raw = request.args.get("direccion", "asc")
        direccion = str(dir_raw).lower()
        if direccion not in ("asc", "desc"):
            direccion = "asc"

        page_raw = request.args.get("page", 1)
        try:
            pagina = int(page_raw)
        except (ValueError, TypeError):
            pagina = 1

        filtros = {
            "dni": dni,
            "nombre": nombre,
            "sector_id": sector_id,
            "tipo_personal_id": tipo_personal_id,
            "activo": activo,
            "orden": orden,
            "direccion": direccion,
        }

        usuario_actual = session.get("user")
        resultado = obtener_listado_personal(filtros, usuario_actual=usuario_actual, pagina=pagina)
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error("Error en index_personal: %s", e, exc_info=True)
        return jsonify({"error": "Error interno del servidor."}), 500



@personal_bp.delete("/<int:personal_id>")
def soft_delete_personal_route(personal_id: int):
    """Da de baja personal sin historial o desactiva su ficha si tiene historial."""
    current_user = session.get('user')
    if not current_user:
        return jsonify({"error": "No autenticado"}), 401
    try:
        success, message, status = soft_delete_personal(personal_id, current_user)
        if not success:
            return jsonify({"error": message}), status
        return jsonify({"success": success, "message": message}), status
    except Exception as e:
        current_app.logger.error("Error en soft_delete_personal_route: %s", e, exc_info=True)
        return jsonify({"error": "Error interno del servidor."}), 500


def _personal_a_dict(personal):
    """Convierte una ficha de personal en un diccionario serializable a JSON.

    Args:
        personal (Personal): Ficha a convertir.

    Returns:
        dict: Datos de la ficha con sus tipos y su sector (None para Residentes).
    """
    return {
        "id": personal.id,
        "dni": personal.dni,
        "nombre": personal.nombre,
        "apellido": personal.apellido,
        "estado": "activo" if personal.estado else "inactivo",
        "tipo_personal": {"id": personal.tipo_personal.id, "nombre": personal.tipo_personal.nombre},
        "tipo_menu": {"id": personal.tipo_menu.id, "nombre": personal.tipo_menu.nombre},
        "sector": (
            {"id": personal.sector.id, "nombre": personal.sector.nombre} if personal.sector else None
        ),
        "fecha_creacion": personal.fecha_creacion.isoformat(),
        "fecha_modificacion": personal.fecha_modificacion.isoformat(),
    }


@personal_bp.post("")
def create_personal_route():
    """Endpoint para que el Administrador registre una persona del hospital.

    Recibe un JSON con dni, nombre, apellido, estado ("activo" o "inactivo"),
    tipo_personal_id, tipo_menu_id y sector_id (obligatorio solo para el
    Personal Fijo). Responde 201 con la ficha creada, 400 si hay datos
    inválidos, 409 si el DNI ya está registrado, 401 sin sesión, 403 si el
    usuario no es Administrador y 500 ante un error inesperado.
    """
    current_user = session.get('user')
    if not current_user:
        return jsonify({"error": "No autenticado"}), 401
    if current_user.get("rol") != ROL_ADMINISTRADOR:
        return jsonify({"error": "Solo un Administrador puede registrar personal."}), 403

    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({"error": "El cuerpo de la solicitud debe ser un objeto JSON."}), 400

    try:
        personal, errores = crear_personal(
            datos.get("dni"), datos.get("nombre"), datos.get("apellido"), datos.get("estado"),
            datos.get("tipo_personal_id"), datos.get("tipo_menu_id"), datos.get("sector_id"),
        )

        if errores == {"dni": MSG_DNI_DUPLICADO}:
            return jsonify({"error": MSG_DNI_DUPLICADO, "errores": errores}), 409
        if errores:
            return jsonify({"error": "No se pudo registrar a la persona. Revisá los datos ingresados.", "errores": errores}), 400

        return jsonify({
            "success": True,
            "message": f"{personal.apellido}, {personal.nombre} (DNI {personal.dni}) se registró correctamente.",
            "personal": _personal_a_dict(personal),
        }), 201
    except Exception as e:
        current_app.logger.error("Error en create_personal_route: %s", e, exc_info=True)
        return jsonify({"error": "Error interno del servidor."}), 500


@personal_bp.post("/import")
def import_personal_route():
    """Importa personal desde un archivo CSV para un Administrador."""
    current_user = session.get("user")
    if not current_user:
        return jsonify({"error": "No autenticado"}), 401
    if current_user.get("rol") != ROL_ADMINISTRADOR:
        return jsonify({"error": "Solo un Administrador puede importar personal."}), 403

    archivo = request.files.get("archivo")
    if archivo is None or not archivo.filename:
        return jsonify({"error": "Seleccioná un archivo CSV."}), 400

    try:
        informe = importar_personal_csv(archivo.stream)
    except ImportacionCsvError as error:
        return jsonify({"error": str(error)}), 400
    except Exception as error:
        current_app.logger.error("Error en import_personal_route: %s", error, exc_info=True)
        return jsonify({"error": "Error interno del servidor."}), 500

    return jsonify(informe), 200


@personal_bp.put("/<int:personal_id>")
@login_required
def update_personal_route(personal_id: int):
    """Endpoint para modificar los datos completos de una persona del hospital por su ID."""
    current_user = session.get("user")
    if not current_user:
        return jsonify({"error": "No autenticado"}), 401

    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify({"error": "El cuerpo de la solicitud debe ser un objeto JSON."}), 400

    try:
        personal, errores, status_code = modificar_personal(personal_id, datos, current_user)
        if errores:
            msg = errores.get("general") or "No se pudo modificar a la persona. Revisá los datos ingresados."
            return jsonify({"error": msg, "errores": errores}), status_code

        return jsonify({
            "success": True,
            "message": f"La persona {personal.apellido}, {personal.nombre} (DNI {personal.dni}) se modificó correctamente.",
            "personal": _personal_a_dict(personal),
        }), 200
    except Exception as e:
        current_app.logger.error("Error en update_personal_route: %s", e, exc_info=True)
        return jsonify({"error": "Error interno del servidor."}), 500

