"""Manejadores de errores HTTP con respuesta JSON para la API o HTML para la
web.
"""

from dataclasses import dataclass
from flask import jsonify, render_template, request


@dataclass
class HTTPError:
    """Datos de un error HTTP para armar la respuesta."""
    code: int
    message: str
    description: str


def _build_response(error: HTTPError):
    """Devuelve JSON si la petición es a la API, o la vista HTML si es web."""
    if request.path == "/api" or request.path.startswith("/api/"):
        return (
            jsonify(
                {
                    "error": error.message,
                    "description": error.description,
                    "code": error.code,
                }
            ),
            error.code,
        )

    return render_template("error.html", error=error), error.code


def not_found(e):
    """Responde un error 404."""
    error = HTTPError(
        code=404, message="Recurso no encontrado", description=e.description
    )
    return _build_response(error)


def unauthorized(e):
    """Responde un error 401."""
    error = HTTPError(
        code=401, message="No autorizado", description=e.description
    )
    return _build_response(error)


def forbidden(e):
    """Responde un error 403."""
    error = HTTPError(
        code=403, message="Acceso denegado", description=e.description
    )
    return _build_response(error)


def internal_server_error(e):
    """Responde un error 500 sin exponer detalles internos."""
    error = HTTPError(
        code=500,
        message="Error interno del servidor",
        description="Lo sentimos, ha ocurrido un error interno en el servidor.",
    )
    return _build_response(error)


def bad_request(e):
    """Devuelve un error de entrada con el formato de la aplicación."""
    return _build_response(HTTPError(400, "Datos inválidos", e.description))


def method_not_allowed(e):
    """Responde a métodos HTTP no disponibles sin producir HTML en la API."""
    respuesta, status = _build_response(
        HTTPError(405, "Método no permitido", e.description)
    )
    return respuesta, status, {"Allow": ", ".join(e.valid_methods or [])}


def conflict(e):
    """Informa conflictos con los registros existentes."""
    return _build_response(HTTPError(409, "Conflicto", e.description))


def unsupported_media_type(e):
    """Informa tipos de contenido no soportados."""
    return _build_response(
        HTTPError(415, "Contenido no soportado", e.description)
    )


def http_exception(e):
    """Mantiene JSON para cualquier otro error HTTP de la API, como 413."""
    return _build_response(HTTPError(e.code or 500, e.name, e.description))
