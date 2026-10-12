"""Consultas para crear pedidos periódicos."""

from datetime import date, datetime, time

from sqlalchemy import func, select

from core.database import db
from core.models import Cupo, Estado, Personal, Sector, Solicitud, TipoComida
from core.models.jefe_sector import jefes_sector
from core.models.pedido import Pedido


def obtener_sector_activo_de_jefe(usuario_id):
	"""Obtiene el sector activo asociado al Jefe de Servicio."""
	consulta = (
		select(Sector)
		.join(jefes_sector, Sector.id == jefes_sector.c.sector_id)
		.where(
			jefes_sector.c.usuario_id == usuario_id,
			Sector.activo.is_(True),
			Sector.fecha_eliminacion.is_(None),
		)
	)
	return db.session.scalar(consulta)


def obtener_comidas_por_nombre(nombres):
	"""Obtiene tipos de comida por nombre, ignorando mayúsculas."""
	consulta = select(TipoComida).where(
		func.lower(TipoComida.nombre).in_([nombre.lower() for nombre in nombres])
	)
	return {
		comida.nombre.strip().lower(): comida
		for comida in db.session.scalars(consulta)
	}


def bloquear_cupos(sector_id, tipo_comida_ids):
	"""Carga y bloquea cupos para serializar altas del mismo sector/comida."""
	consulta = (
		select(Cupo)
		.where(
			Cupo.sector_id == sector_id,
			Cupo.tipo_comida_id.in_(tipo_comida_ids),
		)
		.order_by(Cupo.tipo_comida_id, Cupo.id)
		.with_for_update()
	)
	return list(db.session.scalars(consulta))


def obtener_personal_por_ids(personal_ids):
	"""Obtiene fichas para validar existencia, estado y sector."""
	consulta = select(Personal).where(Personal.id.in_(personal_ids))
	return {persona.id: persona for persona in db.session.scalars(consulta)}


def obtener_estado_pendiente():
	"""Obtiene el estado inicial del pedido."""
	consulta = select(Estado).where(func.lower(Estado.nombre) == "pendiente")
	return db.session.scalar(consulta)


def obtener_solicitudes_del_periodo(
	sector_id: int,
	tipo_comida_id: int,
	fecha_inicio: date,
	fecha_fin: date,
):
	"""Lee solicitudes para contar regulares y detectar duplicados."""
	inicio = datetime.combine(fecha_inicio, time.min)
	fin = datetime.combine(fecha_fin, time.max)
	consulta = (
		select(Solicitud.personal_id, Pedido.fecha_pedido, Solicitud.estado)
		.join(Pedido, Solicitud.pedido_id == Pedido.id)
		.where(
			Pedido.sector_id == sector_id,
			Pedido.tipo_comida_id == tipo_comida_id,
			Pedido.fecha_pedido >= inicio,
			Pedido.fecha_pedido <= fin,
		)
	)
	return db.session.execute(consulta).all()
