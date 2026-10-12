"""Pruebas web de la asignación de Jefes de Servicio desde la edición de sectores."""

import re

import pytest

from core.constants import ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO
from core.database import db
from core.models import Rol, Sector, User


@pytest.fixture
def datos(app):
    """Crea sectores activos e inactivos, jefes libres, bloqueados y ya asociados."""
    with app.app_context():
        rol = Rol(nombre=ROL_JEFE_SERVICIO)
        libre, ocupado, otro_libre, bloqueado, asociado = (
            User(
                dni=40000000 + n,
                email=f"{alias}@example.com",
                nombre=alias.title(),
                apellido="Apellido",
                password_hash="hash-de-prueba",
                rol=rol,
                activo=alias not in ("bloqueado", "asociado"),
            )
            for n, alias in enumerate(
                ("libre", "ocupado", "otro", "bloqueado", "asociado")
            )
        )
        activo = Sector(
            nombre="Pediatría", descripcion="Pediatría", activo=True
        )
        inactivo = Sector(
            nombre="Traumatología",
            descripcion="Traumatología",
            activo=False,
            jefes=[asociado],
        )
        con_jefe = Sector(
            nombre="Cardiología",
            descripcion="Cardiología",
            activo=True,
            jefes=[ocupado],
        )
        db.session.add_all(
            [
                libre,
                ocupado,
                otro_libre,
                bloqueado,
                asociado,
                activo,
                inactivo,
                con_jefe,
            ]
        )
        db.session.commit()
        return {
            "libre": libre.id,
            "ocupado": ocupado.id,
            "otro": otro_libre.id,
            "bloqueado": bloqueado.id,
            "asociado": asociado.id,
            "activo": activo.id,
            "inactivo": inactivo.id,
        }


def _sesion(client, rol):
    """Simula una sesión iniciada con el rol indicado."""
    with client.session_transaction() as sesion:
        sesion["user"] = {
            "id": 1,
            "email": "usuario@example.com",
            "nombre": "Usuario",
            "apellido": "Prueba",
            "rol": rol,
        }


def _checkbox(html, usuario_id):
    """Devuelve la etiqueta <input> del checkbox del jefe indicado."""
    return re.search(
        rf'<input type="checkbox" name="jefes" value="{usuario_id}"[^>]*>',
        html,
    ).group(0)


def _datos_form(jefes, activo="activo", nombre="Pediatría"):
    """Arma el cuerpo del formulario de edición."""
    return {
        "nombre": nombre,
        "descripcion": nombre,
        "activo": activo,
        "jefes": [str(jefe) for jefe in jefes],
    }


def test_asignar_requiere_sesion(app, datos):
    """Sin sesión la asignación redirige al login HTML."""
    respuesta = app.test_client().post(
        f"/sectors/{datos['activo']}/edit", data=_datos_form([datos["libre"]])
    )
    assert respuesta.status_code == 302


def test_asignar_requiere_rol_administrador(app, datos):
    """Un Jefe de Servicio no puede asignar responsables."""
    client = app.test_client()
    _sesion(client, ROL_JEFE_SERVICIO)
    respuesta = client.post(
        f"/sectors/{datos['activo']}/edit", data=_datos_form([datos["libre"]])
    )
    assert respuesta.status_code == 403


def test_administrador_asigna_varios_jefes(app, datos):
    """El Administrador asigna dos jefes y vuelve a la edición del sector."""
    client = app.test_client()
    _sesion(client, ROL_ADMINISTRADOR)
    respuesta = client.post(
        f"/sectors/{datos['activo']}/edit",
        data=_datos_form([datos["libre"], datos["otro"]]),
    )
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith(
        f"/sectors/{datos['activo']}/edit"
    )
    with app.app_context():
        sector = db.session.get(Sector, datos["activo"])
        assert {jefe.id for jefe in sector.jefes} == {
            datos["libre"],
            datos["otro"],
        }


def test_asignar_jefe_de_otro_sector_responde_400(app, datos):
    """El servidor rechaza un jefe asociado a otro sector aunque el front lo bloquee."""
    client = app.test_client()
    _sesion(client, ROL_ADMINISTRADOR)
    respuesta = client.post(
        f"/sectors/{datos['activo']}/edit",
        data=_datos_form([datos["ocupado"]]),
    )
    assert respuesta.status_code == 400
    assert "ya es responsable del sector Cardiología" in respuesta.get_data(
        as_text=True
    )


def test_edicion_deshabilita_jefe_de_otro_sector(app, datos):
    """En un sector activo solo se deshabilita el jefe que está en otro sector."""
    client = app.test_client()
    _sesion(client, ROL_ADMINISTRADOR)
    html = client.get(f"/sectors/{datos['activo']}/edit").get_data(
        as_text=True
    )
    assert "disabled" in _checkbox(html, datos["ocupado"])
    assert "disabled" not in _checkbox(html, datos["libre"])


def test_edicion_de_sector_inactivo_bloquea_nuevas_asignaciones(app, datos):
    """En un sector inactivo se avisa y se deshabilitan los jefes no asociados."""
    client = app.test_client()
    _sesion(client, ROL_ADMINISTRADOR)
    html = client.get(f"/sectors/{datos['inactivo']}/edit").get_data(
        as_text=True
    )
    assert "no se pueden asignar nuevos Jefes de Servicio" in html
    assert "disabled" in _checkbox(html, datos["libre"])
    assert "disabled" in _checkbox(html, datos["bloqueado"])


def test_edicion_de_sector_inactivo_no_deshabilita_jefe_asociado(app, datos):
    """El jefe ya asociado sigue habilitado para que su asociación se envíe al guardar."""
    client = app.test_client()
    _sesion(client, ROL_ADMINISTRADOR)
    html = client.get(f"/sectors/{datos['inactivo']}/edit").get_data(
        as_text=True
    )
    checkbox = _checkbox(html, datos["asociado"])
    assert "checked" in checkbox
    assert "disabled" not in checkbox


def test_asignar_jefe_bloqueado_a_sector_inactivo_responde_400(app, datos):
    """Escenario 4 por HTTP: un jefe nuevo se rechaza aunque esté bloqueado."""
    client = app.test_client()
    _sesion(client, ROL_ADMINISTRADOR)
    respuesta = client.post(
        f"/sectors/{datos['inactivo']}/edit",
        data=_datos_form(
            [datos["asociado"], datos["bloqueado"]],
            activo="inactivo",
            nombre="Traumatología",
        ),
    )
    assert respuesta.status_code == 400
    assert (
        "No se pueden asignar Jefes de Servicio a un sector inactivo."
        in respuesta.get_data(as_text=True)
    )
    with app.app_context():
        jefes = db.session.get(Sector, datos["inactivo"]).jefes
        assert [jefe.id for jefe in jefes] == [datos["asociado"]]
