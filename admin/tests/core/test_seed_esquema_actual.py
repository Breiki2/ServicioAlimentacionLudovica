"""Datos iniciales compatibles con pedidos por sector y fecha."""

from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import func, select

from core.auth.services import generar_token_api
from core.configuracion.services import actualizar_configuracion
from core.database import BaseModel, db
from core.models import (
    Autorizacion, Cupo, Entrega, Pedido, Personal, Sector, Solicitud,
    TipoComida, TipoPersonal, User,
)
from core.seed import COMIDA_POR_TURNO, _turno_y_ventanas, seed_database


def _snapshot():
    """Captura todas las filas para detectar cambios al repetir el seed."""
    return {
        table.name: db.session.execute(
            select(table).order_by(*table.primary_key.columns)
        ).all()
        for table in BaseModel.metadata.sorted_tables
    }


def test_seed_nuevo_esquema_e_idempotencia(app):
    """Agrupa comidas, conserva históricos y no duplica ni reasigna retiros."""
    with app.app_context():
        assert seed_database() > 0
        pedidos = db.session.scalars(select(Pedido)).all()
        assert len({(p.sector_id, p.fecha_pedido) for p in pedidos}) == len(pedidos)
        sector = db.session.scalar(select(Sector).where(Sector.nombre == "Quirófano"))
        pedido = db.session.scalar(select(Pedido).where(
            Pedido.sector_id == sector.id, Pedido.fecha_pedido == date.today(),
        ))
        solicitudes = db.session.scalars(select(Solicitud).where(
            Solicitud.pedido_id == pedido.id,
        )).all()
        assert len({s.tipo_comida_id for s in solicitudes}) == 4
        assert any(s.estado is True for s in solicitudes)
        assert all(p.motivo_rechazo for p in pedidos if p.Estado.nombre == "Rechazado")
        assert {p.programacion.periodicidad for p in pedidos} == {
            "diaria", "semanal", "mensual",
        }
        assert db.session.scalar(select(Autorizacion.id).limit(1)) is not None
        entregas = db.session.scalars(select(Entrega)).all()
        assert entregas
        assert all(
            e.responsable_dni and e.responsable_nombre and e.responsable_apellido
            for e in entregas
        )
        for solicitud in db.session.scalars(
            select(Solicitud).where(Solicitud.entrega_id.is_not(None))
        ):
            assert db.session.scalar(select(Autorizacion.autorizada).where(
                Autorizacion.solicitud_id == solicitud.id,
            )) is True
        # Una baja y un retiro editado por el usuario tampoco se reconstruyen.
        pedido.fecha_eliminacion = pedido.fecha_creacion
        entregas[0].responsable_nombre = "Responsable corregido"
        db.session.commit()
        antes = _snapshot()
        assert seed_database() == 0
        assert _snapshot() == antes


def test_seed_revierte_toda_la_carga_si_falla(app, monkeypatch):
    """Un error durante la carga no deja catálogos ni circuitos incompletos."""
    import core.seed as seed

    original = seed._get_or_create

    def fallar(session, model, lookup, **values):
        """Interrumpe después de crear catálogos y usuarios."""
        if model is Solicitud:
            raise ValueError("Fallo de prueba")
        return original(session, model, lookup, **values)

    with app.app_context():
        antes = _snapshot()
        monkeypatch.setattr(seed, "_get_or_create", fallar)
        with pytest.raises(ValueError, match="Fallo de prueba"):
            seed_database()
        assert _snapshot() == antes


@pytest.mark.parametrize(
    "hora,turno_esperado,turnos_futuros",
    [
        (time(0, 5), "Cena", ("Desayuno", "Almuerzo", "Merienda")),
        (time(2, 15), "Cena", ("Desayuno", "Almuerzo", "Merienda")),
        (time(8, 30), "Desayuno", ("Almuerzo", "Merienda", "Cena")),
        (time(12, 30), "Almuerzo", ("Merienda", "Cena")),
        (time(16, 15), "Merienda", ("Cena",)),
        (time(21, 30), "Cena", ()),
    ],
)
def test_seed_adapta_turnos_y_entregas_a_la_hora_actual(
    app, hora, turno_esperado, turnos_futuros,
):
    """Cada franja horaria deja pendientes activos y entregas previas válidas."""
    hoy = date.today()
    momento = datetime.combine(hoy, hora)
    with app.app_context():
        assert seed_database(momento) > 0

        entregas_hoy = db.session.scalars(
            select(Entrega).where(func.date(Entrega.fecha) == hoy)
        ).all()
        assert entregas_hoy
        assert all(e.fecha.date() == hoy and e.fecha <= momento for e in entregas_hoy)
        assert any(e.personal_id is not None for e in entregas_hoy)
        assert any(e.personal_id is None for e in entregas_hoy)

        rows = db.session.execute(
            select(Solicitud, TipoComida.nombre, Autorizacion.autorizada)
            .join(Pedido, Pedido.id == Solicitud.pedido_id)
            .join(TipoComida, TipoComida.id == Solicitud.tipo_comida_id)
            .join(Autorizacion, Autorizacion.solicitud_id == Solicitud.id)
            .where(Pedido.fecha_pedido == hoy, Autorizacion.autorizada.is_(True))
        ).all()
        por_comida = {}
        for solicitud, comida_nombre, _ in rows:
            por_comida.setdefault(comida_nombre, []).append(solicitud)

        activas = por_comida[turno_esperado]
        pendientes_activas = [s for s in activas if s.entrega_id is None]
        entregadas_activas = [s for s in activas if s.entrega_id is not None]
        assert len(pendientes_activas) >= 60
        assert len(entregadas_activas) >= 2

        for futuro in turnos_futuros:
            assert all(s.entrega_id is None for s in por_comida[futuro])

        mariana = db.session.scalar(select(Personal).where(Personal.dni == 30000001))
        assert any(
            s.personal_id == mariana.id and s.entrega_id is None
            for s in activas
        )


def test_seed_volumen_cobertura_e_invariantes_de_dominio(app):
    """Cubre volumen multi-página, Residentes, estados y ausencia de conflictos."""
    hoy = date.today()
    with app.app_context():
        seed_database(datetime.combine(hoy, time(16, 15)))

        assert db.session.scalar(select(func.count(User.id))) >= 25
        assert db.session.scalar(select(func.count(Personal.id))) >= 180
        assert db.session.scalar(select(func.count(Cupo.id))) >= 40
        assert db.session.scalar(
            select(Sector).where(Sector.nombre == "Residentes", Sector.activo.is_(True))
        ) is not None

        estados_hoy = set(db.session.scalars(
            select(Pedido.estado_id).where(Pedido.fecha_pedido == hoy)
        ).all())
        assert len(estados_hoy) == 3  # Confirmado, Autorizado y Rechazado en el día.

        residentes_slots = db.session.execute(
            select(Solicitud.personal_id, Pedido.fecha_pedido, Solicitud.tipo_comida_id)
            .join(Pedido, Pedido.id == Solicitud.pedido_id)
            .join(Personal, Personal.id == Solicitud.personal_id)
            .join(TipoPersonal, TipoPersonal.id == Personal.tipo_personal_id)
            .where(TipoPersonal.nombre == "Residente")
        ).all()
        assert len(residentes_slots) == len(set(residentes_slots))


def test_seed_respeta_horarios_personalizados_y_repite_otro_dia(app):
    """Usa los horarios configurados vigentes y permite volver a correr otro día."""
    hoy = date.today()
    manana = hoy + timedelta(days=1)
    with app.app_context():
        _, errores = actualizar_configuracion(
            10,
            False,
            "",
            horarios_comida={
                "desayuno": ("05:00", "10:00"),
                "almuerzo": ("10:00", "14:00"),
                "merienda": ("14:00", "18:00"),
                "cena": ("18:00", "05:00"),
            },
        )
        assert errores == {}

        # A las 10:30 con horario personalizado, el turno activo debe ser Almuerzo.
        assert seed_database(datetime.combine(hoy, time(10, 30))) > 0
        entregas_por_comida = set(db.session.scalars(
            select(TipoComida.nombre)
            .join(Solicitud, Solicitud.tipo_comida_id == TipoComida.id)
            .join(Pedido, Pedido.id == Solicitud.pedido_id)
            .where(Pedido.fecha_pedido == hoy, Solicitud.entrega_id.is_not(None))
        ).all())
        assert "Almuerzo" in entregas_por_comida
        assert "Merienda" not in entregas_por_comida
        assert "Cena" not in entregas_por_comida

        # Volver a ejecutar al día siguiente agrega faltantes sin romper unicidad.
        agregados_dia_2 = seed_database(datetime.combine(manana, time(10, 30)))
        assert agregados_dia_2 > 0
        pedidos = db.session.scalars(select(Pedido)).all()
        assert len({(p.sector_id, p.fecha_pedido) for p in pedidos}) == len(pedidos)


def test_seed_permite_operar_kiosco_autorizacion_residentes_y_reportes(app):
    """Tras el seed funcionan retiro en kiosco, autorización, residentes y reportes."""
    hoy = date.today()
    with app.app_context():
        seed_database()
        from core.configuracion.services import obtener_configuracion

        turno, _ = _turno_y_ventanas(obtener_configuracion(), datetime.now())
        comida_activa = db.session.scalar(
            select(TipoComida).where(TipoComida.nombre == COMIDA_POR_TURNO[turno])
        )
        comedor = db.session.scalar(
            select(User).where(User.email == "comedor@hospital.gob.ar")
        )
        alim = db.session.scalar(
            select(User).where(User.email == "alimentacion@hospital.gob.ar")
        )
        h_com = {"Authorization": f"Bearer {generar_token_api(comedor, app.config['SECRET_KEY'])}"}
        h_ali = {"Authorization": f"Bearer {generar_token_api(alim, app.config['SECRET_KEY'])}"}
        client = app.test_client()

        mariana = db.session.scalar(select(Personal).where(Personal.dni == 30000001))
        andres = db.session.scalar(select(Personal).where(Personal.dni == 30000002))

        # 1. Kiosco: búsqueda paginada y retiro grupal en el turno activo.
        resp_meals = client.get(
            "/api/authorized-meals",
            query_string={"fecha": hoy.isoformat(), "tipo_comida_id": comida_activa.id},
            headers=h_com,
        )
        assert resp_meals.status_code == 200
        assert resp_meals.json["paginacion"]["total_paginas"] > 1

        resp_retiro = client.post(
            "/api/deliveries",
            json={
                "personas": [
                    {"personal_id": mariana.id, "comidas": [comida_activa.id]},
                    {"personal_id": andres.id, "comidas": [comida_activa.id]},
                ],
                "responsable": {"personal_id": mariana.id},
            },
            headers=h_com,
        )
        assert resp_retiro.status_code == 201, resp_retiro.json

        # 2. Autorización: pedido pendiente de hoy (Médicos Internos) y corrección (Alimentación).
        internos = db.session.scalar(select(Sector).where(Sector.nombre == "Médicos Internos"))
        pedido_int = db.session.scalar(
            select(Pedido).where(Pedido.sector_id == internos.id, Pedido.fecha_pedido == hoy)
        )
        det_int = client.get(f"/api/authorizations/{pedido_int.id}", headers=h_ali)
        assert det_int.status_code == 200
        aut_int = client.put(
            f"/api/authorizations/{pedido_int.id}",
            json={
                "fecha_modificacion": det_int.json["pedido"]["fecha_modificacion"],
                "solicitudes": [
                    {"solicitud_id": s["solicitud_id"], "autorizada": True}
                    for s in det_int.json["pedido"]["solicitudes"]
                ],
            },
            headers=h_ali,
        )
        assert aut_int.status_code == 200, aut_int.json

        alimentacion = db.session.scalar(select(Sector).where(Sector.nombre == "Alimentación"))
        pedido_ali = db.session.scalar(
            select(Pedido).where(Pedido.sector_id == alimentacion.id, Pedido.fecha_pedido == hoy)
        )
        det_ali = client.get(f"/api/authorizations/{pedido_ali.id}", headers=h_ali)
        assert det_ali.json["pedido"]["tiene_entregas"] is False

        # 3. Residentes: genera pendientes y reporta omitidos existentes hoy.
        resp_res = client.post(
            "/api/resident-lunches",
            json={"fecha_inicio": hoy.isoformat(), "fecha_fin": hoy.isoformat(), "excluidos": []},
            headers=h_ali,
        )
        assert resp_res.status_code == 201, resp_res.json
        assert resp_res.json["generados"] > 0
        assert len(resp_res.json["omitidos"]) > 0

        # 4. Reportes del mes en curso con datos de todos los sectores.
        resp_rep = client.get(
            "/api/summaries/reports",
            query_string={
                "fecha_desde": hoy.replace(day=1).isoformat(),
                "fecha_hasta": hoy.isoformat(),
                "agrupamiento": "sector",
            },
            headers=h_ali,
        )
        assert resp_rep.status_code == 200
        assert resp_rep.json["pedidas"] > 0
        assert len(resp_rep.json["grupos"]) == 12


def test_seed_entregas_hoy_coherentes_paginadas_y_agrupadas(app):
    """Cada entrega es de un solo sector, pagina >1 desde el primer turno y agrupa."""
    hoy = date.today()
    with app.app_context():
        seed_database(datetime.combine(hoy, time(8, 30)))
        entregas_hoy = db.session.scalars(
            select(Entrega).where(func.date(Entrega.fecha) == hoy)
        ).all()
        assert len(entregas_hoy) >= 12
        assert any(len(e.solicitudes) == 1 for e in entregas_hoy)
        assert any(len(e.solicitudes) >= 2 and e.personal_id is not None for e in entregas_hoy)
        assert any(e.personal_id is None for e in entregas_hoy)
        for entrega in entregas_hoy:
            assert len({s.pedido.sector_id for s in entrega.solicitudes}) == 1

        comedor = db.session.scalar(
            select(User).where(User.email == "comedor@hospital.gob.ar")
        )
        headers = {
            "Authorization": f"Bearer {generar_token_api(comedor, app.config['SECRET_KEY'])}"
        }
        client = app.test_client()

        resp_del = client.get(
            "/api/deliveries",
            query_string={"fecha": hoy.isoformat()},
            headers=headers,
        )
        assert resp_del.status_code == 200
        assert resp_del.json["paginacion"]["total_paginas"] >= 2
        assert any(len(g["entregas"]) >= 2 for g in resp_del.json["responsables"])

        resp_dni7 = client.get(
            "/api/authorized-meals",
            query_string={"fecha": hoy.isoformat(), "dni": "9123456"},
            headers=headers,
        )
        assert resp_dni7.status_code == 200
        assert len(resp_dni7.json["comidas"]) == 4
        assert all(not c["entregada"] for c in resp_dni7.json["comidas"])


def test_seed_madrugada_con_huecos_y_fechas_con_zona_horaria(app):
    """No adelanta entregas futuras si hay huecos y acepta datetimes con tzinfo."""
    hoy = date.today()
    with app.app_context():
        from core.configuracion.services import obtener_configuracion

        cfg = obtener_configuracion()
        cfg.hora_inicio_desayuno, cfg.hora_fin_desayuno = time(7, 0), time(9, 0)
        cfg.hora_inicio_almuerzo, cfg.hora_fin_almuerzo = time(12, 0), time(14, 0)
        cfg.hora_inicio_merienda, cfg.hora_fin_merienda = time(16, 0), time(18, 0)
        cfg.hora_inicio_cena, cfg.hora_fin_cena = time(20, 0), time(22, 0)

        turno, ventanas = _turno_y_ventanas(cfg, datetime.combine(hoy, time(5, 0)))
        assert turno == "cena"
        assert ventanas["Desayuno"] is None
        assert ventanas["Almuerzo"] is None
        assert ventanas["Merienda"] is None
        assert ventanas["Cena"] == (
            datetime.combine(hoy, time(0, 0)),
            datetime.combine(hoy, time(5, 0)),
        )

        # Acepta datetime con zona horaria y mantiene autorizacion <= entrega.
        ahora_tz = datetime.combine(
            hoy, time(0, 4), tzinfo=ZoneInfo("America/Argentina/Buenos_Aires")
        )
        fecha_local = ahora_tz.astimezone().date()
        assert seed_database(ahora_tz) > 0
        entregas_fecha = db.session.scalars(
            select(Entrega).where(func.date(Entrega.fecha) == fecha_local)
        ).all()
        assert entregas_fecha
        for entrega in entregas_fecha:
            for sol in entrega.solicitudes:
                aut = db.session.scalar(
                    select(Autorizacion).where(Autorizacion.solicitud_id == sol.id)
                )
                assert aut.fecha_autorizacion <= entrega.fecha


def test_seed_acepta_utc_tzinfo_sin_excepciones(app):
    """Normaliza datetimes en UTC sin lanzar TypeError."""
    with app.app_context():
        ahora_utc = datetime.combine(date.today(), time(14, 0), tzinfo=timezone.utc)
        assert seed_database(ahora_utc) > 0
        assert seed_database(ahora_utc) == 0
