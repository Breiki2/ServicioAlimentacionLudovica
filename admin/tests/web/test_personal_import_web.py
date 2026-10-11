"""Pruebas web de los puntos de entrada para importar personal."""

import io

from core.database import db
from core.models.sector import Sector
from core.models.tipo_menu import TipoMenu
from core.models.tipo_personal import TipoPersonal


def _crear_catalogos():
    """Crea catálogos mínimos y devuelve sus IDs."""
    tipo_fijo = TipoPersonal(nombre="Personal Fijo")
    menu = TipoMenu(nombre="General")
    sector = Sector(nombre="Laboratorio", descripcion="Sector de prueba", activo=True)
    db.session.add_all([tipo_fijo, menu, sector])
    db.session.commit()
    return tipo_fijo.id, menu.id, sector.id


def _csv(tipo_personal_id, tipo_menu_id, sector_id):
    """Construye el archivo de prueba."""
    contenido = (
        "dni,nombre,apellido,estado,tipo_personal_id,tipo_menu_id,sector_id\n"
        f"30123456,Ana,Gomez,activo,{tipo_personal_id},{tipo_menu_id},{sector_id}\n"
    )
    return io.BytesIO(contenido.encode("utf-8"))


def _sesion_admin(client):
    """Autentica al cliente de prueba como Administrador."""
    with client.session_transaction() as sesion:
        sesion["user"] = {
            "id": 1,
            "email": "admin@example.com",
            "nombre": "Admin",
            "apellido": "Prueba",
            "rol": "Administrador",
            "role": "Administrador",
        }


def test_api_importa_csv_y_devuelve_informe(app):
    """El endpoint multipart devuelve el informe de la importación."""
    with app.app_context():
        tipo_id, menu_id, sector_id = _crear_catalogos()

    client = app.test_client()
    _sesion_admin(client)
    respuesta = client.post(
        "/api/personnel/import",
        data={"archivo": (_csv(tipo_id, menu_id, sector_id), "personal.csv")},
        content_type="multipart/form-data",
    )

    assert respuesta.status_code == 200
    assert respuesta.json["procesados"] == 1
    assert respuesta.json["importados"] == 1


def test_pantalla_html_muestra_informe(app):
    """La pantalla administrativa permite cargar el archivo y muestra el resumen."""
    with app.app_context():
        tipo_id, menu_id, sector_id = _crear_catalogos()

    client = app.test_client()
    _sesion_admin(client)
    respuesta = client.post(
        "/staff/import",
        data={"archivo": (_csv(tipo_id, menu_id, sector_id), "personal.csv")},
        content_type="multipart/form-data",
    )

    assert respuesta.status_code == 200
    assert b"Resultado de la importaci" in respuesta.data
    assert b"Importados:" in respuesta.data


def test_api_importacion_requiere_administrador(app):
    """El endpoint rechaza usuarios no autenticados."""
    respuesta = app.test_client().post("/api/personnel/import")

    assert respuesta.status_code == 401
