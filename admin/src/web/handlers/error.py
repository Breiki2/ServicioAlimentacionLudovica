from dataclasses import dataclass
from flask import render_template

@dataclass
class HTTPError:
    code: int
    message: str
    description: str

def not_found(e):
    error = HTTPError(
        code=404,
        message="Página no encontrada",
        description="Lo sentimos, la página que estás buscando no existe."
    )
    return render_template('error.html', error=error), 404

def unauthorized(e):
    error = HTTPError(
        code=401,
        message="No autorizado",
        description="No tienes permisos para acceder a esta sección."
    )
    return render_template('error.html', error=error), 401

def forbidden(e):
    error = HTTPError(
        code=403,
        message="Acceso denegado",
        description="Tu rol no tiene permisos para realizar esta acción."
    )
    return render_template('error.html', error=error), 403

def internal_server_error(e):
    error = HTTPError(
        code=500,
        message="Error interno del servidor",
        description="Lo sentimos, ha ocurrido un error interno en el servidor."
    )
    return render_template('error.html', error=error), 500