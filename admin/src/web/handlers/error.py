from dataclasses import dataclass
from flask import jsonify, render_template, request

@dataclass
class HTTPError:
    code: int
    message: str
    description: str

def _build_response(error: HTTPError):
    """Devuelve JSON si la petición es a la API, o la vista HTML si es web."""
    if request.path.startswith("/api") or request.is_json:
        return jsonify({
            "error": error.message,
            "description": error.description,
            "code": error.code
        }), error.code

    return render_template('error.html', error=error), error.code

def not_found(e):
    error = HTTPError(
        code=404,
        message="Recurso no encontrado",
        description=e.description
    )
    return _build_response(error)

def unauthorized(e):
    error = HTTPError(
        code=401,
        message="No autorizado",
        description=e.description
    )
    return _build_response(error)

def forbidden(e):
    error = HTTPError(
        code=403,
        message="Acceso denegado",
        description=e.description
    )
    return _build_response(error)

def internal_server_error(e):
    error = HTTPError(
        code=500,
        message="Error interno del servidor",
        description="Lo sentimos, ha ocurrido un error interno en el servidor."
    )
    return _build_response(error)