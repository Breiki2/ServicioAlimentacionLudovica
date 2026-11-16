"""Consultas para crear pedidos periódicos."""

from datetime import date, datetime, time

from sqlalchemy import func, select

from core.database import db
from core.models import (
	Autorizacion,
	Cupo,
	Estado,
	Personal,
	Sector,
	Solicitud,
	TipoComida,
	TipoMenu,
	User,
)
from core.models.jefe_sector import jefes_sector
from core.models.pedido import Pedido


def obtener_solicitudes_por_pedido(pedido_id):
	"""Obtiene solicitudes asociadas a un pedido."""
	consulta = select(Solicitud).where(Solicitud.pedido_id == pedido_id)
	consulta = consulta.where(Solicitud.fecha_eliminacion.is_(None))
	return db.session.scalars(consulta).all()


def obtener_pedido_por_id(request_id, bloquear=False):
	"""Obtiene un pedido vigente y opcionalmente bloquea y refresca su fila."""
	consulta = select(Pedido).where(
		Pedido.id == request_id,
		Pedido.fecha_eliminacion.is_(None),
	)
	if bloquear:
		consulta = consulta.with_for_update().execution_options(
			populate_existing=True
		)
	return db.session.scalar(consulta)


def pedido_tiene_historial(pedido_id):
	"""Indica si alguna solicitud del pedido fue autorizada o entregada."""
	consulta = (
		select(Solicitud.id)
		.outerjoin(Autorizacion, Autorizacion.solicitud_id == Solicitud.id)
		.where(
			Solicitud.pedido_id == pedido_id,
			(Autorizacion.id.is_not(None) | Solicitud.entrega_id.is_not(None)),
		)
		.limit(1)
	)
	return db.session.scalar(consulta) is not None

def listar_pedidos_por_sector(sector_id, filtros, pagina, por_pagina):
	"""Lista pedidos filtrados y devuelve totales del conjunto coincidente."""
	condiciones = [
		Pedido.sector_id == sector_id,
		Pedido.fecha_eliminacion.is_(None),
	]
	if filtros.get("fecha_desde") is not None:
		condiciones.append(
			Pedido.fecha_pedido >= datetime.combine(
				filtros["fecha_desde"], time.min
			)
		)
	if filtros.get("fecha_hasta") is not None:
		condiciones.append(
			Pedido.fecha_pedido <= datetime.combine(
				filtros["fecha_hasta"], time.max
			)
		)
	if filtros.get("tipo_comida_id") is not None:
		condiciones.append(Pedido.tipo_comida_id == filtros["tipo_comida_id"])
	if filtros.get("tipo_menu_id") is not None:
		pedidos_con_menu = select(Solicitud.pedido_id).where(
			Solicitud.tipo_menu_id == filtros["tipo_menu_id"],
			Solicitud.fecha_eliminacion.is_(None),
		)
		condiciones.append(Pedido.id.in_(pedidos_con_menu))
	if filtros.get("estado") is not None:
		estados_filtrados = select(Estado.id).where(
			func.lower(Estado.nombre) == filtros["estado"]
		)
		condiciones.append(Pedido.estado_id.in_(estados_filtrados))

	ids_filtrados = select(Pedido.id).where(*condiciones)
	total_pedidos = db.session.scalar(
		select(func.count()).select_from(ids_filtrados.subquery())
	)
	total_pedidos = total_pedidos or 0
	total_solicitudes = db.session.scalar(
		select(func.count(Solicitud.id))
		.join(Pedido, Pedido.id == Solicitud.pedido_id)
		.where(
			Pedido.id.in_(ids_filtrados),
			Solicitud.fecha_eliminacion.is_(None),
		)
	) or 0

	solicitudes_por_pedido = (
		select(func.count(Solicitud.id))
		.where(
			Solicitud.pedido_id == Pedido.id,
			Solicitud.fecha_eliminacion.is_(None),
		)
		.correlate(Pedido)
		.scalar_subquery()
	)
	consulta_pedidos = (
		select(
			Pedido,
			TipoComida.id,
			TipoComida.nombre,
			Estado.id,
			Estado.nombre,
			solicitudes_por_pedido,
		)
		.join(TipoComida, TipoComida.id == Pedido.tipo_comida_id)
		.join(Estado, Estado.id == Pedido.estado_id)
		.where(Pedido.id.in_(ids_filtrados))
		.order_by(Pedido.fecha_pedido.desc(), Pedido.id.desc())
		.offset((pagina - 1) * por_pagina)
		.limit(por_pagina)
	)
	pedidos = db.session.execute(consulta_pedidos).all()

	consulta_por_comida = (
		select(
			TipoComida.id,
			TipoComida.nombre,
			func.count(Solicitud.id),
		)
		.select_from(Pedido)
		.join(TipoComida, TipoComida.id == Pedido.tipo_comida_id)
		.outerjoin(
			Solicitud,
			(Solicitud.pedido_id == Pedido.id)
			& Solicitud.fecha_eliminacion.is_(None),
		)
		.where(
			Pedido.id.in_(ids_filtrados),
			Solicitud.fecha_eliminacion.is_(None),
		)
		.group_by(TipoComida.id, TipoComida.nombre)
		.order_by(TipoComida.nombre)
	)
	por_comida = db.session.execute(consulta_por_comida).all()

	consulta_por_menu = (
		select(
			TipoMenu.id,
			TipoMenu.nombre,
			func.count(Solicitud.id),
		)
		.select_from(Solicitud)
		.join(Pedido, Pedido.id == Solicitud.pedido_id)
		.join(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
		.where(
			Pedido.id.in_(ids_filtrados),
			Solicitud.fecha_eliminacion.is_(None),
		)
		.group_by(TipoMenu.id, TipoMenu.nombre)
		.order_by(TipoMenu.nombre)
	)
	por_menu = db.session.execute(consulta_por_menu).all()

	return pedidos, total_pedidos, total_solicitudes, por_comida, por_menu


def obtener_pedido_detalle(request_id):
	"""Obtiene un pedido con personas, menús y autorizaciones asociadas."""
	consulta = (
		select(
			Pedido,
			TipoComida,
			Estado,
			Sector,
			User,
			Solicitud,
			Personal,
			TipoMenu,
			Autorizacion,
		)
		.join(TipoComida, TipoComida.id == Pedido.tipo_comida_id)
		.join(Estado, Estado.id == Pedido.estado_id)
		.join(Sector, Sector.id == Pedido.sector_id)
		.join(User, User.id == Pedido.usuario_id)
		.outerjoin(
			Solicitud,
			(Solicitud.pedido_id == Pedido.id)
			& Solicitud.fecha_eliminacion.is_(None),
		)
		.outerjoin(Personal, Personal.id == Solicitud.personal_id)
		.outerjoin(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
		.outerjoin(Autorizacion, Autorizacion.solicitud_id == Solicitud.id)
		.where(
			Pedido.id == request_id,
			Pedido.fecha_eliminacion.is_(None),
		)
		.order_by(Solicitud.id, Autorizacion.id)
	)
	return db.session.execute(consulta).all()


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
	"""Bloquea las fichas en orden estable para serializar solicitudes."""
	consulta = (
		select(Personal)
		.where(Personal.id.in_(personal_ids))
		.order_by(Personal.id)
		.with_for_update()
		.execution_options(populate_existing=True)
	)
	return {persona.id: persona for persona in db.session.scalars(consulta)}


def solicitudes_residentes_en_otros_sectores(personas, comidas, fechas, sector_id):
	"""Busca asignaciones activas de residentes fuera del sector solicitado."""
	if not personas or not comidas or not fechas:
		return []
	consulta = (
		select(Solicitud.personal_id, Pedido.fecha_pedido, TipoComida.nombre, Sector.nombre)
		.join(Pedido, Pedido.id == Solicitud.pedido_id)
		.join(Sector, Sector.id == Pedido.sector_id)
		.join(TipoComida, TipoComida.id == Pedido.tipo_comida_id)
		.where(
			Solicitud.personal_id.in_(personas),
			Pedido.tipo_comida_id.in_(comidas),
			Pedido.sector_id != sector_id,
			Pedido.fecha_pedido >= datetime.combine(min(fechas), time.min),
			Pedido.fecha_pedido <= datetime.combine(max(fechas), time.max),
			Pedido.fecha_eliminacion.is_(None),
			Solicitud.fecha_eliminacion.is_(None),
		)
		.order_by(Pedido.fecha_pedido, Solicitud.personal_id, Pedido.id)
	)
	return db.session.execute(consulta).all()


def obtener_estado_confirmado():
	"""Obtiene el estado inicial confirmado del pedido."""
	consulta = select(Estado).where(func.lower(Estado.nombre) == "confirmado")
	return db.session.scalar(consulta)


def obtener_solicitudes_del_periodo(
	sector_id: int,
	tipo_comida_id: int,
	fecha_inicio: date,
	fecha_fin: date,
	pedido_excluido=None,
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
			Pedido.fecha_eliminacion.is_(None),
			Solicitud.fecha_eliminacion.is_(None),
		)
	)
	if pedido_excluido is not None:
		consulta = consulta.where(Pedido.id != pedido_excluido)
	return db.session.execute(consulta).all()
