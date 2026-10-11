from core.auth.exceptions import IncorrectPasswordError
from core.constants import ROL_ADMINISTRADOR
from core.users.exceptions import UserBlockedError, UserNotFoundError, UserIsNotAdminError
from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, session, url_for
from core.auth.services import autenticar, autenticar_admin
from web.decorators import login_required

bp = Blueprint("auth", __name__, url_prefix="/auth")

@bp.get("/login")
def login():
    """"""
    user = session.get("user")
    if user and user.get("rol") == ROL_ADMINISTRADOR:
        return redirect(url_for("home"))
    return render_template("auth/login.html")


@bp.post("/login")
def login_post():
    data = request.form
    email = data.get("email").strip().lower()
    password = data.get("password")

    try:
        user = autenticar_admin(email, password)
        session.clear()

        session["user"] = {
            "id": user.id,
            "email": user.email,
            "nombre": user.nombre,
            "apellido": user.apellido,
            "rol": user.rol.nombre
        }

        return redirect(url_for("home"))
    
    except (IncorrectPasswordError, UserNotFoundError):
        flash("Correo electrónico o contraseña incorrectos.", "error")
        return render_template("auth/login.html"), 401

    except UserIsNotAdminError:
        flash("Este usuario no tiene permisos de administrador.", "error")
        return render_template("auth/login.html"), 403

    except UserBlockedError:
        flash("Este usuario se encuentra bloqueado.", "error")
        return render_template("auth/login.html"), 403

@bp.post("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("auth.login"))

@bp.get("/me")
@login_required
def me():
    """Muestra el perfil del usuario autenticado en HTML."""

    user = session.get("user")
    if not user:
        return redirect(url_for("auth.login"))

    return render_template("auth/me.html", user=user)