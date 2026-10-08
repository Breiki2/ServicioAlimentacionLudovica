from core.personal.services import soft_delete_personal
from flask import Blueprint, jsonify, session

personal_bp = Blueprint("personal", __name__, url_prefix="/api/personal")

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