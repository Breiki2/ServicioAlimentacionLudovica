"""Decoradores de acceso para las vistas HTML de la administración."""

from functools import wraps

from flask import abort, redirect, session, url_for

from core.constants import ROL_ADMINISTRADOR


def admin_required(view):
    """Restringe una vista a usuarios autenticados con rol Administrador.

    Lee el usuario guardado en `session["user"]` (lo carga el login).
    Responde 401 si no hay sesión y 403 si el rol no es Administrador.

    Args:
        view (Callable): Función de vista a proteger.

    Returns:
        Callable: La vista envuelta con la verificación.
    """

    @wraps(view)
    def wrapper(*args, **kwargs):
        """Responde 401 sin sesión y 403 si el usuario no es Administrador."""
        user = session.get("user")
        if not user:
            abort(401)
        if user.get("rol") != ROL_ADMINISTRADOR:
            abort(403)
        return view(*args, **kwargs)

    return wrapper


def login_required(view):
    """Exige una sesión HTML; los endpoints JSON usan api_decorators."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        """Redirige al login si no hay una sesión iniciada."""
        user = session.get("user")
        if not user:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapper
