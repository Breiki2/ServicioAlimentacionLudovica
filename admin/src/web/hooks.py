"""Hooks globales de ciclo de vida de la aplicación web."""

from flask import abort, g, redirect, request, session, url_for

from core.constants import ROL_ADMINISTRADOR
from web.api_decorators import autenticar_peticion_api


def register_hooks(app):
    """Registra hooks."""

    @app.before_request
    def check_web_authentication():
        """Protege toda la API con Bearer y todo el panel con sesión de admin."""
        # La identidad pertenece a esta petición, incluso con app_context externo.
        g.pop("current_user", None)
        g.pop("api_token", None)
        es_api = request.path == "/api" or request.path.startswith("/api/")
        if es_api:
            # El preflight CORS negocia el acceso y no ejecuta una operación.
            if (
                request.method == "OPTIONS"
                and request.headers.get("Origin")
                and request.headers.get("Access-Control-Request-Method")
            ):
                return None
            if (
                request.endpoint
                in ("api.api_auth.login", "api.api_auth.login_google")
                and request.method == "POST"
            ):
                return None
            if (
                request.endpoint == "api.api_configuracion.show"
                and request.method == "GET"
            ):
                return None
            if (
                request.endpoint == "api.api_health.estado_api"
                and request.method == "GET"
            ):
                return None
            return autenticar_peticion_api()
        # 1. Ignorar archivos estáticos
        if request.endpoint == "static" or request.path.startswith("/static"):
            return None

        # 2. Ignorar endpoints de autenticación pública (login)
        if request.path.startswith("/auth/login"):
            return None

        # 4. En el panel de administración web: si no hay sesión, al login
        if not session.get("user"):
            return redirect(url_for("auth.login"))
        if session["user"].get("rol") != ROL_ADMINISTRADOR:
            abort(403)

        return None
