"""Endpoints de autenticación de la API: login, logout y usuario autenticado.
"""

from core.auth.exceptions import (
    IncorrectPasswordError,
    InvalidGoogleTokenError,
)
from core.users.exceptions import (
    AdminCannotUseApiError,
    UserBlockedError,
    UserNotFoundError,
)
from flask import Blueprint, g, jsonify, request, current_app
from core.auth.services import (
    autenticar_api,
    autenticar_google_api,
    generar_token_api,
    revocar_token_api,
    serializar_usuario_api,
)
from core.auth.validators import (
    validar_credencial_google,
    validar_credenciales,
)
from web.api_decorators import ROLES_OPERATIVOS, roles_required

bp = Blueprint("api_auth", __name__, url_prefix="/auth")


@bp.post("/login")
def login():
    """Autentica a un usuario por API y retorna un token de acceso.

    Valida el email y la contraseña, y en caso de error muestra el
    mensaje correspondiente según la excepción levantada.
    """
    data, errores = validar_credenciales(request.get_json(silent=True))
    if errores:
        return (
            jsonify(
                {
                    "error": "Datos inválidos",
                    "errores": errores,
                }
            ),
            400,
        )

    try:
        user = autenticar_api(data["email"], data["password"])
        token = generar_token_api(user, current_app.config["SECRET_KEY"])

        return (
            jsonify(
                {
                    "token": token,
                    "user": serializar_usuario_api(user),
                }
            ),
            200,
        )

    except (IncorrectPasswordError, UserNotFoundError):
        return (
            jsonify(
                {
                    "error": "Credenciales inválidas",
                    "description": "Correo electrónico y/o contraseña incorrectos.",
                }
            ),
            401,
        )

    except AdminCannotUseApiError:
        return (
            jsonify(
                {
                    "error": "Acceso no permitido",
                    "description": "El rol Administrador no tiene acceso a la API operativa. Use el panel web de administración.",
                }
            ),
            403,
        )

    except UserBlockedError:
        return (
            jsonify(
                {
                    "error": "Acceso denegado",
                    "description": "El usuario se encuentra bloqueado.",
                }
            ),
            403,
        )


@bp.post("/google")
def login_google():
    """Autentica a un usuario por API con un ID token de Google Identity Services."""
    data, errores = validar_credencial_google(request.get_json(silent=True))
    if errores:
        return (
            jsonify(
                {
                    "error": "Datos inválidos",
                    "errores": errores,
                }
            ),
            400,
        )

    try:
        user = autenticar_google_api(
            data["credential"],
            current_app.config.get("GOOGLE_CLIENT_ID", ""),
        )
        token = generar_token_api(user, current_app.config["SECRET_KEY"])

        return (
            jsonify(
                {
                    "token": token,
                    "user": serializar_usuario_api(user),
                }
            ),
            200,
        )

    except InvalidGoogleTokenError:
        return (
            jsonify(
                {
                    "error": "Credenciales de Google inválidas",
                    "description": "No se pudo verificar el token de Google. Intentá iniciar sesión nuevamente.",
                }
            ),
            401,
        )

    except UserNotFoundError:
        return (
            jsonify(
                {
                    "error": "Usuario no registrado",
                    "description": "Tu cuenta de Google no está registrada en el sistema. Solicitá el alta al Administrador.",
                }
            ),
            403,
        )

    except AdminCannotUseApiError:
        return (
            jsonify(
                {
                    "error": "Acceso no permitido",
                    "description": "El rol Administrador no tiene acceso a la API operativa. Use el panel web de administración.",
                }
            ),
            403,
        )

    except UserBlockedError:
        return (
            jsonify(
                {
                    "error": "Acceso denegado",
                    "description": "El usuario se encuentra bloqueado.",
                }
            ),
            403,
        )


@bp.post("/logout")
@roles_required(*ROLES_OPERATIVOS)
def logout():
    """Cierra la sesión del usuario autenticado revocando el token."""

    if not revocar_token_api(g.api_token, current_app.config["SECRET_KEY"]):
        return jsonify({"error": "No se pudo revocar el token."}), 401

    return jsonify({"message": "Sesión cerrada correctamente."}), 200


@bp.get("/me")
@roles_required(*ROLES_OPERATIVOS)
def me():
    """Retorna los datos del usuario autenticado a partir del token."""
    user = g.current_user

    return jsonify(serializar_usuario_api(user)), 200
