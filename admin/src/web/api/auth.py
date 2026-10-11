from core.auth.exceptions import IncorrectPasswordError
from core.users.exceptions import AdminCannotUseApiError, UserBlockedError, UserNotFoundError
from flask import Blueprint, g, jsonify, request, current_app
from core.auth.services import autenticar_api, generar_token_api, revocar_token_api
from web.api_decorators import token_required

bp = Blueprint("api_auth", __name__, url_prefix="/auth")

@bp.post("/login")
def login():
    """Autentica a un usuario por API y retorna un token de acceso.

    Valida el email y la contraseña, y en caso de error muestra el
    mensaje correspondiente según la excepción levantada.
    """
    data = request.get_json(silent=True) or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password")

    if not email or not password:
        return jsonify({
            "error": "Datos inválidos",
            "description": "El correo electrónico y la contraseña son obligatorios."
        }), 400

    try:
        user = autenticar_api(email, password)
        token = generar_token_api(user, current_app.config["SECRET_KEY"])

        return jsonify({
            "token": token,
            "user": {
                "id": user.id,
                "email": user.email,
                "nombre": user.nombre,
                "apellido": user.apellido,
                "rol": user.rol.nombre
            }
        }), 200
    
    except (IncorrectPasswordError, UserNotFoundError):
        return jsonify({
            "error": "Credenciales inválidas",
            "description": "Corre electrónico y/o contraseña incorrectos."
        }), 401
    
    except AdminCannotUseApiError:
        return jsonify({
            "error": "Acceso no permitido",
            "description": "El rol Administrador no tiene acceso a la API operativa. Use el panel web de administración."
        }), 403
    
    except UserBlockedError:
        return jsonify({
            "error": "Acceso denegado",
            "description": "El usuario se encuentra bloqueado."
        }), 403

@bp.post("/logout")
@token_required
def logout():
    """Cierra la sesión del usuario autenticado revocando el token."""

    auth_header = request.headers.get("Authorization", "")
    _, _, token = auth_header.partition(" ")
    revocar_token_api(token, current_app.config["SECRET_KEY"])
    
    return jsonify({
        "message": "Sesión cerrada correctamente."
    }), 200

@bp.get("/me")
@token_required
def me():
    """Retorna los datos del usuario autenticado a partir del token."""
    user = g.current_user

    return jsonify({
        "id": user.id,
        "email": user.email,
        "nombre": user.nombre,
        "apellido": user.apellido,
        "rol": user.rol.nombre
        }), 200