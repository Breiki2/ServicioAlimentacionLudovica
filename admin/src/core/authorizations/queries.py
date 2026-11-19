"""Consultas de persistencia para autorizaciones nominadas."""

from sqlalchemy import String, case, cast, func, select

from core.database import db
from core.models import (
    Autorizacion, Estado, Pedido, Personal, Sector, Solicitud, TipoComida,
    TipoMenu,
)


def obtener_pedido_activo(request_id, bloquear=False):
    """Obtiene un pedido activo."""
    consulta = select(Pedido).where(
        Pedido.id == request_id, Pedido.fecha_eliminacion.is_(None)
    )
    if bloquear:
        consulta = consulta.with_for_update()
    return db.session.scalar(consulta)


def pedido_tiene_autorizaciones_positivas(pedido_id):
    """Indica si alguna solicitud activa fue autorizada."""
    solicitudes = select(Solicitud.id).where(
        Solicitud.pedido_id == pedido_id,
        Solicitud.fecha_eliminacion.is_(None),
    )
    return db.session.scalar(
        select(Autorizacion.id)
        .where(
            Autorizacion.solicitud_id.in_(solicitudes),
            Autorizacion.autorizada.is_(True),
        )
        .limit(1)
    ) is not None


def obtener_estado_por_nombre(nombre):
    return db.session.scalar(
        select(Estado).where(func.lower(Estado.nombre) == nombre.casefold())
    )


def listar_solicitudes_activas(pedido_id, bloquear=False):
    """Lista las solicitudes activas; con bloqueo, en orden estable.

    El bloqueo serializa la autorización con las entregas, que bloquean las
    mismas solicitudes antes de registrar un retiro.
    """
    consulta = select(Solicitud).where(
        Solicitud.pedido_id == pedido_id,
        Solicitud.fecha_eliminacion.is_(None),
    ).order_by(Solicitud.id)
    if bloquear:
        consulta = consulta.with_for_update().execution_options(
            populate_existing=True
        )
    return db.session.scalars(consulta).all()


def ultimas_decisiones(pedido_id):
    """Última decisión (autorizada o no) de cada solicitud del pedido."""
    ultima = (
        select(func.max(Autorizacion.id))
        .join(Solicitud, Solicitud.id == Autorizacion.solicitud_id)
        .where(Solicitud.pedido_id == pedido_id)
        .group_by(Autorizacion.solicitud_id)
    )
    return dict(db.session.execute(
        select(Autorizacion.solicitud_id, Autorizacion.autorizada)
        .where(Autorizacion.id.in_(ultima))
    ).all())


def obtener_ultima_autorizacion(solicitud_id):
    return db.session.scalar(
        select(Autorizacion)
        .where(Autorizacion.solicitud_id == solicitud_id)
        .order_by(Autorizacion.id.desc())
        .limit(1)
    )


def obtener_detalle_para_autorizacion(pedido_id):
    return db.session.execute(
        select(Solicitud, Personal, TipoMenu, TipoComida, Autorizacion)
        .join(Personal, Personal.id == Solicitud.personal_id)
        .join(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
        .join(TipoComida, TipoComida.id == Solicitud.tipo_comida_id)
        .outerjoin(Autorizacion, Autorizacion.solicitud_id == Solicitud.id)
        .where(
            Solicitud.pedido_id == pedido_id,
            Solicitud.fecha_eliminacion.is_(None),
        )
        .order_by(Solicitud.id, Autorizacion.id)
    ).all()


def obtener_datos_generales_pedido(pedido_id):
    return db.session.execute(
        select(Pedido, Sector, Estado)
        .join(Sector, Sector.id == Pedido.sector_id)
        .join(Estado, Estado.id == Pedido.estado_id)
        .where(Pedido.id == pedido_id)
    ).one_or_none()


def listar_pedidos_para_autorizacion(filtros, pagina, por_pagina):
    """Ordena todos los pedidos coincidentes antes de paginar."""
    condiciones = _condiciones_pedidos_autorizacion(filtros)
    total = db.session.scalar(select(func.count(Pedido.id)).where(*condiciones)) or 0
    orden = filtros["orden"]
    nombre = func.lower(Personal.nombre)
    apellido = func.lower(Personal.apellido)
    criterios_persona = {
        "nombre": (nombre, apellido, Personal.dni),
        "apellido": (apellido, nombre, Personal.dni),
        "dni": (Personal.dni, nombre, apellido),
    }
    criterio_persona = criterios_persona.get(orden, criterios_persona["nombre"])
    personas = _solicitudes_filtradas(filtros).add_columns(
        Personal.nombre,
        Personal.apellido,
        Personal.dni,
        func.row_number().over(
            partition_by=Solicitud.pedido_id,
            order_by=(*criterio_persona, Solicitud.id),
        ).label("posicion"),
    ).subquery()
    criterios = {
        "nombre": (func.lower(personas.c.nombre), func.lower(personas.c.apellido)),
        "apellido": (func.lower(personas.c.apellido), func.lower(personas.c.nombre)),
        "dni": (personas.c.dni,),
        "fecha": (Pedido.fecha_pedido,),
        "sector": (func.lower(Sector.nombre),),
        "estado": (func.lower(Estado.nombre),),
    }
    columnas = criterios[orden]
    if filtros["direccion"] == "desc":
        columnas = tuple(columna.desc() for columna in columnas)
    pedidos = db.session.execute(
        select(Pedido, Sector, Estado, personas.c.nombre, personas.c.apellido, personas.c.dni)
        .join(Sector, Sector.id == Pedido.sector_id)
        .join(Estado, Estado.id == Pedido.estado_id)
        .join(personas, (personas.c.pedido_id == Pedido.id) & (personas.c.posicion == 1))
        .where(*condiciones)
        .order_by(*columnas, Pedido.fecha_pedido.desc(), Pedido.id.desc())
        .offset((pagina - 1) * por_pagina)
        .limit(por_pagina)
    ).all()
    return pedidos, total


def resumir_solicitudes_por_pedido(pedido_ids):
    if not pedido_ids:
        return []
    ultima_autorizacion = (
        select(
            Autorizacion.solicitud_id.label("solicitud_id"),
            func.max(Autorizacion.id).label("autorizacion_id"),
        )
        .group_by(Autorizacion.solicitud_id)
        .subquery()
    )
    return db.session.execute(
        select(
            Pedido.id,
            TipoComida.id,
            TipoComida.nombre,
            TipoMenu.id,
            TipoMenu.nombre,
            func.count(Solicitud.id),
            func.sum(case((Autorizacion.autorizada.is_(True), 1), else_=0)),
            func.sum(case((Autorizacion.autorizada.is_(False), 1), else_=0)),
            func.count(Autorizacion.id),
            func.sum(case((Solicitud.estado.is_(False), 1), else_=0)),
            func.sum(case((Solicitud.estado.is_(True), 1), else_=0)),
        )
        .select_from(Pedido)
        .join(Solicitud, Solicitud.pedido_id == Pedido.id)
        .join(TipoComida, TipoComida.id == Solicitud.tipo_comida_id)
        .join(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
        .outerjoin(ultima_autorizacion, ultima_autorizacion.c.solicitud_id == Solicitud.id)
        .outerjoin(Autorizacion, Autorizacion.id == ultima_autorizacion.c.autorizacion_id)
        .where(Pedido.id.in_(pedido_ids), Solicitud.fecha_eliminacion.is_(None))
        .group_by(Pedido.id, TipoComida.id, TipoComida.nombre, TipoMenu.id, TipoMenu.nombre)
        .order_by(Pedido.id, TipoComida.nombre, TipoMenu.nombre)
    ).all()


def listar_fechas_con_pedidos(filtros):
    return sorted(set(db.session.scalars(
        select(Pedido.fecha_pedido)
        .where(*_condiciones_pedidos_autorizacion(filtros))
        .distinct()
        .order_by(Pedido.fecha_pedido)
    ).all()))


ESTADOS_CALENDARIO = ("confirmado", "autorizado", "rechazado")


def contar_pedidos_por_fecha_y_estado(filtros):
    return db.session.execute(
        select(Pedido.fecha_pedido, func.lower(Estado.nombre), func.count(Pedido.id))
        .join(Estado, Estado.id == Pedido.estado_id)
        .where(*_condiciones_pedidos_autorizacion(filtros, ESTADOS_CALENDARIO))
        .group_by(Pedido.fecha_pedido, func.lower(Estado.nombre))
    ).all()


def _condiciones_pedidos_autorizacion(filtros, estados_por_defecto=("confirmado", "autorizado")):
    condiciones = [
        Pedido.fecha_eliminacion.is_(None),
        Pedido.id.in_(_solicitudes_filtradas(filtros)),
    ]
    fecha = filtros.get("fecha")
    desde = fecha or filtros.get("fecha_desde")
    hasta = fecha or filtros.get("fecha_hasta")
    if desde is not None:
        condiciones.append(Pedido.fecha_pedido >= desde)
    if hasta is not None:
        condiciones.append(Pedido.fecha_pedido <= hasta)
    if filtros.get("sector_id") is not None:
        condiciones.append(Pedido.sector_id == filtros["sector_id"])

    estados = [filtros["estado"]] if filtros.get("estado") else list(estados_por_defecto)
    condiciones.append(Pedido.estado_id.in_(select(Estado.id).where(func.lower(Estado.nombre).in_(estados))))
    return condiciones


def _solicitudes_filtradas(filtros):
    """Aplica todos los filtros nominados sobre una misma solicitud activa."""
    consulta = (
        select(Solicitud.pedido_id)
        .join(Personal, Personal.id == Solicitud.personal_id)
        .where(Solicitud.fecha_eliminacion.is_(None))
    )
    if filtros.get("tipo_comida_id") is not None:
        consulta = consulta.where(Solicitud.tipo_comida_id == filtros["tipo_comida_id"])
    if filtros.get("tipo_menu_id") is not None:
        consulta = consulta.where(Solicitud.tipo_menu_id == filtros["tipo_menu_id"])
    if filtros.get("condicion") in ("regular", "excepcion"):
        consulta = consulta.where(Solicitud.estado.is_(filtros["condicion"] == "excepcion"))
    for campo, columna in (
        ("nombre", Personal.nombre),
        ("apellido", Personal.apellido),
        ("dni", cast(Personal.dni, String)),
    ):
        if filtros.get(campo):
            consulta = consulta.where(columna.icontains(filtros[campo], autoescape=True))
    return consulta
