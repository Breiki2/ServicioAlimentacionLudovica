"""Pruebas de generación de almuerzos de residentes."""

from datetime import date, datetime, time, timedelta
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from sqlalchemy import select

from core.constants import ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION
from core.database import db
from core.models import Autorizacion, Cupo, Estado, Pedido, Personal, Sector, Solicitud, TipoComida, TipoMenu, TipoPersonal, User, jefes_sector


def preparar():
    """Crea el sector especial y un residente activo."""
    sector = Sector(nombre="Residentes", descripcion="Residentes", activo=True)
    comida = TipoComida(nombre="Almuerzo")
    estado = Estado(nombre="Autorizado")
    menu = TipoMenu(nombre="General")
    tipo = TipoPersonal(nombre="Residente")
    residente = Personal(dni=31000001, nombre="Ana", apellido="Paz", estado=True, tipo_personal=tipo, tipo_menu=menu)
    db.session.add_all([sector, comida, estado, residente])
    db.session.commit()
    return residente


def test_generar_y_repetir_sin_duplicar(app, usuarios_api, bearer_headers):
    """Autoriza por día, conserva el menú y reporta una repetición omitida."""
    persona = preparar()
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    inicio = date.today()
    datos = {"fecha_inicio": inicio.isoformat(), "fecha_fin": (inicio + timedelta(days=1)).isoformat()}
    primera = client.post("/api/resident-lunches", json=datos, headers=headers)
    assert primera.status_code == 201
    assert primera.json == {"generados": 2, "omitidos": []}
    solicitudes = db.session.scalars(select(Solicitud)).all()
    assert len(solicitudes) == 2
    assert all(s.estado is None and s.tipo_menu_id == persona.tipo_menu_id for s in solicitudes)
    assert len(db.session.scalars(select(Autorizacion).where(Autorizacion.autorizada.is_(True))).all()) == 2
    consulta = client.get(f"/api/authorized-meals?fecha={inicio.isoformat()}", headers=headers)
    assert consulta.status_code == 200
    assert any(item["persona"]["id"] == persona.id and item["sector"]["nombre"] == "Residentes" for item in consulta.json["comidas"])
    segunda = client.post("/api/resident-lunches", json=datos, headers=headers)
    assert segunda.status_code == 201
    assert segunda.json["generados"] == 0
    assert len(segunda.json["omitidos"]) == 2
    assert len(db.session.scalars(select(Solicitud)).all()) == 2


def test_exclusiones_y_permisos(app, usuarios_api, bearer_headers):
    """Las exclusiones se informan y solo Alimentación puede generar."""
    persona = preparar()
    client = app.test_client()
    hoy = date.today().isoformat()
    datos = {"fecha_inicio": hoy, "fecha_fin": hoy, "excluidos": [persona.id]}
    assert client.post("/api/resident-lunches", json=datos).status_code == 401
    jefe = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    assert client.post("/api/resident-lunches", json=datos, headers=jefe).status_code == 403
    alimentacion = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    respuesta = client.post("/api/resident-lunches", json=datos, headers=alimentacion)
    assert respuesta.status_code == 201
    assert respuesta.json["generados"] == 0
    assert respuesta.json["omitidos"][0]["person_id"] == persona.id
    assert not db.session.scalars(select(Solicitud)).all()


def test_omite_persona_ya_asignada_en_otro_sector(app, usuarios_api, bearer_headers):
    """La generación omite un almuerzo ya solicitado en otro sector."""
    persona = preparar()
    sector = Sector(nombre="Pediatría", descripcion="Pediatría", activo=True)
    estado = Estado(nombre="Confirmado")
    comida = db.session.scalar(select(TipoComida).where(TipoComida.nombre == "Almuerzo"))
    pedido = Pedido(fecha_pedido=datetime.combine(date.today(), time.min), Sector=sector, Usuario=db.session.get(User, usuarios_api[ROL_JEFE_SERVICIO]), tipo_comida=comida, Estado=estado)
    db.session.add(pedido)
    db.session.flush()
    db.session.add(Solicitud(pedido_id=pedido.id, personal_id=persona.id, tipo_menu_id=persona.tipo_menu_id, estado=False))
    db.session.commit()
    hoy = date.today().isoformat()
    respuesta = app.test_client().post(
        "/api/resident-lunches", json={"fecha_inicio": hoy, "fecha_fin": hoy},
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 201
    assert respuesta.json["generados"] == 0
    assert "Pediatría" in respuesta.json["omitidos"][0]["motivo"]
    assert len(db.session.scalars(select(Solicitud)).all()) == 1


def test_sin_sector_residentes_no_crea_pedidos(app, usuarios_api, bearer_headers):
    """La ausencia del sector especial se informa sin persistir solicitudes."""
    hoy = date.today().isoformat()
    respuesta = app.test_client().post(
        "/api/resident-lunches", json={"fecha_inicio": hoy, "fecha_fin": hoy},
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 400
    assert not db.session.scalars(select(Solicitud)).all()


def test_generacion_simultanea_postgresql(app, usuarios_api, bearer_headers):
    """Dos generaciones simultáneas no crean dos almuerzos para una persona."""
    if db.engine.dialect.name != "postgresql":
        pytest.skip("Requiere bloqueos reales de PostgreSQL")
    persona = preparar()
    persona_id = persona.id
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    hoy = date.today().isoformat()
    barrera = Barrier(2)

    def enviar():
        """Genera desde una sesión HTTP independiente."""
        with app.test_client() as client:
            barrera.wait(timeout=10)
            respuesta = client.post("/api/resident-lunches", json={"fecha_inicio": hoy, "fecha_fin": hoy}, headers=headers)
            return respuesta.status_code, respuesta.json

    with ThreadPoolExecutor(max_workers=2) as ejecutor:
        resultados = list(ejecutor.map(lambda _: enviar(), range(2)))
    assert [status for status, _ in resultados] == [201, 201]
    assert sorted(datos["generados"] for _, datos in resultados) == [0, 1]
    assert len(db.session.scalars(select(Solicitud).where(Solicitud.personal_id == persona_id)).all()) == 1


def test_generacion_con_pedido_simultaneo_postgresql(app, usuarios_api, bearer_headers):
    """Un pedido de sector y la generación no duplican el almuerzo."""
    if db.engine.dialect.name != "postgresql":
        pytest.skip("Requiere bloqueos reales de PostgreSQL")
    persona = preparar()
    persona_id = persona.id
    sector = Sector(nombre="Pediatría", descripcion="Pediatría", activo=True)
    comida = db.session.scalar(select(TipoComida).where(TipoComida.nombre == "Almuerzo"))
    db.session.add_all([sector, Estado(nombre="Confirmado")])
    db.session.flush()
    db.session.add(Cupo(sector_id=sector.id, tipo_comida_id=comida.id, cantidad=10))
    db.session.execute(jefes_sector.insert().values(usuario_id=usuarios_api[ROL_JEFE_SERVICIO], sector_id=sector.id))
    db.session.commit()
    jefe = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    alimentacion = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    hoy = date.today().isoformat()
    barrera = Barrier(2)

    def enviar(generacion):
        """Ejecuta una de las dos operaciones desde otra sesión HTTP."""
        with app.test_client() as client:
            barrera.wait(timeout=10)
            if generacion:
                respuesta = client.post("/api/resident-lunches", json={"fecha_inicio": hoy, "fecha_fin": hoy}, headers=alimentacion)
            else:
                respuesta = client.post("/api/requests", json={"periodicidad": "diaria", "fecha": hoy, "personas": [persona_id], "comidas": ["almuerzo"]}, headers=jefe)
            return respuesta.status_code, respuesta.json

    with ThreadPoolExecutor(max_workers=2) as ejecutor:
        generacion, pedido = ejecutor.map(enviar, [True, False])
    assert generacion[0] == 201
    assert (generacion[1]["generados"], pedido[0]) in [(1, 409), (0, 201)]
    assert len(db.session.scalars(select(Solicitud).where(Solicitud.personal_id == persona_id)).all()) == 1
