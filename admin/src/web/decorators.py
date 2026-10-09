from functools import wraps

from flask import abort, jsonify, session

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
        user = session.get("user")
        if not user:
            abort(401)
        if user.get("rol") != ROL_ADMINISTRADOR:
            abort(403)
        return view(*args, **kwargs)

    return wrapper


def api_admin_required(view):
    """Restringe un endpoint de la API a usuarios autenticados con rol Administrador.

    Responde en formato JSON 401 (no autenticado) o 403 (no autorizado).
    """
    @wraps(view)
    def wrapper(*args, **kwargs):
        user = session.get("user")
        if not user:
            return jsonify({"error": "No autenticado."}), 401
        if user.get("rol") != ROL_ADMINISTRADOR:
            return jsonify({"error": "No autorizado. Se requiere rol de Administrador."}), 403
        return view(*args, **kwargs)

    return wrapper


def login_required(view):

    @wraps(view)
    def wrapper(*args, **kwargs):
        user = session.get("user")
        if not user:
            abort(401)
        return view(*args, **kwargs)
    return wrapper