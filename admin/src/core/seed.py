"""Datos ficticios para recorrer la administración y el circuito de comidas."""

from datetime import datetime, time, timedelta

from sqlalchemy import func, select

from core.auth.services import hash_password
from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import BaseModel, db
from core.models import (
    Autorizacion, Configuracion, Cupo, Entrega, Estado, Pedido, Permiso,
    Personal, ProgramacionPedido, Rol, Sector, Solicitud, TipoComida,
    TipoMenu, TipoOperacion, TipoPersonal, User,
)
from core.models.jefe_sector import jefes_sector
from core.pedidos.services import generar_fechas

CANTIDAD_CUPO_SEED = 25


def _get_or_create(session, model, lookup, **values):
    """Obtiene un registro por sus campos estables o lo crea si falta."""
    instance = session.scalar(select(model).filter_by(**lookup))
    if instance is not None:
        return instance, False
    instance = model(**lookup, **values)
    session.add(instance)
    session.flush()
    return instance, True


def seed_database() -> int:
    """Agrega escenarios de demostración en una transacción y cuenta las altas.

    Conserva registros existentes, incluso bloqueados o eliminados. Si ya hay
    un pedido de un sector/día, no modifica su circuito. Las fechas son
    relativas al día de ejecución; repetir otro día agrega los casos faltantes.
    """
    BaseModel.metadata.create_all(db.engine)
    session = db.session
    created = 0
    ahora = datetime.now()
    hoy = ahora.date()

    def ensure(model, lookup, **values):
        """Cuenta solamente los registros efectivamente agregados."""
        nonlocal created
        instance, was_created = _get_or_create(session, model, lookup, **values)
        created += int(was_created)
        return instance

    try:
        pedidos_previos = set(session.execute(select(
            Pedido.sector_id, Pedido.fecha_pedido,
        )).all())
        roles = {
            nombre: ensure(Rol, {"nombre": nombre})
            for nombre in (
                ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO,
                ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR,
            )
        }
        # El catálogo no sustituye la verificación de permisos por acción.
        for modulo in ("user", "sector", "personal", "pedido"):
            for accion in ("index", "new", "update", "destroy", "show"):
                ensure(Permiso, {"descripcion": f"{modulo}_{accion}"})
        for descripcion in (
            "autorizacion_index", "autorizacion_update", "entrega_index",
            "entrega_new", "config_index", "config_update",
        ):
            ensure(Permiso, {"descripcion": descripcion})
        comidas = {
            n: ensure(TipoComida, {"nombre": n})
            for n in ("Desayuno", "Almuerzo", "Merienda", "Cena")
        }
        menus = {
            n: ensure(TipoMenu, {"nombre": n})
            for n in ("General", "Vegetariano", "Celíaco")
        }
        tipos = {
            n: ensure(TipoPersonal, {"nombre": n})
            for n in ("Personal Fijo", "Residente")
        }
        estados = {
            n: ensure(Estado, {"nombre": n})
            for n in ("Confirmado", "Autorizado", "Rechazado")
        }
        for nombre in ("Creación", "Edición", "Eliminación", "Autorización", "Entrega"):
            ensure(TipoOperacion, {"nombre": nombre})

        sectores = {
            nombre: ensure(
                Sector, {"nombre": nombre}, descripcion=descripcion,
                activo=nombre != "Sector en Refacción",
            )
            for nombre, descripcion in (
                ("Quirófano", "Área quirúrgica central."),
                ("Médicos Internos", "Internación clínica."),
                ("Pediatría", "Atención pediátrica general."),
                ("Neurocirugía", "Neurocirugía infantil."),
                ("Laboratorio de Guardia", "Análisis de emergencias."),
                ("Intendencia", "Maestranza e intendencia."),
                ("Alimentación", "Alimentación y dietética."),
                ("Hemoterapia", "Medicina transfusional."),
                ("Rayos", "Diagnóstico por imágenes."),
                ("Esterilización", "Preparación de materiales."),
                ("Mantenimiento", "Mantenimiento hospitalario."),
                ("Sector en Refacción", "Inactivo, sin asociaciones iniciales."),
            )
        }
        for sector in session.scalars(select(Sector).where(
            Sector.activo.is_(True), Sector.fecha_eliminacion.is_(None),
        )).all():
            for comida in session.scalars(select(TipoComida)).all():
                ensure(
                    Cupo, {"sector_id": sector.id, "tipo_comida_id": comida.id},
                    cantidad=CANTIDAD_CUPO_SEED,
                )

        usuarios = {}
        cuentas = (
            ("demo@example.com", 40000000, "Administrador", "General",
             ROL_ADMINISTRADOR, None),
            ("admin@hospital.gob.ar", 40000001, "Martín", "Gómez",
             ROL_ADMINISTRADOR, None),
            ("jefe.quirofano@hospital.gob.ar", 40000002, "Laura", "Ferrer",
             ROL_JEFE_SERVICIO, "Quirófano"),
            ("jefe.internos@hospital.gob.ar", 40000003, "Carlos", "Bilardo",
             ROL_JEFE_SERVICIO, "Médicos Internos"),
            ("jefe.pediatria@hospital.gob.ar", 40000004, "Lucía", "Méndez",
             ROL_JEFE_SERVICIO, "Pediatría"),
            ("jefe.bloqueado@hospital.gob.ar", 40000005, "Esteban", "Paredes",
             ROL_JEFE_SERVICIO, "Quirófano"),
            ("jefe.quirofano.turno@hospital.gob.ar", 40000006, "Ana", "Torres",
             ROL_JEFE_SERVICIO, "Quirófano"),
            ("jefe.laboratorio@hospital.gob.ar", 40000007, "Diego", "Suárez",
             ROL_JEFE_SERVICIO, "Laboratorio de Guardia"),
            ("alimentacion@hospital.gob.ar", 40000010, "Patricia", "Dietista",
             ROL_SERVICIO_ALIMENTACION, None),
            ("alimentacion.turno@hospital.gob.ar", 40000011, "Paula", "Vega",
             ROL_SERVICIO_ALIMENTACION, None),
            ("comedor@hospital.gob.ar", 40000020, "Roberto", "Operador",
             ROL_SECTOR_COMEDOR, None),
            ("comedor.turno@hospital.gob.ar", 40000021, "Gabriela", "Ramos",
             ROL_SECTOR_COMEDOR, None),
        )
        for email, dni, nombre, apellido, rol, sector_nombre in cuentas:
            usuario = session.scalar(select(User).where(
                func.lower(User.email) == email,
            ))
            if usuario is None:
                usuario = ensure(
                    User, {"email": email}, dni=dni, nombre=nombre,
                    apellido=apellido, rol=roles[rol],
                    password_hash=hash_password(
                        "admin1234" if email == "admin@hospital.gob.ar" else "demo1234"
                    ),
                    activo=email != "jefe.bloqueado@hospital.gob.ar",
                )
            usuarios[email] = usuario
            sector = sectores.get(sector_nombre)
            asociado = session.scalar(select(jefes_sector.c.sector_id).where(
                jefes_sector.c.usuario_id == usuario.id,
            ))
            if (
                sector is not None and asociado is None
                and usuario.rol.nombre == ROL_JEFE_SERVICIO
                and usuario.fecha_eliminacion is None
                and sector.activo and sector.fecha_eliminacion is None
            ):
                session.execute(jefes_sector.insert().values(
                    usuario_id=usuario.id, sector_id=sector.id,
                ))
                created += 1

        personas = {}

        def persona(dni, nombre, apellido, tipo, menu, sector=None, activo=True):
            """Conserva la identidad por DNI y no resucita bajas existentes."""
            personas[dni] = ensure(
                Personal, {"dni": dni}, nombre=nombre, apellido=apellido,
                tipo_personal=tipos[tipo], tipo_menu=menus[menu],
                sector=sectores.get(sector), estado=activo,
            )
            return personas[dni]

        for datos in (
            (30000001, "Mariana", "López", "Personal Fijo", "General", "Quirófano"),
            (30000002, "Andrés", "Ríos", "Residente", "Vegetariano"),
            (30000003, "Facundo", "Quiroga", "Personal Fijo", "Celíaco",
             "Médicos Internos"),
            (30000004, "Sofía", "Albarracín", "Residente", "General"),
            (30000005, "Joaquín", "Morales", "Personal Fijo", "General", "Pediatría"),
            (30000006, "Clara", "Vidal", "Residente", "Vegetariano"),
        ):
            persona(*datos)
        nombres = ("Valentina", "Mateo", "Camila", "Nicolás", "Julieta", "Tomás")
        apellidos = ("Acosta", "Benítez", "Castro", "Díaz", "Escobar")
        equipo = []
        for indice in range(30):
            equipo.append(persona(
                30000100 + indice, nombres[indice % 6], apellidos[indice // 6],
                "Personal Fijo", tuple(menus)[indice % 3], "Quirófano",
                activo=sectores["Quirófano"].activo,
            ))
        for indice, sector_nombre in enumerate(sectores):
            if sector_nombre in ("Quirófano", "Sector en Refacción"):
                continue
            for turno in range(2):
                persona(
                    30000200 + indice * 2 + turno,
                    ("Elena", "Pablo")[turno], f"{apellidos[indice % 5]} {indice}",
                    "Personal Fijo", tuple(menus)[(indice + turno) % 3],
                    sector_nombre, activo=sectores[sector_nombre].activo,
                )
        historica = persona(
            30000900, "Inés", "Histórica", "Personal Fijo", "Celíaco",
            "Pediatría", activo=False,
        )
        persona(30000901, "Bruno", "Sin pedidos", "Residente", "General", activo=False)
        persona(30000902, "Eva", "Disponible", "Residente", "General")

        def caso(sector_nombre, comida_nombre, dias, participantes, autorizadas=None,
                 retiros=(), periodicidad="diaria"):
            """Crea un circuito completo solo para fechas sin pedido previo."""
            nonlocal created
            sector = sectores[sector_nombre]
            jefe_email = {
                "Quirófano": "jefe.quirofano@hospital.gob.ar",
                "Médicos Internos": "jefe.internos@hospital.gob.ar",
                "Pediatría": "jefe.pediatria@hospital.gob.ar",
            }[sector_nombre]
            jefe = usuarios[jefe_email]
            alimentacion = usuarios["alimentacion@hospital.gob.ar"]
            comedor = usuarios["comedor@hospital.gob.ar"]
            jefe_sector = session.scalar(select(jefes_sector.c.sector_id).where(
                jefes_sector.c.usuario_id == jefe.id,
            ))
            if (
                not sector.activo or sector.fecha_eliminacion is not None
                or not jefe.activo or jefe.fecha_eliminacion is not None
                or jefe.rol.nombre != ROL_JEFE_SERVICIO or jefe_sector != sector.id
            ):
                return
            if autorizadas is not None and (
                not alimentacion.activo or alimentacion.fecha_eliminacion is not None
                or alimentacion.rol.nombre != ROL_SERVICIO_ALIMENTACION
            ):
                return
            if retiros and (
                not comedor.activo or comedor.fecha_eliminacion is not None
                or comedor.rol.nombre != ROL_SECTOR_COMEDOR
                or any(
                    not responsable.estado
                    or responsable.fecha_eliminacion is not None
                    for responsable, _ in retiros
                )
            ):
                return
            comida = comidas[comida_nombre]
            cupo = session.scalar(select(Cupo).filter_by(
                sector_id=sector.id, tipo_comida_id=comida.id,
            ))
            programacion = None
            for dia in dias:
                if (sector.id, dia) in pedidos_previos:
                    continue
                existente = session.scalar(select(Pedido).where(
                    Pedido.sector_id == sector.id,
                    Pedido.fecha_pedido == dia,
                    Pedido.fecha_eliminacion.is_(None),
                ))
                if any(
                    p.fecha_eliminacion is not None
                    or (dia >= hoy and (not p.estado or not menu.activo))
                    or (p.tipo_personal.nombre == "Residente"
                        and p.sector_id is not None)
                    or (p.tipo_personal.nombre == "Personal Fijo"
                        and p.sector_id != sector.id)
                    for p, menu in participantes
                ):
                    continue
                if programacion is None:
                    programacion = ensure(
                        ProgramacionPedido, {
                            "sector_id": sector.id, "usuario_id": jefe.id,
                            "periodicidad": periodicidad,
                            "fecha_inicio": dias[0], "fecha_fin": dias[-1],
                        }, fecha_creacion=min(ahora, datetime.combine(dias[0], time())),
                    )
                estado = "Confirmado" if autorizadas is None else (
                    "Autorizado" if autorizadas else "Rechazado"
                )
                pedido = existente or ensure(
                    Pedido, {"sector_id": sector.id, "fecha_pedido": dia},
                    usuario_id=jefe.id, estado_id=estados[estado].id,
                    motivo_rechazo=(
                        "Pedido de demostración rechazado por planificación."
                        if estado == "Rechazado" else None
                    ),
                    programacion_id=programacion.id,
                    fecha_creacion=min(ahora, datetime.combine(dia, time())),
                )
                solicitudes = []
                instante = min(ahora, datetime.combine(dia, time(12)))
                for indice, (p, menu) in enumerate(participantes):
                    solicitud = ensure(
                        Solicitud, {"pedido_id": pedido.id, "personal_id": p.id,
                                    "tipo_comida_id": comida.id},
                        tipo_menu_id=menu.id, estado=indice >= cupo.cantidad,
                    )
                    solicitudes.append(solicitud)
                    if autorizadas is not None:
                        ensure(
                            Autorizacion, {"solicitud_id": solicitud.id},
                            autorizada=indice < autorizadas,
                            fecha_autorizacion=instante, user_id=alimentacion.id,
                        )
                for responsable, indices in retiros:
                    entrega = Entrega(
                        fecha=instante, personal_id=responsable.id,
                        responsable_dni=str(responsable.dni),
                        responsable_nombre=responsable.nombre,
                        responsable_apellido=responsable.apellido,
                        usuario_id=comedor.id,
                    )
                    session.add(entrega)
                    session.flush()
                    created += 1
                    for indice in indices:
                        solicitudes[indice].entrega_id = entrega.id

        def incluidos(*dnis):
            """Toma el menú actual al generar una solicitud nueva."""
            return [(personas[dni], personas[dni].tipo_menu) for dni in dnis]

        caso("Quirófano", "Desayuno", [hoy], incluidos(30000001, 30000002), 2,
             ((personas[30000001], (0,)), (personas[30000002], (1,))))
        caso("Quirófano", "Almuerzo", [hoy],
             [(p, p.tipo_menu) for p in equipo[:28]], 26,
             ((equipo[0], (0,)), (equipo[29], (1, 2, 3))))
        caso("Quirófano", "Merienda", [hoy], incluidos(30000001, 30000002, 30000004), 2)
        caso("Quirófano", "Cena", [hoy], incluidos(30000001, 30000002), 2)
        caso("Médicos Internos", "Almuerzo", [hoy],
             incluidos(30000003, 30000004, 30000006))
        caso("Pediatría", "Cena", [hoy], incluidos(30000005, 30000006), 0)
        caso("Quirófano", "Almuerzo", [hoy + timedelta(days=1)],
             incluidos(30000001, 30000002))
        dias = generar_fechas(
            "semanal", hoy + timedelta(days=2), hoy + timedelta(days=16),
        )
        caso("Quirófano", "Cena", dias, incluidos(30000001, 30000002, 30000004),
             periodicidad="semanal")
        dias = generar_fechas(
            "diaria", hoy - timedelta(days=8), hoy - timedelta(days=6),
        )
        caso("Quirófano", "Almuerzo", dias, incluidos(30000001, 30000002), 1,
             ((personas[30000001], (0,)),))
        mes_anterior = hoy.replace(day=1) - timedelta(days=1)
        primer_mes = mes_anterior.replace(day=1)
        for _ in range(2):
            primer_mes = (primer_mes - timedelta(days=1)).replace(day=1)
        dias = generar_fechas("mensual", primer_mes, mes_anterior.replace(day=1))
        caso("Pediatría", "Desayuno", dias, incluidos(30000005, 30000006), 2,
             ((personas[30000005], (0, 1)),), periodicidad="mensual")
        caso("Pediatría", "Cena", [hoy - timedelta(days=40)],
             [(historica, menus["General"])], 1)

        ensure(
            Configuracion, {"id": 1}, elementos_por_pagina=10,
            modo_mantenimiento=False, mensaje_mantenimiento="",
            hora_corte_pedidos=time(18, 0),
            hora_inicio_desayuno=time(7, 0), hora_fin_desayuno=time(9, 0),
            hora_inicio_almuerzo=time(12, 0), hora_fin_almuerzo=time(14, 0),
            hora_inicio_merienda=time(16, 0), hora_fin_merienda=time(18, 0),
            hora_inicio_cena=time(20, 0), hora_fin_cena=time(22, 0),
        )
        session.commit()
        return created
    except Exception:
        session.rollback()
        raise
