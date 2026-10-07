"""Carga datos de demostración para desarrollo local."""

from datetime import datetime

from sqlalchemy import select
from werkzeug.security import generate_password_hash

from core.database import BaseModel, db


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
    """Crea el esquema faltante y carga el conjunto de datos de demostración.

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
        )

        rol_admin = ensure(Rol, {"nombre": "Administrador"})
        rol_jefe_servicio = ensure(Rol, {"nombre": "Jefe de Servicio"})
        rol_servicio_alimentacion = ensure(Rol, {"nombre": "Servicio de Alimentación"})
        rol_sector_comedor = ensure(Rol, {"nombre": "Sector Comedor"})

        for descripcion in (
            "Gestionar pedidos",
            "Gestionar personal",
            "Gestionar sectores",
            "Gestionar usuarios",
            "Autorizar solicitudes",
        ):
            ensure(Permiso, {"descripcion": descripcion})

        tipo_desayuno = ensure(TipoComida, {"nombre": "Desayuno"})
        tipo_almuerzo = ensure(TipoComida, {"nombre": "Almuerzo"})
        tipo_merienda = ensure(TipoComida, {"nombre": "Merienda"})
        tipo_menu = ensure(TipoMenu, {"nombre": "General"})
        tipo_menu_especial = ensure(TipoMenu, {"nombre": "Especial"})
        tipo_personal = ensure(TipoPersonal, {"nombre": "Residente"})
        tipo_personal_visita = ensure(TipoPersonal, {"nombre": "Visitante"})
        tipo_operacion = ensure(TipoOperacion, {"nombre": "Creación"})
        tipo_operacion_edicion = ensure(TipoOperacion, {"nombre": "Edición"})
        tipo_operacion_eliminacion = ensure(TipoOperacion, {"nombre": "Eliminación"})
        estado_pendiente = ensure(Estado, {"nombre": "Pendiente"})
        estado_aprobado = ensure(Estado, {"nombre": "Aprobado"})
        estado_rechazado = ensure(Estado, {"nombre": "Rechazado"})

        sector = ensure(
            Sector,
            {"nombre": "Sector de prueba", "fecha_eliminacion": None},
            descripcion="Sector de demostración para probar pedidos y entregas.",
        )
        sector_secundario = ensure(
            Sector,
            {"nombre": "Sector secundario", "fecha_eliminacion": None},
            descripcion="Sector adicional para datos de demostración.",
        )

        usuario = ensure(
            User,
            {"email": "demo@example.com", "fecha_eliminacion": None},
            dni=40000000,
            password_hash=generate_password_hash("demo1234"),
            estado=True,
            nombre="Usuario",
            apellido="Demo",
            rol=rol_admin,
        )
        usuario_personal = ensure(
            User,
            {"email": "personal@example.com", "fecha_eliminacion": None},
            dni=40000001,
            password_hash=generate_password_hash("demo1234"),
            estado=True,
            nombre="Patricia",
            apellido="Estrella",
            rol=rol_personal,
        )

        # Usuarios adicionales para probar listados, filtros y permisos con
        # perfiles variados. La clave estable hace que la carga sea repetible.
        usuarios_extra = []
        perfiles = (
            ("Clark", "Kent", 40000002, "clark.gomez@example.com", rol_personal, True),
            ("Bruce", "Wayne", 40000003, "bruce.wayne@example.com", rol_personal, True),
            ("Peter", "Parker", 40000004, "peter.parker@example.com", rol_admin, True),
            ("Mike", "Wasousky", 40000005, "mike.wasousky@example.com", rol_personal, False),
            ("Lionel", "Messi", 40000006, "lionel.messi@example.com", rol_personal, True),
            ("Bob", "Esponja", 40000007, "bob.esponja@example.com", rol_admin, True),
        )
        for nombre, apellido, dni, email, rol, activo in perfiles:
            usuarios_extra.append(ensure(
                User,
                {"email": email, "fecha_eliminacion": None},
                dni=dni,
                password_hash=generate_password_hash("demo1234"),
                estado=activo,
                nombre=nombre,
                apellido=apellido,
                rol=rol,
            ))

        persona = ensure(
            Personal,
            {
                "nombre": "Alex",
                "apellido": "Prueba",
                "sector_id": sector.id,
                "fecha_eliminacion": None,
            },
            tipo_personal=tipo_personal,
            tipo_menu=tipo_menu,
            sector=sector,
        )
        persona_secundaria = ensure(
            Personal,
            {
                "nombre": "Sam",
                "apellido": "Ejemplo",
                "sector_id": sector_secundario.id,
                "fecha_eliminacion": None,
            },
            tipo_personal=tipo_personal_visita,
            tipo_menu=tipo_menu_especial,
            sector=sector_secundario,
        )

        fecha_demo = datetime(2025, 1, 1, 12, 0)
        pedido = ensure(
            Pedido,
            {
                "fecha_pedido": fecha_demo,
                "sector_id": sector.id,
                "usuario_id": usuario.id,
                "tipo_comida_id": tipo_desayuno.id,
                "estado_id": estado_pendiente.id,
            },
            Sector=sector,
            Usuario=usuario,
            tipo_comida=tipo_desayuno,
            Estado=estado_pendiente,
        )
        pedido_secundario = ensure(
            Pedido,
            {
                "fecha_pedido": datetime(2025, 1, 2, 12, 0),
                "sector_id": sector_secundario.id,
                "usuario_id": usuario_personal.id,
                "tipo_comida_id": tipo_almuerzo.id,
                "estado_id": estado_aprobado.id,
            },
            Sector=sector_secundario,
            Usuario=usuario_personal,
            tipo_comida=tipo_almuerzo,
            Estado=estado_aprobado,
        )
        ensure(
            Pedido,
            {
                "fecha_pedido": datetime(2025, 1, 3, 16, 0),
                "sector_id": sector.id,
                "usuario_id": usuario.id,
                "tipo_comida_id": tipo_merienda.id,
                "estado_id": estado_rechazado.id,
            },
            Sector=sector,
            Usuario=usuario,
            tipo_comida=tipo_merienda,
            Estado=estado_rechazado,
        )

        entrega = ensure(
            Entrega,
            {
                "fecha": fecha_demo,
                "personal_id": persona.id,
                "usuario_id": usuario.id,
            },
            personal=persona,
            usuario=usuario,
        )
        entrega_secundaria = ensure(
            Entrega,
            {
                "fecha": datetime(2025, 1, 2, 13, 0),
                "personal_id": persona_secundaria.id,
                "usuario_id": usuario_personal.id,
            },
            personal=persona_secundaria,
            usuario=usuario_personal,
        )

        solicitud = ensure(
            Solicitud,
            {
                "pedido_id": pedido.id,
                "personal_id": persona.id,
                "entrega_id": entrega.id,
                "tipo_menu_id": tipo_menu.id,
            },
            pedido=pedido,
            personal=persona,
            entrega=entrega,
            tipo_menu=tipo_menu,
        )
        solicitud_secundaria = ensure(
            Solicitud,
            {
                "pedido_id": pedido_secundario.id,
                "personal_id": persona_secundaria.id,
                "entrega_id": entrega_secundaria.id,
                "tipo_menu_id": tipo_menu_especial.id,
            },
            pedido=pedido_secundario,
            personal=persona_secundaria,
            entrega=entrega_secundaria,
            tipo_menu=tipo_menu_especial,
        )

        ensure(
            Autorizacion,
            {"solicitud_id": solicitud.id},
            autorizada=True,
            fecha_autorizacion=fecha_demo,
            user=usuario,
        )
        ensure(
            Autorizacion,
            {"solicitud_id": solicitud_secundaria.id},
            autorizada=False,
            fecha_autorizacion=datetime(2025, 1, 2, 14, 0),
            user=usuario_personal,
        )
        ensure(
            Operacion,
            {"user_id": usuario.id, "tipo_operacion_id": tipo_operacion.id},
            user=usuario,
            tipo_operacion=tipo_operacion,
        )
        ensure(
            Operacion,
            {"user_id": usuario_personal.id, "tipo_operacion_id": tipo_operacion_edicion.id},
            user=usuario_personal,
            tipo_operacion=tipo_operacion_edicion,
        )
        ensure(
            Operacion,
            {"user_id": usuario.id, "tipo_operacion_id": tipo_operacion_eliminacion.id},
            user=usuario,
            tipo_operacion=tipo_operacion_eliminacion,
        )

        # Más registros relacionados para poblar todas las entidades principales.
        comidas_extra = [
            ensure(TipoComida, {"nombre": nombre})
            for nombre in ("Cena", "Colación", "Almuerzo liviano")
        ]
        menus_extra = [
            ensure(TipoMenu, {"nombre": nombre})
            for nombre in ("Vegetariano", "Sin TACC", "Hiposódico")
        ]
        sectores_extra = []
        for i, (nombre, descripcion) in enumerate((
            ("Pediatría", "Atención y alimentación de pacientes pediátricos."),
            ("Clínica médica", "Sector de internación de clínica médica."),
            ("Cirugía", "Sector de recuperación y cuidados quirúrgicos."),
            ("Maternidad", "Sector de maternidad y neonatología."),
        )):
            sectores_extra.append(ensure(
                Sector,
                {"nombre": nombre, "fecha_eliminacion": None},
                descripcion=descripcion,
            ))

        tipos_personal_extra = [
            ensure(TipoPersonal, {"nombre": nombre})
            for nombre in ("Profesional", "Enfermería", "Internado")
        ]
        todos_los_sectores = [sector, sector_secundario, *sectores_extra]
        personas_extra = []
        for i, sector_item in enumerate(todos_los_sectores):
            personas_extra.append(ensure(
                Personal,
                {
                    "nombre": ("Camila", "Bruno", "Malena", "Joaquín", "Abril", "Federico")[i],
                    "apellido": ("Suárez", "Molina", "Castro", "Acosta", "Vega", "Ríos")[i],
                    "sector_id": sector_item.id,
                    "fecha_eliminacion": None,
                },
                tipo_personal=tipos_personal_extra[i % len(tipos_personal_extra)],
                tipo_menu=menus_extra[i % len(menus_extra)],
                sector=sector_item,
            ))

        usuarios_para_pedidos = [usuario, usuario_personal, *usuarios_extra]
        estados = [estado_pendiente, estado_aprobado, estado_rechazado]
        tipos_comida = [tipo_desayuno, tipo_almuerzo, tipo_merienda, *comidas_extra]
        for i, persona_extra in enumerate(personas_extra):
            usuario_extra = usuarios_para_pedidos[i % len(usuarios_para_pedidos)]
            sector_extra = todos_los_sectores[i]
            fecha = datetime(2025, 2, 1 + i, 8 + (i % 3) * 4, 0)
            pedido_extra = ensure(
                Pedido,
                {
                    "fecha_pedido": fecha,
                    "sector_id": sector_extra.id,
                    "usuario_id": usuario_extra.id,
                    "tipo_comida_id": tipos_comida[i % len(tipos_comida)].id,
                    "estado_id": estados[i % len(estados)].id,
                },
                Sector=sector_extra,
                Usuario=usuario_extra,
                tipo_comida=tipos_comida[i % len(tipos_comida)],
                Estado=estados[i % len(estados)],
            )
            entrega_extra = ensure(
                Entrega,
                {"fecha": fecha, "personal_id": persona_extra.id, "usuario_id": usuario_extra.id},
                personal=persona_extra,
                usuario=usuario_extra,
            )
            solicitud_extra = ensure(
                Solicitud,
                {
                    "pedido_id": pedido_extra.id,
                    "personal_id": persona_extra.id,
                    "entrega_id": entrega_extra.id,
                    "tipo_menu_id": menus_extra[i % len(menus_extra)].id,
                },
                pedido=pedido_extra,
                personal=persona_extra,
                entrega=entrega_extra,
                tipo_menu=menus_extra[i % len(menus_extra)],
            )
            ensure(
                Autorizacion,
                {"solicitud_id": solicitud_extra.id},
                autorizada=(i % 2 == 0),
                fecha_autorizacion=fecha,
                user=usuario_extra,
            )
            ensure(
                Operacion,
                {"user_id": usuario_extra.id, "tipo_operacion_id": (tipo_operacion, tipo_operacion_edicion, tipo_operacion_eliminacion)[i % 3].id},
                user=usuario_extra,
                tipo_operacion=(tipo_operacion, tipo_operacion_edicion, tipo_operacion_eliminacion)[i % 3],
            )

        session.commit()
        return created
    except Exception:
        session.rollback()
        raise
