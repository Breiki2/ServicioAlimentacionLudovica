from core.auth.exceptions import IncorrectPasswordError
from core.users.exceptions import UserBlockedError, UserNotFoundError
from flask import Blueprint, jsonify, request, session
from core.auth.services import autenticar
from web.decorators import login_required

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.post("/login")
def login():
    data = request.get_json() or {}
    
    email = data.get("email").strip().lower()
    password = data.get("password")

    try:
        user = autenticar(email, password)
        session["user"] = {
            "id": user.id,
            "email": user.email,
            "nombre": user.nombre,
            "apellido": user.apellido,
            "rol": user.rol.nombre
        }

        return jsonify({
            "message": "Inicio de sesión exitoso.",
            "user": {
                "id": user.id,
                "email": user.email,
                "nombre": user.nombre,
                "apellido": user.apellido,
                "rol": user.rol.nombre
            }
        }), 200
    
    except (IncorrectPasswordError, UserNotFoundError):
        return jsonify({"error": "Correo electrónico o contraseña incorrectos."}), 401
    
    except UserBlockedError:
        return jsonify({"error": "El usuario se encuentra bloqueado."}), 403

@auth_bp.post("/logout")
@login_required
def logout():
    session.clear()
    return jsonify({"message": "Sesión cerrada exitosamente."}), 200

@auth_bp.get("/me")
@login_required
def get_current_user():
    user = session.get("user_id")
    if user:
        return jsonify(user), 200
    else:
        return jsonify({"error": "No hay usuario autenticado."}), 401