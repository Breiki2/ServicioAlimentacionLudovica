"""Pruebas de totales, filtros e identidad del resumen de entregas."""

from datetime import datetime

import pytest

from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.models import (
    Autorizacion, Entrega, Estado, Pedido, Personal, Sector, Solicitud,
    TipoComida, TipoMenu, TipoPersonal,
)
from core.models.jefe_sector import jefes_sector

RUTA = "/api/summaries/deliveries"


@pytest.fixture
def datos_resumen(app, usuarios_api):
    """Incluye retiro grupal, decisiones repetidas, pendientes e históricos."""
    sectores = [Sector(nombre=n, descripcion=n) for n in ("Guardia", "Lab")]
    comidas = [TipoComida(nombre=n) for n in ("Desayuno", "Cena")]
    menus = [TipoMenu(nombre=n) for n in ("General", "Vegetariano")]
    tipo = TipoPersonal(nombre="Personal Fijo")
    estado = Estado(nombre="Autorizado")
    personas = [
        Personal(
            dni=30000000 + i, nombre="Ana", apellido=str(i),
            tipo_personal=tipo, tipo_menu=menus[0], sector=sectores[0],
        )
        for i in range(6)
    ]
    db.session.add_all([*sectores, *comidas, *menus, estado, *personas])
    db.session.flush()
    entrega = Entrega(
        personal_id=personas[0].id,
        usuario_id=usuarios_api[ROL_SECTOR_COMEDOR],
        fecha=datetime(2026, 10, 16),
    )
    db.session.add(entrega)
    pedidos = [
        Pedido(
            fecha_pedido=datetime(2026, 10, dia, 23, 59),
            sector_id=sectores[sector].id,
            tipo_comida_id=comidas[comida].id,
            estado_id=estado.id,
            usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
        )
        for sector, comida, dia in ((0, 0, 14), (1, 1, 15), (0, 1, 14))
    ]
    db.session.add_all(pedidos)
    db.session.flush()
    especificaciones = [
        (0, 0, 0, [False, True, True], True),
        (0, 1, 0, [True], True),
        (0, 2, 1, [True], False),
        (0, 3, 0, [True, False], False),
        (0, 4, 0, [], False),
        (0, 5, 0, [True], False),
        (1, 0, 0, [True], True),
        (2, 0, 0, [True], False),
    ]
    solicitudes = []
    for pedido, persona, menu, decisiones, entregada in especificaciones:
        solicitud = Solicitud(
            pedido_id=pedidos[pedido].id,
            personal_id=personas[persona].id,
            tipo_menu_id=menus[menu].id,
            entrega_id=entrega.id if entregada else None,
        )
        db.session.add(solicitud)
        db.session.flush()
        solicitudes.append(solicitud)
        for decision in decisiones:
            db.session.add(Autorizacion(
                solicitud_id=solicitud.id, autorizada=decision,
                fecha_autorizacion=datetime(2026, 10, 14),
                user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION],
            ))
    solicitudes[5].delete()
    # Las fichas actuales no deben cambiar sector/menú ni excluir históricos.
    sectores[0].activo = False
    personas[0].estado = False
    personas[0].sector = sectores[1]
    personas[0].tipo_menu = menus[1]
    db.session.commit()
    return {
        "sector_id": sectores[0].id,
        "tipo_comida_id": comidas[0].id,
        "tipo_menu_id": menus[1].id,
        "pedido": pedidos[1],
        "pedidos": pedidos,
        "sectores": sectores,
        "menus": menus,
    }


@pytest.mark.parametrize(
    "filtros,autorizadas,entregadas",
    [
        ({}, 5, 3),
        ({"fecha": "2026-10-14"}, 4, 2),
        ({"fecha_desde": "2026-10-15"}, 1, 1),
        ({"fecha_hasta": "2026-10-14"}, 4, 2),
        ({"fecha": "2026-10-16"}, 0, 0),
        ({"sector_id": "fixture"}, 4, 2),
        ({"tipo_comida_id": "fixture"}, 3, 2),
        ({"tipo_menu_id": "fixture"}, 1, 0),
        ({"sector_id": "fixture", "tipo_menu_id": "fixture"}, 1, 0),
        ({"sector_id": "99999"}, 0, 0),
    ],
)
def test_totales_y_filtros(
    app, usuarios_api, bearer_headers, datos_resumen,
    filtros, autorizadas, entregadas,
):
    """Cuenta comidas, usa última decisión y filtra por datos del pedido."""
    filtros = {
        campo: datos_resumen[campo] if valor == "fixture" else valor
        for campo, valor in filtros.items()
    }
    respuesta = app.test_client().get(
        RUTA, query_string=filtros,
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 200
    assert respuesta.json == {
        "autorizadas": autorizadas, "entregadas": entregadas,
        "diferencia": autorizadas - entregadas,
    }


def test_excluye_pedidos_eliminados(
    app, usuarios_api, bearer_headers, datos_resumen,
):
    """Un pedido eliminado no participa en los totales."""
    datos_resumen["pedido"].delete()
    db.session.commit()
    respuesta = app.test_client().get(
        RUTA, headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.json == {
        "autorizadas": 4, "entregadas": 2, "diferencia": 2,
    }


def test_sin_datos_devuelve_ceros(app, usuarios_api, bearer_headers):
    """La ausencia de comidas no es un error ni genera valores NULL."""
    respuesta = app.test_client().get(
        RUTA, headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 200
    assert respuesta.json == {
        "autorizadas": 0, "entregadas": 0, "diferencia": 0,
    }


@pytest.mark.parametrize("filtros", [
    {"fecha": "2026-02-30"},
    {"fecha": "2026-10-14", "fecha_desde": "2026-10-14"},
    {"fecha_desde": "2026-10-15", "fecha_hasta": "2026-10-14"},
    {"sector_id": "-1"}, {"tipo_comida_id": "texto"},
    {"tipo_menu_id": "0"}, {"desconocido": "1"},
    {"page": "1"}, {"estado": "autorizado"},
])
def test_filtros_invalidos(app, usuarios_api, bearer_headers, filtros):
    """Responde con errores por campo antes de ejecutar la consulta."""
    respuesta = app.test_client().get(
        RUTA, query_string=filtros,
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 400
    assert respuesta.json["errores"]


@pytest.mark.parametrize(
    "rol", [ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR],
)
def test_solo_alimentacion(app, usuarios_api, bearer_headers, rol):
    """Los demás roles reciben 403 incluso con filtros inválidos."""
    respuesta = app.test_client().get(
        RUTA, query_string={"fecha": "inválida"},
        headers=bearer_headers(usuarios_api[rol]),
    )
    assert respuesta.status_code == 403
    assert respuesta.is_json


def test_autentica_antes_de_validar(app):
    """Sin Bearer responde 401 antes de examinar los filtros."""
    respuesta = app.test_client().get(RUTA, query_string={"fecha": "inválida"})
    assert respuesta.status_code == 401
    assert respuesta.is_json


@pytest.mark.parametrize("tipo,esperado", [
    ("requests", {"pedidas": 7}),
    ("authorizations", {"pedidas": 7, "autorizadas": 5, "diferencia": 2}),
])
def test_nuevos_resumenes(
    app, usuarios_api, bearer_headers, datos_resumen, tipo, esperado,
):
    """Ambos endpoints comparten las cantidades sin mezclar sus salidas."""
    respuesta = app.test_client().get(
        f"/api/summaries/{tipo}",
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 200
    assert respuesta.json == esperado


@pytest.mark.parametrize("tipo,campos", [
    ("requests", ("pedidas",)),
    ("authorizations", ("pedidas", "autorizadas")),
    ("deliveries", ("autorizadas", "entregadas")),
])
@pytest.mark.parametrize("agrupamiento,grupos", [
    ("dia", [("2026-10-14", 6, 4, 2), ("2026-10-15", 1, 1, 1)]),
    ("semana", [("2026-10-12", 7, 5, 3)]),
    ("mes", [("2026-10-01", 7, 5, 3)]),
    ("sector", [("sector0", 6, 4, 2), ("sector1", 1, 1, 1)]),
    ("comida", [("comida0", 5, 3, 2), ("comida1", 2, 2, 1)]),
    ("tipo_menu", [("menu0", 6, 4, 3), ("menu1", 1, 1, 0)]),
])
def test_agrupamientos(
    app, usuarios_api, bearer_headers, datos_resumen,
    tipo, campos, agrupamiento, grupos,
):
    """Cada agrupamiento conserva totales y compara dentro de cada grupo."""
    referencias = {
        "sector0": datos_resumen["sector_id"],
        "sector1": datos_resumen["pedido"].sector_id,
        "comida0": datos_resumen["tipo_comida_id"],
        "comida1": datos_resumen["pedido"].tipo_comida_id,
        "menu0": datos_resumen["menus"][0].id,
        "menu1": datos_resumen["tipo_menu_id"],
    }
    esperados = []
    for grupo, pedidas, autorizadas, entregadas in grupos:
        cantidades = dict(
            pedidas=pedidas, autorizadas=autorizadas, entregadas=entregadas
        )
        esperado = {campo: cantidades[campo] for campo in campos}
        esperado["grupo"] = referencias.get(grupo, grupo)
        if len(campos) == 2:
            esperado["diferencia"] = (
                cantidades[campos[0]] - cantidades[campos[1]]
            )
        esperados.append(esperado)
    respuesta = app.test_client().get(
        f"/api/summaries/{tipo}",
        query_string={"agrupamiento": agrupamiento},
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 200
    assert respuesta.json["agrupamiento"] == agrupamiento
    assert respuesta.json["grupos"] == esperados
    for campo in campos:
        assert respuesta.json[campo] == sum(g[campo] for g in esperados)


@pytest.mark.parametrize("tipo", ["requests", "authorizations", "deliveries"])
def test_agrupamiento_con_filtros_y_sin_resultados(
    app, usuarios_api, bearer_headers, datos_resumen, tipo,
):
    """El filtro se aplica a las solicitudes antes de agruparlas."""
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    respuesta = client.get(
        f"/api/summaries/{tipo}", headers=headers,
        query_string={
            "agrupamiento": "dia", "sector_id": datos_resumen["sector_id"],
            "tipo_menu_id": datos_resumen["tipo_menu_id"],
            "fecha_desde": "2026-10-14", "fecha_hasta": "2026-10-14",
        },
    )
    assert respuesta.status_code == 200
    assert len(respuesta.json["grupos"]) == 1
    for campo in ("pedidas", "autorizadas", "entregadas"):
        if campo in respuesta.json:
            assert respuesta.json[campo] == (0 if campo == "entregadas" else 1)
    vacio = client.get(
        f"/api/summaries/{tipo}", headers=headers,
        query_string={"agrupamiento": "mes", "fecha_hasta": "2020-01-01"},
    )
    assert vacio.status_code == 200
    assert vacio.json["grupos"] == []
    assert all(
        vacio.json[c] == 0
        for c in ("pedidas", "autorizadas", "entregadas") if c in vacio.json
    )


@pytest.mark.parametrize("agrupamiento,esperados", [
    ("semana", ["2026-12-28", "2027-01-04", "2027-02-01"]),
    ("mes", ["2027-01-01", "2027-02-01"]),
])
def test_limites_de_semana_mes_y_anio(
    app, usuarios_api, bearer_headers, datos_resumen, agrupamiento, esperados,
):
    """Las semanas empiezan lunes y los meses no se mezclan entre períodos."""
    for pedido, fecha in zip(datos_resumen["pedidos"], [
        datetime(2027, 1, 3), datetime(2027, 1, 4), datetime(2027, 2, 1),
    ]):
        pedido.fecha_pedido = fecha
    db.session.commit()
    respuesta = app.test_client().get(
        "/api/summaries/requests", query_string={"agrupamiento": agrupamiento},
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 200
    assert [g["grupo"] for g in respuesta.json["grupos"]] == esperados
    assert respuesta.json["pedidas"] == 7


@pytest.mark.parametrize("filtro,activo,status", [
    (None, True, 200), ("propio", True, 200), ("ajeno", True, 403),
    (None, False, 403),
])
def test_alcance_del_jefe(
    app, usuarios_api, bearer_headers, datos_resumen, filtro, activo, status,
):
    """Fuerza el sector y rechaza filtros ajenos o sector inactivo."""
    sector = datos_resumen["sectores"][0]
    sector.activo = activo
    db.session.execute(jefes_sector.insert().values(
        usuario_id=usuarios_api[ROL_JEFE_SERVICIO], sector_id=sector.id,
    ))
    db.session.commit()
    filtros = {"agrupamiento": "sector"}
    if filtro is not None:
        filtros["sector_id"] = (
            sector.id if filtro == "propio"
            else datos_resumen["pedido"].sector_id
        )
    respuesta = app.test_client().get(
        "/api/summaries/requests", query_string=filtros,
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == status
    if status == 200:
        assert respuesta.json["pedidas"] == 6
        assert respuesta.json["grupos"] == [{"grupo": sector.id, "pedidas": 6}]


def test_jefe_sin_sector(app, usuarios_api, bearer_headers):
    """Un Jefe sin asociación no puede obtener totales de otros sectores."""
    respuesta = app.test_client().get(
        "/api/summaries/requests",
        headers=bearer_headers(usuarios_api[ROL_JEFE_SERVICIO]),
    )
    assert respuesta.status_code == 403


@pytest.mark.parametrize("tipo", ["requests", "authorizations", "deliveries"])
@pytest.mark.parametrize("agrupamiento", ["", "anio", "dia,sector"])
def test_agrupamiento_invalido(
    app, usuarios_api, bearer_headers, tipo, agrupamiento,
):
    """Agrupamientos no soportados responden 400, sin ejecutar consultas."""
    respuesta = app.test_client().get(
        f"/api/summaries/{tipo}", query_string={"agrupamiento": agrupamiento},
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 400
    assert "agrupamiento" in respuesta.json["errores"]


@pytest.mark.parametrize("tipo,rol", [
    ("requests", ROL_SECTOR_COMEDOR), ("requests", ROL_ADMINISTRADOR),
    ("authorizations", ROL_JEFE_SERVICIO),
    ("authorizations", ROL_SECTOR_COMEDOR),
    ("authorizations", ROL_ADMINISTRADOR),
])
def test_permisos_nuevas_rutas(app, usuarios_api, bearer_headers, tipo, rol):
    """La ampliación de roles de pedidos no habilita los demás resúmenes."""
    respuesta = app.test_client().get(
        f"/api/summaries/{tipo}", query_string={"agrupamiento": "inválido"},
        headers=bearer_headers(usuarios_api[rol]),
    )
    assert respuesta.status_code == 403


def test_detalle_existente_separa_pedidas_y_autorizadas(
    app, usuarios_api, bearer_headers, datos_resumen,
):
    """El GET actual cubre la salida de detalle indicada en la HU del PUT."""
    sector = datos_resumen["sectores"][0]
    sector.activo = True
    db.session.execute(jefes_sector.insert().values(
        usuario_id=usuarios_api[ROL_JEFE_SERVICIO], sector_id=sector.id,
    ))
    db.session.commit()
    client = app.test_client()
    headers = bearer_headers(usuarios_api[ROL_JEFE_SERVICIO])
    respuesta = client.get(
        f"/api/requests/{datos_resumen['pedidos'][0].id}", headers=headers,
    )
    assert respuesta.status_code == 200
    assert respuesta.json["cantidades_pedidas"]["total"] == 5
    assert respuesta.json["cantidades_autorizadas"]["total"] == 3
    assert len(respuesta.json["personas"]) == 5
    assert respuesta.json["estado"]["nombre"] == "autorizado"
    assert (
        respuesta.json["cantidades_pedidas"]["por_comida"][0]["cantidad"] == 5
    )
    assert (
        respuesta.json["cantidades_autorizadas"]["por_comida"][0]["cantidad"]
        == 3
    )
    assert [
        menu["cantidad"]
        for menu in respuesta.json["cantidades_pedidas"]["por_tipo_menu"]
    ] == [4, 1]
    assert [
        menu["cantidad"]
        for menu in respuesta.json["cantidades_autorizadas"]["por_tipo_menu"]
    ] == [2, 1]
    assert client.get(
        f"/api/requests/{datos_resumen['pedido'].id}", headers=headers,
    ).status_code == 403
    inexistente = client.get("/api/requests/99999", headers=headers)
    assert inexistente.status_code == 404
