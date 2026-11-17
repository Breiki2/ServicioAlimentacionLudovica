"""Pruebas de permisos y conservación de historial en la baja de personal."""

from datetime import datetime

import pytest
from sqlalchemy.exc import IntegrityError

from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.auth.services import generar_token_api
from core.users.queries import find_rol_by_nombre
from core.models import (
    Autorizacion,
    Entrega,
    Estado,
    Pedido,
    Personal,
    Rol,
    Sector,
    Solicitud,
    TipoComida,
    TipoMenu,
    TipoPersonal,
    User,
)
from core.models.jefe_sector import jefes_sector


@pytest.fixture
def datos_baja(app):
    """Crea personas, sectores y un Jefe cuya asignación reside en la BD."""
    with app.app_context():
        sector = Sector(nombre="Guardia", descripcion="Guardia", activo=True)
        otro_sector = Sector(
            nombre="Laboratorio", descripcion="Laboratorio", activo=True
        )
        tipo_fijo = TipoPersonal(nombre="Personal Fijo")
        tipo_residente = TipoPersonal(nombre="Residente")
        menu = TipoMenu(nombre="General")
        rol = Rol(nombre=ROL_JEFE_SERVICIO)
        jefe = User(
            dni=40000000,
            email="jefe@example.com",
            nombre="Ana",
            apellido="Pérez",
            password_hash="hash-de-prueba",
            rol=rol,
            activo=True,
        )
        persona = Personal(
            dni=30000000,
            nombre="María",
            apellido="Gómez",
            estado=True,
            tipo_personal=tipo_fijo,
            tipo_menu=menu,
            sector=sector,
        )
        otra_persona = Personal(
            dni=30000001,
            nombre="Juan",
            apellido="López",
            estado=True,
            tipo_personal=tipo_fijo,
            tipo_menu=menu,
            sector=otro_sector,
        )
        residente = Personal(
            dni=30000002,
            nombre="Julia",
            apellido="Ruiz",
            estado=True,
            tipo_personal=tipo_residente,
            tipo_menu=menu,
        )
        db.session.add_all(
            [sector, otro_sector, jefe, persona, otra_persona, residente]
        )
        db.session.flush()
        db.session.execute(
            jefes_sector.insert().values(
                usuario_id=jefe.id, sector_id=sector.id
            )
        )
        db.session.commit()
        return {
            "persona": persona.id,
            "otra_persona": otra_persona.id,
            "residente": residente.id,
            "jefe": jefe.id,
            "sector": sector.id,
            "otro_sector": otro_sector.id,
        }


def _cliente_autenticado(app, rol, datos):
    """Emite Bearer para un usuario real y agrega una sesión adulterada."""
    client = app.test_client()
    usuario = db.session.get(User, datos["jefe"])
    rol_modelo = find_rol_by_nombre(rol)
    if rol_modelo is None:
        rol_modelo = Rol(nombre=rol)
    usuario.rol = rol_modelo
    db.session.commit()
    token = generar_token_api(usuario, app.config["SECRET_KEY"])
    client.environ_base["HTTP_AUTHORIZATION"] = f"Bearer {token}"
    with client.session_transaction() as sesion:
        sesion["user"] = {
            "id": datos["jefe"],
            "rol": rol,
            "sector_id": datos["otro_sector"],
        }
    return client


def _crear_historial(app, datos, con_solicitud):
    """Registra un retiro y, opcionalmente, un pedido autorizado."""
    with app.app_context():
        responsable = db.session.get(
            Personal, datos["otra_persona"] if con_solicitud else datos["persona"]
        )
        entrega = Entrega(
            personal_id=responsable.id,
            responsable_dni=str(responsable.dni),
            responsable_nombre=responsable.nombre,
            responsable_apellido=responsable.apellido,
            usuario_id=datos["jefe"],
        )
        db.session.add(entrega)
        if con_solicitud:
            comida = TipoComida(nombre="Almuerzo")
            db.session.add(comida)
            pedido = Pedido(
                fecha_pedido=datetime(2026, 10, 10).date(),
                sector_id=datos["sector"],
                usuario_id=datos["jefe"],
                Estado=Estado(nombre="autorizado"),
            )
            solicitud = Solicitud(
                pedido=pedido,
                personal_id=datos["persona"],
                entrega=entrega,
                tipo_comida=comida,
                tipo_menu=db.session.get(Personal, datos["persona"]).tipo_menu,
            )
            db.session.add(
                Autorizacion(
                    solicitud=solicitud,
                    autorizada=True,
                    fecha_autorizacion=datetime(2026, 10, 10),
                    user_id=datos["jefe"],
                )
            )
        db.session.commit()


def test_baja_sin_sesion_responde_401_antes_de_buscar(app):
    """Una persona inexistente también requiere autenticación previa."""
    response = app.test_client().delete("/api/personnel/999")
    assert response.status_code == 401


@pytest.mark.parametrize("rol", [ROL_SERVICIO_ALIMENTACION, ROL_JEFE_SERVICIO])
def test_baja_sin_historial_es_logica(app, datos_baja, rol):
    """Los roles habilitados dan de baja sin el atributo inexistente email."""
    client = _cliente_autenticado(app, rol, datos_baja)
    response = client.delete(f"/api/personnel/{datos_baja['persona']}")
    assert response.status_code == 200
    assert response.get_json()["success"] is True
    assert "Gómez, María (DNI 30000000)" in response.get_json()["message"]
    with app.app_context():
        persona = db.session.get(Personal, datos_baja["persona"])
        assert persona.is_deleted
        assert persona.estado is False
    assert (
        client.delete(f"/api/personnel/{datos_baja['persona']}").status_code
        == 404
    )


@pytest.mark.parametrize("con_solicitud", [False, True])
def test_baja_con_historial_desactiva_sin_ocultar(
    app, datos_baja, con_solicitud
):
    """Conserva retiros, solicitudes y autorizaciones existentes."""
    _crear_historial(app, datos_baja, con_solicitud)
    client = _cliente_autenticado(app, ROL_SERVICIO_ALIMENTACION, datos_baja)
    response = client.delete(f"/api/personnel/{datos_baja['persona']}")
    assert response.status_code == 200
    assert "se desactivó" in response.get_json()["message"]
    with app.app_context():
        persona = db.session.get(Personal, datos_baja["persona"])
        assert persona.estado is False
        assert not persona.is_deleted
        responsable = (
            datos_baja["otra_persona"] if con_solicitud else persona.id
        )
        assert db.session.get(Entrega, 1).personal_id == responsable
        if con_solicitud:
            assert db.session.get(Solicitud, 1).personal_id == persona.id
            assert db.session.get(Autorizacion, 1).autorizada is True
    listado = client.get("/api/personnel?activo=false").get_json()
    assert datos_baja["persona"] in [p["id"] for p in listado["personnel"]]


@pytest.mark.parametrize("persona", ["otra_persona", "residente"])
def test_jefe_no_puede_retirar_personal_ajeno_ni_residentes(
    app, datos_baja, persona
):
    """El sector enviado en sesión no otorga permisos sobre otro sector."""
    client = _cliente_autenticado(app, ROL_JEFE_SERVICIO, datos_baja)
    response = client.delete(f"/api/personnel/{datos_baja[persona]}")
    assert response.status_code == 403
    with app.app_context():
        ficha = db.session.get(Personal, datos_baja[persona])
        assert ficha.estado is True
        assert not ficha.is_deleted


def test_jefe_sin_sector_no_puede_dar_de_baja(app, datos_baja):
    """Un Jefe sin asignación no tiene permisos sobre las fichas."""
    with app.app_context():
        db.session.execute(jefes_sector.delete())
        db.session.commit()
    client = _cliente_autenticado(app, ROL_JEFE_SERVICIO, datos_baja)
    assert (
        client.delete(f"/api/personnel/{datos_baja['persona']}").status_code
        == 403
    )


def test_comedor_no_puede_dar_de_baja(app, datos_baja):
    """El rol Comedor recibe 403 incluso si la persona no existe."""
    client = _cliente_autenticado(app, ROL_SECTOR_COMEDOR, datos_baja)
    assert client.delete("/api/personnel/999").status_code == 403
    assert (
        client.delete(f"/api/personnel/{datos_baja['persona']}").status_code
        == 403
    )


def test_persona_inexistente_responde_404(app, datos_baja):
    """Un usuario habilitado recibe 404 ante una ficha inexistente."""
    client = _cliente_autenticado(app, ROL_SERVICIO_ALIMENTACION, datos_baja)
    assert client.delete("/api/personnel/999").status_code == 404


def test_error_de_integridad_revierte_la_baja(app, datos_baja, monkeypatch):
    """Una transacción fallida no persiste una baja parcial."""
    with app.app_context():
        sesion = db.session

        def fallar_commit():
            """Simula un conflicto al confirmar la operación."""
            raise IntegrityError("baja", {}, Exception("conflicto"))

        monkeypatch.setattr(sesion, "commit", fallar_commit)
        from core.personal.services import soft_delete_personal

        exito, _, codigo = soft_delete_personal(
            datos_baja["persona"],
            {"id": datos_baja["jefe"], "rol": ROL_ADMINISTRADOR},
        )
        assert exito is False
        assert codigo == 409
        persona = db.session.get(Personal, datos_baja["persona"])
        assert persona.estado is True
        assert not persona.is_deleted
