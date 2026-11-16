"""Consultas de solo lectura para catálogos."""

from sqlalchemy import select

from core.database import db
from core.models.tipo_comida import TipoComida
from core.models.tipo_menu import TipoMenu
from core.models.tipo_personal import TipoPersonal


def listar_tipos_menu():
    """Obtiene todos los tipos de menú por nombre e identificador."""
    return list(
        db.session.scalars(
            select(TipoMenu).order_by(TipoMenu.nombre, TipoMenu.id)
        )
    )


def listar_tipos_personal():
    """Obtiene todos los tipos de personal por nombre e identificador."""
    return list(
        db.session.scalars(
            select(TipoPersonal).order_by(TipoPersonal.nombre, TipoPersonal.id)
        )
    )


def listar_tipos_comida():
    """Obtiene los tipos de comida por nombre e identificador."""
    return list(
        db.session.scalars(
            select(TipoComida).order_by(TipoComida.nombre, TipoComida.id)
        )
    )
