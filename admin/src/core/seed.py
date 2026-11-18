"""Datos ficticios para recorrer la administración y el circuito de comidas."""

from datetime import date, datetime, time, timedelta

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
from core.models.configuracion import DEFAULT_HORA_CORTE, DEFAULT_HORARIOS_COMIDA
from core.models.jefe_sector import jefes_sector
from core.pedidos.services import generar_fechas

CANTIDAD_CUPO_SEED = 25
ORDEN_TURNOS = ("desayuno", "almuerzo", "merienda", "cena")
COMIDA_POR_TURNO = {
    "desayuno": "Desayuno",
    "almuerzo": "Almuerzo",
    "merienda": "Merienda",
    "cena": "Cena",
}

SECTORES_SEED = (
    ("Quirófano", "Área quirúrgica central.", True,
     {"Desayuno": 20, "Almuerzo": 25, "Merienda": 18, "Cena": 16}),
    ("Médicos Internos", "Internación clínica.", True,
     {"Desayuno": 10, "Almuerzo": 12, "Merienda": 10, "Cena": 10}),
    ("Pediatría", "Atención pediátrica general.", True,
     {"Desayuno": 10, "Almuerzo": 12, "Merienda": 10, "Cena": 8}),
    ("Neurocirugía", "Neurocirugía infantil.", True,
     {"Desayuno": 8, "Almuerzo": 10, "Merienda": 8, "Cena": 8}),
    ("Laboratorio de Guardia", "Análisis de emergencias.", True,
     {"Desayuno": 8, "Almuerzo": 10, "Merienda": 8, "Cena": 8}),
    ("Intendencia", "Maestranza e intendencia.", True,
     {"Desayuno": 8, "Almuerzo": 10, "Merienda": 8, "Cena": 6}),
    ("Alimentación", "Alimentación y dietética.", True,
     {"Desayuno": 8, "Almuerzo": 10, "Merienda": 8, "Cena": 6}),
    ("Hemoterapia", "Medicina transfusional.", True,
     {"Desayuno": 8, "Almuerzo": 10, "Merienda": 8, "Cena": 6}),
    ("Rayos", "Diagnóstico por imágenes.", True,
     {"Desayuno": 8, "Almuerzo": 10, "Merienda": 8, "Cena": 6}),
    ("Esterilización", "Preparación de materiales.", True,
     {"Desayuno": 6, "Almuerzo": 8, "Merienda": 6, "Cena": 6}),
    ("Mantenimiento", "Mantenimiento hospitalario.", True,
     {"Desayuno": 6, "Almuerzo": 8, "Merienda": 6, "Cena": 6}),
    ("Residentes", "Médicos y profesionales residentes.", True, None),
    ("Sector en Refacción", "Inactivo, sin asociaciones iniciales.", False, None),
)

NOMBRES_EXTRA = (
    "Lucía", "Santiago", "Martina", "Joaquín", "Agustina",
    "Benjamín", "Florencia", "Facundo", "Micaela", "Ignacio",
    "Catalina", "Lautaro", "Rocío", "Franco", "Pilar",
    "Bautista", "Malena", "Federico", "Abril", "Emiliano",
)
APELLIDOS_EXTRA = (
    "Gómez", "Fernández", "Rodríguez", "López", "Martínez",
    "Sánchez", "Pereyra", "Romero", "Domínguez", "Ferreyra",
    "Suárez", "Navarro", "Giménez", "Molina", "Álvarez", "Vázquez",
)


def _get_or_create(session, model, lookup, **values):
    """Obtiene un registro por sus campos estables o lo crea si falta."""
    instance = session.scalar(select(model).filter_by(**lookup))
    if instance is not None:
        return instance, False
    instance = model(**lookup, **values)
    session.add(instance)
    session.flush()
    return instance, True


def _horarios_configurados(configuracion: Configuracion) -> dict[str, tuple[time, time]]:
    """Extrae los rangos horarios por turno de la configuración vigente."""
    return {
        turno: (
            getattr(configuracion, f"hora_inicio_{turno}")
            or DEFAULT_HORARIOS_COMIDA[turno][0],
            getattr(configuracion, f"hora_fin_{turno}")
            or DEFAULT_HORARIOS_COMIDA[turno][1],
        )
        for turno in ORDEN_TURNOS
    }


def _normalizar_ahora(ahora: datetime | None) -> datetime:
    """Devuelve la fecha y hora local sin zona horaria para operar con las ventanas."""
    if ahora is None:
        return datetime.now()
    if ahora.tzinfo is not None:
        return ahora.astimezone().replace(tzinfo=None)
    return ahora


def _turno_y_ventanas(
    configuracion: Configuracion, ahora: datetime,
) -> tuple[str, dict[str, tuple[datetime, datetime] | None]]:
    """Determina el turno activo y las ventanas de entrega ya iniciadas hoy."""
    ahora = _normalizar_ahora(ahora)
    hoy = ahora.date()
    hora = ahora.time()
    horarios = _horarios_configurados(configuracion)

    turno_actual = None
    for turno in ORDEN_TURNOS:
        inicio, fin = horarios[turno]
        if inicio < fin and inicio <= hora < fin:
            turno_actual = turno
            break
        if inicio > fin and (
            (fin == time(0, 0) and hora >= inicio)
            or (fin > time(0, 0) and (hora >= inicio or hora < fin))
        ):
            turno_actual = turno
            break
    if turno_actual is None:
        # Resguardo idéntico al frontend si hay huecos horarios configurados.
        turno_actual = "cena"
        for turno in ORDEN_TURNOS:
            if horarios[turno][0] <= hora:
                turno_actual = turno

    # En madrugada (antes del desayuno), el turno nocturno no implica que
    # desayuno/almuerzo/merienda de hoy ya hayan ocurrido (incluso con huecos).
    en_madrugada_cena = (
        turno_actual == "cena" and hora < horarios["desayuno"][0]
    )
    indice_actual = ORDEN_TURNOS.index(turno_actual)
    ventanas: dict[str, tuple[datetime, datetime] | None] = {}
    for indice, turno in enumerate(ORDEN_TURNOS):
        nombre_comida = COMIDA_POR_TURNO[turno]
        inicio, fin = horarios[turno]
        if turno == turno_actual:
            inicio_dt = (
                datetime.combine(hoy, time(0, 0))
                if en_madrugada_cena
                else datetime.combine(hoy, inicio)
            )
            ventanas[nombre_comida] = (min(inicio_dt, ahora), ahora)
        elif not en_madrugada_cena and indice < indice_actual:
            inicio_dt = datetime.combine(hoy, inicio)
            fin_dt = (
                datetime.combine(hoy + timedelta(days=1), time(0, 0))
                if fin == time(0, 0)
                else datetime.combine(hoy, fin)
            )
            fin_real = min(ahora, fin_dt - timedelta(minutes=1))
            ventanas[nombre_comida] = (min(inicio_dt, fin_real), fin_real)
        else:
            ventanas[nombre_comida] = None
    return turno_actual, ventanas


def _instante_en_ventana(
    ventana: tuple[datetime, datetime], posicion: int, total: int,
) -> datetime:
    """Distribuye marcas de tiempo reales dentro de una ventana ya iniciada."""
    inicio_dt, fin_dt = ventana
    if fin_dt <= inicio_dt or total <= 0:
        return fin_dt
    segundos = int((fin_dt - inicio_dt).total_seconds())
    desplazamiento = (segundos * (posicion + 1)) // (total + 1)
    return inicio_dt + timedelta(seconds=desplazamiento)


def _ventana_dia_pasado(
    dia: date, configuracion: Configuracion, comida_nombre: str,
) -> tuple[datetime, datetime]:
    """Calcula un rango horario dentro de la misma fecha para días pasados."""
    turno = comida_nombre.lower()
    inicio, fin = _horarios_configurados(configuracion)[turno]
    inicio_dt = datetime.combine(dia, inicio)
    if fin > inicio:
        fin_dt = datetime.combine(dia, fin) - timedelta(minutes=1)
    else:
        fin_dt = datetime.combine(dia, time(23, 30))
    return inicio_dt, max(inicio_dt, fin_dt)


def seed_database(ahora: datetime | None = None) -> int:
    """Agrega escenarios de demostración en una transacción y cuenta las altas.

    Conserva registros existentes, incluso bloqueados o eliminados. Si ya hay
    un pedido de un sector/día, no modifica su circuito. Las fechas y entregas
    de hoy se calculan respecto a la fecha y hora actuales para probar todos
    los turnos y módulos al instante.
    """
    BaseModel.metadata.create_all(db.engine)
    session = db.session
    created = 0
    ahora = _normalizar_ahora(ahora)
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
        residentes_previos = {
            (persona_id, fecha, comida)
            for persona_id, fecha, comida in session.execute(
                select(Solicitud.personal_id, Pedido.fecha_pedido, TipoComida.nombre)
                .join(Pedido, Pedido.id == Solicitud.pedido_id)
                .join(TipoComida, TipoComida.id == Solicitud.tipo_comida_id)
                .join(Personal, Personal.id == Solicitud.personal_id)
                .join(TipoPersonal, TipoPersonal.id == Personal.tipo_personal_id)
                .where(
                    TipoPersonal.nombre == "Residente",
                    Pedido.fecha_eliminacion.is_(None),
                    Solicitud.fecha_eliminacion.is_(None),
                )
            ).all()
        }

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

        configuracion = ensure(
            Configuracion, {"id": 1}, elementos_por_pagina=10,
            modo_mantenimiento=False, mensaje_mantenimiento="",
            hora_corte_pedidos=DEFAULT_HORA_CORTE,
            **{
                f"hora_{prefijo}_{turno}": valor
                for turno, (inicio, fin) in DEFAULT_HORARIOS_COMIDA.items()
                for prefijo, valor in (("inicio", inicio), ("fin", fin))
            },
        )
        turno_actual, ventanas_hoy = _turno_y_ventanas(configuracion, ahora)

        sectores = {}
        for nombre, descripcion, activo, cupos_sector in SECTORES_SEED:
            sector = ensure(
                Sector, {"nombre": nombre}, descripcion=descripcion, activo=activo,
            )
            sectores[nombre] = sector
            if sector.activo and sector.fecha_eliminacion is None and cupos_sector:
                for comida_nombre, cantidad in cupos_sector.items():
                    ensure(
                        Cupo,
                        {"sector_id": sector.id, "tipo_comida_id": comidas[comida_nombre].id},
                        cantidad=cantidad,
                    )

        hashes_por_clave: dict[str, str] = {}

        def _hash_cached(clave: str) -> str:
            """Calcula cada hash bcrypt una sola vez por corrida."""
            if clave not in hashes_por_clave:
                hashes_por_clave[clave] = hash_password(clave)
            return hashes_por_clave[clave]

        usuarios = {}
        cuentas = (
            ("demo@example.com", 40000000, "Administrador", "General",
             ROL_ADMINISTRADOR, None, True, "demo1234"),
            ("admin@hospital.gob.ar", 40000001, "Martín", "Gómez",
             ROL_ADMINISTRADOR, None, True, "admin1234"),
            ("admin.soporte@hospital.gob.ar", 40000037, "Valeria", "Paz",
             ROL_ADMINISTRADOR, None, True, "admin1234"),
            ("jefe.quirofano@hospital.gob.ar", 40000002, "Laura", "Ferrer",
             ROL_JEFE_SERVICIO, "Quirófano", True, "demo1234"),
            ("jefe.internos@hospital.gob.ar", 40000003, "Carlos", "Bilardo",
             ROL_JEFE_SERVICIO, "Médicos Internos", True, "demo1234"),
            ("jefe.pediatria@hospital.gob.ar", 40000004, "Lucía", "Méndez",
             ROL_JEFE_SERVICIO, "Pediatría", True, "demo1234"),
            ("jefe.bloqueado@hospital.gob.ar", 40000005, "Esteban", "Paredes",
             ROL_JEFE_SERVICIO, "Quirófano", False, "demo1234"),
            ("jefe.quirofano.turno@hospital.gob.ar", 40000006, "Ana", "Torres",
             ROL_JEFE_SERVICIO, "Quirófano", True, "demo1234"),
            ("jefe.laboratorio@hospital.gob.ar", 40000007, "Diego", "Suárez",
             ROL_JEFE_SERVICIO, "Laboratorio de Guardia", True, "demo1234"),
            ("jefe.neurocirugia@hospital.gob.ar", 40000030, "Marcela", "Ibarra",
             ROL_JEFE_SERVICIO, "Neurocirugía", True, "demo1234"),
            ("jefe.intendencia@hospital.gob.ar", 40000031, "Héctor", "Ledesma",
             ROL_JEFE_SERVICIO, "Intendencia", True, "demo1234"),
            ("jefe.alimentacion@hospital.gob.ar", 40000032, "Silvia", "Correa",
             ROL_JEFE_SERVICIO, "Alimentación", True, "demo1234"),
            ("jefe.hemoterapia@hospital.gob.ar", 40000033, "Federico", "Bustos",
             ROL_JEFE_SERVICIO, "Hemoterapia", True, "demo1234"),
            ("jefe.rayos@hospital.gob.ar", 40000034, "Verónica", "Mansilla",
             ROL_JEFE_SERVICIO, "Rayos", True, "demo1234"),
            ("jefe.esterilizacion@hospital.gob.ar", 40000035, "Sergio", "Peralta",
             ROL_JEFE_SERVICIO, "Esterilización", True, "demo1234"),
            ("jefe.mantenimiento@hospital.gob.ar", 40000036, "Gustavo", "Roldán",
             ROL_JEFE_SERVICIO, "Mantenimiento", True, "demo1234"),
            ("jefe.pediatria.turno@hospital.gob.ar", 40000038, "Natalia", "Cabrera",
             ROL_JEFE_SERVICIO, "Pediatría", True, "demo1234"),
            ("jefe.internos.turno@hospital.gob.ar", 40000039, "Ramiro", "Quiroga",
             ROL_JEFE_SERVICIO, "Médicos Internos", True, "demo1234"),
            ("jefe.suplente@hospital.gob.ar", 40000040, "Julián", "Moreno",
             ROL_JEFE_SERVICIO, None, True, "demo1234"),
            ("alimentacion@hospital.gob.ar", 40000010, "Patricia", "Dietista",
             ROL_SERVICIO_ALIMENTACION, None, True, "demo1234"),
            ("alimentacion.turno@hospital.gob.ar", 40000011, "Paula", "Vega",
             ROL_SERVICIO_ALIMENTACION, None, True, "demo1234"),
            ("alimentacion.noche@hospital.gob.ar", 40000041, "Andrea", "Sánchez",
             ROL_SERVICIO_ALIMENTACION, None, True, "demo1234"),
            ("alimentacion.bloqueado@hospital.gob.ar", 40000042, "Mauro", "Cárdenas",
             ROL_SERVICIO_ALIMENTACION, None, False, "demo1234"),
            ("comedor@hospital.gob.ar", 40000020, "Roberto", "Operador",
             ROL_SECTOR_COMEDOR, None, True, "demo1234"),
            ("comedor.turno@hospital.gob.ar", 40000021, "Gabriela", "Ramos",
             ROL_SECTOR_COMEDOR, None, True, "demo1234"),
            ("comedor.noche@hospital.gob.ar", 40000043, "Leandro", "Duarte",
             ROL_SECTOR_COMEDOR, None, True, "demo1234"),
            ("comedor.bloqueado@hospital.gob.ar", 40000044, "Miriam", "Ponce",
             ROL_SECTOR_COMEDOR, None, False, "demo1234"),
        )
        for email, dni, nombre, apellido, rol, sector_nombre, activo, clave in cuentas:
            usuario = session.scalar(select(User).where(
                func.lower(User.email) == email,
            ))
            if usuario is None:
                usuario = ensure(
                    User, {"email": email}, dni=dni, nombre=nombre,
                    apellido=apellido, rol=roles[rol],
                    password_hash=_hash_cached(clave),
                    activo=activo,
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

        jefe_por_sector = {
            "Quirófano": "jefe.quirofano@hospital.gob.ar",
            "Médicos Internos": "jefe.internos@hospital.gob.ar",
            "Pediatría": "jefe.pediatria@hospital.gob.ar",
            "Neurocirugía": "jefe.neurocirugia@hospital.gob.ar",
            "Laboratorio de Guardia": "jefe.laboratorio@hospital.gob.ar",
            "Intendencia": "jefe.intendencia@hospital.gob.ar",
            "Alimentación": "jefe.alimentacion@hospital.gob.ar",
            "Hemoterapia": "jefe.hemoterapia@hospital.gob.ar",
            "Rayos": "jefe.rayos@hospital.gob.ar",
            "Esterilización": "jefe.esterilizacion@hospital.gob.ar",
            "Mantenimiento": "jefe.mantenimiento@hospital.gob.ar",
        }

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
            (9123456, "Martín", "Salazar", "Personal Fijo", "Celíaco", "Quirófano"),
            (8765432, "Cecilia", "Ibarra", "Personal Fijo", "Vegetariano", "Pediatría"),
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

        sectores_operativos = [
            nombre for nombre in jefe_por_sector if nombre != "Quirófano"
        ]
        for indice, sector_nombre in enumerate(sectores_operativos, start=1):
            for turno in range(2):
                persona(
                    30000200 + indice * 2 + turno,
                    ("Elena", "Pablo")[turno], f"{apellidos[indice % 5]} {indice}",
                    "Personal Fijo", tuple(menus)[(indice + turno) % 3],
                    sector_nombre, activo=sectores[sector_nombre].activo,
                )

        # Personal adicional por sector para paginación, cupos y búsquedas en el kiosco.
        personal_por_sector: dict[str, list[Personal]] = {
            "Quirófano": [personas[30000001], *equipo],
        }
        menu_nombres = tuple(menus)
        dni_seq = 30000300
        for s_idx, sector_nombre in enumerate(sectores_operativos):
            lista_sector = [
                personas[30000200 + (s_idx + 1) * 2],
                personas[30000200 + (s_idx + 1) * 2 + 1],
            ]
            if sector_nombre == "Médicos Internos":
                lista_sector.insert(0, personas[30000003])
            elif sector_nombre == "Pediatría":
                lista_sector.insert(0, personas[8765432])
                lista_sector.insert(0, personas[30000005])
            for p_idx in range(10):
                indice_global = s_idx * 10 + p_idx
                p = persona(
                    dni_seq,
                    NOMBRES_EXTRA[indice_global % len(NOMBRES_EXTRA)],
                    APELLIDOS_EXTRA[(indice_global + s_idx) % len(APELLIDOS_EXTRA)],
                    "Personal Fijo",
                    menu_nombres[(s_idx + p_idx) % 3],
                    sector_nombre,
                    activo=sectores[sector_nombre].activo,
                )
                lista_sector.append(p)
                dni_seq += 1
            personal_por_sector[sector_nombre] = lista_sector

        for p_idx in range(4):
            personal_por_sector["Quirófano"].append(persona(
                dni_seq + p_idx,
                NOMBRES_EXTRA[(p_idx + 4) % len(NOMBRES_EXTRA)],
                APELLIDOS_EXTRA[(p_idx + 6) % len(APELLIDOS_EXTRA)],
                "Personal Fijo",
                menu_nombres[p_idx % 3],
                "Quirófano",
                activo=sectores["Quirófano"].activo,
            ))

        residentes_extra = []
        for r_idx in range(20):
            residentes_extra.append(persona(
                30000700 + r_idx,
                NOMBRES_EXTRA[(r_idx + 7) % len(NOMBRES_EXTRA)],
                APELLIDOS_EXTRA[(r_idx + 3) % len(APELLIDOS_EXTRA)],
                "Residente",
                menu_nombres[r_idx % 3],
            ))

        historica = persona(
            30000900, "Inés", "Histórica", "Personal Fijo", "Celíaco",
            "Pediatría", activo=False,
        )
        persona(30000901, "Bruno", "Sin pedidos", "Residente", "General", activo=False)
        persona(30000902, "Eva", "Disponible", "Residente", "General")

        def registrar_entrega(
            solicitudes: list[Solicitud],
            instante: datetime,
            responsable: Personal | None = None,
            tercero: tuple[str, str, str] | None = None,
            operador_email: str = "comedor@hospital.gob.ar",
        ) -> Entrega | None:
            """Crea una entrega asociando solicitudes ya autorizadas."""
            nonlocal created
            if not solicitudes:
                return None
            comedor = usuarios[operador_email]
            if not comedor.activo or comedor.fecha_eliminacion is not None:
                return None
            if responsable is not None:
                if not responsable.estado or responsable.fecha_eliminacion is not None:
                    return None
                dni_resp = str(responsable.dni)
                nombre_resp = responsable.nombre
                apellido_resp = responsable.apellido
                personal_resp_id = responsable.id
            elif tercero is not None:
                dni_resp, nombre_resp, apellido_resp = tercero
                personal_resp_id = None
            else:
                return None
            entrega = Entrega(
                fecha=instante,
                personal_id=personal_resp_id,
                responsable_dni=dni_resp,
                responsable_nombre=nombre_resp,
                responsable_apellido=apellido_resp,
                usuario_id=comedor.id,
            )
            session.add(entrega)
            session.flush()
            created += 1
            for solicitud in solicitudes:
                solicitud.entrega_id = entrega.id
            return entrega

        def registrar_pedidos(
            sector_nombre: str,
            dias: list[date],
            comidas_participantes: dict[str, list[tuple[Personal, TipoMenu]]],
            estado_pedido: str = "Autorizado",
            periodicidad: str = "diaria",
            motivo_rechazo: str | None = None,
            autorizar_fn=None,
            autorizador_email: str = "alimentacion@hospital.gob.ar",
            instante_autorizacion: datetime | None = None,
        ) -> dict[date, dict[str, list[tuple[Solicitud, bool]]]]:
            """Persiste pedidos completos de un sector por fecha y devuelve solicitudes."""
            nonlocal created
            sector = sectores[sector_nombre]
            es_residentes = sector_nombre == "Residentes"
            creador = (
                usuarios[autorizador_email]
                if es_residentes
                else usuarios[jefe_por_sector[sector_nombre]]
            )
            if not sector.activo or sector.fecha_eliminacion is not None:
                return {}
            if not creador.activo or creador.fecha_eliminacion is not None:
                return {}
            if not es_residentes:
                jefe_sector = session.scalar(select(jefes_sector.c.sector_id).where(
                    jefes_sector.c.usuario_id == creador.id,
                ))
                if creador.rol.nombre != ROL_JEFE_SERVICIO or jefe_sector != sector.id:
                    return {}
            autorizador = usuarios[autorizador_email]
            if estado_pedido != "Confirmado" and (
                not autorizador.activo
                or autorizador.fecha_eliminacion is not None
                or autorizador.rol.nombre != ROL_SERVICIO_ALIMENTACION
            ):
                return {}

            cupos_por_comida = {}
            if not es_residentes:
                for comida_nombre in comidas_participantes:
                    cupo = session.scalar(select(Cupo).filter_by(
                        sector_id=sector.id,
                        tipo_comida_id=comidas[comida_nombre].id,
                    ))
                    if cupo is None:
                        return {}
                    cupos_por_comida[comida_nombre] = cupo.cantidad

            if not dias:
                return {}
            dias = sorted(dias)
            resultado: dict[date, dict[str, list[tuple[Solicitud, bool]]]] = {}
            programacion = None

            for dia in dias:
                if (sector.id, dia) in pedidos_previos:
                    continue
                existente = session.scalar(select(Pedido).where(
                    Pedido.sector_id == sector.id,
                    Pedido.fecha_pedido == dia,
                    Pedido.fecha_eliminacion.is_(None),
                ))
                if existente is not None:
                    continue

                solicitudes_dia: dict[str, list[tuple[Personal, TipoMenu]]] = {}
                invalido = False
                for comida_nombre, lista in comidas_participantes.items():
                    filtradas = []
                    vistos_ids: set[int] = set()
                    for p, menu in lista:
                        if p.id in vistos_ids:
                            continue
                        if (
                            p.fecha_eliminacion is not None
                            or (dia >= hoy and (not p.estado or not menu.activo))
                            or (p.tipo_personal.nombre == "Residente"
                                and p.sector_id is not None)
                            or (p.tipo_personal.nombre == "Personal Fijo"
                                and p.sector_id != sector.id)
                        ):
                            invalido = True
                            break
                        if (
                            p.tipo_personal.nombre == "Residente"
                            and (p.id, dia, comida_nombre) in residentes_previos
                        ):
                            continue
                        vistos_ids.add(p.id)
                        filtradas.append((p, menu))
                    if invalido:
                        break
                    if filtradas:
                        solicitudes_dia[comida_nombre] = filtradas
                if invalido or not solicitudes_dia:
                    continue

                if programacion is None:
                    programacion = ensure(
                        ProgramacionPedido,
                        {
                            "sector_id": sector.id,
                            "usuario_id": creador.id,
                            "periodicidad": periodicidad,
                            "fecha_inicio": dias[0],
                            "fecha_fin": dias[-1],
                        },
                        fecha_creacion=min(ahora, datetime.combine(dias[0], time())),
                    )

                pedido = ensure(
                    Pedido,
                    {"sector_id": sector.id, "fecha_pedido": dia},
                    usuario_id=creador.id,
                    estado_id=estados[estado_pedido].id,
                    motivo_rechazo=(
                        motivo_rechazo
                        or "Pedido de demostración rechazado por planificación."
                        if estado_pedido == "Rechazado"
                        else None
                    ),
                    programacion_id=programacion.id,
                    fecha_creacion=min(ahora, datetime.combine(dia, time())),
                )
                pedidos_previos.add((sector.id, dia))

                inicio_desayuno = _horarios_configurados(configuracion)["desayuno"][0]
                instante_aut = (
                    instante_autorizacion
                    if instante_autorizacion is not None and dia == hoy
                    else min(
                        ahora,
                        datetime.combine(dia, time(5, 30)),
                        datetime.combine(dia, inicio_desayuno),
                    )
                )
                creadas_dia: dict[str, list[tuple[Solicitud, bool]]] = {}
                for comida_nombre, lista in solicitudes_dia.items():
                    comida = comidas[comida_nombre]
                    cupo_cant = cupos_por_comida.get(comida_nombre)
                    creadas_comida: list[tuple[Solicitud, bool]] = []
                    for indice, (p, menu) in enumerate(lista):
                        condicion = (
                            None if es_residentes else (indice >= cupo_cant)
                        )
                        solicitud = ensure(
                            Solicitud,
                            {
                                "pedido_id": pedido.id,
                                "personal_id": p.id,
                                "tipo_comida_id": comida.id,
                            },
                            tipo_menu_id=menu.id,
                            estado=condicion,
                        )
                        if p.tipo_personal.nombre == "Residente":
                            residentes_previos.add((p.id, dia, comida_nombre))
                        autorizada = False
                        if estado_pedido == "Autorizado":
                            autorizada = (
                                True
                                if autorizar_fn is None
                                else bool(autorizar_fn(comida_nombre, indice, len(lista), p))
                            )
                            session.add(Autorizacion(
                                solicitud_id=solicitud.id,
                                autorizada=autorizada,
                                fecha_autorizacion=instante_aut,
                                user_id=autorizador.id,
                            ))
                            created += 1
                        elif estado_pedido == "Rechazado":
                            session.add(Autorizacion(
                                solicitud_id=solicitud.id,
                                autorizada=False,
                                fecha_autorizacion=instante_aut,
                                user_id=autorizador.id,
                            ))
                            created += 1
                        creadas_comida.append((solicitud, autorizada))
                    creadas_dia[comida_nombre] = creadas_comida
                resultado[dia] = creadas_dia
            return resultado

        def con_menu_actual(lista_personas: list[Personal]) -> list[tuple[Personal, TipoMenu]]:
            """Empareja cada persona con su menú predeterminado."""
            return [(p, p.tipo_menu) for p in lista_personas]

        # ------------------------------------------------------------------
        # 1. HOY: cobertura integral de turnos, cupos, estados y entregas
        # ------------------------------------------------------------------
        inicios_hoy = [v[0] for v in ventanas_hoy.values() if v is not None]
        instante_aut_hoy = min(
            ahora,
            datetime.combine(hoy, time(5, 30)),
            *inicios_hoy,
        )
        # Lotes por comida: (solicitudes del mismo sector, es_tercero, idx_tercero).
        lotes_entregas_hoy: dict[str, list[tuple[list[Solicitud], bool, int]]] = {
            n: [] for n in ("Desayuno", "Almuerzo", "Merienda", "Cena")
        }
        comida_turno_actual = COMIDA_POR_TURNO[turno_actual]
        dnis_reservados = (30000001, 30000002, 9123456, 8765432)

        def _encolar_lotes_hoy(
            sector_nombre: str,
            comida_nombre: str,
            autorizadas: list[Solicitud],
            s_idx: int,
        ) -> None:
            lotes = lotes_entregas_hoy[comida_nombre]
            if comida_nombre != comida_turno_actual:
                corte = max(1, (len(autorizadas) * 2) // 3)
                entregar = autorizadas[:corte]
                if not entregar:
                    return
                if len(entregar) >= 4:
                    mitad = len(entregar) // 2
                    lotes.append((entregar[:1], False, 0))
                    lotes.append((entregar[1:mitad], False, 0))
                    lotes.append((entregar[mitad:], True, s_idx))
                else:
                    mitad = max(1, len(entregar) // 2)
                    lotes.append((entregar[:mitad], False, 0))
                    if entregar[mitad:]:
                        lotes.append((entregar[mitad:], True, s_idx))
                return

            cand = [s for s in autorizadas if s.personal.dni not in dnis_reservados]
            if sector_nombre == "Quirófano":
                if cand[:1]:
                    lotes.append((cand[:1], False, 0))
                if cand[1:3]:
                    lotes.append((cand[1:3], False, 0))
                if cand[3:5]:
                    lotes.append((cand[3:5], True, 0))
            elif sector_nombre == "Pediatría":
                if cand[:1]:
                    lotes.append((cand[:1], False, 0))
                if cand[1:3]:
                    lotes.append((cand[1:3], False, 0))
            elif sector_nombre == "Neurocirugía":
                if cand[:1]:
                    lotes.append((cand[:1], False, 0))
                if cand[1:2]:
                    lotes.append((cand[1:2], True, 0))
            elif sector_nombre == "Laboratorio de Guardia":
                if cand[:2]:
                    lotes.append((cand[:2], False, 0))
            elif sector_nombre == "Hemoterapia":
                if cand[:1]:
                    lotes.append((cand[:1], False, 0))
                if cand[1:2]:
                    lotes.append((cand[1:2], True, 1))
            elif sector_nombre in ("Rayos", "Intendencia"):
                if cand[:1]:
                    lotes.append((cand[:1], False, 0))
            elif sector_nombre == "Residentes":
                if cand[:1]:
                    lotes.append((cand[:1], False, 0))
                if cand[1:3]:
                    lotes.append((cand[1:3], True, 2))

        # Quirófano hoy: 4 comidas completas, >20 comensales con Regulares y Excepciones.
        equipo_quirofano = personal_por_sector["Quirófano"]
        quirofano_hoy_spec = {
            "Desayuno": con_menu_actual([
                personas[30000001], personas[30000002], personas[9123456],
                personas[30000714], *equipo_quirofano[1:21],
            ]),
            "Almuerzo": con_menu_actual([
                personas[30000001], personas[30000002], personas[9123456],
                *equipo_quirofano[1:27],
            ]),
            "Merienda": con_menu_actual([
                personas[30000001], personas[30000002], personas[9123456],
                personas[30000004], personas[30000700], *equipo_quirofano[1:19],
            ]),
            "Cena": con_menu_actual([
                personas[30000001], personas[30000002], personas[9123456],
                personas[30000004], personas[30000701], *equipo_quirofano[1:17],
            ]),
        }

        def _aut_quirofano(comida_nombre, indice, total, p):
            # 30000001, 30000002 y 9123456 siempre autorizados para búsqueda por teclado.
            if p.dni in (30000001, 30000002, 9123456):
                return True
            # Casos visibles en búsqueda por DNI/nombre con una comida no autorizada hoy.
            if comida_nombre == "Merienda" and p.dni == 30000004:
                return False
            if comida_nombre == "Almuerzo" and p.dni in (30000110, 30000111):
                return False
            if comida_nombre == "Desayuno" and p.dni == 30000112:
                return False
            if comida_nombre == "Cena" and p.dni == 30000113:
                return False
            # Las últimas 2 solicitudes (excepciones) quedan no autorizadas.
            return indice < total - 2

        creadas_quirofano = registrar_pedidos(
            "Quirófano",
            [hoy],
            quirofano_hoy_spec,
            estado_pedido="Autorizado",
            autorizar_fn=_aut_quirofano,
            instante_autorizacion=instante_aut_hoy,
        )
        if hoy in creadas_quirofano:
            for comida_nombre, items in creadas_quirofano[hoy].items():
                autorizadas_comida = [s for s, aut in items if aut]
                _encolar_lotes_hoy("Quirófano", comida_nombre, autorizadas_comida, 0)

        # Sectores operativos autorizados hoy con 4 comidas y volumen por sector.
        sectores_autorizados_hoy = (
            ("Pediatría", (personas[30000006], personas[30000715]), 12, True),
            ("Neurocirugía", (personas[30000716],), 10, True),
            ("Laboratorio de Guardia", (personas[30000717],), 10, True),
            ("Hemoterapia", (personas[30000718],), 9, True),
            ("Rayos", (), 9, True),
            ("Intendencia", (), 9, True),
            # Alimentación queda sin entregas para probar "Corregir autorización" hoy.
            ("Alimentación", (), 10, False),
        )
        for s_idx, (sector_nombre, res_sector, cant_fijos, con_entregas) in enumerate(
            sectores_autorizados_hoy, start=1,
        ):
            staff = personal_por_sector[sector_nombre][:cant_fijos]
            espec_sector = {}
            for comida_nombre in ("Desayuno", "Almuerzo", "Merienda", "Cena"):
                extras_res = (
                    list(res_sector)
                    if comida_nombre != "Almuerzo" or sector_nombre == "Pediatría"
                    else []
                )
                participantes = con_menu_actual([*staff, *extras_res])
                if comida_nombre == "Desayuno" and sector_nombre == "Pediatría":
                    participantes.extend(con_menu_actual([personas[30000702]]))
                if comida_nombre == "Cena" and sector_nombre == "Neurocirugía":
                    participantes.extend(con_menu_actual([personas[30000703]]))
                espec_sector[comida_nombre] = participantes

            def _aut_sector(comida_nombre, indice, total, p):
                # En sectores grandes dejamos 1 solicitud sin autorizar para variedad.
                return True if total <= 9 else indice < total - 1

            creadas = registrar_pedidos(
                sector_nombre,
                [hoy],
                espec_sector,
                estado_pedido="Autorizado",
                autorizar_fn=_aut_sector,
                instante_autorizacion=instante_aut_hoy,
                autorizador_email=(
                    "alimentacion.turno@hospital.gob.ar"
                    if s_idx % 2 else "alimentacion@hospital.gob.ar"
                ),
            )
            if con_entregas and hoy in creadas:
                for comida_nombre, items in creadas[hoy].items():
                    aut = [s for s, ok in items if ok]
                    _encolar_lotes_hoy(sector_nombre, comida_nombre, aut, s_idx)

        # Sector Residentes hoy: almuerzo nominado sin condición
        # (14 en Residentes + 3 en otros sectores = 17 con Almuerzo; 7 libres).
        creadas_res_hoy = registrar_pedidos(
            "Residentes",
            [hoy],
            {"Almuerzo": con_menu_actual(residentes_extra[:14])},
            estado_pedido="Autorizado",
            instante_autorizacion=instante_aut_hoy,
        )
        if hoy in creadas_res_hoy:
            aut_res = [s for s, ok in creadas_res_hoy[hoy]["Almuerzo"] if ok]
            _encolar_lotes_hoy("Residentes", "Almuerzo", aut_res, 8)

        # Registrar entregas reales de hoy respetando el horario actual (nunca en turnos futuros).
        terceros_hoy = (
            ("31555444", "Luciana", "Roldán"),
            ("29888777", "Martín", "Sosa"),
            ("32444888", "Carolina", "Medina"),
            ("28777333", "Hernán", "Quiroga"),
        )
        for turno in ORDEN_TURNOS:
            nombre_comida = COMIDA_POR_TURNO[turno]
            ventana = ventanas_hoy[nombre_comida]
            lotes = lotes_entregas_hoy[nombre_comida]
            if ventana is None or not lotes:
                continue
            total_lotes = len(lotes)
            for idx_lote, (grupo, es_tercero, t_idx) in enumerate(lotes):
                instante = _instante_en_ventana(ventana, idx_lote, total_lotes)
                if es_tercero:
                    registrar_entrega(
                        grupo,
                        instante,
                        tercero=terceros_hoy[t_idx % len(terceros_hoy)],
                        operador_email="comedor.turno@hospital.gob.ar",
                    )
                else:
                    resp = grupo[0].personal
                    if not resp.estado:
                        resp = personas[30000001]
                    registrar_entrega(
                        grupo,
                        instante,
                        responsable=resp,
                        operador_email="comedor@hospital.gob.ar",
                    )

        # Pedidos pendientes (Confirmado) y rechazados hoy para probar Autorización en el día.
        registrar_pedidos(
            "Médicos Internos",
            [hoy],
            {
                comida: con_menu_actual(
                    personal_por_sector["Médicos Internos"][:13]
                    + ([personas[30000719]] if comida != "Almuerzo" else [])
                )
                for comida in ("Desayuno", "Almuerzo", "Merienda", "Cena")
            },
            estado_pedido="Confirmado",
        )
        registrar_pedidos(
            "Esterilización",
            [hoy],
            {
                comida: con_menu_actual(personal_por_sector["Esterilización"][:8])
                for comida in ("Desayuno", "Almuerzo", "Merienda")
            },
            estado_pedido="Confirmado",
        )
        registrar_pedidos(
            "Mantenimiento",
            [hoy],
            {
                "Almuerzo": con_menu_actual(personal_por_sector["Mantenimiento"][:8]),
                "Cena": con_menu_actual(personal_por_sector["Mantenimiento"][:6]),
            },
            estado_pedido="Rechazado",
            motivo_rechazo="Reorganización de guardia nocturna y stock de dietas especiales.",
        )

        # ------------------------------------------------------------------
        # 2. FUTURO: pedidos confirmados, autorizados corregibles y programaciones
        # ------------------------------------------------------------------
        registrar_pedidos(
            "Quirófano",
            [hoy + timedelta(days=1)],
            {
                comida: con_menu_actual(
                    [personas[30000001], personas[30000002], *equipo_quirofano[1:19]]
                )
                for comida in ("Desayuno", "Almuerzo", "Merienda", "Cena")
            },
            estado_pedido="Confirmado",
        )
        registrar_pedidos(
            "Pediatría",
            [hoy + timedelta(days=1)],
            {
                comida: con_menu_actual(personal_por_sector["Pediatría"][:12])
                for comida in ("Desayuno", "Almuerzo", "Merienda", "Cena")
            },
            estado_pedido="Confirmado",
        )
        registrar_pedidos(
            "Médicos Internos",
            [hoy + timedelta(days=1)],
            {
                comida: con_menu_actual(personal_por_sector["Médicos Internos"][:12])
                for comida in ("Desayuno", "Almuerzo", "Merienda", "Cena")
            },
            estado_pedido="Autorizado",
        )
        registrar_pedidos(
            "Neurocirugía",
            [hoy + timedelta(days=1)],
            {
                "Almuerzo": con_menu_actual(personal_por_sector["Neurocirugía"][:10]),
                "Cena": con_menu_actual(personal_por_sector["Neurocirugía"][:8]),
            },
            estado_pedido="Confirmado",
        )
        registrar_pedidos(
            "Laboratorio de Guardia",
            [hoy + timedelta(days=1)],
            {"Almuerzo": con_menu_actual(personal_por_sector["Laboratorio de Guardia"][:8])},
            estado_pedido="Rechazado",
            motivo_rechazo="Pedido duplicado con programación de guardia.",
        )
        registrar_pedidos(
            "Hemoterapia",
            [hoy + timedelta(days=1)],
            {
                "Desayuno": con_menu_actual(personal_por_sector["Hemoterapia"][:8]),
                "Almuerzo": con_menu_actual(personal_por_sector["Hemoterapia"][:8]),
            },
            estado_pedido="Autorizado",
        )

        # Días futuros (>= +2) siempre habilitados respecto al horario de corte (18:00).
        dias_quirofano_sem = generar_fechas(
            "semanal", hoy + timedelta(days=2), hoy + timedelta(days=16),
        )
        registrar_pedidos(
            "Quirófano",
            dias_quirofano_sem,
            {
                "Desayuno": con_menu_actual([personas[30000001], *equipo_quirofano[1:14]]),
                "Merienda": con_menu_actual([
                    personas[30000001], personas[30000004], *equipo_quirofano[1:12],
                ]),
                "Cena": con_menu_actual([
                    personas[30000001], personas[30000002], personas[30000004],
                    *equipo_quirofano[1:10],
                ]),
            },
            estado_pedido="Confirmado",
            periodicidad="semanal",
        )
        registrar_pedidos(
            "Quirófano",
            [hoy + timedelta(days=3)],
            {
                comida: con_menu_actual([personas[30000001], *equipo_quirofano[1:16]])
                for comida in ("Desayuno", "Almuerzo", "Merienda", "Cena")
            },
            estado_pedido="Autorizado",
        )
        registrar_pedidos(
            "Quirófano",
            [hoy + timedelta(days=4)],
            {
                comida: con_menu_actual([personas[30000001], *equipo_quirofano[1:14]])
                for comida in ("Desayuno", "Almuerzo", "Merienda", "Cena")
            },
            estado_pedido="Confirmado",
        )
        registrar_pedidos(
            "Médicos Internos",
            [hoy + timedelta(days=2), hoy + timedelta(days=4)],
            {
                "Almuerzo": con_menu_actual(personal_por_sector["Médicos Internos"][:11]),
                "Cena": con_menu_actual(personal_por_sector["Médicos Internos"][:9]),
            },
            estado_pedido="Confirmado",
        )
        registrar_pedidos(
            "Pediatría",
            [hoy + timedelta(days=2)],
            {
                "Desayuno": con_menu_actual(personal_por_sector["Pediatría"][:10]),
                "Almuerzo": con_menu_actual(personal_por_sector["Pediatría"][:10]),
            },
            estado_pedido="Confirmado",
        )
        registrar_pedidos(
            "Pediatría",
            [hoy + timedelta(days=3)],
            {"Cena": con_menu_actual(personal_por_sector["Pediatría"][:7])},
            estado_pedido="Rechazado",
            motivo_rechazo="Cobertura reducida por jornada institucional.",
        )
        registrar_pedidos(
            "Laboratorio de Guardia",
            generar_fechas("semanal", hoy + timedelta(days=2), hoy + timedelta(days=23)),
            {
                "Desayuno": con_menu_actual(personal_por_sector["Laboratorio de Guardia"][:8]),
                "Cena": con_menu_actual(personal_por_sector["Laboratorio de Guardia"][:8]),
            },
            estado_pedido="Confirmado",
            periodicidad="semanal",
        )
        registrar_pedidos(
            "Hemoterapia",
            generar_fechas("semanal", hoy + timedelta(days=3), hoy + timedelta(days=17)),
            {"Almuerzo": con_menu_actual(personal_por_sector["Hemoterapia"][:8])},
            estado_pedido="Autorizado",
            periodicidad="semanal",
        )
        registrar_pedidos(
            "Rayos",
            [hoy + timedelta(days=2)],
            {"Almuerzo": con_menu_actual(personal_por_sector["Rayos"][:8])},
            estado_pedido="Confirmado",
        )
        registrar_pedidos(
            "Esterilización",
            [hoy + timedelta(days=3)],
            {"Almuerzo": con_menu_actual(personal_por_sector["Esterilización"][:8])},
            estado_pedido="Confirmado",
        )
        registrar_pedidos(
            "Intendencia",
            generar_fechas("mensual", hoy + timedelta(days=25), hoy + timedelta(days=56)),
            {"Almuerzo": con_menu_actual(personal_por_sector["Intendencia"][:8])},
            estado_pedido="Confirmado",
            periodicidad="mensual",
        )

        # ------------------------------------------------------------------
        # 3. HISTÓRICO: últimos 14 días + últimos 3 meses para reportes y lectura
        # ------------------------------------------------------------------
        def _entregar_historico(
            creadas_por_dia: dict[date, dict[str, list[tuple[Solicitud, bool]]]],
            fraccion_num: int = 3,
            fraccion_den: int = 4,
            tercero_idx: int = 0,
        ) -> None:
            for dia, por_comida in creadas_por_dia.items():
                for c_idx, (comida_nombre, items) in enumerate(por_comida.items()):
                    autorizadas = [s for s, ok in items if ok]
                    corte = (len(autorizadas) * fraccion_num) // fraccion_den
                    a_entregar = autorizadas[:corte]
                    if not a_entregar:
                        continue
                    ventana = _ventana_dia_pasado(dia, configuracion, comida_nombre)
                    instante = _instante_en_ventana(ventana, c_idx, len(por_comida))
                    resp = a_entregar[0].personal
                    if (dia + timedelta(days=c_idx)).day % 2 == 0 and resp.estado:
                        registrar_entrega(a_entregar, instante, responsable=resp)
                    else:
                        registrar_entrega(
                            a_entregar,
                            instante,
                            tercero=terceros_hoy[(tercero_idx + c_idx) % len(terceros_hoy)],
                            operador_email="comedor.noche@hospital.gob.ar",
                        )

        # Últimos 14 días con datos diarios variados para gráficos del mes en curso.
        plan_reciente = (
            ("Quirófano", (-1, -2, -3, -5, -6, -7, -8, -10, -12, -14), 22, "Autorizado"),
            ("Quirófano", (-4,), 12, "Confirmado"),
            ("Quirófano", (-9,), 10, "Rechazado"),
            ("Pediatría", (-1, -2, -4, -7, -10, -13), 12, "Autorizado"),
            ("Pediatría", (-6,), 8, "Rechazado"),
            ("Médicos Internos", (-1, -3, -5, -8, -11, -14), 12, "Autorizado"),
            ("Médicos Internos", (-2,), 10, "Confirmado"),
            ("Neurocirugía", (-1, -4, -7, -11), 10, "Autorizado"),
            ("Laboratorio de Guardia", (-2, -5, -9, -12), 10, "Autorizado"),
            ("Hemoterapia", (-1, -6, -13), 9, "Autorizado"),
            ("Rayos", (-3, -8, -14), 9, "Autorizado"),
            ("Intendencia", (-2, -7, -11), 8, "Autorizado"),
            ("Alimentación", (-1, -5, -10), 8, "Autorizado"),
            ("Esterilización", (-4, -9), 8, "Autorizado"),
            ("Mantenimiento", (-3, -12), 8, "Autorizado"),
        )
        for s_idx, (sector_nombre, offsets, cantidad, estado_ped) in enumerate(plan_reciente):
            dias_hist = [hoy + timedelta(days=offset) for offset in offsets]
            staff = personal_por_sector[sector_nombre][:cantidad]
            comidas_hist = {
                "Desayuno": con_menu_actual(staff),
                "Almuerzo": con_menu_actual(staff),
                "Merienda": con_menu_actual(staff[:max(4, cantidad - 2)]),
                "Cena": con_menu_actual(staff[:max(4, cantidad - 3)]),
            }
            if sector_nombre == "Quirófano" and estado_ped == "Autorizado":
                comidas_hist["Desayuno"].append((personas[30000002], personas[30000002].tipo_menu))
                comidas_hist["Cena"].append((personas[30000004], personas[30000004].tipo_menu))
            creadas_hist = registrar_pedidos(
                sector_nombre,
                dias_hist,
                comidas_hist,
                estado_pedido=estado_ped,
                motivo_rechazo=(
                    "Pedido histórico vencido antes de la confirmación final."
                    if estado_ped == "Rechazado"
                    else None
                ),
                autorizar_fn=(
                    (lambda _c, idx, tot, _p: idx < max(1, tot - 1))
                    if estado_ped == "Autorizado"
                    else None
                ),
            )
            if estado_ped == "Autorizado":
                _entregar_historico(creadas_hist, fraccion_num=3, fraccion_den=4, tercero_idx=s_idx)

        # Almuerzos históricos de Residentes (sin condición) en los últimos 14 días.
        creadas_res_hist = registrar_pedidos(
            "Residentes",
            [hoy - timedelta(days=d) for d in (1, 2, 3, 5, 7, 10, 14)],
            {"Almuerzo": con_menu_actual(residentes_extra[:14])},
            estado_pedido="Autorizado",
        )
        _entregar_historico(creadas_res_hist, fraccion_num=4, fraccion_den=5, tercero_idx=2)

        # Históricos de meses anteriores para evolución semanal y mensual en Reportes.
        mes_anterior = hoy.replace(day=1) - timedelta(days=1)
        primer_mes = mes_anterior.replace(day=1)
        for _ in range(2):
            primer_mes = (primer_mes - timedelta(days=1)).replace(day=1)
        dias_mensual_ped = generar_fechas("mensual", primer_mes, mes_anterior.replace(day=1))
        creadas_mensual = registrar_pedidos(
            "Pediatría",
            dias_mensual_ped,
            {
                "Desayuno": con_menu_actual([
                    personas[30000005], personas[30000006],
                    *personal_por_sector["Pediatría"][1:9],
                ]),
                "Almuerzo": con_menu_actual([
                    personas[30000005], *personal_por_sector["Pediatría"][1:9],
                ]),
            },
            estado_pedido="Autorizado",
            periodicidad="mensual",
        )
        _entregar_historico(creadas_mensual, fraccion_num=1, fraccion_den=1, tercero_idx=1)

        dias_mensual_int = generar_fechas(
            "mensual", primer_mes + timedelta(days=9), mes_anterior.replace(day=10),
        )
        creadas_mensual_int = registrar_pedidos(
            "Médicos Internos",
            dias_mensual_int,
            {"Almuerzo": con_menu_actual(personal_por_sector["Médicos Internos"][:10])},
            estado_pedido="Autorizado",
            periodicidad="mensual",
        )
        _entregar_historico(creadas_mensual_int, fraccion_num=4, fraccion_den=5, tercero_idx=3)

        dias_sem_hist = generar_fechas(
            "semanal", hoy - timedelta(days=35), hoy - timedelta(days=21),
        )
        creadas_sem_hist = registrar_pedidos(
            "Quirófano",
            dias_sem_hist,
            {"Almuerzo": con_menu_actual([personas[30000001], *equipo_quirofano[1:15]])},
            estado_pedido="Autorizado",
            periodicidad="semanal",
        )
        _entregar_historico(creadas_sem_hist, fraccion_num=4, fraccion_den=5, tercero_idx=0)

        # Persona dada de baja visible en históricos (sin colisionar con mensuales).
        dia_historica = hoy - timedelta(days=40)
        if dia_historica.day in (1, 10):
            dia_historica = hoy - timedelta(days=41)
        registrar_pedidos(
            "Pediatría",
            [dia_historica],
            {"Cena": [(historica, menus["General"])]},
            estado_pedido="Autorizado",
        )

        session.commit()
        return created
    except Exception:
        session.rollback()
        raise
