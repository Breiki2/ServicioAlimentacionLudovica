"""Carga datos de demostración para desarrollo local según el dominio del Hospital Sor María Ludovica."""

from datetime import datetime

from sqlalchemy import select
from core.auth.services import hash_password

from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import BaseModel, db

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
    """Crea el esquema faltante y carga el conjunto de datos de demostración
    alineado con los roles, sectores y circuito del Servicio de Alimentación del Hospital.

    Devuelve la cantidad de registros nuevos. No elimina ni modifica registros
    existentes y puede ejecutarse más de una vez.
    """
    # Registrar todos los modelos antes de crear el esquema.
    import core.models  # noqa: F401

    BaseModel.metadata.create_all(db.engine)
    session = db.session
    created = 0

    def ensure(model, lookup, **values):
        nonlocal created
        instance, was_created = _get_or_create(session, model, lookup, **values)
        created += int(was_created)
        return instance

    try:
        from core.models import (
            Autorizacion,
            Cupo,
            Entrega,
            Estado,
            Operacion,
            Pedido,
            Permiso,
            Personal,
            Rol,
            Sector,
            Solicitud,
            TipoComida,
            TipoMenu,
            TipoOperacion,
            TipoPersonal,
            User,
            Configuracion,
        )
        from core.models.jefe_sector import jefes_sector

        # ---------------------------------------------------------
        # 1. ROLES DEL SISTEMA (4 roles del dominio)
        # ---------------------------------------------------------
        rol_admin = ensure(Rol, {"nombre": ROL_ADMINISTRADOR})
        rol_jefe_servicio = ensure(Rol, {"nombre": ROL_JEFE_SERVICIO})
        rol_servicio_alimentacion = ensure(Rol, {"nombre": ROL_SERVICIO_ALIMENTACION})
        rol_sector_comedor = ensure(Rol, {"nombre": ROL_SECTOR_COMEDOR})

        # ---------------------------------------------------------
        # 2. PERMISOS POR MÓDULO (Patrón modulo_accion)
        # ---------------------------------------------------------
        permisos_catalogo = (
            # Usuarios
            "user_index", "user_new", "user_update", "user_destroy", "user_show",
            # Sectores
            "sector_index", "sector_new", "sector_update", "sector_destroy", "sector_show",
            # Personal
            "personal_index", "personal_new", "personal_update", "personal_destroy", "personal_show",
            # Pedidos / Solicitudes
            "pedido_index", "pedido_new", "pedido_update", "pedido_destroy", "pedido_show",
            # Autorizaciones (Servicio de Alimentación)
            "autorizacion_index", "autorizacion_update",
            # Entregas (Sector Comedor)
            "entrega_index", "entrega_new",
            # Configuración / Ajustes
            "config_index", "config_update",
        )
        for descripcion in permisos_catalogo:
            ensure(Permiso, {"descripcion": descripcion})

        # ---------------------------------------------------------
        # 3. CATÁLOGOS PREDEFINIDOS
        # ---------------------------------------------------------
        # Tipos de comida: Desayuno, Almuerzo, Merienda, Cena
        tipo_desayuno = ensure(TipoComida, {"nombre": "Desayuno"})
        tipo_almuerzo = ensure(TipoComida, {"nombre": "Almuerzo"})
        tipo_merienda = ensure(TipoComida, {"nombre": "Merienda"})
        tipo_cena = ensure(TipoComida, {"nombre": "Cena"})

        # Tipos de menú: General, Vegetariano, Celíaco
        menu_general = ensure(TipoMenu, {"nombre": "General"})
        menu_vegetariano = ensure(TipoMenu, {"nombre": "Vegetariano"})
        menu_celiaco = ensure(TipoMenu, {"nombre": "Celíaco"})

        # Tipos de personal: Personal Fijo, Residente
        tipo_fijo = ensure(TipoPersonal, {"nombre": "Personal Fijo"})
        tipo_residente = ensure(TipoPersonal, {"nombre": "Residente"})

        # Estados de pedido: Confirmado, Autorizado y Rechazado
        estado_confirmado = ensure(Estado, {"nombre": "Confirmado"})
        estado_autorizado = ensure(Estado, {"nombre": "Autorizado"})
        estado_rechazado = ensure(Estado, {"nombre": "Rechazado"})

        # Tipos de operación para auditoría
        tipo_op_creacion = ensure(TipoOperacion, {"nombre": "Creación"})
        tipo_op_edicion = ensure(TipoOperacion, {"nombre": "Edición"})
        tipo_op_eliminacion = ensure(TipoOperacion, {"nombre": "Eliminación"})
        tipo_op_autorizacion = ensure(TipoOperacion, {"nombre": "Autorización"})
        tipo_op_entrega = ensure(TipoOperacion, {"nombre": "Entrega"})

        # ---------------------------------------------------------
        # 4. SECTORES REALES DEL HOSPITAL "SOR MARÍA LUDOVICA"
        # ---------------------------------------------------------
        sector_quirofano = ensure(
            Sector,
            {"nombre": "Quirófano", "fecha_eliminacion": None},
            descripcion="Área quirúrgica central del hospital.",
            activo=True,
        )
        sector_internos = ensure(
            Sector,
            {"nombre": "Médicos Internos", "fecha_eliminacion": None},
            descripcion="Cuerpo de médicos de guardia e internación clínica.",
            activo=True,
        )
        sector_pediatria = ensure(
            Sector,
            {"nombre": "Pediatría", "fecha_eliminacion": None},
            descripcion="Sector de atención e internación pediátrica general.",
            activo=True,
        )
        sector_neurocirugia = ensure(
            Sector,
            {"nombre": "Neurocirugía", "fecha_eliminacion": None},
            descripcion="Servicio especializado de neurocirugía infantil.",
            activo=True,
        )
        sector_laboratorio = ensure(
            Sector,
            {"nombre": "Laboratorio de Guardia", "fecha_eliminacion": None},
            descripcion="Análisis clínicos y laboratorio de emergencias.",
            activo=True,
        )
        sector_intendencia = ensure(
            Sector,
            {"nombre": "Intendencia", "fecha_eliminacion": None},
            descripcion="Mantenimiento general, maestranza e intendencia hospitalaria.",
            activo=True,
        )
        sector_alimentacion = ensure(
            Sector,
            {"nombre": "Alimentación", "fecha_eliminacion": None},
            descripcion="Servicio de Alimentación y Dietética central.",
            activo=True,
        )
        sector_inactivo = ensure(
            Sector,
            {"nombre": "Sector en Refacción", "fecha_eliminacion": None},
            descripcion="Sector cerrado temporalmente para pruebas de validación.",
            activo=False,
        )

        sectores_activos = session.scalars(
            select(Sector).where(
                Sector.activo.is_(True),
                Sector.fecha_eliminacion.is_(None),
            )
        ).all()
        tipos_comida = session.scalars(select(TipoComida)).all()
        for sector in sectores_activos:
            for tipo_comida in tipos_comida:
                ensure(
                    Cupo,
                    {
                        "sector_id": sector.id,
                        "tipo_comida_id": tipo_comida.id,
                    },
                    cantidad=CANTIDAD_CUPO_SEED,
                )

        # ---------------------------------------------------------
        # 5. USUARIOS REPRESENTATIVOS DE CADA ROL
        # ---------------------------------------------------------
        # Administrador general
        usuario_admin = ensure(
            User,
            {"email": "demo@example.com", "fecha_eliminacion": None},
            dni=40000000,
            password_hash=hash_password("demo1234"),
            nombre="Administrador",
            apellido="General",
            rol=rol_admin,
        )
        ensure(
            User,
            {"email": "admin@hospital.gob.ar", "fecha_eliminacion": None},
            dni=40000001,
            password_hash=hash_password("admin1234"),
            nombre="Martín",
            apellido="Gómez",
            rol=rol_admin,
        )

        # Jefes de Servicio (responsables de sectores)
        jefe_quirofano = ensure(
            User,
            {"email": "jefe.quirofano@hospital.gob.ar", "fecha_eliminacion": None},
            dni=40000002,
            password_hash=hash_password("demo1234"),
            nombre="Laura",
            apellido="Ferrer",
            rol=rol_jefe_servicio,
        )
        jefe_internos = ensure(
            User,
            {"email": "jefe.internos@hospital.gob.ar", "fecha_eliminacion": None},
            dni=40000003,
            password_hash=hash_password("demo1234"),
            nombre="Carlos",
            apellido="Bilardo",
            rol=rol_jefe_servicio,
        )
        jefe_pediatria = ensure(
            User,
            {"email": "jefe.pediatria@hospital.gob.ar", "fecha_eliminacion": None},
            dni=40000004,
            password_hash=hash_password("demo1234"),
            nombre="Lucía",
            apellido="Méndez",
            rol=rol_jefe_servicio,
        )
        jefe_bloqueado = ensure(
            User,
            {"email": "jefe.bloqueado@hospital.gob.ar", "fecha_eliminacion": None},
            dni=40000005,
            password_hash=hash_password("demo1234"),
            activo=False,
            nombre="Esteban",
            apellido="Paredes",
            rol=rol_jefe_servicio,
        )

        # Personal del Servicio de Alimentación (autoriza pedidos)
        usuario_alimentacion = ensure(
            User,
            {"email": "alimentacion@hospital.gob.ar", "fecha_eliminacion": None},
            dni=40000010,
            password_hash=hash_password("demo1234"),
            nombre="Patricia",
            apellido="Dietista",
            rol=rol_servicio_alimentacion,
        )

        # Personal del Sector Comedor (registra entregas)
        usuario_comedor = ensure(
            User,
            {"email": "comedor@hospital.gob.ar", "fecha_eliminacion": None},
            dni=40000020,
            password_hash=hash_password("demo1234"),
            nombre="Roberto",
            apellido="Operador",
            rol=rol_sector_comedor,
        )

        # ---------------------------------------------------------
        # 6. ASOCIACIÓN JEFE DE SERVICIO ↔ SECTOR (jefes_sector)
        # ---------------------------------------------------------
        def vincular_jefe_sector(jefe, sector_destino):
            existe_vinculo = session.scalar(
                select(jefes_sector.c.usuario_id).where(
                    jefes_sector.c.usuario_id == jefe.id,
                    jefes_sector.c.sector_id == sector_destino.id,
                )
            )
            if not existe_vinculo:
                session.execute(
                    jefes_sector.insert().values(usuario_id=jefe.id, sector_id=sector_destino.id)
                )

        vincular_jefe_sector(jefe_quirofano, sector_quirofano)
        vincular_jefe_sector(jefe_internos, sector_internos)
        vincular_jefe_sector(jefe_pediatria, sector_pediatria)

        # ---------------------------------------------------------
        # 7. PERSONAL DEL HOSPITAL (Personal Fijo y Residentes)
        # ---------------------------------------------------------
        # Quirófano
        personal_quirofano_1 = ensure(
            Personal,
            {"nombre": "Mariana", "apellido": "López", "sector_id": sector_quirofano.id, "fecha_eliminacion": None},
            dni=30000001,
            estado=True,
            tipo_personal=tipo_fijo,
            tipo_menu=menu_general,
            sector=sector_quirofano,
        )
        personal_quirofano_2 = ensure(
            Personal,
            {"nombre": "Andrés", "apellido": "Ríos", "sector_id": sector_quirofano.id, "fecha_eliminacion": None},
            dni=30000002,
            estado=True,
            tipo_personal=tipo_residente,
            tipo_menu=menu_vegetariano,
            sector=sector_quirofano,
        )

        # Médicos Internos
        personal_internos_1 = ensure(
            Personal,
            {"nombre": "Facundo", "apellido": "Quiroga", "sector_id": sector_internos.id, "fecha_eliminacion": None},
            dni=30000003,
            estado=True,
            tipo_personal=tipo_fijo,
            tipo_menu=menu_celiaco,
            sector=sector_internos,
        )
        personal_internos_2 = ensure(
            Personal,
            {"nombre": "Sofía", "apellido": "Albarracín", "sector_id": sector_internos.id, "fecha_eliminacion": None},
            dni=30000004,
            estado=True,
            tipo_personal=tipo_residente,
            tipo_menu=menu_general,
            sector=sector_internos,
        )

        # Pediatría
        personal_pediatria_1 = ensure(
            Personal,
            {"nombre": "Joaquín", "apellido": "Morales", "sector_id": sector_pediatria.id, "fecha_eliminacion": None},
            dni=30000005,
            estado=True,
            tipo_personal=tipo_fijo,
            tipo_menu=menu_general,
            sector=sector_pediatria,
        )
        personal_pediatria_2 = ensure(
            Personal,
            {"nombre": "Clara", "apellido": "Vidal", "sector_id": sector_pediatria.id, "fecha_eliminacion": None},
            dni=30000006,
            estado=True,
            tipo_personal=tipo_residente,
            tipo_menu=menu_vegetariano,
            sector=sector_pediatria,
        )

        # ---------------------------------------------------------
        # 8. CIRCUITO DE COMIDAS: PEDIDOS, SOLICITUDES, AUTORIZACIÓN, ENTREGA
        # ---------------------------------------------------------
        fecha_ayer = datetime(2026, 10, 6, 12, 0)
        fecha_hoy = datetime(2026, 10, 7, 12, 0)

        # CASO 1: Pedido HISTÓRICO y COMPLETADO (Autorizado + Entregado)
        # Quirófano pide Almuerzo para ayer
        pedido_completado = ensure(
            Pedido,
            {
                "fecha_pedido": fecha_ayer,
                "sector_id": sector_quirofano.id,
                "usuario_id": jefe_quirofano.id,
                "tipo_comida_id": tipo_almuerzo.id,
                "estado_id": estado_autorizado.id,
            },
            Sector=sector_quirofano,
            Usuario=jefe_quirofano,
            tipo_comida=tipo_almuerzo,
            Estado=estado_autorizado,
        )

        # Entrega registrada por el operador del comedor a Mariana López
        entrega_ayer = ensure(
            Entrega,
            {
                "fecha": fecha_ayer,
                "personal_id": personal_quirofano_2.id,
                "usuario_id": usuario_comedor.id,
            },
            personal=personal_quirofano_2,
            usuario=usuario_comedor,
        )

        # Solicitud de la comida asociada
        solicitud_ayer = ensure(
            Solicitud,
            {
                "pedido_id": pedido_completado.id,
                "personal_id": personal_quirofano_1.id,
                "entrega_id": entrega_ayer.id,
                "tipo_menu_id": menu_general.id,
            },
            pedido=pedido_completado,
            personal=personal_quirofano_1,
            entrega=entrega_ayer,
            tipo_menu=menu_general,
        )

        # Autorización por parte de Servicio de Alimentación
        ensure(
            Autorizacion,
            {"solicitud_id": solicitud_ayer.id},
            autorizada=True,
            fecha_autorizacion=fecha_ayer,
            user=usuario_alimentacion,
        )

        # CASO 1B: Pedido de hoy completamente autorizado y entregado.
        fecha_hoy = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
        pedido_desayuno_hoy = ensure(
            Pedido,
            {
                "fecha_pedido": fecha_hoy,
                "sector_id": sector_quirofano.id,
                "usuario_id": jefe_quirofano.id,
                "tipo_comida_id": tipo_desayuno.id,
                "estado_id": estado_autorizado.id,
            },
            Sector=sector_quirofano,
            Usuario=jefe_quirofano,
            tipo_comida=tipo_desayuno,
            Estado=estado_autorizado,
        )

        for personal, responsable in (
            (personal_quirofano_1, personal_quirofano_2),
            (personal_quirofano_2, personal_quirofano_1),
        ):
            entrega_hoy = ensure(
                Entrega,
                {
                    "fecha": fecha_hoy,
                    "personal_id": responsable.id,
                    "usuario_id": usuario_comedor.id,
                },
                personal=responsable,
                usuario=usuario_comedor,
            )
            solicitud_hoy = ensure(
                Solicitud,
                {
                    "pedido_id": pedido_desayuno_hoy.id,
                    "personal_id": personal.id,
                    "entrega_id": entrega_hoy.id,
                    "tipo_menu_id": personal.tipo_menu_id,
                },
                pedido=pedido_desayuno_hoy,
                personal=personal,
                entrega=entrega_hoy,
                tipo_menu=personal.tipo_menu,
                estado=False,
            )
            ensure(
                Autorizacion,
                {"solicitud_id": solicitud_hoy.id},
                autorizada=True,
                fecha_autorizacion=fecha_hoy,
                user=usuario_alimentacion,
            )

        # CASO 2: Pedido CONFIRMADO (Médicos Internos para hoy, sin entrega aún)
        # Sirve para probar que jefe_internos no pueda eliminarse con pedidos confirmados.
        pedido_confirmado = ensure(
            Pedido,
            {
                "fecha_pedido": fecha_hoy,
                "sector_id": sector_internos.id,
                "usuario_id": jefe_internos.id,
                "tipo_comida_id": tipo_almuerzo.id,
                "estado_id": estado_confirmado.id,
            },
            Sector=sector_internos,
            Usuario=jefe_internos,
            tipo_comida=tipo_almuerzo,
            Estado=estado_confirmado,
        )

        # CASO 3: Pedido RECHAZADO (Pediatría, cena)
        pedido_rechazado = ensure(
            Pedido,
            {
                "fecha_pedido": fecha_ayer,
                "sector_id": sector_pediatria.id,
                "usuario_id": jefe_pediatria.id,
                "tipo_comida_id": tipo_cena.id,
                "estado_id": estado_rechazado.id,
            },
            Sector=sector_pediatria,
            Usuario=jefe_pediatria,
            tipo_comida=tipo_cena,
            Estado=estado_rechazado,
        )

        # ---------------------------------------------------------
        # 9. HISTORIAL DE OPERACIONES (Auditoría)
        # ---------------------------------------------------------
        ensure(
            Operacion,
            {"user_id": usuario_admin.id, "tipo_operacion_id": tipo_op_creacion.id},
            user=usuario_admin,
            tipo_operacion=tipo_op_creacion,
        )
        ensure(
            Operacion,
            {"user_id": jefe_quirofano.id, "tipo_operacion_id": tipo_op_edicion.id},
            user=jefe_quirofano,
            tipo_operacion=tipo_op_edicion,
        )
        ensure(
            Operacion,
            {"user_id": usuario_alimentacion.id, "tipo_operacion_id": tipo_op_autorizacion.id},
            user=usuario_alimentacion,
            tipo_operacion=tipo_op_autorizacion,
        )
        ensure(
            Operacion,
            {"user_id": usuario_comedor.id, "tipo_operacion_id": tipo_op_entrega.id},
            user=usuario_comedor,
            tipo_operacion=tipo_op_entrega,
        )

        # ---------------------------------------------------------
        # 10. PAGINACIÓN
        # ---------------------------------------------------------

        ensure(
            Configuracion,
            {"id": 1},
            elementos_por_pagina=10,
            modo_mantenimiento=False,
            mensaje_mantenimiento="",
        )

        session.commit()
        return created
    except Exception:
        session.rollback()
        raise
