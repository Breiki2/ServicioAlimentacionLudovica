"""Datos iniciales compatibles con pedidos por sector y fecha."""

from datetime import date

import pytest
from sqlalchemy import select

from core.database import BaseModel, db
from core.models import Autorizacion, Entrega, Pedido, Sector, Solicitud
from core.seed import seed_database


def _snapshot():
    """Captura todas las filas para detectar cambios al repetir el seed."""
    return {
        table.name: db.session.execute(
            select(table).order_by(*table.primary_key.columns)
        ).all()
        for table in BaseModel.metadata.sorted_tables
    }


def test_seed_nuevo_esquema_e_idempotencia(app):
    """Agrupa comidas, conserva históricos y no duplica ni reasigna retiros."""
    with app.app_context():
        assert seed_database() > 0
        pedidos = db.session.scalars(select(Pedido)).all()
        assert len({(p.sector_id, p.fecha_pedido) for p in pedidos}) == len(pedidos)
        sector = db.session.scalar(select(Sector).where(Sector.nombre == "Quirófano"))
        pedido = db.session.scalar(select(Pedido).where(
            Pedido.sector_id == sector.id, Pedido.fecha_pedido == date.today(),
        ))
        solicitudes = db.session.scalars(select(Solicitud).where(
            Solicitud.pedido_id == pedido.id,
        )).all()
        assert len({s.tipo_comida_id for s in solicitudes}) == 4
        assert any(s.estado is True for s in solicitudes)
        assert all(p.motivo_rechazo for p in pedidos if p.Estado.nombre == "Rechazado")
        assert {p.programacion.periodicidad for p in pedidos} == {
            "diaria", "semanal", "mensual",
        }
        assert db.session.scalar(select(Autorizacion.id).limit(1)) is not None
        entregas = db.session.scalars(select(Entrega)).all()
        assert entregas
        assert all(e.responsable_dni and e.responsable_nombre and e.responsable_apellido for e in entregas)
        for solicitud in db.session.scalars(select(Solicitud).where(Solicitud.entrega_id.is_not(None))):
            assert db.session.scalar(select(Autorizacion.autorizada).where(
                Autorizacion.solicitud_id == solicitud.id,
            )) is True
        # Una baja y un retiro editado por el usuario tampoco se reconstruyen.
        pedido.fecha_eliminacion = pedido.fecha_creacion
        entregas[0].responsable_nombre = "Responsable corregido"
        db.session.commit()
        antes = _snapshot()
        assert seed_database() == 0
        assert _snapshot() == antes


def test_seed_revierte_toda_la_carga_si_falla(app, monkeypatch):
    """Un error durante la carga no deja catálogos ni circuitos incompletos."""
    import core.seed as seed

    original = seed._get_or_create

    def fallar(session, model, lookup, **values):
        """Interrumpe después de crear catálogos y usuarios."""
        if model is Solicitud:
            raise ValueError("Fallo de prueba")
        return original(session, model, lookup, **values)

    with app.app_context():
        antes = _snapshot()
        monkeypatch.setattr(seed, "_get_or_create", fallar)
        with pytest.raises(ValueError, match="Fallo de prueba"):
            seed_database()
        assert _snapshot() == antes
