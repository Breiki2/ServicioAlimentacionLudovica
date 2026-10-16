"""Integridad, conservación y recorridos HTTP de los datos de demostración."""

from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from sqlalchemy import func, select

from core.database import BaseModel, db
from core.models import (
    Autorizacion, Configuracion, Cupo, Entrega, Pedido, Personal,
    ProgramacionPedido, Rol, Sector, Solicitud, User,
)
from core.models.jefe_sector import jefes_sector
from core.seed import seed_database


def _persona(dni):
    """Localiza una persona sin depender del ID asignado por la base."""
    return db.session.scalar(select(Personal).filter_by(dni=dni))


def _pedido(sector, comida, dia=None):
    """Localiza un escenario por sus datos visibles en la demostración."""
    return db.session.scalar(select(Pedido).where(
        Pedido.Sector.has(nombre=sector),
        Pedido.tipo_comida.has(nombre=comida),
        func.date(Pedido.fecha_pedido) == (dia or date.today()),
    ))


def _filas():
    """Captura todas las tablas, incluidas asociaciones y bajas lógicas."""
    db.session.flush()
    return {
        tabla.name: set(db.session.execute(select(tabla)).all())
        for tabla in BaseModel.metadata.sorted_tables
    }


def _login(client, email):
    """Comprueba las credenciales publicadas y devuelve un Bearer real."""
    respuesta = client.post("/api/auth/login", json={
        "email": email, "password": "demo1234",
    })
    assert respuesta.status_code == 200, respuesta.json
    return {"Authorization": f"Bearer {respuesta.json['token']}"}


def test_seed_integridad_del_circuito_y_catalogos(app):
    """Cada comida entregada tiene autorización, menú histórico y responsables."""
    seed_database()
    personas = db.session.scalars(select(Personal)).all()
    assert len(personas) == 59
    assert db.session.scalar(select(func.count(User.id))) == 12
    assert db.session.scalar(select(func.count(Sector.id))) == 12
    assert db.session.scalar(select(func.count(Cupo.id))) == 44
    for persona in personas:
        if persona.tipo_personal.nombre == "Residente":
            assert persona.sector_id is None
        else:
            assert persona.sector_id is not None

    pedidos = db.session.scalars(select(Pedido)).all()
    assert len(pedidos) == 17
    vistas = set()
    for pedido in pedidos:
        solicitudes = db.session.scalars(select(Solicitud).filter_by(
            pedido_id=pedido.id,
        ).order_by(Solicitud.id)).all()
        assert solicitudes
        cupo = db.session.scalar(select(Cupo).filter_by(
            sector_id=pedido.sector_id, tipo_comida_id=pedido.tipo_comida_id,
        ))
        for indice, solicitud in enumerate(solicitudes):
            clave = (
                pedido.fecha_pedido.date(), pedido.tipo_comida_id,
                solicitud.personal_id,
            )
            assert clave not in vistas
            vistas.add(clave)
            assert solicitud.estado == (indice >= cupo.cantidad)
            decisiones = db.session.scalars(select(Autorizacion).filter_by(
                solicitud_id=solicitud.id,
            )).all()
            if pedido.Estado.nombre == "Confirmado":
                assert decisiones == []
                assert solicitud.entrega_id is None
            else:
                assert len(decisiones) == 1
                decision = decisiones[0]
                assert decision.user.rol.nombre == "Servicio de Alimentación"
                assert decision.fecha_autorizacion.date() == pedido.fecha_pedido.date()
                if pedido.Estado.nombre == "Rechazado":
                    assert decision.autorizada is False
                if solicitud.entrega_id is not None:
                    assert decision.autorizada is True
                    entrega = solicitud.entrega
                    assert entrega.usuario.rol.nombre == "Sector Comedor"
                    assert entrega.personal.estado is True
                    assert entrega.fecha.date() == pedido.fecha_pedido.date()

    entregas = db.session.scalars(select(Entrega)).all()
    assert any(len(e.solicitudes) > 1 for e in entregas)
    assert any(len(e.solicitudes) == 1 for e in entregas)
    assert all(len({s.pedido_id for s in e.solicitudes}) == 1 for e in entregas)
    assert {p.periodicidad for p in db.session.scalars(select(ProgramacionPedido))} == {
        "diaria", "semanal", "mensual",
    }
    historica = db.session.scalar(select(Solicitud).filter_by(
        personal_id=_persona(30000900).id,
    ))
    assert historica.personal.estado is False
    assert historica.tipo_menu.nombre == "General"
    assert historica.personal.tipo_menu.nombre == "Celíaco"
    assert seed_database() == 0


def test_seed_conserva_ediciones_bajas_y_configuracion(app):
    """Repetir no repone personas retiradas ni cambia decisiones o contraseñas."""
    seed_database()
    pedido = _pedido("Quirófano", "Merienda")
    pedido.delete()
    solicitud = db.session.scalar(select(Solicitud).filter_by(pedido_id=pedido.id))
    solicitud.delete()
    persona = _persona(30000100)
    persona.nombre = "Nombre editado"
    persona.estado = False
    _persona(30000902).delete()
    usuario = db.session.scalar(select(User).filter_by(
        email="comedor.turno@hospital.gob.ar",
    ))
    usuario.activo = False
    usuario.password_hash = "hash cambiado por la demostración"
    db.session.scalar(select(Cupo).limit(1)).cantidad = 7
    configuracion = db.session.get(Configuracion, 1)
    configuracion.elementos_por_pagina = 3
    configuracion.modo_mantenimiento = True
    configuracion.mensaje_mantenimiento = "Pausa de demostración"
    db.session.commit()
    antes = _filas()
    assert seed_database() == 0
    assert _filas() == antes


def test_seed_revierte_altas_si_falla_el_commit(app, monkeypatch):
    """Una carga fallida conserva los datos ajenos y no deja circuitos parciales."""
    db.session.add(Sector(nombre="Previo", descripcion="Conservar"))
    db.session.commit()
    antes = _filas()

    def falla():
        """Simula un error después de los flush y antes de confirmar."""
        raise RuntimeError("Fallo de prueba")

    monkeypatch.setattr(db.session, "commit", falla)
    with pytest.raises(RuntimeError, match="Fallo de prueba"):
        seed_database()
    assert _filas() == antes


def test_seed_respeta_sector_previo_del_jefe_y_email_sin_mayusculas(
    app, password_hash_api,
):
    """No reasigna al Jefe ni duplica su correo al cargar una base existente."""
    sector = Sector(nombre="Destino previo", descripcion="Conservar")
    jefe = User(
        email="JEFE.QUIROFANO@hospital.gob.ar", dni=40000002,
        nombre="Jefe", apellido="Existente", password_hash=password_hash_api,
        rol=Rol(nombre="Jefe de Servicio"),
    )
    db.session.add_all([sector, jefe])
    db.session.flush()
    db.session.execute(jefes_sector.insert().values(
        usuario_id=jefe.id, sector_id=sector.id,
    ))
    db.session.commit()
    seed_database()
    assert db.session.scalar(select(func.count(User.id))) == 12
    assert jefe.email == "JEFE.QUIROFANO@hospital.gob.ar"
    assert jefe.password_hash == password_hash_api
    assert db.session.scalar(select(jefes_sector.c.sector_id).where(
        jefes_sector.c.usuario_id == jefe.id,
    )) == sector.id
    assert _pedido("Quirófano", "Almuerzo") is None
    assert seed_database() == 0


def test_seed_recorrido_de_roles_resumenes_y_entregas(app):
    """Los datos se consultan y una comida pendiente se entrega por HTTP."""
    seed_database()
    client = app.test_client()
    admin = client.post("/auth/login", data={
        "email": "demo@example.com", "password": "demo1234",
    })
    assert admin.status_code == 302
    assert client.get("/users").status_code == 200
    assert client.get("/api/personnel").status_code == 401
    bloqueado = client.post("/api/auth/login", json={
        "email": "jefe.bloqueado@hospital.gob.ar", "password": "demo1234",
    })
    assert bloqueado.status_code == 403
    jefe = _login(client, "jefe.quirofano@hospital.gob.ar")
    alimentacion = _login(client, "alimentacion@hospital.gob.ar")
    comedor = _login(client, "comedor@hospital.gob.ar")
    assert client.get("/api/requests", headers=jefe).json["paginacion"] == {
        "total": 11, "pagina": 1, "por_pagina": 10, "total_paginas": 2,
    }
    ajeno = _pedido("Médicos Internos", "Almuerzo")
    assert client.get(f"/api/requests/{ajeno.id}", headers=jefe).status_code == 403
    filtros = {
        "fecha_desde": date.today().isoformat(),
        "fecha_hasta": date.today().isoformat(),
    }
    for tipo, esperado in (
        ("requests", {"pedidas": 40}),
        ("authorizations", {"pedidas": 40, "autorizadas": 30, "diferencia": 10}),
        ("deliveries", {"autorizadas": 30, "entregadas": 6, "diferencia": 24}),
    ):
        respuesta = client.get(
            f"/api/summaries/{tipo}", query_string=filtros,
            headers=alimentacion,
        )
        assert respuesta.status_code == 200
        assert respuesta.json == esperado
    resumen_propio = client.get(
        "/api/summaries/requests", query_string=filtros, headers=jefe,
    )
    assert resumen_propio.json == {"pedidas": 35}
    pedido = _pedido("Quirófano", "Almuerzo")
    persona = _persona(30000104)
    cuerpo = {
        "pedido_id": pedido.id, "tipo_comida_id": pedido.tipo_comida_id,
        "responsable_id": _persona(30000129).id,
        "personas": [{"personal_id": persona.id, "tipo_menu_id": persona.tipo_menu_id}],
    }
    respuesta = client.post("/api/deliveries", json=cuerpo, headers=comedor)
    assert respuesta.status_code == 201
    repetida = client.post("/api/deliveries", json=cuerpo, headers=comedor)
    assert repetida.status_code == 409
    resumen = client.get(
        "/api/deliveries/summary", headers=comedor,
        query_string={"fecha": date.today().isoformat()},
    )
    assert resumen.status_code == 200
    antes = _filas()
    assert seed_database() == 0
    assert _filas() == antes


def test_seed_permite_modificar_y_autorizar_por_http(app):
    """Un pedido confirmado admite reemplazo nominativo y autorización parcial."""
    seed_database()
    client = app.test_client()
    jefe = _login(client, "jefe.quirofano@hospital.gob.ar")
    alimentacion = _login(client, "alimentacion@hospital.gob.ar")
    pedido = _pedido("Quirófano", "Merienda")
    personas = [_persona(30000001), _persona(30000902)]
    respuesta = client.put(f"/api/requests/{pedido.id}", headers=jefe,
                           json={"personas": [p.id for p in personas]})
    assert respuesta.status_code == 200, respuesta.json
    solicitudes = db.session.scalars(select(Solicitud).where(
        Solicitud.pedido_id == pedido.id, Solicitud.fecha_eliminacion.is_(None),
    ).order_by(Solicitud.id)).all()
    respuesta = client.put(
        f"/api/authorizations/{pedido.id}", headers=alimentacion,
        json={"solicitudes": [
            {"solicitud_id": s.id, "autorizada": indice == 0}
            for indice, s in enumerate(solicitudes)
        ]},
    )
    assert respuesta.status_code == 200, respuesta.json
    assert client.put(f"/api/requests/{pedido.id}", headers=jefe,
                      json={"personas": [p.id for p in personas]}).status_code == 409
    antes = _filas()
    assert seed_database() == 0
    assert _filas() == antes


def test_csv_de_demostracion_informa_altas_y_rechazos(app):
    """El archivo entregado se puede importar desde el panel administrativo."""
    seed_database()
    client = app.test_client()
    assert client.post("/auth/login", data={
        "email": "demo@example.com", "password": "demo1234",
    }).status_code == 302
    archivo = Path(__file__).resolve().parents[2] / "demo" / "personal_evaluacion.csv"
    with archivo.open("rb") as csv:
        respuesta = client.post("/staff/import", data={"archivo": (csv, archivo.name)})
    assert respuesta.status_code == 200
    assert _persona(31000001).sector_id is None
    assert _persona(31000002).sector.nombre == "Quirófano"
    assert _persona(31000003) is None
    assert db.session.scalar(select(func.count(Personal.id))) == 61
    assert b"Procesados" in respuesta.data
    assert b"Rechazados" in respuesta.data


@pytest.mark.parametrize("dia", [date(2026, 1, 1), date(2028, 3, 31)])
def test_seed_fechas_relativas_en_cambio_de_anio_y_mes(app, monkeypatch, dia):
    """El historial mensual cruza años y febrero sin perder sus tres fechas."""
    class Reloj(datetime):
        """Fija únicamente el reloj de la carga de demostración."""

        @classmethod
        def now(cls):
            """Devuelve una hora reproducible para los límites de calendario."""
            return cls.combine(dia, datetime.min.time())

    monkeypatch.setattr("core.seed.datetime", Reloj)
    seed_database()
    mensual = db.session.scalar(select(ProgramacionPedido).filter_by(
        periodicidad="mensual",
    ))
    assert len(mensual.pedidos) == 3
    assert all(p.fecha_pedido.date() < dia for p in mensual.pedidos)
    assert _pedido("Quirófano", "Almuerzo", dia + timedelta(days=1)) is not None
    assert seed_database() == 0
