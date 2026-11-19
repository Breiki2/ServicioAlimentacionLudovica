"""Filtros combinables y paridad JSON/CSV de reportes nominados."""

import csv
from datetime import date, datetime, timedelta
from io import StringIO

import pytest

from core.constants import ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION
from core.database import db
from core.models import (
    Autorizacion, Entrega, Estado, Pedido, Personal, Sector, Solicitud,
    TipoComida, TipoMenu, TipoPersonal,
)

RUTA = "/api/summaries/reports"
HOY = date.today()


@pytest.fixture
def datos(app, usuarios_api):
    """Mezcla comidas/menús/condiciones en el mismo pedido y agrega históricos."""
    sectores = [Sector(nombre=n, descripcion=n) for n in ("Guardia", "Laboratorio", "Residentes")]
    comidas = [TipoComida(nombre=n) for n in ("Almuerzo", "Cena")]
    menus = [TipoMenu(nombre=n) for n in ("General", "Celíaco")]
    estados = [Estado(nombre=n) for n in ("Autorizado", "Rechazado", "Confirmado")]
    tipo = TipoPersonal(nombre="Residente")
    db.session.add_all([*sectores, *comidas, *menus, *estados, tipo])
    db.session.flush()
    pedidos = []
    for sector, estado, dias in [(0, 0, 0), (1, 1, 0), (0, 2, 1), (2, 0, 0), (0, 0, -1)]:
        pedido = Pedido(
            sector_id=sectores[sector].id, estado_id=estados[estado].id,
            usuario_id=usuarios_api[ROL_JEFE_SERVICIO],
            fecha_pedido=HOY + timedelta(days=dias),
            fecha_eliminacion=datetime.now() if dias == -1 else None,
        )
        db.session.add(pedido)
        db.session.flush()
        pedidos.append(pedido)
    entrega = Entrega(
        usuario_id=usuarios_api[ROL_SECTOR_COMEDOR], responsable_dni="30123456",
        responsable_nombre="Ana", responsable_apellido="Prueba",
    )
    db.session.add(entrega)
    db.session.flush()
    for i, (pedido, comida, menu, condicion, autorizada) in enumerate([
        (0, 0, 0, False, True), (0, 1, 1, True, False),
        (1, 0, 0, False, False), (2, 1, 1, True, None),
        (3, 0, 1, None, True), (4, 0, 0, False, True),
    ]):
        persona = Personal(dni=31000000+i, nombre="Ana", apellido=str(i), tipo_personal=tipo, tipo_menu=menus[menu])
        db.session.add(persona)
        db.session.flush()
        solicitud = Solicitud(
            pedido_id=pedidos[pedido].id, personal_id=persona.id,
            tipo_comida_id=comidas[comida].id, tipo_menu_id=menus[menu].id,
            estado=condicion, entrega_id=entrega.id if i == 0 else None,
        )
        db.session.add(solicitud)
        db.session.flush()
        if autorizada is not None:
            if i == 0:
                db.session.add(Autorizacion(solicitud_id=solicitud.id, autorizada=False, user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION]))
                db.session.flush()
            db.session.add(Autorizacion(solicitud_id=solicitud.id, autorizada=autorizada, user_id=usuarios_api[ROL_SERVICIO_ALIMENTACION]))
    db.session.commit()
    return {"sector_id": sectores[0].id, "tipo_comida_id": comidas[0].id, "tipo_menu_id": menus[0].id}


def consultar(app, usuarios, bearer, params, rol=ROL_SERVICIO_ALIMENTACION, ruta=RUTA):
    """Consulta con rol explícito sin usar cookies de sesión."""
    return app.test_client().get(ruta, query_string=params, headers=bearer(usuarios[rol]))


@pytest.mark.parametrize("filtros,totales", [
    ({}, (5, 2, 1)), ({"estado": "autorizado"}, (3, 2, 1)),
    ({"estado": "confirmado"}, (1, 0, 0)), ({"estado": "rechazado"}, (1, 0, 0)),
    ({"condicion": "regular"}, (2, 1, 1)), ({"condicion": "excepcion"}, (2, 0, 0)),
    ({"condicion": "todas"}, (5, 2, 1)),
    ({"estado": "autorizado", "condicion": "regular"}, (1, 1, 1)),
    ({"estado": "rechazado", "condicion": "excepcion"}, (0, 0, 0)),
])
def test_estado_y_condicion(app, usuarios_api, bearer_headers, datos, filtros, totales):
    """Filtra nominados sin duplicar decisiones ni perder residentes sin condición."""
    respuesta = consultar(app, usuarios_api, bearer_headers, filtros)
    assert respuesta.status_code == 200
    assert tuple(respuesta.json[c] for c in ("pedidas", "autorizadas", "entregadas")) == totales


def test_todos_los_filtros_sobre_la_misma_solicitud(app, usuarios_api, bearer_headers, datos):
    """Combina seis filtros; menú y condición no se satisfacen en filas distintas."""
    filtros = {**datos, "fecha_desde": HOY.isoformat(), "fecha_hasta": HOY.isoformat(), "estado": "autorizado", "condicion": "regular"}
    respuesta = consultar(app, usuarios_api, bearer_headers, filtros)
    assert respuesta.json == {"pedidas": 1, "autorizadas": 1, "entregadas": 1}
    filtros["condicion"] = "excepcion"
    assert consultar(app, usuarios_api, bearer_headers, filtros).json["pedidas"] == 0


@pytest.mark.parametrize("agrupamiento", [None, "sector", "tipo_menu", "comida", "dia", "semana", "mes"])
def test_csv_es_el_mismo_json(app, usuarios_api, bearer_headers, datos, agrupamiento):
    """Exporta las mismas etiquetas/cantidades para los mismos filtros."""
    filtros = {"fecha_desde": (HOY-timedelta(days=3)).isoformat(), "fecha_hasta": (HOY+timedelta(days=3)).isoformat(), "condicion": "regular", "estado": "autorizado"}
    if agrupamiento:
        filtros["agrupamiento"] = agrupamiento
    json = consultar(app, usuarios_api, bearer_headers, filtros).json
    respuesta = consultar(app, usuarios_api, bearer_headers, {**filtros, "formato": "csv"})
    assert respuesta.status_code == 200
    assert respuesta.mimetype == "text/csv"
    filas = list(csv.DictReader(StringIO(respuesta.data.decode("utf-8-sig"))))
    esperadas = json.get("grupos", [{"etiqueta": "Total del período", **json}])
    assert [f["Grupo"] for f in filas] == [f["etiqueta"] for f in esperadas]
    assert [tuple(int(f[c.capitalize()]) for c in ("pedidas", "autorizadas", "entregadas")) for f in filas] == [tuple(f[c] for c in ("pedidas", "autorizadas", "entregadas")) for f in esperadas]


@pytest.mark.parametrize("params,campo", [
    ({"fecha_desde": "2026-11-20", "fecha_hasta": "2026-11-10"}, "fecha_hasta"),
    ({"fecha_desde": "2026-02-30"}, "fecha_desde"),
    ({"estado": "otro"}, "estado"), ({"condicion": "otra"}, "condicion"),
    ({"sector_id": "0"}, "sector_id"), ({"tipo_comida_id": "x"}, "tipo_comida_id"),
    ({"tipo_menu_id": "-1"}, "tipo_menu_id"), ({"formato": "pdf"}, "formato"),
    ({"formato": "csv"}, "fecha_desde"), ({"page": "1"}, "page"),
])
def test_filtros_invalidos(app, usuarios_api, bearer_headers, params, campo):
    """No acepta rangos inválidos, formatos ni filtros silenciosamente ignorados."""
    respuesta = consultar(app, usuarios_api, bearer_headers, params)
    assert respuesta.status_code == 400
    assert campo in respuesta.json["errores"]


def test_permisos_antes_que_validacion(app, usuarios_api, bearer_headers):
    """Falta de token y rol incorrecto se rechazan antes del rango inválido."""
    assert app.test_client().get(RUTA+"?fecha_desde=invalida").status_code == 401
    for rol in (ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR):
        assert consultar(app, usuarios_api, bearer_headers, {"fecha_desde": "invalida"}, rol).status_code == 403


def test_csv_neutraliza_formulas(app, usuarios_api, bearer_headers, datos):
    """El nombre de sector se mantiene en JSON y se neutraliza al exportarlo."""
    db.session.get(Sector, datos["sector_id"]).nombre = "=1+1"
    db.session.commit()
    filtros = {"fecha_desde": HOY.isoformat(), "fecha_hasta": HOY.isoformat(), "agrupamiento": "sector"}
    respuesta = consultar(app, usuarios_api, bearer_headers, {**filtros, "formato": "csv"})
    assert "'=1+1" in respuesta.data.decode("utf-8-sig")


CAMPOS_INDICADORES = (
    "pedidas", "regulares", "excepciones", "sin_condicion",
    "autorizadas", "entregadas", "diferencia_pedidas_autorizadas",
    "diferencia_autorizadas_entregadas",
)
RUTA_INDICADORES = "/api/summaries/indicators"


@pytest.mark.parametrize("condicion,esperados", [
    ("todas", (5, 2, 2, 1, 2, 1, 3, 1)),
    ("regular", (2, 2, 0, 0, 1, 1, 1, 0)),
    ("excepcion", (2, 0, 2, 0, 0, 0, 2, 0)),
])
def test_indicadores_por_condicion(app, usuarios_api, bearer_headers, datos, condicion, esperados):
    """Las diferencias usan el total, sin contar NULL como regular ni excepción."""
    respuesta = consultar(app, usuarios_api, bearer_headers, {"condicion": condicion}, ruta=RUTA_INDICADORES)
    assert respuesta.status_code == 200
    assert tuple(respuesta.json[c] for c in CAMPOS_INDICADORES) == esperados


@pytest.mark.parametrize("agrupamiento", [
    None, "dia", "semana", "mes", "sector", "comida", "tipo_menu",
    "semana,sector", "sector,comida,tipo_menu",
])
def test_indicadores_agrupados_y_csv(app, usuarios_api, bearer_headers, datos, agrupamiento):
    """Totales, desglose y diferencias son aditivos y se exportan sin recalcular."""
    filtros = {"fecha_desde": HOY.isoformat(), "fecha_hasta": (HOY+timedelta(days=1)).isoformat()}
    if agrupamiento:
        filtros["agrupamiento"] = agrupamiento
    resultado = consultar(app, usuarios_api, bearer_headers, filtros, ruta=RUTA_INDICADORES)
    assert resultado.status_code == 200
    resultado = resultado.json
    filas = resultado.get("grupos", [{"etiqueta": "Total del período", **resultado}])
    for campo in CAMPOS_INDICADORES:
        assert sum(f[campo] for f in filas) == resultado[campo]
    csv_response = consultar(app, usuarios_api, bearer_headers, {**filtros, "formato": "csv"}, ruta=RUTA_INDICADORES)
    assert csv_response.status_code == 200
    exportadas = list(csv.reader(StringIO(csv_response.data.decode("utf-8-sig"))))
    assert exportadas[0] == [
        "Grupo", "Pedidas", "Pedidas regulares", "Pedidas por excepción",
        "Pedidas sin condición", "Autorizadas", "Entregadas",
        "Pedidas − autorizadas", "Autorizadas − entregadas",
    ]
    assert exportadas[1:] == [
        [f["etiqueta"], *[str(f[campo]) for campo in CAMPOS_INDICADORES]]
        for f in filas
    ]
    if agrupamiento == "sector":
        residentes = next(f for f in filas if f["etiqueta"] == "Residentes")
        assert residentes["sin_condicion"] == 1
        assert residentes["regulares"] == residentes["excepciones"] == 0
        guardia = next(f for f in filas if f["etiqueta"] == "Guardia")
        assert guardia["pedidas"] == 3  # Residentes pedidos por un Jefe conservan su sector.


@pytest.mark.parametrize("agrupamiento,esperados", [
    ("dia", [("2026-12-31", 3), ("2027-01-01", 1), ("2027-01-04", 1)]),
    ("semana", [("2026-12-28", 4), ("2027-01-04", 1)]),
    ("mes", [("2026-12-01", 3), ("2027-01-01", 2)]),
])
def test_limites_de_periodos(app, usuarios_api, bearer_headers, datos, agrupamiento, esperados):
    """Agrupa inclusive entre años, con semanas de lunes y meses calendario."""
    pedidos = db.session.query(Pedido).order_by(Pedido.id).all()
    for pedido, fecha in zip(pedidos, ("2026-12-31", "2026-12-31", "2027-01-01", "2027-01-04", "2026-12-30")):
        pedido.fecha_pedido = date.fromisoformat(fecha)
    db.session.commit()
    respuesta = consultar(app, usuarios_api, bearer_headers, {
        "fecha_desde": "2026-12-31", "fecha_hasta": "2027-01-04",
        "agrupamiento": agrupamiento,
    }, ruta=RUTA_INDICADORES)
    assert respuesta.status_code == 200
    assert [(f["grupo"], f["pedidas"]) for f in respuesta.json["grupos"]] == esperados
    assert respuesta.json["pedidas"] == 5


def test_agrupacion_combinada_y_csv_comparten_etiquetas(
    app, usuarios_api, bearer_headers, datos,
):
    """Conserva los criterios en el orden solicitado y usa guiones en las etiquetas."""
    filtros = {
        "fecha_desde": HOY.isoformat(), "fecha_hasta": HOY.isoformat(),
        "estado": "autorizado", "agrupamiento": " día , sector , comida ",
    }
    json_resultado = consultar(
        app, usuarios_api, bearer_headers, filtros, ruta=RUTA_INDICADORES,
    )
    assert json_resultado.status_code == 200
    esperado = json_resultado.json
    assert esperado["agrupamiento"] == "dia,sector,comida"
    fecha = HOY.strftime("%d/%m/%Y")
    assert [(fila["etiqueta"], fila["pedidas"]) for fila in esperado["grupos"]] == [
        (f"{fecha} - Guardia - Almuerzo", 1),
        (f"{fecha} - Guardia - Cena", 1),
        (f"{fecha} - Residentes - Almuerzo", 1),
    ]
    assert esperado["grupos"][0]["grupo"] == [
        HOY.isoformat(), datos["sector_id"], datos["tipo_comida_id"],
    ]

    exportado = consultar(
        app, usuarios_api, bearer_headers, {**filtros, "formato": "csv"},
        ruta=RUTA_INDICADORES,
    )
    assert exportado.status_code == 200
    filas = list(csv.reader(StringIO(exportado.data.decode("utf-8-sig"))))
    assert filas[1:] == [
        [fila["etiqueta"], *[str(fila[campo]) for campo in CAMPOS_INDICADORES]]
        for fila in esperado["grupos"]
    ]


@pytest.mark.parametrize("formato", ["pdf", "pptx"])
def test_indicadores_solo_exporta_csv(app, usuarios_api, bearer_headers, formato):
    """Limita la exportación de indicadores al formato de la consigna."""
    respuesta = consultar(app, usuarios_api, bearer_headers, {
        "formato": formato, "fecha_desde": HOY.isoformat(), "fecha_hasta": HOY.isoformat(),
    }, ruta=RUTA_INDICADORES)
    assert respuesta.status_code == 400
    assert respuesta.json["errores"]["formato"] == "Usá csv."


@pytest.mark.parametrize("valor", ["día,dia", "sector,", "sector,otro"])
def test_agrupacion_combinada_invalida(app, usuarios_api, bearer_headers, valor):
    """El agrupamiento rechaza duplicados, valores vacíos y criterios desconocidos."""
    respuesta = consultar(
        app, usuarios_api, bearer_headers, {"agrupamiento": valor}, ruta=RUTA_INDICADORES,
    )
    assert respuesta.status_code == 400
    assert "agrupamiento" in respuesta.json["errores"]


def test_almuerzos_generados_conservan_sector_historico(app, usuarios_api, bearer_headers, datos):
    """La generación real se informa como Residentes aunque cambie la ficha."""
    fecha = (HOY+timedelta(days=2)).isoformat()
    respuesta = app.test_client().post(
        "/api/resident-lunches", json={"fecha_inicio": fecha, "fecha_fin": fecha, "excluidos": []},
        headers=bearer_headers(usuarios_api[ROL_SERVICIO_ALIMENTACION]),
    )
    assert respuesta.status_code == 201, respuesta.json
    generados = respuesta.json["generados"]
    assert generados > 0
    persona = db.session.query(Personal).order_by(Personal.id).first()
    persona.tipo_personal = TipoPersonal(nombre="Personal Fijo")
    persona.sector_id = datos["sector_id"]
    # El nombre canónico no depende de la capitalización del catálogo.
    sector = db.session.query(Sector).filter_by(nombre="Residentes").one()
    sector.nombre = "residentes"
    db.session.commit()
    resultado = consultar(app, usuarios_api, bearer_headers, {"fecha": fecha, "agrupamiento": "sector"}, ruta=RUTA_INDICADORES)
    assert resultado.status_code == 200
    assert len(resultado.json["grupos"]) == 1
    fila = resultado.json["grupos"][0]
    assert fila["grupo"] == sector.id
    assert fila["etiqueta"] == "Residentes"
    assert tuple(fila[c] for c in CAMPOS_INDICADORES) == (generados, 0, 0, generados, generados, 0, 0, generados)


def test_indicadores_vacios_y_permisos(app, usuarios_api, bearer_headers):
    """El vacío es explícito y los roles se verifican antes de los filtros."""
    resultado = consultar(app, usuarios_api, bearer_headers, {"agrupamiento": "sector"}, ruta=RUTA_INDICADORES)
    assert resultado.status_code == 200
    assert all(resultado.json[c] == 0 for c in CAMPOS_INDICADORES)
    assert resultado.json["grupos"] == []
    assert app.test_client().get(RUTA_INDICADORES).status_code == 401
    for rol in (ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR):
        assert consultar(app, usuarios_api, bearer_headers, {"agrupamiento": "otro"}, rol, ruta=RUTA_INDICADORES).status_code == 403
    assert consultar(app, usuarios_api, bearer_headers, {"agrupamiento": "otro"}, ruta=RUTA_INDICADORES).status_code == 400
