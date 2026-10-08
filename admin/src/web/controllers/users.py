from core.users.exceptions import EmailAlreadyExistsError
from core.users.services import crear_user, soft_delete_user
from flask import Blueprint, jsonify, request
from core.users import toggle_block_user

users_bp = Blueprint("users", __name__, url_prefix="/users")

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