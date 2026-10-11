"""Hooks globales de ciclo de vida de la aplicación web."""

from flask import redirect, request, session, url_for


def register_hooks(app):
    """Registra hooks."""

    @app.before_request
    def check_web_authentication():
        # 1. Ignorar archivos estáticos
        if request.endpoint == "static" or request.path.startswith("/static"):
            return None

        # 2. Ignorar endpoints de autenticación pública (login)
        if request.path.startswith("/auth/login"):
            return None

        # 3. La API JSON tiene sus propias reglas (tokens / respuestas 401 JSON)
        if request.path.startswith("/api"):
            return None

        # 4. En el panel de administración web: si no hay sesión, al login
        if not session.get("user"):
            return redirect(url_for("auth.login"))

        return None