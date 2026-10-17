"""Pruebas del archivo pegable en PostgreSQL, en bases temporales exclusivas."""

import os
from pathlib import Path
from uuid import uuid4

import psycopg
from psycopg import sql
import pytest
from sqlalchemy import select, text
from sqlalchemy.engine import make_url

from core.database import BaseModel, db
from core.models import ProgramacionPedido, Sector
from core.seed import seed_database
from web import create_app
from web.config import TestingConfig

from tests.core import test_seed_integral as recorridos


ARCHIVO_SQL = (
    Path(__file__).resolve().parents[2] / "demo" / "seed_integral_pgadmin.sql"
)


@pytest.fixture
def app_sql(monkeypatch):
    """Crea y retira una base propia; nunca usa la base de desarrollo."""
    entrada = os.environ.get("LUDOVICA_SEED_SQL_TEST_URL")
    if not entrada:
        pytest.skip("Requiere PostgreSQL temporal: LUDOVICA_SEED_SQL_TEST_URL")
    servidor = make_url(entrada)
    assert servidor.host in ("127.0.0.1", "localhost")
    assert servidor.port == 55439 and servidor.username == "seed_sql"
    nombre = "codex_seed_sql_" + uuid4().hex
    servidor_psycopg = servidor.set(drivername="postgresql").render_as_string(
        hide_password=False,
    )
    destino = servidor.set(database=nombre, drivername="postgresql+psycopg")
    with psycopg.connect(servidor_psycopg, autocommit=True) as conexion:
        conexion.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nombre)))
    try:
        monkeypatch.setattr(TestingConfig, "SQLALCHEMY_ENGINES", {"default": destino})
        app = create_app("testing")
        with app.app_context():
            try:
                yield app
            finally:
                db.session.rollback()
                db.session.close()
                db.engine.dispose()
    finally:
        assert nombre.startswith("codex_seed_sql_")
        with psycopg.connect(servidor_psycopg, autocommit=True) as conexion:
            conexion.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(nombre)))


def _ejecutar(contenido=None):
    """Ejecuta el mismo archivo completo que recibe el usuario en pgAdmin."""
    if contenido is None:
        contenido = ARCHIVO_SQL.read_text(encoding="utf-8")
    destino = db.engine.url.set(drivername="postgresql").render_as_string(
        hide_password=False,
    )
    with psycopg.connect(destino, autocommit=True) as conexion:
        try:
            conexion.execute(contenido)
        except Exception:
            conexion.execute("ROLLBACK")
            raise
    db.session.expire_all()


@pytest.fixture
def carga_sql(app_sql, monkeypatch):
    """Reutiliza las comprobaciones del seed Python con la carga SQL real."""
    def cargar():
        """Cuenta diferencias de filas, sin convertir el SQL en código Python."""
        antes = recorridos._filas()
        _ejecutar()
        despues = recorridos._filas()
        return sum(len(despues[t] - antes[t]) for t in antes)

    monkeypatch.setattr(recorridos, "seed_database", cargar)
    return cargar


@pytest.mark.parametrize("comprobacion", [
    recorridos.test_seed_integridad_del_circuito_y_catalogos,
    recorridos.test_seed_conserva_ediciones_bajas_y_configuracion,
    recorridos.test_seed_recorrido_de_roles_resumenes_y_entregas,
    recorridos.test_seed_permite_modificar_y_autorizar_por_http,
])
def test_sql_recorridos_integrales(app_sql, carga_sql, comprobacion):
    """Verifica datos, repetición, modificaciones, permisos y operaciones HTTP."""
    comprobacion(app_sql)


def test_sql_respeta_asociacion_y_email_existentes(
    app_sql, carga_sql, password_hash_api,
):
    """No mueve un Jefe que ya tenía otro sector ni cambia sus credenciales."""
    recorridos.test_seed_respeta_sector_previo_del_jefe_y_email_sin_mayusculas(
        app_sql, password_hash_api,
    )


def test_sql_sin_ids_fijos_y_equivalencia_con_python(app_sql):
    """IDs desde 500 no alteran las FK ni obligan al seed Python a corregir SQL."""
    for tabla in BaseModel.metadata.sorted_tables:
        if "id" in tabla.c:
            secuencia = db.session.scalar(text(
                "SELECT pg_get_serial_sequence(:tabla, 'id')"
            ), {"tabla": tabla.name})
            if secuencia is not None:
                db.session.execute(text("SELECT setval(:secuencia, 500, false)"), {
                    "secuencia": secuencia,
                })
    db.session.commit()
    _ejecutar()
    assert recorridos._persona(30000001).id >= 500
    antes = recorridos._filas()
    assert seed_database() == 0
    assert recorridos._filas() == antes
    _ejecutar()
    assert recorridos._filas() == antes


def test_sql_conserva_seed_python_preexistente(app_sql):
    """Se puede cargar SQL después de seed-db sin duplicar ni alterar nada."""
    seed_database()
    antes = recorridos._filas()
    _ejecutar()
    assert recorridos._filas() == antes


def test_sql_error_revierte_toda_la_carga(app_sql):
    """Una excepción después de las altas no deja datos parcialmente cargados."""
    db.session.add(Sector(nombre="Anterior", descripcion="Debe conservarse"))
    db.session.commit()
    antes = recorridos._filas()
    contenido = ARCHIVO_SQL.read_text(encoding="utf-8").replace(
        "DO $seed$", "SELECT 1 / 0;\nDO $seed$", 1,
    )
    with pytest.raises(psycopg.errors.DivisionByZero):
        _ejecutar(contenido)
    assert recorridos._filas() == antes


@pytest.mark.parametrize("dia", ["2026-01-01", "2028-03-31"])
def test_sql_fechas_relativas_en_limites_de_calendario(app_sql, dia):
    """Prueba el SQL con el primero de año y un marzo posterior a febrero bisiesto."""
    contenido = ARCHIVO_SQL.read_text(encoding="utf-8").replace(
        "CURRENT_DATE", f"DATE '{dia}'",
    ).replace("LOCALTIMESTAMP", f"TIMESTAMP '{dia} 12:00:00'")
    _ejecutar(contenido)
    mensual = db.session.scalar(select(ProgramacionPedido).filter_by(
        periodicidad="mensual",
    ))
    assert len(mensual.pedidos) == 3
    assert all(p.fecha_pedido.date().isoformat() < dia for p in mensual.pedidos)
    antes = recorridos._filas()
    _ejecutar(contenido)
    assert recorridos._filas() == antes
