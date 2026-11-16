"""Pruebas de la consulta de comidas autorizadas para el Sector Comedor."""

from datetime import date, datetime
import csv
from io import StringIO

import pytest

from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.models import (
    Autorizacion, Configuracion, Entrega, Estado, Pedido, Personal, Sector,
    Solicitud, TipoComida, TipoMenu, TipoPersonal,
)

RUTA = "/api/authorized-meals"


def _filas_csv(respuesta):
    """Interpreta la exportación UTF-8 incluyendo la marca opcional."""
    return list(csv.DictReader(StringIO(respuesta.data.decode("utf-8-sig"))))


@pytest.fixture
def datos_comidas(app, usuarios_api):
    """Pedidos autorizados, confirmados y eliminados con decisiones mixtas."""
    sectores = [Sector(nombre=n, descripcion=n) for n in ("Guardia", "Lab")]
    comidas = [TipoComida(nombre=n) for n in ("Desayuno", "Cena")]
    menus = [TipoMenu(nombre=n) for n in ("General", "Celíaco")]
    tipo = TipoPersonal(nombre="Personal Fijo")
    autorizado = Estado(nombre="Autorizado")
    confirmado = Estado(nombre="Confirmado")
    personas = [
        Personal(
            dni=30000000 + i, nombre="Ana", apellido=f"Pérez{i}",
            tipo_personal=tipo, tipo_menu=menus[0], sector=sectores[0],
        )
        for i in range(5)
    ]
    db.session.add_all(
        [*sectores, *comidas, *menus, autorizado, confirmado, *personas]
    )
    db.session.flush()
    entrega = Entrega(
        personal_id=personas[0].id,
        usuario_id=usuarios_api[ROL_SECTOR_COMEDOR],
        fecha=datetime(2026, 10, 15, 8, 30),
    )
    db.session.add(entrega)
    pedidos = [
        Pedido(
            fecha_pedido=datetime(2026, 10, dia, 12, 0),
            sector_id=sectores[sector].id,
            tipo_comida_id=comidas[comida].id,
            estado_id=estado.id,
            usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
        )
        for sector, comida, dia, estado in (
            (0, 0, 15, autorizado),
            (1, 1, 15, confirmado),
            (1, 1, 14, autorizado),
            (0, 1, 15, autorizado),
        )
    ]
    db.session.add_all(pedidos)
    db.session.flush()
    # (pedido, persona, menú, decisiones, entregada)
    especificaciones = [
        (0, 0, 1, [True], True),
        (0, 1, 0, [True, False], False),
        (0, 2, 0, [True], False),
        (0, 3, 0, [True], False),
        (1, 4, 0, [True], False),
        (2, 0, 0, [True], False),
        (3, 2, 0, [True], False),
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
    solicitudes[3].delete()
    pedidos[3].delete()
    # Cambios en la ficha actual no alteran lo autorizado ni lo ocultan.
    personas[0].estado = False
    personas[0].tipo_menu = menus[0]
    personas[0].sector = sectores[1]
    db.session.commit()
    return {
        "solicitudes": [s.id for s in solicitudes],
        "personas": [p.id for p in personas],
        "sectores": [s.id for s in sectores],
        "comidas": [c.id for c in comidas],
        "menus": [m.id for m in menus],
        "eliminada": personas[4],
    }


def _get(app, usuarios_api, bearer_headers, ruta=RUTA, rol=None, **query):
    """Consulta la API con el token del rol indicado (Comedor por defecto)."""
    return app.test_client().get(
        ruta, query_string=query,
        headers=bearer_headers(usuarios_api[rol or ROL_SECTOR_COMEDOR]),
    )


def test_listado_por_fecha_solo_autorizadas_y_totales(
    app, usuarios_api, bearer_headers, datos_comidas,
):
    """Excluye decisiones revertidas, eliminadas y pedidos no autorizados."""
    respuesta = _get(app, usuarios_api, bearer_headers, fecha="2026-10-15")
    assert respuesta.status_code == 200
    ids = [comida["solicitud_id"] for comida in respuesta.json["comidas"]]
    assert ids == [
        datos_comidas["solicitudes"][0], datos_comidas["solicitudes"][2],
    ]
    assert respuesta.json["totales"] == {
        "autorizadas": 2, "entregadas": 1, "pendientes": 1,
    }
    entregada = respuesta.json["comidas"][0]
    assert entregada["entregada"] is True
    assert entregada["fecha_entrega"].startswith("2026-10-15T08:30")
    # Menú y sector históricos, aunque la ficha haya cambiado.
    assert entregada["tipo_menu"]["id"] == datos_comidas["menus"][1]
    assert entregada["sector"]["id"] == datos_comidas["sectores"][0]
    assert entregada["persona"]["dni"] == 30000000
    assert respuesta.json["comidas"][1]["entregada"] is False
    assert respuesta.json["comidas"][1]["fecha_entrega"] is None


@pytest.mark.parametrize(
    "filtros,indices",
    [
        ({"dni": "30000002"}, [2]),
        ({"dni": "3000000"}, [5, 0, 2]),
        ({"nombre": "pérez2"}, [2]),
        ({"nombre": "ana", "fecha": "2026-10-14"}, [5]),
        ({"sector_id": 1}, [5]),
        ({"tipo_comida_id": 0}, [0, 2]),
        ({"sector_id": 0, "tipo_comida_id": 1}, []),
    ],
)
def test_filtros_combinables(
    app, usuarios_api, bearer_headers, datos_comidas, filtros, indices,
):
    """DNI y nombre son parciales; sector y comida usan los del pedido."""
    if "sector_id" in filtros:
        filtros["sector_id"] = datos_comidas["sectores"][filtros["sector_id"]]
    if "tipo_comida_id" in filtros:
        filtros["tipo_comida_id"] = (
            datos_comidas["comidas"][filtros["tipo_comida_id"]]
        )
    respuesta = _get(app, usuarios_api, bearer_headers, **filtros)
    assert respuesta.status_code == 200
    assert [c["solicitud_id"] for c in respuesta.json["comidas"]] == [
        datos_comidas["solicitudes"][i] for i in indices
    ]


def test_paginacion_configurable_con_totales_completos(
    app, usuarios_api, bearer_headers, datos_comidas,
):
    """La página respeta la configuración; los totales cubren todo el filtro."""
    db.session.add(Configuracion(id=1, elementos_por_pagina=1))
    db.session.commit()
    respuesta = _get(
        app, usuarios_api, bearer_headers, fecha="2026-10-15", page="2",
    )
    assert respuesta.status_code == 200
    assert [c["solicitud_id"] for c in respuesta.json["comidas"]] == [
        datos_comidas["solicitudes"][2]
    ]
    assert respuesta.json["paginacion"] == {
        "total": 2, "pagina": 2, "por_pagina": 1, "total_paginas": 2,
    }
    assert respuesta.json["totales"]["autorizadas"] == 2


@pytest.mark.parametrize("filtros", [
    {}, {"page": "1"}, {"dni": ""}, {"dni": "12a"}, {"dni": "123456789"},
    {"nombre": "x" * 102}, {"fecha": "2026-02-30"}, {"sector_id": "0"},
    {"tipo_comida_id": "texto"}, {"desconocido": "1"},
    {"fecha_desde": "2026-10-14"},
])
def test_filtros_invalidos_o_ausentes(
    app, usuarios_api, bearer_headers, filtros,
):
    """Sin filtros de búsqueda o con valores inválidos responde 400."""
    respuesta = _get(app, usuarios_api, bearer_headers, **filtros)
    assert respuesta.status_code == 400
    assert respuesta.json["errores"]


@pytest.mark.parametrize("ruta", [RUTA, f"{RUTA}/1"])
@pytest.mark.parametrize("rol", [ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO])
def test_roles_sin_acceso(app, usuarios_api, bearer_headers, ruta, rol):
    """Solo Comedor y Alimentación consultan; los demás reciben 403."""
    respuesta = _get(
        app, usuarios_api, bearer_headers, ruta=ruta, rol=rol,
        fecha="2026-10-15",
    )
    assert respuesta.status_code == 403
    assert respuesta.is_json


@pytest.mark.parametrize("ruta", [RUTA, f"{RUTA}/1"])
def test_autentica_antes_de_validar(app, ruta):
    """Sin Bearer responde 401 antes de examinar los filtros."""
    respuesta = app.test_client().get(ruta, query_string={"fecha": "mal"})
    assert respuesta.status_code == 401
    assert respuesta.is_json


def test_alimentacion_tambien_consulta(
    app, usuarios_api, bearer_headers, datos_comidas,
):
    """El Servicio de Alimentación ve el mismo listado que el Comedor."""
    respuesta = _get(
        app, usuarios_api, bearer_headers, rol=ROL_SERVICIO_ALIMENTACION,
        fecha="2026-10-15",
    )
    assert respuesta.status_code == 200
    assert respuesta.json["totales"]["autorizadas"] == 2


def test_exportaciones_csv_filtran_y_no_paginar(
    app, usuarios_api, bearer_headers, datos_comidas
):
    """Detalle y totales usan el mismo rango y menú histórico."""
    db.session.add(Configuracion(id=1, elementos_por_pagina=1))
    db.session.commit()
    headers = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    params = {"formato": "csv", "fecha_desde": "2026-10-14", "fecha_hasta": "2026-10-15"}
    client = app.test_client()
    detalle = client.get(RUTA, query_string=params, headers=headers)
    assert detalle.status_code == 200
    assert detalle.mimetype == "text/csv"
    filas = _filas_csv(detalle)
    assert len(filas) == 3
    assert {f["fecha"] for f in filas} == {"2026-10-14", "2026-10-15"}
    assert any(f["tipo de menú"] == "Celíaco" and f["desayuno"] == "Sí" for f in filas)
    totales = client.get("/api/summaries/authorizations", query_string=params, headers=headers)
    assert totales.status_code == 200
    assert sum(int(f["cantidad autorizada"]) for f in _filas_csv(totales)) == 3
    resumen = client.get("/api/summaries/authorizations", query_string={"fecha_desde": params["fecha_desde"], "fecha_hasta": params["fecha_hasta"], "agrupamiento": "sector_comida_menu"}, headers=headers)
    assert resumen.status_code == 200
    assert [(f["sector"], f["comida"], f["tipo de menú"], int(f["cantidad autorizada"])) for f in _filas_csv(totales)] == [(f["sector"], f["comida"], f["tipo_menu"], f["cantidad_autorizada"]) for f in resumen.json["grupos"]]
    params["sector_id"] = datos_comidas["sectores"][0]
    detalle = _filas_csv(client.get(RUTA, query_string=params, headers=headers))
    totales = _filas_csv(client.get("/api/summaries/authorizations", query_string=params, headers=headers))
    assert len(detalle) == 2
    assert sum(int(f["cantidad autorizada"]) for f in totales) == 2
    params["tipo_menu_id"] = datos_comidas["menus"][1]
    detalle = _filas_csv(client.get(RUTA, query_string=params, headers=headers))
    assert len(detalle) == 1 and detalle[0]["tipo de menú"] == "Celíaco"
    params["condicion"] = "excepcion"
    assert not _filas_csv(client.get(RUTA, query_string=params, headers=headers))
    params["condicion"] = "regular"
    params["estado"] = "confirmado"
    assert not _filas_csv(client.get(RUTA, query_string=params, headers=headers))


def test_exportacion_exige_rango_formato_y_rol(app, usuarios_api, bearer_headers):
    """La exportación exige permisos y rango válido antes de consultar."""
    client = app.test_client()
    params = {"formato": "csv", "fecha_desde": "2026-10-14", "fecha_hasta": "2026-10-15"}
    assert client.get(RUTA, query_string=params).status_code == 401
    comedor = bearer_headers(usuarios_api[ROL_SECTOR_COMEDOR])
    assert client.get(RUTA, query_string=params, headers=comedor).status_code == 403
    alimentacion = bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION])
    assert client.get(RUTA, query_string={"formato": "csv"}, headers=alimentacion).status_code == 400
    assert client.get(RUTA, query_string={**params, "formato": "pdf"}, headers=alimentacion).status_code == 400


def test_csv_neutraliza_formulas_en_datos_de_personas(
    app, usuarios_api, bearer_headers, datos_comidas
):
    """El nombre de una persona no se interpreta como fórmula al abrir el CSV."""
    persona = db.session.get(Personal, datos_comidas["personas"][0])
    persona.apellido = "=SUMA(1,1)"
    db.session.commit()
    respuesta = _get(
        app, usuarios_api, bearer_headers, rol=ROL_SERVICIO_ALIMENTACION,
        formato="csv", fecha_desde="2026-10-15", fecha_hasta="2026-10-15",
    )
    assert respuesta.status_code == 200
    fila = next(f for f in _filas_csv(respuesta) if f["dni"] == str(persona.dni))
    assert fila["apellido y nombre"].startswith("'=")


def test_persona_en_fecha(app, usuarios_api, bearer_headers, datos_comidas):
    """Devuelve las comidas de la persona inactiva con su estado de entrega."""
    persona_id = datos_comidas["personas"][0]
    respuesta = _get(
        app, usuarios_api, bearer_headers, ruta=f"{RUTA}/{persona_id}",
        fecha="2026-10-15",
    )
    assert respuesta.status_code == 200
    assert respuesta.json["persona"]["id"] == persona_id
    assert respuesta.json["fecha"] == "2026-10-15"
    assert [c["solicitud_id"] for c in respuesta.json["comidas"]] == [
        datos_comidas["solicitudes"][0]
    ]
    assert respuesta.json["comidas"][0]["entregada"] is True
    assert respuesta.json["totales"] == {
        "autorizadas": 1, "entregadas": 1, "pendientes": 0,
    }

    otro_dia = _get(
        app, usuarios_api, bearer_headers, ruta=f"{RUTA}/{persona_id}",
        fecha="2026-10-14",
    )
    assert [c["solicitud_id"] for c in otro_dia.json["comidas"]] == [
        datos_comidas["solicitudes"][5]
    ]
    assert otro_dia.json["comidas"][0]["entregada"] is False


def test_persona_sin_fecha_usa_hoy(
    app, usuarios_api, bearer_headers, datos_comidas,
):
    """Sin parámetro fecha consulta el día actual del servidor."""
    persona_id = datos_comidas["personas"][1]
    respuesta = _get(
        app, usuarios_api, bearer_headers, ruta=f"{RUTA}/{persona_id}",
    )
    assert respuesta.status_code == 200
    assert respuesta.json["fecha"] == date.today().isoformat()


def test_persona_con_decision_revertida_no_tiene_comidas(
    app, usuarios_api, bearer_headers, datos_comidas,
):
    """La última decisión denegada deja a la persona sin comida autorizada."""
    persona_id = datos_comidas["personas"][1]
    respuesta = _get(
        app, usuarios_api, bearer_headers, ruta=f"{RUTA}/{persona_id}",
        fecha="2026-10-15",
    )
    assert respuesta.json["comidas"] == []
    assert respuesta.json["totales"] == {
        "autorizadas": 0, "entregadas": 0, "pendientes": 0,
    }


def test_persona_inexistente_o_eliminada(
    app, usuarios_api, bearer_headers, datos_comidas,
):
    """Una ficha inexistente o eliminada responde 404."""
    datos_comidas["eliminada"].delete()
    db.session.commit()
    for persona_id in (99999, datos_comidas["personas"][4]):
        respuesta = _get(
            app, usuarios_api, bearer_headers, ruta=f"{RUTA}/{persona_id}",
        )
        assert respuesta.status_code == 404
        assert respuesta.json["error"]


@pytest.mark.parametrize(
    "ruta,filtros",
    [
        (f"{RUTA}/1", {"fecha": "15/10/2026"}),
        (f"{RUTA}/1", {"dni": "30000000"}),
        (f"{RUTA}/2147483648", {}),
    ],
)
def test_persona_entradas_invalidas(
    app, usuarios_api, bearer_headers, ruta, filtros,
):
    """Fecha mal formada, parámetros ajenos o ID fuera de rango dan 400."""
    respuesta = _get(app, usuarios_api, bearer_headers, ruta=ruta, **filtros)
    assert respuesta.status_code == 400
    assert respuesta.is_json
