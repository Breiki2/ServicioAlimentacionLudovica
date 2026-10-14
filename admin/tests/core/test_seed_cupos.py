"""Pruebas del seed de cupos para sectores activos."""

from datetime import datetime

from sqlalchemy import func, select

from core.database import db
from core.models import Autorizacion, Cupo, Pedido, Sector, Solicitud, TipoComida
from core.seed import CANTIDAD_CUPO_SEED, seed_database


def test_seed_crea_cupo_por_sector_activo_y_comida_sin_duplicar(app):
    """El seed cubre catálogos completos y puede volver a ejecutarse."""
    with app.app_context():
        sector_adicional = Sector(
            nombre="Sector adicional",
            descripcion="No está declarado en el seed.",
            activo=True,
        )
        comida_adicional = TipoComida(nombre="Colación")
        db.session.add_all([sector_adicional, comida_adicional])
        db.session.commit()

        seed_database()

        sectores = db.session.scalars(
            select(Sector).where(
                Sector.activo.is_(True),
                Sector.fecha_eliminacion.is_(None),
            )
        ).all()
        comidas = db.session.scalars(select(TipoComida)).all()
        cupos = db.session.scalars(select(Cupo)).all()

        pares_esperados = {
            (sector.id, comida.id)
            for sector in sectores
            for comida in comidas
        }
        pares_obtenidos = {
            (cupo.sector_id, cupo.tipo_comida_id) for cupo in cupos
        }
        assert pares_obtenidos == pares_esperados
        assert len(cupos) == len(pares_esperados)
        assert {cupo.cantidad for cupo in cupos} == {CANTIDAD_CUPO_SEED}

        cupo_existente = cupos[0]
        cupo_existente.cantidad = 7
        db.session.commit()

        seed_database()
        cupos_repetidos = db.session.scalars(select(Cupo)).all()
        pares_repetidos = {
            (cupo.sector_id, cupo.tipo_comida_id) for cupo in cupos_repetidos
        }
        assert pares_repetidos == pares_esperados
        assert len(cupos_repetidos) == len(pares_esperados)
        assert db.session.get(Cupo, cupo_existente.id).cantidad == 7


def test_seed_crea_desayuno_de_quirofano_hoy_autorizado_y_entregado(app):
    """El seed deja dos solicitudes de desayuno comprometidas para probar el PUT."""
    with app.app_context():
        seed_database()
        hoy = datetime.now().date()
        pedido = db.session.scalar(
            select(Pedido)
            .join(Sector, Sector.id == Pedido.sector_id)
            .join(TipoComida, TipoComida.id == Pedido.tipo_comida_id)
            .where(
                Sector.nombre == "Quirófano",
                TipoComida.nombre == "Desayuno",
                func.date(Pedido.fecha_pedido) == hoy,
            )
        )

        assert pedido is not None
        solicitudes = db.session.scalars(
            select(Solicitud).where(Solicitud.pedido_id == pedido.id)
        ).all()
        assert len(solicitudes) == 2
        assert all(solicitud.entrega_id is not None for solicitud in solicitudes)
        assert all(
            db.session.scalar(
                select(Autorizacion.id).where(
                    Autorizacion.solicitud_id == solicitud.id,
                    Autorizacion.autorizada.is_(True),
                )
            )
            for solicitud in solicitudes
        )
