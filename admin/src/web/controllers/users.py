from core.users.services import soft_delete_user
from flask import Blueprint, jsonify
from core.users import toggle_block_user

users_bp = Blueprint("users", __name__, url_prefix="/api/users")

@users_bp.put("/<int:user_id>/toggle-block")
def toggle_block_user_route(user_id: int):  
    """Endpoint para bloquear o desbloquear un usuario por su ID."""
    try:
        success, message = toggle_block_user(user_id)
        return jsonify({"success": success, "message": message}), 200
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception as e:
        #Imprime el error en la terminal de warp para debugear
        print("Error en toggle block:", str(e))
        import traceback
        traceback.print_exc()

        #Devuelve el mensaje de la excepcion a Insomnia para debuguear
        return jsonify({"error_real": str(e), "tipo_error": type(e).__name__}), 500


@users_bp.delete("/<int:user_id>")
def soft_delete_user_route(user_id: int):  
    """Endpoint para eliminar lógicamente un usuario por su ID."""
    try:
        success, message = soft_delete_user(user_id)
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