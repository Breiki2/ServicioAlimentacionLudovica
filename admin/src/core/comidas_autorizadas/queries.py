"""Consultas de solicitudes autorizadas y su estado de entrega."""

from sqlalchemy import String, and_, case, cast, func, or_, select

from core.database import db
from core.models import (
    Autorizacion,
    Entrega,
    Estado,
    Pedido,
    Personal,
    Sector,
    Solicitud,
    TipoComida,
    TipoMenu,
)


def _condiciones_comidas_autorizadas(filtros):
    """Arma las condiciones: pedido Autorizado y última decisión positiva.

    Sector, fecha, comida y menú son los guardados en el pedido y la
    solicitud, no los de la ficha actual de la persona.
    """
    ultima_decision = (
        select(Autorizacion.autorizada)
        .where(Autorizacion.solicitud_id == Solicitud.id)
        .order_by(Autorizacion.id.desc())
        .limit(1)
        .correlate(Solicitud)
        .scalar_subquery()
    )
    estado_autorizado = select(Estado.id).where(
        func.lower(Estado.nombre) == "autorizado"
    )
    condiciones = [
        Pedido.fecha_eliminacion.is_(None),
        Solicitud.fecha_eliminacion.is_(None),
        Pedido.estado_id.in_(estado_autorizado),
        ultima_decision.is_(True),
    ]
    fecha = filtros.get("fecha")
    if fecha is not None:
        condiciones.append(
            Pedido.fecha_pedido == fecha
        )
    if filtros.get("fecha_desde") is not None:
        condiciones.append(Pedido.fecha_pedido >= filtros["fecha_desde"])
    if filtros.get("fecha_hasta") is not None:
        condiciones.append(Pedido.fecha_pedido <= filtros["fecha_hasta"])
    if filtros.get("sector_id") is not None:
        condiciones.append(Pedido.sector_id == filtros["sector_id"])
    if filtros.get("tipo_comida_id") is not None:
        condiciones.append(Solicitud.tipo_comida_id == filtros["tipo_comida_id"])
    if filtros.get("tipo_menu_id") is not None:
        condiciones.append(Solicitud.tipo_menu_id == filtros["tipo_menu_id"])
    if filtros.get("condicion") == "regular":
        condiciones.append(Solicitud.estado.is_(False))
    elif filtros.get("condicion") == "excepcion":
        condiciones.append(Solicitud.estado.is_(True))
    if filtros.get("estado") and filtros["estado"] != "autorizado":
        condiciones.append(Pedido.id == -1)
    if filtros.get("personal_id") is not None:
        condiciones.append(Solicitud.personal_id == filtros["personal_id"])
    if filtros.get("solo_pendientes") is True:
        condiciones.append(Solicitud.entrega_id.is_(None))
    elif filtros.get("solo_pendientes") is False:
        condiciones.append(Solicitud.entrega_id.is_not(None))
    if filtros.get("dni"):
        condiciones.append(
            cast(Personal.dni, String).ilike(f"%{filtros['dni']}%")
        )
    if filtros.get("nombre"):
        termino = f"%{filtros['nombre']}%"
        condiciones.append(
            Personal.nombre.ilike(termino) | Personal.apellido.ilike(termino)
        )
    return condiciones


def consultar_comidas_autorizadas(filtros, pagina=None, por_pagina=None):
    """Lista solicitudes autorizadas y totaliza las entregadas.

    Args:
        filtros (dict): fecha, sector_id, tipo_comida_id, personal_id, dni
            y/o nombre.
        pagina (int | None): Página pedida; None devuelve todas las filas.
        por_pagina (int | None): Tamaño de página.

    Returns:
        tuple[list, Row]: Filas (Solicitud, Pedido, Personal, Sector,
        TipoComida, TipoMenu, fecha de entrega) y totales `autorizadas` y
        `entregadas` sobre todo el filtro.
    """
    condiciones = _condiciones_comidas_autorizadas(filtros)
    totales = db.session.execute(
        select(
            func.count(Solicitud.id).label("autorizadas"),
            func.count(Solicitud.entrega_id).label("entregadas"),
        )
        .select_from(Solicitud)
        .join(Pedido, Pedido.id == Solicitud.pedido_id)
        .join(Personal, Personal.id == Solicitud.personal_id)
        .where(*condiciones)
    ).one()
    consulta = (
        select(
            Solicitud, Pedido, Personal, Sector, TipoComida, TipoMenu,
            Entrega.fecha,
        )
        .join(Pedido, Pedido.id == Solicitud.pedido_id)
        .join(Personal, Personal.id == Solicitud.personal_id)
        .join(Sector, Sector.id == Pedido.sector_id)
        .join(TipoComida, TipoComida.id == Solicitud.tipo_comida_id)
        .join(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
        .outerjoin(Entrega, Entrega.id == Solicitud.entrega_id)
        .where(*condiciones)
        .order_by(
            Pedido.fecha_pedido,
            TipoComida.id,
            Personal.apellido,
            Personal.nombre,
            Solicitud.id,
        )
    )
    if pagina is not None:
        consulta = consulta.offset((pagina - 1) * por_pagina).limit(por_pagina)
    return db.session.execute(consulta).all(), totales


def bloquear_solicitudes_autorizadas(
    personal_ids, tipo_comida_id, fecha, pedido_id=None
):
    """Carga y bloquea las solicitudes autorizadas de esas personas.

    Incluye las ya entregadas para poder distinguir un retiro repetido de
    una falta de autorización. El bloqueo serializa entregas simultáneas.

    Args:
        personal_ids (list[int]): Personas incluidas en el retiro.
        tipo_comida_id (int): Comida que se retira.
        fecha (date): Fecha de los pedidos.

    Returns:
        list[Solicitud]: Solicitudes ordenadas por id.
    """
    condiciones = _condiciones_comidas_autorizadas(
        {"fecha": fecha, "tipo_comida_id": tipo_comida_id}
    )
    if pedido_id is not None:
        condiciones.append(Pedido.id == pedido_id)
    consulta = (
        select(Solicitud)
        .join(Pedido, Pedido.id == Solicitud.pedido_id)
        .where(*condiciones, Solicitud.personal_id.in_(personal_ids))
        .order_by(Solicitud.id)
        .with_for_update(of=Solicitud)
    )
    return list(db.session.scalars(consulta))


def consultar_comidas_kiosco(filtros, pagina=None, por_pagina=None):
    """Lista todas las solicitudes del kiosco filtradas por estado modular.

    Incluye solicitudes pendientes, entregadas y no autorizadas (pedidos
    Confirmado/Rechazado o solicitudes cuya última autorización no es True).

    Args:
        filtros (dict): fecha, sector_id, tipo_comida_id, dni, nombre y
            `estados` (subconjunto de pendiente, entregada, no_autorizada).
        pagina (int | None): Página pedida; None devuelve todas las filas.
        por_pagina (int | None): Tamaño de página.

    Returns:
        tuple[list, Row]: Filas (Solicitud, Pedido, Personal, Sector,
        TipoComida, TipoMenu, fecha de entrega, autorizada) y totales sobre
        el conjunto filtrado.
    """
    ultima_decision = (
        select(Autorizacion.autorizada)
        .where(Autorizacion.solicitud_id == Solicitud.id)
        .order_by(Autorizacion.id.desc())
        .limit(1)
        .correlate(Solicitud)
        .scalar_subquery()
    )
    estado_autorizado = select(Estado.id).where(
        func.lower(Estado.nombre) == "autorizado"
    )
    es_autorizada = and_(
        Pedido.estado_id.in_(estado_autorizado),
        ultima_decision.is_(True),
    )
    es_pendiente = and_(es_autorizada, Solicitud.entrega_id.is_(None))
    es_entregada = and_(es_autorizada, Solicitud.entrega_id.is_not(None))
    es_no_autorizada = or_(
        Pedido.estado_id.notin_(estado_autorizado),
        ultima_decision.is_not(True),
    )

    condiciones = [
        Pedido.fecha_eliminacion.is_(None),
        Solicitud.fecha_eliminacion.is_(None),
    ]
    if filtros.get("fecha") is not None:
        condiciones.append(Pedido.fecha_pedido == filtros["fecha"])
    if filtros.get("sector_id") is not None:
        condiciones.append(Pedido.sector_id == filtros["sector_id"])
    if filtros.get("tipo_comida_id") is not None:
        condiciones.append(Solicitud.tipo_comida_id == filtros["tipo_comida_id"])
    if filtros.get("dni"):
        condiciones.append(
            cast(Personal.dni, String).ilike(f"%{filtros['dni']}%")
        )
    if filtros.get("nombre"):
        termino = f"%{filtros['nombre']}%"
        condiciones.append(
            Personal.nombre.ilike(termino) | Personal.apellido.ilike(termino)
        )

    mapa_estados = {
        "pendiente": es_pendiente,
        "entregada": es_entregada,
        "no_autorizada": es_no_autorizada,
    }
    estados = filtros.get("estados") or list(mapa_estados)
    condiciones.append(or_(*(mapa_estados[e] for e in estados)))

    totales = db.session.execute(
        select(
            func.count(Solicitud.id).label("total"),
            func.coalesce(
                func.sum(case((es_autorizada, 1), else_=0)), 0
            ).label("autorizadas"),
            func.coalesce(
                func.sum(case((es_entregada, 1), else_=0)), 0
            ).label("entregadas"),
            func.coalesce(
                func.sum(case((es_pendiente, 1), else_=0)), 0
            ).label("pendientes"),
            func.coalesce(
                func.sum(case((es_no_autorizada, 1), else_=0)), 0
            ).label("no_autorizadas"),
        )
        .select_from(Solicitud)
        .join(Pedido, Pedido.id == Solicitud.pedido_id)
        .join(Personal, Personal.id == Solicitud.personal_id)
        .where(*condiciones)
    ).one()

    consulta = (
        select(
            Solicitud, Pedido, Personal, Sector, TipoComida, TipoMenu,
            Entrega.fecha, es_autorizada.label("autorizada"),
        )
        .join(Pedido, Pedido.id == Solicitud.pedido_id)
        .join(Personal, Personal.id == Solicitud.personal_id)
        .join(Sector, Sector.id == Pedido.sector_id)
        .join(TipoComida, TipoComida.id == Solicitud.tipo_comida_id)
        .join(TipoMenu, TipoMenu.id == Solicitud.tipo_menu_id)
        .outerjoin(Entrega, Entrega.id == Solicitud.entrega_id)
        .where(*condiciones)
        .order_by(
            Pedido.fecha_pedido,
            TipoComida.id,
            Personal.apellido,
            Personal.nombre,
            Solicitud.id,
        )
    )
    if pagina is not None:
        consulta = consulta.offset((pagina - 1) * por_pagina).limit(por_pagina)
    return db.session.execute(consulta).all(), totales
