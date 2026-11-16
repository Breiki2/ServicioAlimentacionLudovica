"""Pruebas del catalogo de comidas de la API."""

from core.constants import ROL_ADMINISTRADOR, ROL_SERVICIO_ALIMENTACION
from core.database import db
from core.models.tipo_comida import TipoComida


def test_catalogo_comidas_y_permisos(app, usuarios_api, bearer_headers):
    """La consulta requiere sesion y rol operativo y devuelve IDs reales."""
    comida = TipoComida(nombre="Cena prueba")
    db.session.add(comida)
    db.session.commit()
    client = app.test_client()
    assert client.get("/api/meal-types").status_code == 401
    admin = bearer_headers(usuarios_api[ROL_ADMINISTRADOR])
    assert client.get("/api/meal-types", headers=admin).status_code == 403
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    respuesta = client.get("/api/meal-types", headers=headers)
    assert respuesta.status_code == 200
    assert {"id": comida.id, "nombre": comida.nombre} in respuesta.json
