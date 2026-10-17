"""Controlador HTML de autenticación de la administración."""

from core.auth.exceptions import IncorrectPasswordError
from core.constants import ROL_ADMINISTRADOR
from core.users.exceptions import (
    UserBlockedError,
    UserNotFoundError,
    UserIsNotAdminError,
)
from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from core.auth.services import autenticar_admin
from core.auth.validators import validar_credenciales
from web.decorators import login_required

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.get("/login")
def login():
    """Muestra la vista de login para administradores.

    Si el usuario ya tiene una sesión activa con rol de administrador,
    se redirige al inicio de la aplicación.
    """
    user = session.get("user")
    if user and user.get("rol") == ROL_ADMINISTRADOR:
        return redirect(url_for("home"))
    return render_template("auth/login.html")


@bp.post("/login")
def login_post():
    """Autentica a un administrador y crea la sesión del usuario.

    Valida el email y la contraseña, y en caso de error muestra el
    mensaje correspondiente según la excepción levantada.
    """
    data, errores = validar_credenciales(dict(request.form))
    if errores:
        flash("Ingresá un correo y una contraseña válidos.", "error")
        return render_template("auth/login.html"), 400
    email = data["email"]
    password = data["password"]

    try:
        user = autenticar_admin(email, password)
        session.clear()

        session["user"] = {
            "id": user.id,
            "email": user.email,
            "nombre": user.nombre,
            "apellido": user.apellido,
            "rol": user.rol.nombre,
        }

        return redirect(url_for("home"))

    except (IncorrectPasswordError, UserNotFoundError):
        flash("Correo electrónico o contraseña incorrectos.", "error")
        return render_template("auth/login.html"), 401

    except UserIsNotAdminError:
        # dejo los errores diferenciados pero con la misma salida para no revelar información.
        # eventualmente se podría poner un logger para registrar intentos fallidos y su motivo.
        flash("Correo electrónico o contraseña incorrectos.", "error")
        return render_template("auth/login.html"), 401

# TODO: REFACTOR.
# un administrador nunca puede estar bloqueado así que esta excepción nunca se levantaría en la app web.
# ahora el autenticar admin usa el método autenticar de la api que sí levanta la excepción de UserBlocked.

    except UserBlockedError:
        # ídem excepción de arriba
        # si el usuario común está bloqueado se le informará en el login de la api.
        flash("Correo electrónico o contraseña incorrectos.", "error")
        return render_template("auth/login.html"), 401


@bp.post("/logout")
@login_required
def logout():
    """Cierra la sesión del usuario autenticado y redirige al login."""
    session.clear()
    return redirect(url_for("auth.login"))


@bp.get("/me")
@login_required
def me():
    """Muestra el perfil del usuario autenticado en formato HTML."""

    user = session.get("user")
    if not user:
        return redirect(url_for("auth.login"))

    return render_template("auth/me.html", user=user)
