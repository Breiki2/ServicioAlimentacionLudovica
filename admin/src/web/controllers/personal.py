from core.constants import ROL_ADMINISTRADOR
from core.personal.services import MSG_DNI_DUPLICADO, crear_personal, soft_delete_personal
from flask import Blueprint, current_app, jsonify, request, session

personal_bp = Blueprint("personal", __name__, url_prefix="/personal")


@personal_bp.delete("/<int:personal_id>")
def soft_delete_personal_route(personal_id: int):  
    """Endpoint para eliminar lógicamente un personal por su ID."""
    current_user = session.get('user')
    if not current_user:
        return jsonify({"error": "No autenticado"}), 401
    try:
        success, message = soft_delete_personal(personal_id, current_user)
        return jsonify({"success": success, "message": message}), 200
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception as e:
        #Imprime el error en la terminal de warp para debugear
        print("Error en soft delete:", str(e))
        import traceback
        traceback.print_exc()

        #Devuelve el mensaje de la excepcion a Insomnia para debuguear
        return jsonify({"error_real": str(e), "tipo_error": type(e).__name__}), 500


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
