"""Pruebas del seed de cupos para sectores activos."""

from sqlalchemy import select

from core.database import db
from core.models import Cupo, Sector, TipoComida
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