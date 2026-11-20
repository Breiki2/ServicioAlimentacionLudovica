-- Proyecto Ludovica: carga idempotente de esquema y datos de demostración (equivalente SQL de `flask seed-db`).
-- Puede ejecutarse en pgAdmin sobre una base de producción que YA tiene las tablas creadas (o sobre una base vacía).
-- Conserva registros existentes (incluidos bloqueados o dados de baja lógica), calcula fechas relativas al día
-- de ejecución y sincroniza las secuencias al finalizar.
-- Cuentas públicas de prueba: alimentacion@hospital.gob.ar / demo1234;
-- admin@hospital.gob.ar / admin1234; comedor@hospital.gob.ar / demo1234.

BEGIN;

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', 'public, pg_catalog', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

-- =============================================================================
-- 1. Esquema idempotente (como BaseModel.metadata.create_all en seed_database)
-- =============================================================================

CREATE TABLE IF NOT EXISTS public.autorizaciones (
    id integer NOT NULL,
    autorizada boolean NOT NULL,
    fecha_autorizacion timestamp without time zone,
    solicitud_id integer NOT NULL,
    user_id integer
);

CREATE SEQUENCE IF NOT EXISTS public.autorizaciones_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.autorizaciones_id_seq OWNED BY public.autorizaciones.id;
ALTER TABLE ONLY public.autorizaciones ALTER COLUMN id SET DEFAULT nextval('public.autorizaciones_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.configuracion (
    id integer NOT NULL,
    elementos_por_pagina integer NOT NULL,
    modo_mantenimiento boolean NOT NULL,
    mensaje_mantenimiento character varying(255) NOT NULL,
    hora_corte_pedidos time without time zone NOT NULL,
    hora_inicio_desayuno time without time zone NOT NULL,
    hora_fin_desayuno time without time zone NOT NULL,
    hora_inicio_almuerzo time without time zone NOT NULL,
    hora_fin_almuerzo time without time zone NOT NULL,
    hora_inicio_merienda time without time zone NOT NULL,
    hora_fin_merienda time without time zone NOT NULL,
    hora_inicio_cena time without time zone NOT NULL,
    hora_fin_cena time without time zone NOT NULL,
    fecha_creacion timestamp with time zone NOT NULL,
    fecha_modificacion timestamp with time zone NOT NULL,
    CONSTRAINT ck_configuracion_id_unico CHECK ((id = 1)),
    CONSTRAINT ck_configuracion_paginacion_rango CHECK (((elementos_por_pagina >= 1) AND (elementos_por_pagina <= 25)))
);

CREATE TABLE IF NOT EXISTS public.cupos (
    id integer NOT NULL,
    cantidad integer NOT NULL,
    sector_id integer NOT NULL,
    tipo_comida_id integer NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.cupos_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.cupos_id_seq OWNED BY public.cupos.id;
ALTER TABLE ONLY public.cupos ALTER COLUMN id SET DEFAULT nextval('public.cupos_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.entregas (
    id integer NOT NULL,
    fecha timestamp with time zone NOT NULL,
    personal_id integer,
    responsable_dni character varying(20) NOT NULL,
    responsable_nombre character varying(50) NOT NULL,
    responsable_apellido character varying(50) NOT NULL,
    usuario_id integer NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.entregas_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.entregas_id_seq OWNED BY public.entregas.id;
ALTER TABLE ONLY public.entregas ALTER COLUMN id SET DEFAULT nextval('public.entregas_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.estados (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.estados_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.estados_id_seq OWNED BY public.estados.id;
ALTER TABLE ONLY public.estados ALTER COLUMN id SET DEFAULT nextval('public.estados_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.jefes_sector (
    usuario_id integer NOT NULL,
    sector_id integer NOT NULL
);

CREATE TABLE IF NOT EXISTS public.operaciones (
    id integer NOT NULL,
    user_id integer NOT NULL,
    tipo_operacion_id integer NOT NULL,
    fecha_creacion timestamp with time zone NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.operaciones_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.operaciones_id_seq OWNED BY public.operaciones.id;
ALTER TABLE ONLY public.operaciones ALTER COLUMN id SET DEFAULT nextval('public.operaciones_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.pedidos (
    id integer NOT NULL,
    fecha_pedido date NOT NULL,
    programacion_id integer,
    sector_id integer NOT NULL,
    usuario_id integer NOT NULL,
    estado_id integer NOT NULL,
    motivo_rechazo character varying(255),
    fecha_eliminacion timestamp with time zone,
    fecha_creacion timestamp with time zone NOT NULL,
    fecha_modificacion timestamp with time zone NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.pedidos_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.pedidos_id_seq OWNED BY public.pedidos.id;
ALTER TABLE ONLY public.pedidos ALTER COLUMN id SET DEFAULT nextval('public.pedidos_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.permisos (
    id integer NOT NULL,
    descripcion character varying(50) NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.permisos_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.permisos_id_seq OWNED BY public.permisos.id;
ALTER TABLE ONLY public.permisos ALTER COLUMN id SET DEFAULT nextval('public.permisos_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.personal (
    id integer NOT NULL,
    dni integer NOT NULL,
    nombre character varying(50) NOT NULL,
    apellido character varying(50) NOT NULL,
    estado boolean NOT NULL,
    tipo_personal_id integer NOT NULL,
    tipo_menu_id integer NOT NULL,
    sector_id integer,
    fecha_creacion timestamp with time zone NOT NULL,
    fecha_modificacion timestamp with time zone NOT NULL,
    fecha_eliminacion timestamp with time zone
);

CREATE SEQUENCE IF NOT EXISTS public.personal_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.personal_id_seq OWNED BY public.personal.id;
ALTER TABLE ONLY public.personal ALTER COLUMN id SET DEFAULT nextval('public.personal_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.programaciones_pedidos (
    id integer NOT NULL,
    periodicidad character varying(10) NOT NULL,
    fecha_inicio date NOT NULL,
    fecha_fin date NOT NULL,
    sector_id integer NOT NULL,
    usuario_id integer NOT NULL,
    fecha_creacion timestamp with time zone NOT NULL,
    CONSTRAINT ck_programaciones_pedidos_periodicidad CHECK (((periodicidad)::text = ANY ((ARRAY['diaria'::character varying, 'semanal'::character varying, 'mensual'::character varying])::text[]))),
    CONSTRAINT ck_programaciones_pedidos_rango_fechas CHECK ((fecha_inicio <= fecha_fin))
);

CREATE SEQUENCE IF NOT EXISTS public.programaciones_pedidos_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.programaciones_pedidos_id_seq OWNED BY public.programaciones_pedidos.id;
ALTER TABLE ONLY public.programaciones_pedidos ALTER COLUMN id SET DEFAULT nextval('public.programaciones_pedidos_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.roles (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.roles_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.roles_id_seq OWNED BY public.roles.id;
ALTER TABLE ONLY public.roles ALTER COLUMN id SET DEFAULT nextval('public.roles_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.sectores (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL,
    descripcion character varying(255) NOT NULL,
    activo boolean NOT NULL,
    fecha_creacion timestamp with time zone NOT NULL,
    fecha_modificacion timestamp with time zone NOT NULL,
    fecha_eliminacion timestamp with time zone
);

CREATE SEQUENCE IF NOT EXISTS public.sectores_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.sectores_id_seq OWNED BY public.sectores.id;
ALTER TABLE ONLY public.sectores ALTER COLUMN id SET DEFAULT nextval('public.sectores_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.solicitudes (
    id integer NOT NULL,
    pedido_id integer NOT NULL,
    personal_id integer NOT NULL,
    tipo_comida_id integer NOT NULL,
    entrega_id integer,
    tipo_menu_id integer NOT NULL,
    estado boolean,
    fecha_eliminacion timestamp with time zone
);

CREATE SEQUENCE IF NOT EXISTS public.solicitudes_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.solicitudes_id_seq OWNED BY public.solicitudes.id;
ALTER TABLE ONLY public.solicitudes ALTER COLUMN id SET DEFAULT nextval('public.solicitudes_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.tipos_comida (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.tipos_comida_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.tipos_comida_id_seq OWNED BY public.tipos_comida.id;
ALTER TABLE ONLY public.tipos_comida ALTER COLUMN id SET DEFAULT nextval('public.tipos_comida_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.tipos_menu (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL,
    activo boolean NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.tipos_menu_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.tipos_menu_id_seq OWNED BY public.tipos_menu.id;
ALTER TABLE ONLY public.tipos_menu ALTER COLUMN id SET DEFAULT nextval('public.tipos_menu_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.tipos_operacion (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.tipos_operacion_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.tipos_operacion_id_seq OWNED BY public.tipos_operacion.id;
ALTER TABLE ONLY public.tipos_operacion ALTER COLUMN id SET DEFAULT nextval('public.tipos_operacion_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.tipos_personal (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL
);

CREATE SEQUENCE IF NOT EXISTS public.tipos_personal_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.tipos_personal_id_seq OWNED BY public.tipos_personal.id;
ALTER TABLE ONLY public.tipos_personal ALTER COLUMN id SET DEFAULT nextval('public.tipos_personal_id_seq'::regclass);

CREATE TABLE IF NOT EXISTS public.tokens_revocados (
    jti character varying(36) NOT NULL,
    expiracion timestamp with time zone NOT NULL
);

CREATE TABLE IF NOT EXISTS public.users (
    id integer NOT NULL,
    dni integer NOT NULL,
    email character varying(255) NOT NULL,
    password_hash character varying(255) NOT NULL,
    activo boolean NOT NULL,
    nombre character varying(50) NOT NULL,
    apellido character varying(50) NOT NULL,
    rol_id integer NOT NULL,
    fecha_creacion timestamp with time zone NOT NULL,
    fecha_modificacion timestamp with time zone NOT NULL,
    fecha_eliminacion timestamp with time zone
);

CREATE SEQUENCE IF NOT EXISTS public.users_id_seq
    AS integer START WITH 1 INCREMENT BY 1 NO MINVALUE NO MAXVALUE CACHE 1;
ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;
ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);

-- Constraints (solo si no existen en la base actual)
DO $$
DECLARE
    r RECORD;
BEGIN
    FOR r IN SELECT * FROM (VALUES
        ('autorizaciones_pkey', 'ALTER TABLE ONLY public.autorizaciones ADD CONSTRAINT autorizaciones_pkey PRIMARY KEY (id)'),
        ('configuracion_pkey', 'ALTER TABLE ONLY public.configuracion ADD CONSTRAINT configuracion_pkey PRIMARY KEY (id)'),
        ('cupos_pkey', 'ALTER TABLE ONLY public.cupos ADD CONSTRAINT cupos_pkey PRIMARY KEY (id)'),
        ('entregas_pkey', 'ALTER TABLE ONLY public.entregas ADD CONSTRAINT entregas_pkey PRIMARY KEY (id)'),
        ('estados_pkey', 'ALTER TABLE ONLY public.estados ADD CONSTRAINT estados_pkey PRIMARY KEY (id)'),
        ('jefes_sector_pkey', 'ALTER TABLE ONLY public.jefes_sector ADD CONSTRAINT jefes_sector_pkey PRIMARY KEY (usuario_id)'),
        ('operaciones_pkey', 'ALTER TABLE ONLY public.operaciones ADD CONSTRAINT operaciones_pkey PRIMARY KEY (id)'),
        ('pedidos_pkey', 'ALTER TABLE ONLY public.pedidos ADD CONSTRAINT pedidos_pkey PRIMARY KEY (id)'),
        ('permisos_pkey', 'ALTER TABLE ONLY public.permisos ADD CONSTRAINT permisos_pkey PRIMARY KEY (id)'),
        ('personal_pkey', 'ALTER TABLE ONLY public.personal ADD CONSTRAINT personal_pkey PRIMARY KEY (id)'),
        ('programaciones_pedidos_pkey', 'ALTER TABLE ONLY public.programaciones_pedidos ADD CONSTRAINT programaciones_pedidos_pkey PRIMARY KEY (id)'),
        ('roles_pkey', 'ALTER TABLE ONLY public.roles ADD CONSTRAINT roles_pkey PRIMARY KEY (id)'),
        ('sectores_pkey', 'ALTER TABLE ONLY public.sectores ADD CONSTRAINT sectores_pkey PRIMARY KEY (id)'),
        ('solicitudes_pkey', 'ALTER TABLE ONLY public.solicitudes ADD CONSTRAINT solicitudes_pkey PRIMARY KEY (id)'),
        ('tipos_comida_pkey', 'ALTER TABLE ONLY public.tipos_comida ADD CONSTRAINT tipos_comida_pkey PRIMARY KEY (id)'),
        ('tipos_menu_nombre_key', 'ALTER TABLE ONLY public.tipos_menu ADD CONSTRAINT tipos_menu_nombre_key UNIQUE (nombre)'),
        ('tipos_menu_pkey', 'ALTER TABLE ONLY public.tipos_menu ADD CONSTRAINT tipos_menu_pkey PRIMARY KEY (id)'),
        ('tipos_operacion_nombre_key', 'ALTER TABLE ONLY public.tipos_operacion ADD CONSTRAINT tipos_operacion_nombre_key UNIQUE (nombre)'),
        ('tipos_operacion_pkey', 'ALTER TABLE ONLY public.tipos_operacion ADD CONSTRAINT tipos_operacion_pkey PRIMARY KEY (id)'),
        ('tipos_personal_nombre_key', 'ALTER TABLE ONLY public.tipos_personal ADD CONSTRAINT tipos_personal_nombre_key UNIQUE (nombre)'),
        ('tipos_personal_pkey', 'ALTER TABLE ONLY public.tipos_personal ADD CONSTRAINT tipos_personal_pkey PRIMARY KEY (id)'),
        ('tokens_revocados_pkey', 'ALTER TABLE ONLY public.tokens_revocados ADD CONSTRAINT tokens_revocados_pkey PRIMARY KEY (jti)'),
        ('uq_cupo_sector_comida', 'ALTER TABLE ONLY public.cupos ADD CONSTRAINT uq_cupo_sector_comida UNIQUE (sector_id, tipo_comida_id)'),
        ('users_pkey', 'ALTER TABLE ONLY public.users ADD CONSTRAINT users_pkey PRIMARY KEY (id)'),
        ('autorizaciones_solicitud_id_fkey', 'ALTER TABLE ONLY public.autorizaciones ADD CONSTRAINT autorizaciones_solicitud_id_fkey FOREIGN KEY (solicitud_id) REFERENCES public.solicitudes(id)'),
        ('autorizaciones_user_id_fkey', 'ALTER TABLE ONLY public.autorizaciones ADD CONSTRAINT autorizaciones_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id)'),
        ('cupos_sector_id_fkey', 'ALTER TABLE ONLY public.cupos ADD CONSTRAINT cupos_sector_id_fkey FOREIGN KEY (sector_id) REFERENCES public.sectores(id)'),
        ('cupos_tipo_comida_id_fkey', 'ALTER TABLE ONLY public.cupos ADD CONSTRAINT cupos_tipo_comida_id_fkey FOREIGN KEY (tipo_comida_id) REFERENCES public.tipos_comida(id)'),
        ('entregas_personal_id_fkey', 'ALTER TABLE ONLY public.entregas ADD CONSTRAINT entregas_personal_id_fkey FOREIGN KEY (personal_id) REFERENCES public.personal(id)'),
        ('entregas_usuario_id_fkey', 'ALTER TABLE ONLY public.entregas ADD CONSTRAINT entregas_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.users(id)'),
        ('jefes_sector_sector_id_fkey', 'ALTER TABLE ONLY public.jefes_sector ADD CONSTRAINT jefes_sector_sector_id_fkey FOREIGN KEY (sector_id) REFERENCES public.sectores(id)'),
        ('jefes_sector_usuario_id_fkey', 'ALTER TABLE ONLY public.jefes_sector ADD CONSTRAINT jefes_sector_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.users(id)'),
        ('operaciones_tipo_operacion_id_fkey', 'ALTER TABLE ONLY public.operaciones ADD CONSTRAINT operaciones_tipo_operacion_id_fkey FOREIGN KEY (tipo_operacion_id) REFERENCES public.tipos_operacion(id)'),
        ('operaciones_user_id_fkey', 'ALTER TABLE ONLY public.operaciones ADD CONSTRAINT operaciones_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id)'),
        ('pedidos_estado_id_fkey', 'ALTER TABLE ONLY public.pedidos ADD CONSTRAINT pedidos_estado_id_fkey FOREIGN KEY (estado_id) REFERENCES public.estados(id)'),
        ('pedidos_programacion_id_fkey', 'ALTER TABLE ONLY public.pedidos ADD CONSTRAINT pedidos_programacion_id_fkey FOREIGN KEY (programacion_id) REFERENCES public.programaciones_pedidos(id)'),
        ('pedidos_sector_id_fkey', 'ALTER TABLE ONLY public.pedidos ADD CONSTRAINT pedidos_sector_id_fkey FOREIGN KEY (sector_id) REFERENCES public.sectores(id)'),
        ('pedidos_usuario_id_fkey', 'ALTER TABLE ONLY public.pedidos ADD CONSTRAINT pedidos_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.users(id)'),
        ('personal_sector_id_fkey', 'ALTER TABLE ONLY public.personal ADD CONSTRAINT personal_sector_id_fkey FOREIGN KEY (sector_id) REFERENCES public.sectores(id)'),
        ('personal_tipo_menu_id_fkey', 'ALTER TABLE ONLY public.personal ADD CONSTRAINT personal_tipo_menu_id_fkey FOREIGN KEY (tipo_menu_id) REFERENCES public.tipos_menu(id)'),
        ('personal_tipo_personal_id_fkey', 'ALTER TABLE ONLY public.personal ADD CONSTRAINT personal_tipo_personal_id_fkey FOREIGN KEY (tipo_personal_id) REFERENCES public.tipos_personal(id)'),
        ('programaciones_pedidos_sector_id_fkey', 'ALTER TABLE ONLY public.programaciones_pedidos ADD CONSTRAINT programaciones_pedidos_sector_id_fkey FOREIGN KEY (sector_id) REFERENCES public.sectores(id)'),
        ('programaciones_pedidos_usuario_id_fkey', 'ALTER TABLE ONLY public.programaciones_pedidos ADD CONSTRAINT programaciones_pedidos_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.users(id)'),
        ('solicitudes_entrega_id_fkey', 'ALTER TABLE ONLY public.solicitudes ADD CONSTRAINT solicitudes_entrega_id_fkey FOREIGN KEY (entrega_id) REFERENCES public.entregas(id)'),
        ('solicitudes_pedido_id_fkey', 'ALTER TABLE ONLY public.solicitudes ADD CONSTRAINT solicitudes_pedido_id_fkey FOREIGN KEY (pedido_id) REFERENCES public.pedidos(id)'),
        ('solicitudes_personal_id_fkey', 'ALTER TABLE ONLY public.solicitudes ADD CONSTRAINT solicitudes_personal_id_fkey FOREIGN KEY (personal_id) REFERENCES public.personal(id)'),
        ('solicitudes_tipo_comida_id_fkey', 'ALTER TABLE ONLY public.solicitudes ADD CONSTRAINT solicitudes_tipo_comida_id_fkey FOREIGN KEY (tipo_comida_id) REFERENCES public.tipos_comida(id)'),
        ('solicitudes_tipo_menu_id_fkey', 'ALTER TABLE ONLY public.solicitudes ADD CONSTRAINT solicitudes_tipo_menu_id_fkey FOREIGN KEY (tipo_menu_id) REFERENCES public.tipos_menu(id)'),
        ('users_rol_id_fkey', 'ALTER TABLE ONLY public.users ADD CONSTRAINT users_rol_id_fkey FOREIGN KEY (rol_id) REFERENCES public.roles(id)')
    ) AS t(conname, ddl)
    LOOP
        IF NOT EXISTS (
            SELECT 1 FROM pg_catalog.pg_constraint c
            JOIN pg_catalog.pg_namespace n ON n.oid = c.connamespace
            WHERE n.nspname = 'public' AND c.conname = r.conname
        ) THEN
            EXECUTE r.ddl;
        END IF;
    END LOOP;
END $$;

CREATE UNIQUE INDEX IF NOT EXISTS uq_pedido_sector_fecha_activo ON public.pedidos USING btree (sector_id, fecha_pedido) WHERE (fecha_eliminacion IS NULL);
CREATE UNIQUE INDEX IF NOT EXISTS uq_personal_dni_activo ON public.personal USING btree (dni) WHERE (fecha_eliminacion IS NULL);
CREATE UNIQUE INDEX IF NOT EXISTS uq_sector_nombre_activo ON public.sectores USING btree (lower((nombre)::text)) WHERE (fecha_eliminacion IS NULL);
CREATE UNIQUE INDEX IF NOT EXISTS uq_solicitud_pedido_persona_comida_activa ON public.solicitudes USING btree (pedido_id, personal_id, tipo_comida_id) WHERE (fecha_eliminacion IS NULL);
CREATE UNIQUE INDEX IF NOT EXISTS uq_user_dni_activo ON public.users USING btree (dni) WHERE (fecha_eliminacion IS NULL);
CREATE UNIQUE INDEX IF NOT EXISTS uq_user_email_activo ON public.users USING btree (lower((email)::text)) WHERE (fecha_eliminacion IS NULL);

-- =============================================================================
-- 2. Sincronización previa de secuencias (evita colisiones si ya hay filas)
-- =============================================================================

SELECT pg_catalog.setval('public.autorizaciones_id_seq', COALESCE((SELECT MAX(id) FROM public.autorizaciones), 1), (SELECT COUNT(*) > 0 FROM public.autorizaciones));
SELECT pg_catalog.setval('public.cupos_id_seq', COALESCE((SELECT MAX(id) FROM public.cupos), 1), (SELECT COUNT(*) > 0 FROM public.cupos));
SELECT pg_catalog.setval('public.entregas_id_seq', COALESCE((SELECT MAX(id) FROM public.entregas), 1), (SELECT COUNT(*) > 0 FROM public.entregas));
SELECT pg_catalog.setval('public.estados_id_seq', COALESCE((SELECT MAX(id) FROM public.estados), 1), (SELECT COUNT(*) > 0 FROM public.estados));
SELECT pg_catalog.setval('public.operaciones_id_seq', COALESCE((SELECT MAX(id) FROM public.operaciones), 1), (SELECT COUNT(*) > 0 FROM public.operaciones));
SELECT pg_catalog.setval('public.pedidos_id_seq', COALESCE((SELECT MAX(id) FROM public.pedidos), 1), (SELECT COUNT(*) > 0 FROM public.pedidos));
SELECT pg_catalog.setval('public.permisos_id_seq', COALESCE((SELECT MAX(id) FROM public.permisos), 1), (SELECT COUNT(*) > 0 FROM public.permisos));
SELECT pg_catalog.setval('public.personal_id_seq', COALESCE((SELECT MAX(id) FROM public.personal), 1), (SELECT COUNT(*) > 0 FROM public.personal));
SELECT pg_catalog.setval('public.programaciones_pedidos_id_seq', COALESCE((SELECT MAX(id) FROM public.programaciones_pedidos), 1), (SELECT COUNT(*) > 0 FROM public.programaciones_pedidos));
SELECT pg_catalog.setval('public.roles_id_seq', COALESCE((SELECT MAX(id) FROM public.roles), 1), (SELECT COUNT(*) > 0 FROM public.roles));
SELECT pg_catalog.setval('public.sectores_id_seq', COALESCE((SELECT MAX(id) FROM public.sectores), 1), (SELECT COUNT(*) > 0 FROM public.sectores));
SELECT pg_catalog.setval('public.solicitudes_id_seq', COALESCE((SELECT MAX(id) FROM public.solicitudes), 1), (SELECT COUNT(*) > 0 FROM public.solicitudes));
SELECT pg_catalog.setval('public.tipos_comida_id_seq', COALESCE((SELECT MAX(id) FROM public.tipos_comida), 1), (SELECT COUNT(*) > 0 FROM public.tipos_comida));
SELECT pg_catalog.setval('public.tipos_menu_id_seq', COALESCE((SELECT MAX(id) FROM public.tipos_menu), 1), (SELECT COUNT(*) > 0 FROM public.tipos_menu));
SELECT pg_catalog.setval('public.tipos_operacion_id_seq', COALESCE((SELECT MAX(id) FROM public.tipos_operacion), 1), (SELECT COUNT(*) > 0 FROM public.tipos_operacion));
SELECT pg_catalog.setval('public.tipos_personal_id_seq', COALESCE((SELECT MAX(id) FROM public.tipos_personal), 1), (SELECT COUNT(*) > 0 FROM public.tipos_personal));
SELECT pg_catalog.setval('public.users_id_seq', COALESCE((SELECT MAX(id) FROM public.users), 1), (SELECT COUNT(*) > 0 FROM public.users));

-- =============================================================================
-- =============================================================================
-- 3. Carga idempotente de catálogos, personal y circuito de comidas (seed-db)
--    Equivalente SQL de admin/src/core/seed.py (fechas relativas a CURRENT_DATE)
-- =============================================================================

CREATE OR REPLACE FUNCTION pg_temp._seed_generar_fechas(
    p_periodicidad text,
    p_inicio date,
    p_fin date
) RETURNS date[]
LANGUAGE plpgsql
AS $$
DECLARE
    v_fechas date[] := ARRAY[]::date[];
    v_actual date := p_inicio;
    v_meses integer := 0;
    v_dia_obj integer := EXTRACT(DAY FROM p_inicio)::integer;
    v_base date;
    v_ultimo_dia integer;
BEGIN
    IF p_fin < p_inicio THEN
        RETURN v_fechas;
    END IF;
    IF p_periodicidad = 'diaria' THEN
        WHILE v_actual <= p_fin LOOP
            v_fechas := array_append(v_fechas, v_actual);
            v_actual := v_actual + 1;
        END LOOP;
    ELSIF p_periodicidad = 'semanal' THEN
        WHILE v_actual <= p_fin LOOP
            v_fechas := array_append(v_fechas, v_actual);
            v_actual := v_actual + 7;
        END LOOP;
    ELSE
        -- mensual: conserva el día objetivo o el último día del mes
        WHILE v_actual <= p_fin LOOP
            v_fechas := array_append(v_fechas, v_actual);
            v_meses := v_meses + 1;
            v_base := (date_trunc('month', p_inicio)::date + (v_meses || ' month')::interval)::date;
            v_ultimo_dia := EXTRACT(DAY FROM (date_trunc('month', v_base) + interval '1 month - 1 day'))::integer;
            v_actual := v_base + (LEAST(v_dia_obj, v_ultimo_dia) - 1);
        END LOOP;
    END IF;
    RETURN v_fechas;
END;
$$;

CREATE OR REPLACE FUNCTION pg_temp._seed_instante_en_ventana(
    p_inicio timestamp without time zone,
    p_fin timestamp without time zone,
    p_pos integer,
    p_total integer
) RETURNS timestamp without time zone
LANGUAGE plpgsql
AS $$
DECLARE
    v_seg integer;
    v_desp integer;
BEGIN
    IF p_fin <= p_inicio OR p_total <= 0 THEN
        RETURN p_fin;
    END IF;
    v_seg := FLOOR(EXTRACT(EPOCH FROM (p_fin - p_inicio)))::integer;
    v_desp := (v_seg * (p_pos + 1)) / (p_total + 1);
    RETURN p_inicio + (v_desp || ' seconds')::interval;
END;
$$;

CREATE OR REPLACE FUNCTION pg_temp._seed_ventana_dia_pasado(
    p_dia date,
    p_comida text,
    p_horarios jsonb
) RETURNS TABLE(v_ini timestamp without time zone, v_fin timestamp without time zone)
LANGUAGE plpgsql
AS $$
DECLARE
    v_turno text := lower(p_comida);
    v_h_ini time := (p_horarios->v_turno->>'inicio')::time;
    v_h_fin time := (p_horarios->v_turno->>'fin')::time;
BEGIN
    v_ini := p_dia + v_h_ini;
    IF v_h_fin > v_h_ini THEN
        v_fin := (p_dia + v_h_fin) - interval '1 minute';
    ELSE
        v_fin := p_dia + time '23:30:00';
    END IF;
    IF v_fin < v_ini THEN
        v_fin := v_ini;
    END IF;
    RETURN NEXT;
END;
$$;

CREATE OR REPLACE FUNCTION pg_temp._seed_registrar_entrega(
    p_sol_ids integer[],
    p_instante timestamp without time zone,
    p_resp_personal_id integer,
    p_tercero_dni text,
    p_tercero_nombre text,
    p_tercero_apellido text,
    p_operador_email text
) RETURNS integer
LANGUAGE plpgsql
AS $$
DECLARE
    v_comedor_id integer;
    v_comedor_activo boolean;
    v_comedor_elim timestamp with time zone;
    v_dni_resp text;
    v_nom_resp text;
    v_ape_resp text;
    v_pers_resp_id integer;
    v_pers_estado boolean;
    v_pers_elim timestamp with time zone;
    v_entrega_id integer;
    v_sid integer;
BEGIN
    IF p_sol_ids IS NULL OR COALESCE(array_length(p_sol_ids, 1), 0) = 0 THEN
        RETURN 0;
    END IF;
    SELECT id, activo, fecha_eliminacion
    INTO v_comedor_id, v_comedor_activo, v_comedor_elim
    FROM public.users WHERE lower(email) = lower(p_operador_email) LIMIT 1;
    IF v_comedor_id IS NULL OR NOT v_comedor_activo OR v_comedor_elim IS NOT NULL THEN
        RETURN 0;
    END IF;

    IF p_resp_personal_id IS NOT NULL THEN
        SELECT dni::text, nombre, apellido, estado, fecha_eliminacion
        INTO v_dni_resp, v_nom_resp, v_ape_resp, v_pers_estado, v_pers_elim
        FROM public.personal WHERE id = p_resp_personal_id;
        IF NOT FOUND OR NOT v_pers_estado OR v_pers_elim IS NOT NULL THEN
            RETURN 0;
        END IF;
        v_pers_resp_id := p_resp_personal_id;
    ELSIF p_tercero_dni IS NOT NULL THEN
        v_dni_resp := p_tercero_dni;
        v_nom_resp := p_tercero_nombre;
        v_ape_resp := p_tercero_apellido;
        v_pers_resp_id := NULL;
    ELSE
        RETURN 0;
    END IF;

    INSERT INTO public.entregas (
        fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id
    ) VALUES (
        p_instante, v_pers_resp_id, v_dni_resp, v_nom_resp, v_ape_resp, v_comedor_id
    ) RETURNING id INTO v_entrega_id;

    FOREACH v_sid IN ARRAY p_sol_ids LOOP
        UPDATE public.solicitudes SET entrega_id = v_entrega_id WHERE id = v_sid;
    END LOOP;
    RETURN 1;
END;
$$;

CREATE OR REPLACE FUNCTION pg_temp._seed_registrar_pedidos(
    p_sector_nombre text,
    p_dias date[],
    p_comidas_json jsonb,
    p_estado_pedido text DEFAULT 'Autorizado',
    p_periodicidad text DEFAULT 'diaria',
    p_motivo_rechazo text DEFAULT NULL,
    p_autorizar_mode text DEFAULT 'all',
    p_instante_aut timestamp without time zone DEFAULT NULL,
    p_autorizador_email text DEFAULT 'alimentacion@hospital.gob.ar',
    p_hoy date DEFAULT CURRENT_DATE,
    p_ahora timestamp without time zone DEFAULT localtimestamp
) RETURNS integer
LANGUAGE plpgsql
AS $$
DECLARE
    v_created integer := 0;
    v_sector_id integer;
    v_sector_activo boolean;
    v_sector_elim timestamp with time zone;
    v_es_residentes boolean;
    v_jefe_email text;
    v_jefe_id integer;
    v_jefe_activo boolean;
    v_jefe_elim timestamp with time zone;
    v_jefe_rol text;
    v_jefe_sector_ok boolean;
    v_autorizador_id integer;
    v_alim_activo boolean;
    v_alim_elim timestamp with time zone;
    v_alim_rol text;
    v_estado_id integer;
    v_prog_id integer := NULL;
    v_dia date;
    v_pedido_id integer;
    v_comida_nombre text;
    v_comida_id integer;
    v_cupo_cant integer;
    v_items jsonb;
    v_item jsonb;
    v_idx integer;
    v_total integer;
    v_pers_id integer;
    v_pers_dni integer;
    v_pers_tipo text;
    v_menu_id integer;
    v_condicion boolean;
    v_sol_id integer;
    v_aut boolean;
    v_inst_aut timestamp without time zone;
    v_residente_tipo_id integer;
BEGIN
    IF p_dias IS NULL OR COALESCE(array_length(p_dias, 1), 0) = 0 THEN
        RETURN 0;
    END IF;
    SELECT id, activo, fecha_eliminacion
    INTO v_sector_id, v_sector_activo, v_sector_elim
    FROM public.sectores WHERE lower(nombre) = lower(p_sector_nombre) LIMIT 1;
    IF v_sector_id IS NULL OR NOT v_sector_activo OR v_sector_elim IS NOT NULL THEN
        RETURN 0;
    END IF;
    v_es_residentes := (p_sector_nombre = 'Residentes');

    v_jefe_email := CASE p_sector_nombre
        WHEN 'Quirófano' THEN 'jefe.quirofano@hospital.gob.ar'
        WHEN 'Médicos Internos' THEN 'jefe.internos@hospital.gob.ar'
        WHEN 'Pediatría' THEN 'jefe.pediatria@hospital.gob.ar'
        WHEN 'Neurocirugía' THEN 'jefe.neurocirugia@hospital.gob.ar'
        WHEN 'Laboratorio de Guardia' THEN 'jefe.laboratorio@hospital.gob.ar'
        WHEN 'Intendencia' THEN 'jefe.intendencia@hospital.gob.ar'
        WHEN 'Alimentación' THEN 'jefe.alimentacion@hospital.gob.ar'
        WHEN 'Hemoterapia' THEN 'jefe.hemoterapia@hospital.gob.ar'
        WHEN 'Rayos' THEN 'jefe.rayos@hospital.gob.ar'
        WHEN 'Esterilización' THEN 'jefe.esterilizacion@hospital.gob.ar'
        WHEN 'Mantenimiento' THEN 'jefe.mantenimiento@hospital.gob.ar'
        ELSE 'alimentacion@hospital.gob.ar'
    END;

    SELECT u.id, u.activo, u.fecha_eliminacion, r.nombre
    INTO v_jefe_id, v_jefe_activo, v_jefe_elim, v_jefe_rol
    FROM public.users u JOIN public.roles r ON r.id = u.rol_id
    WHERE lower(u.email) = lower(v_jefe_email) LIMIT 1;

    IF v_jefe_id IS NULL OR NOT v_jefe_activo OR v_jefe_elim IS NOT NULL THEN
        RETURN 0;
    END IF;
    IF NOT v_es_residentes THEN
        SELECT EXISTS (
            SELECT 1 FROM public.jefes_sector js
            WHERE js.usuario_id = v_jefe_id AND js.sector_id = v_sector_id
        ) INTO v_jefe_sector_ok;
        IF v_jefe_rol <> 'Jefe de Servicio' OR NOT v_jefe_sector_ok THEN
            RETURN 0;
        END IF;
    END IF;

    SELECT u.id, u.activo, u.fecha_eliminacion, r.nombre
    INTO v_autorizador_id, v_alim_activo, v_alim_elim, v_alim_rol
    FROM public.users u JOIN public.roles r ON r.id = u.rol_id
    WHERE lower(u.email) = lower(p_autorizador_email) LIMIT 1;

    IF p_estado_pedido IN ('Autorizado', 'Rechazado') AND (
        v_autorizador_id IS NULL OR NOT v_alim_activo OR v_alim_elim IS NOT NULL OR v_alim_rol <> 'Servicio de Alimentación'
    ) THEN
        RETURN 0;
    END IF;

    SELECT id INTO v_estado_id FROM public.estados WHERE nombre = p_estado_pedido LIMIT 1;
    SELECT id INTO v_residente_tipo_id FROM public.tipos_personal WHERE nombre = 'Residente' LIMIT 1;

    IF p_periodicidad <> 'diaria' AND EXISTS (
        SELECT 1 FROM unnest(p_dias) d
        WHERE NOT EXISTS (SELECT 1 FROM _seed_pedidos_previos pp WHERE pp.sector_id = v_sector_id AND pp.fecha_pedido = d)
    ) THEN
        INSERT INTO public.programaciones_pedidos (
            periodicidad, fecha_inicio, fecha_fin, sector_id, usuario_id, fecha_creacion
        ) VALUES (
            p_periodicidad, p_dias[1], p_dias[array_length(p_dias, 1)], v_sector_id, v_jefe_id, clock_timestamp()
        ) RETURNING id INTO v_prog_id;
        v_created := v_created + 1;
    END IF;

    FOREACH v_dia IN ARRAY p_dias LOOP
        IF EXISTS (SELECT 1 FROM _seed_pedidos_previos pp WHERE pp.sector_id = v_sector_id AND pp.fecha_pedido = v_dia) THEN
            CONTINUE;
        END IF;

        IF p_instante_aut IS NOT NULL THEN
            v_inst_aut := p_instante_aut;
        ELSIF v_dia >= p_hoy THEN
            v_inst_aut := p_ahora;
        ELSE
            v_inst_aut := v_dia + time '06:00:00';
        END IF;

        INSERT INTO public.pedidos (
            fecha_pedido, fecha_creacion, fecha_modificacion, fecha_eliminacion,
            sector_id, usuario_id, estado_id, programacion_id, motivo_rechazo
        ) VALUES (
            v_dia,
            (LEAST(p_ahora, v_dia + time '05:30:00'))::timestamptz,
            (LEAST(p_ahora, v_dia + time '05:30:00'))::timestamptz,
            NULL,
            v_sector_id,
            v_jefe_id,
            v_estado_id,
            v_prog_id,
            CASE WHEN p_estado_pedido = 'Rechazado' THEN p_motivo_rechazo ELSE NULL END
        ) RETURNING id INTO v_pedido_id;
        v_created := v_created + 1;

        INSERT INTO _seed_pedidos_previos (sector_id, fecha_pedido) VALUES (v_sector_id, v_dia);

        FOR v_comida_nombre IN SELECT key FROM jsonb_each(p_comidas_json) LOOP
            SELECT id INTO v_comida_id FROM public.tipos_comida WHERE nombre = v_comida_nombre LIMIT 1;
            SELECT cantidad INTO v_cupo_cant FROM public.cupos
            WHERE sector_id = v_sector_id AND tipo_comida_id = v_comida_id LIMIT 1;

            v_items := p_comidas_json->v_comida_nombre;
            v_total := jsonb_array_length(v_items);
            v_idx := 0;

            FOR v_item IN SELECT value FROM jsonb_array_elements(v_items) LOOP
                v_pers_dni := (v_item->>'dni')::integer;
                SELECT p.id, tp.nombre, p.tipo_menu_id
                INTO v_pers_id, v_pers_tipo, v_menu_id
                FROM public.personal p
                JOIN public.tipos_personal tp ON tp.id = p.tipo_personal_id
                WHERE p.dni = v_pers_dni AND p.estado IS TRUE AND p.fecha_eliminacion IS NULL
                LIMIT 1;

                IF v_pers_id IS NULL THEN
                    CONTINUE;
                END IF;
                IF v_pers_tipo = 'Residente' AND EXISTS (
                    SELECT 1 FROM _seed_residentes_previos rp
                    WHERE rp.personal_id = v_pers_id AND rp.fecha = v_dia AND rp.comida = v_comida_nombre
                ) THEN
                    CONTINUE;
                END IF;

                IF v_es_residentes THEN
                    v_condicion := NULL;
                ELSE
                    v_condicion := (v_idx >= COALESCE(v_cupo_cant, 0));
                END IF;

                SELECT id INTO v_sol_id FROM public.solicitudes
                WHERE pedido_id = v_pedido_id AND personal_id = v_pers_id AND tipo_comida_id = v_comida_id
                LIMIT 1;

                IF v_sol_id IS NULL THEN
                    INSERT INTO public.solicitudes (
                        estado, fecha_eliminacion, pedido_id, personal_id, tipo_comida_id, tipo_menu_id
                    ) VALUES (
                        v_condicion, NULL, v_pedido_id, v_pers_id, v_comida_id,
                        COALESCE((v_item->>'menu_id')::integer, v_menu_id)
                    ) RETURNING id INTO v_sol_id;
                    v_created := v_created + 1;
                END IF;

                IF v_pers_tipo = 'Residente' THEN
                    INSERT INTO _seed_residentes_previos (personal_id, fecha, comida)
                    VALUES (v_pers_id, v_dia, v_comida_nombre)
                    ON CONFLICT DO NOTHING;
                END IF;

                v_aut := false;
                IF p_estado_pedido = 'Autorizado' THEN
                    IF p_autorizar_mode = 'all' THEN
                        v_aut := true;
                    ELSIF p_autorizar_mode = 'quirofano_hoy' THEN
                        IF v_pers_dni IN (30000001, 30000002, 9123456) THEN
                            v_aut := true;
                        ELSIF (v_comida_nombre = 'Merienda' AND v_pers_dni = 30000004)
                           OR (v_comida_nombre = 'Almuerzo' AND v_pers_dni IN (30000110, 30000111))
                           OR (v_comida_nombre = 'Desayuno' AND v_pers_dni = 30000112)
                           OR (v_comida_nombre = 'Cena' AND v_pers_dni = 30000113) THEN
                            v_aut := false;
                        ELSE
                            v_aut := (v_idx < v_total - 2);
                        END IF;
                    ELSIF p_autorizar_mode = 'sector_hoy' THEN
                        v_aut := (v_total <= 9 OR v_idx < v_total - 1);
                    ELSIF p_autorizar_mode = 'hist_last1' THEN
                        v_aut := (v_idx < GREATEST(1, v_total - 1));
                    END IF;

                    INSERT INTO public.autorizaciones (solicitud_id, autorizada, fecha_autorizacion, user_id)
                    VALUES (v_sol_id, v_aut, v_inst_aut, v_autorizador_id);
                    v_created := v_created + 1;
                ELSIF p_estado_pedido = 'Rechazado' THEN
                    v_aut := false;
                    INSERT INTO public.autorizaciones (solicitud_id, autorizada, fecha_autorizacion, user_id)
                    VALUES (v_sol_id, false, v_inst_aut, v_autorizador_id);
                    v_created := v_created + 1;
                END IF;

                INSERT INTO _seed_solicitudes_creadas (
                    sector_nombre, dia, comida_nombre, solicitud_id, personal_id, dni, autorizada
                ) VALUES (
                    p_sector_nombre, v_dia, v_comida_nombre, v_sol_id, v_pers_id, v_pers_dni, v_aut
                );

                v_idx := v_idx + 1;
            END LOOP;
        END LOOP;
    END LOOP;

    RETURN v_created;
END;
$$;

DO $$
DECLARE
    v_ahora timestamp without time zone := localtimestamp;
    v_ahora_tz timestamp with time zone := clock_timestamp();
    v_hoy date := CURRENT_DATE;
    v_pedido_id integer;
    v_sol_hist_id integer;
    v_hora time := localtimestamp::time;
    v_created integer := 0;

    r RECORD;
    v_rol_id integer;
    v_user_id integer;
    v_user_rol text;
    v_user_elim timestamp with time zone;
    v_sector_id integer;
    v_sector_activo boolean;
    v_sector_elim timestamp with time zone;
    v_tipo_pers_id integer;
    v_tipo_menu_id integer;
    v_comida_id integer;
    v_estado_nombre text;
    v_menu_nombres text[] := ARRAY['General', 'Vegetariano', 'Celíaco'];
    v_nombres_extra text[] := ARRAY[
        'Lucía', 'Santiago', 'Martina', 'Joaquín', 'Agustina',
        'Benjamín', 'Florencia', 'Facundo', 'Micaela', 'Ignacio',
        'Catalina', 'Lautaro', 'Rocío', 'Franco', 'Pilar',
        'Bautista', 'Malena', 'Federico', 'Abril', 'Emiliano'
    ];
    v_apellidos_extra text[] := ARRAY[
        'Gómez', 'Fernández', 'Rodríguez', 'López', 'Martínez',
        'Sánchez', 'Pereyra', 'Romero', 'Domínguez', 'Ferreyra',
        'Suárez', 'Navarro', 'Giménez', 'Molina', 'Álvarez', 'Vázquez'
    ];
    v_nombres_q text[] := ARRAY['Valentina', 'Mateo', 'Camila', 'Nicolás', 'Julieta', 'Tomás'];
    v_apellidos_q text[] := ARRAY['Acosta', 'Benítez', 'Castro', 'Díaz', 'Escobar'];
    v_sectores_op text[] := ARRAY[
        'Médicos Internos', 'Pediatría', 'Neurocirugía', 'Laboratorio de Guardia',
        'Intendencia', 'Alimentación', 'Hemoterapia', 'Rayos', 'Esterilización', 'Mantenimiento'
    ];

    v_horarios jsonb;
    v_turno_actual text := NULL;
    v_orden_turnos text[] := ARRAY['desayuno', 'almuerzo', 'merienda', 'cena'];
    v_t text;
    v_t_ini time;
    v_t_fin time;
    v_en_madrugada boolean;
    v_idx_actual integer;
    v_idx_t integer;
    v_ventanas jsonb := '{}'::jsonb;
    v_w_ini timestamp without time zone;
    v_w_fin timestamp without time zone;
    v_inst_aut_hoy timestamp without time zone;
    v_comida_actual text;

    v_dni_seq integer := 30000300;
    v_s_idx integer;
    v_p_idx integer;
    v_global_idx integer;
    v_sec text;

    v_q_equipo jsonb;
    v_dnis_json jsonb;
    v_staff_dnis integer[];
    v_res_dnis integer[];
    v_aut_ids integer[];
    v_cand_ids integer[];
    v_corte integer;
    v_mitad integer;
    v_lotes_total integer;
    v_lote_idx integer;
    v_tercero_dnis text[] := ARRAY['31555444', '29888777', '32444888', '28777333'];
    v_tercero_noms text[] := ARRAY['Luciana', 'Martín', 'Carolina', 'Hernán'];
    v_tercero_apes text[] := ARRAY['Roldán', 'Sosa', 'Medina', 'Quiroga'];
    v_resp_id integer;
    v_resp_estado boolean;
    v_inst timestamp without time zone;
    v_dia_hist date;
    v_mes_ant date;
    v_primer_mes date;
    v_dias_arr date[];
    v_menu_gen_id integer;
    v_hist_rec RECORD;
    v_frac_num integer;
    v_frac_den integer;
    v_t_idx integer;
    v_c_idx integer;
BEGIN
    CREATE TEMP TABLE _seed_pedidos_previos ON COMMIT DROP AS
    SELECT sector_id, fecha_pedido FROM public.pedidos;

    CREATE TEMP TABLE _seed_residentes_previos (
        personal_id integer NOT NULL,
        fecha date NOT NULL,
        comida text NOT NULL,
        PRIMARY KEY (personal_id, fecha, comida)
    ) ON COMMIT DROP;

    INSERT INTO _seed_residentes_previos (personal_id, fecha, comida)
    SELECT DISTINCT s.personal_id, pe.fecha_pedido, tc.nombre
    FROM public.solicitudes s
    JOIN public.pedidos pe ON pe.id = s.pedido_id
    JOIN public.tipos_comida tc ON tc.id = s.tipo_comida_id
    JOIN public.personal p ON p.id = s.personal_id
    JOIN public.tipos_personal tp ON tp.id = p.tipo_personal_id
    WHERE tp.nombre = 'Residente'
      AND pe.fecha_eliminacion IS NULL
      AND s.fecha_eliminacion IS NULL
    ON CONFLICT DO NOTHING;

    CREATE TEMP TABLE _seed_solicitudes_creadas (
        id serial PRIMARY KEY,
        sector_nombre text NOT NULL,
        dia date NOT NULL,
        comida_nombre text NOT NULL,
        solicitud_id integer NOT NULL,
        personal_id integer NOT NULL,
        dni integer NOT NULL,
        autorizada boolean NOT NULL
    ) ON COMMIT DROP;

    CREATE TEMP TABLE _seed_lotes_hoy (
        id serial PRIMARY KEY,
        comida_nombre text NOT NULL,
        sol_ids integer[] NOT NULL,
        es_tercero boolean NOT NULL,
        t_idx integer NOT NULL
    ) ON COMMIT DROP;

    -- Roles
    FOREACH v_estado_nombre IN ARRAY ARRAY[
        'Administrador', 'Jefe de Servicio', 'Servicio de Alimentación', 'Sector Comedor'
    ] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.roles WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.roles (nombre) VALUES (v_estado_nombre);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Permisos
    FOREACH v_estado_nombre IN ARRAY ARRAY[
        'user_index', 'user_new', 'user_update', 'user_destroy', 'user_show',
        'sector_index', 'sector_new', 'sector_update', 'sector_destroy', 'sector_show',
        'personal_index', 'personal_new', 'personal_update', 'personal_destroy', 'personal_show',
        'pedido_index', 'pedido_new', 'pedido_update', 'pedido_destroy', 'pedido_show',
        'autorizacion_index', 'autorizacion_update', 'entrega_index', 'entrega_new',
        'config_index', 'config_update'
    ] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.permisos WHERE descripcion = v_estado_nombre) THEN
            INSERT INTO public.permisos (descripcion) VALUES (v_estado_nombre);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Tipos de comida, menú, personal, estados, operaciones
    FOREACH v_estado_nombre IN ARRAY ARRAY['Desayuno', 'Almuerzo', 'Merienda', 'Cena'] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.tipos_comida WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.tipos_comida (nombre) VALUES (v_estado_nombre);
            v_created := v_created + 1;
        END IF;
    END LOOP;
    FOREACH v_estado_nombre IN ARRAY ARRAY['General', 'Vegetariano', 'Celíaco'] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.tipos_menu WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.tipos_menu (nombre, activo) VALUES (v_estado_nombre, true);
            v_created := v_created + 1;
        END IF;
    END LOOP;
    FOREACH v_estado_nombre IN ARRAY ARRAY['Personal Fijo', 'Residente'] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.tipos_personal WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.tipos_personal (nombre) VALUES (v_estado_nombre);
            v_created := v_created + 1;
        END IF;
    END LOOP;
    FOREACH v_estado_nombre IN ARRAY ARRAY['Confirmado', 'Autorizado', 'Rechazado'] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.estados WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.estados (nombre) VALUES (v_estado_nombre);
            v_created := v_created + 1;
        END IF;
    END LOOP;
    FOREACH v_estado_nombre IN ARRAY ARRAY['Creación', 'Edición', 'Eliminación', 'Autorización', 'Entrega'] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.tipos_operacion WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.tipos_operacion (nombre) VALUES (v_estado_nombre);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Configuración única (id = 1) con horarios continuos 24h
    IF NOT EXISTS (SELECT 1 FROM public.configuracion WHERE id = 1) THEN
        INSERT INTO public.configuracion (
            id, elementos_por_pagina, modo_mantenimiento, mensaje_mantenimiento,
            hora_corte_pedidos, hora_inicio_desayuno, hora_fin_desayuno,
            hora_inicio_almuerzo, hora_fin_almuerzo, hora_inicio_merienda,
            hora_fin_merienda, hora_inicio_cena, hora_fin_cena,
            fecha_creacion, fecha_modificacion
        ) VALUES (
            1, 10, false, '',
            '18:00:00', '06:00:00', '11:00:00',
            '11:00:00', '15:00:00', '15:00:00',
            '19:00:00', '19:00:00', '06:00:00',
            v_ahora_tz, v_ahora_tz
        );
        v_created := v_created + 1;
    END IF;

    SELECT jsonb_build_object(
        'desayuno', jsonb_build_object('inicio', to_char(hora_inicio_desayuno, 'HH24:MI'), 'fin', to_char(hora_fin_desayuno, 'HH24:MI')),
        'almuerzo', jsonb_build_object('inicio', to_char(hora_inicio_almuerzo, 'HH24:MI'), 'fin', to_char(hora_fin_almuerzo, 'HH24:MI')),
        'merienda', jsonb_build_object('inicio', to_char(hora_inicio_merienda, 'HH24:MI'), 'fin', to_char(hora_fin_merienda, 'HH24:MI')),
        'cena',     jsonb_build_object('inicio', to_char(hora_inicio_cena, 'HH24:MI'),     'fin', to_char(hora_fin_cena, 'HH24:MI'))
    ) INTO v_horarios FROM public.configuracion WHERE id = 1;

    -- Sectores y cupos por sector/comida (SECTORES_SEED)
    FOR r IN SELECT * FROM (VALUES
        ('Quirófano', 'Área quirúrgica central.', true, 20, 25, 18, 16),
        ('Médicos Internos', 'Internación clínica.', true, 10, 12, 10, 10),
        ('Pediatría', 'Atención pediátrica general.', true, 10, 12, 10, 8),
        ('Neurocirugía', 'Neurocirugía infantil.', true, 8, 10, 8, 8),
        ('Laboratorio de Guardia', 'Análisis de emergencias.', true, 8, 10, 8, 8),
        ('Intendencia', 'Maestranza e intendencia.', true, 8, 10, 8, 6),
        ('Alimentación', 'Alimentación y dietética.', true, 8, 10, 8, 6),
        ('Hemoterapia', 'Medicina transfusional.', true, 8, 10, 8, 6),
        ('Rayos', 'Diagnóstico por imágenes.', true, 8, 10, 8, 6),
        ('Esterilización', 'Preparación de materiales.', true, 6, 8, 6, 6),
        ('Mantenimiento', 'Mantenimiento hospitalario.', true, 6, 8, 6, 6),
        ('Residentes', 'Médicos y profesionales residentes.', true, NULL::integer, NULL::integer, NULL::integer, NULL::integer),
        ('Sector en Refacción', 'Inactivo, sin asociaciones iniciales.', false, NULL::integer, NULL::integer, NULL::integer, NULL::integer)
    ) AS t(nombre, descripcion, activo, cupo_des, cupo_alm, cupo_mer, cupo_cen)
    LOOP
        SELECT id, activo, fecha_eliminacion
        INTO v_sector_id, v_sector_activo, v_sector_elim
        FROM public.sectores WHERE lower(nombre) = lower(r.nombre) LIMIT 1;

        IF v_sector_id IS NULL THEN
            INSERT INTO public.sectores (nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion)
            VALUES (r.nombre, r.descripcion, r.activo, v_ahora_tz, v_ahora_tz, NULL)
            RETURNING id INTO v_sector_id;
            v_sector_activo := r.activo;
            v_sector_elim := NULL;
            v_created := v_created + 1;
        END IF;

        IF v_sector_activo IS TRUE AND v_sector_elim IS NULL AND r.cupo_des IS NOT NULL THEN
            FOR v_t, v_p_idx IN VALUES
                ('Desayuno', r.cupo_des), ('Almuerzo', r.cupo_alm),
                ('Merienda', r.cupo_mer), ('Cena', r.cupo_cen)
            LOOP
                SELECT id INTO v_comida_id FROM public.tipos_comida WHERE nombre = v_t LIMIT 1;
                IF NOT EXISTS (SELECT 1 FROM public.cupos WHERE sector_id = v_sector_id AND tipo_comida_id = v_comida_id) THEN
                    INSERT INTO public.cupos (cantidad, sector_id, tipo_comida_id)
                    VALUES (v_p_idx, v_sector_id, v_comida_id);
                    v_created := v_created + 1;
                END IF;
            END LOOP;
        END IF;
    END LOOP;

    -- Usuarios (27 cuentas) y asociaciones jefes_sector
    FOR r IN SELECT * FROM (VALUES
        ('demo@example.com', 40000000, 'Administrador', 'General', 'Administrador', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('admin@hospital.gob.ar', 40000001, 'Martín', 'Gómez', 'Administrador', NULL, '$2b$12$lcx4nMa8L8FxdrHBSH2tsehg8d6mbYjI12LZIJWc1.lrYBYV.0YEm', true),
        ('admin.soporte@hospital.gob.ar', 40000037, 'Valeria', 'Paz', 'Administrador', NULL, '$2b$12$lcx4nMa8L8FxdrHBSH2tsehg8d6mbYjI12LZIJWc1.lrYBYV.0YEm', true),
        ('jefe.quirofano@hospital.gob.ar', 40000002, 'Laura', 'Ferrer', 'Jefe de Servicio', 'Quirófano', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.internos@hospital.gob.ar', 40000003, 'Carlos', 'Bilardo', 'Jefe de Servicio', 'Médicos Internos', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.pediatria@hospital.gob.ar', 40000004, 'Lucía', 'Méndez', 'Jefe de Servicio', 'Pediatría', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.bloqueado@hospital.gob.ar', 40000005, 'Esteban', 'Paredes', 'Jefe de Servicio', 'Quirófano', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', false),
        ('jefe.quirofano.turno@hospital.gob.ar', 40000006, 'Ana', 'Torres', 'Jefe de Servicio', 'Quirófano', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.laboratorio@hospital.gob.ar', 40000007, 'Diego', 'Suárez', 'Jefe de Servicio', 'Laboratorio de Guardia', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.neurocirugia@hospital.gob.ar', 40000030, 'Marcela', 'Ibarra', 'Jefe de Servicio', 'Neurocirugía', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.intendencia@hospital.gob.ar', 40000031, 'Héctor', 'Ledesma', 'Jefe de Servicio', 'Intendencia', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.alimentacion@hospital.gob.ar', 40000032, 'Silvia', 'Correa', 'Jefe de Servicio', 'Alimentación', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.hemoterapia@hospital.gob.ar', 40000033, 'Federico', 'Bustos', 'Jefe de Servicio', 'Hemoterapia', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.rayos@hospital.gob.ar', 40000034, 'Verónica', 'Mansilla', 'Jefe de Servicio', 'Rayos', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.esterilizacion@hospital.gob.ar', 40000035, 'Sergio', 'Peralta', 'Jefe de Servicio', 'Esterilización', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.mantenimiento@hospital.gob.ar', 40000036, 'Gustavo', 'Roldán', 'Jefe de Servicio', 'Mantenimiento', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.pediatria.turno@hospital.gob.ar', 40000038, 'Natalia', 'Cabrera', 'Jefe de Servicio', 'Pediatría', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.internos.turno@hospital.gob.ar', 40000039, 'Ramiro', 'Quiroga', 'Jefe de Servicio', 'Médicos Internos', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('jefe.suplente@hospital.gob.ar', 40000040, 'Julián', 'Moreno', 'Jefe de Servicio', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('alimentacion@hospital.gob.ar', 40000010, 'Patricia', 'Dietista', 'Servicio de Alimentación', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('alimentacion.turno@hospital.gob.ar', 40000011, 'Paula', 'Vega', 'Servicio de Alimentación', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('alimentacion.noche@hospital.gob.ar', 40000041, 'Andrea', 'Sánchez', 'Servicio de Alimentación', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('alimentacion.bloqueado@hospital.gob.ar', 40000042, 'Mauro', 'Cárdenas', 'Servicio de Alimentación', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', false),
        ('comedor@hospital.gob.ar', 40000020, 'Roberto', 'Operador', 'Sector Comedor', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('comedor.turno@hospital.gob.ar', 40000021, 'Gabriela', 'Ramos', 'Sector Comedor', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('comedor.noche@hospital.gob.ar', 40000043, 'Leandro', 'Duarte', 'Sector Comedor', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('comedor.bloqueado@hospital.gob.ar', 40000044, 'Miriam', 'Ponce', 'Sector Comedor', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', false)
    ) AS t(email, dni, nombre, apellido, rol_nombre, sector_nombre, password_hash, activo)
    LOOP
        SELECT u.id INTO v_user_id FROM public.users u WHERE lower(u.email) = lower(r.email) LIMIT 1;
        IF v_user_id IS NULL THEN
            SELECT id INTO v_rol_id FROM public.roles WHERE nombre = r.rol_nombre LIMIT 1;
            INSERT INTO public.users (dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion)
            VALUES (r.dni, r.email, r.password_hash, r.activo, r.nombre, r.apellido, v_rol_id, v_ahora_tz, v_ahora_tz, NULL)
            RETURNING id INTO v_user_id;
            v_created := v_created + 1;
        END IF;
        IF r.sector_nombre IS NOT NULL THEN
            SELECT s.id, s.activo, s.fecha_eliminacion INTO v_sector_id, v_sector_activo, v_sector_elim
            FROM public.sectores s WHERE lower(s.nombre) = lower(r.sector_nombre) LIMIT 1;
            SELECT ro.nombre, u.fecha_eliminacion INTO v_user_rol, v_user_elim
            FROM public.users u JOIN public.roles ro ON ro.id = u.rol_id WHERE u.id = v_user_id;
            IF v_sector_id IS NOT NULL
               AND NOT EXISTS (SELECT 1 FROM public.jefes_sector WHERE usuario_id = v_user_id)
               AND v_user_rol = 'Jefe de Servicio' AND v_user_elim IS NULL
               AND v_sector_activo IS TRUE AND v_sector_elim IS NULL THEN
                INSERT INTO public.jefes_sector (usuario_id, sector_id) VALUES (v_user_id, v_sector_id);
                v_created := v_created + 1;
            END IF;
        END IF;
    END LOOP;

    -- Personal (185 personas)
    CREATE TEMP TABLE _seed_personal_sector (
        sector_nombre text NOT NULL,
        orden integer NOT NULL,
        dni integer NOT NULL
    ) ON COMMIT DROP;

    FOR r IN SELECT * FROM (VALUES
        (30000001, 'Mariana', 'López', 'Personal Fijo', 'General', 'Quirófano', true),
        (30000002, 'Andrés', 'Ríos', 'Residente', 'Vegetariano', NULL, true),
        (30000003, 'Facundo', 'Quiroga', 'Personal Fijo', 'Celíaco', 'Médicos Internos', true),
        (30000004, 'Sofía', 'Albarracín', 'Residente', 'General', NULL, true),
        (30000005, 'Joaquín', 'Morales', 'Personal Fijo', 'General', 'Pediatría', true),
        (30000006, 'Clara', 'Vidal', 'Residente', 'Vegetariano', NULL, true),
        (9123456,  'Martín', 'Salazar', 'Personal Fijo', 'Celíaco', 'Quirófano', true),
        (8765432,  'Cecilia', 'Ibarra', 'Personal Fijo', 'Vegetariano', 'Pediatría', true),
        (30000900, 'Inés', 'Histórica', 'Personal Fijo', 'Celíaco', 'Pediatría', false),
        (30000901, 'Bruno', 'Sin pedidos', 'Residente', 'General', NULL, false),
        (30000902, 'Eva', 'Disponible', 'Residente', 'General', NULL, true)
    ) AS t(dni, nombre, apellido, tipo_pers, menu, sector_nombre, activo)
    LOOP
        IF NOT EXISTS (SELECT 1 FROM public.personal WHERE dni = r.dni) THEN
            SELECT id INTO v_tipo_pers_id FROM public.tipos_personal WHERE nombre = r.tipo_pers LIMIT 1;
            SELECT id INTO v_tipo_menu_id FROM public.tipos_menu WHERE nombre = r.menu LIMIT 1;
            v_sector_id := NULL;
            IF r.sector_nombre IS NOT NULL THEN
                SELECT id INTO v_sector_id FROM public.sectores WHERE lower(nombre) = lower(r.sector_nombre) LIMIT 1;
            END IF;
            INSERT INTO public.personal (dni, nombre, apellido, estado, fecha_creacion, fecha_modificacion, fecha_eliminacion, tipo_personal_id, tipo_menu_id, sector_id)
            VALUES (r.dni, r.nombre, r.apellido, r.activo, v_ahora_tz, v_ahora_tz, NULL, v_tipo_pers_id, v_tipo_menu_id, v_sector_id);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    INSERT INTO _seed_personal_sector (sector_nombre, orden, dni) VALUES ('Quirófano', 0, 30000001);

    -- 30 personas de Quirófano (30000100..30000129)
    SELECT id INTO v_tipo_pers_id FROM public.tipos_personal WHERE nombre = 'Personal Fijo' LIMIT 1;
    SELECT id, activo INTO v_sector_id, v_sector_activo FROM public.sectores WHERE nombre = 'Quirófano' LIMIT 1;
    FOR v_p_idx IN 0..29 LOOP
        v_dni_seq := 30000100 + v_p_idx;
        IF NOT EXISTS (SELECT 1 FROM public.personal WHERE dni = v_dni_seq) THEN
            SELECT id INTO v_tipo_menu_id FROM public.tipos_menu WHERE nombre = v_menu_nombres[(v_p_idx % 3) + 1] LIMIT 1;
            INSERT INTO public.personal (dni, nombre, apellido, estado, fecha_creacion, fecha_modificacion, fecha_eliminacion, tipo_personal_id, tipo_menu_id, sector_id)
            VALUES (v_dni_seq, v_nombres_q[(v_p_idx % 6) + 1], v_apellidos_q[(v_p_idx / 6) + 1], v_sector_activo, v_ahora_tz, v_ahora_tz, NULL, v_tipo_pers_id, v_tipo_menu_id, v_sector_id);
            v_created := v_created + 1;
        END IF;
        INSERT INTO _seed_personal_sector (sector_nombre, orden, dni) VALUES ('Quirófano', v_p_idx + 1, v_dni_seq);
    END LOOP;

    -- 2 personas base + 10 extra por cada uno de los 10 sectores operativos
    v_dni_seq := 30000300;
    FOR v_s_idx IN 1..array_length(v_sectores_op, 1) LOOP
        v_sec := v_sectores_op[v_s_idx];
        SELECT id, activo INTO v_sector_id, v_sector_activo FROM public.sectores WHERE nombre = v_sec LIMIT 1;
        v_p_idx := 0;
        IF v_sec = 'Médicos Internos' THEN
            INSERT INTO _seed_personal_sector VALUES (v_sec, v_p_idx, 30000003);
            v_p_idx := v_p_idx + 1;
        ELSIF v_sec = 'Pediatría' THEN
            INSERT INTO _seed_personal_sector VALUES (v_sec, v_p_idx, 30000005);
            v_p_idx := v_p_idx + 1;
            INSERT INTO _seed_personal_sector VALUES (v_sec, v_p_idx, 8765432);
            v_p_idx := v_p_idx + 1;
        END IF;

        FOR v_idx_t IN 0..1 LOOP
            v_global_idx := 30000200 + v_s_idx * 2 + v_idx_t;
            IF NOT EXISTS (SELECT 1 FROM public.personal WHERE dni = v_global_idx) THEN
                SELECT id INTO v_tipo_menu_id FROM public.tipos_menu WHERE nombre = v_menu_nombres[((v_s_idx + v_idx_t) % 3) + 1] LIMIT 1;
                INSERT INTO public.personal (dni, nombre, apellido, estado, fecha_creacion, fecha_modificacion, fecha_eliminacion, tipo_personal_id, tipo_menu_id, sector_id)
                VALUES (
                    v_global_idx,
                    CASE WHEN v_idx_t = 0 THEN 'Elena' ELSE 'Pablo' END,
                    v_apellidos_q[(v_s_idx % 5) + 1] || ' ' || v_s_idx,
                    v_sector_activo, v_ahora_tz, v_ahora_tz, NULL, v_tipo_pers_id, v_tipo_menu_id, v_sector_id
                );
                v_created := v_created + 1;
            END IF;
            INSERT INTO _seed_personal_sector VALUES (v_sec, v_p_idx, v_global_idx);
            v_p_idx := v_p_idx + 1;
        END LOOP;

        FOR v_idx_t IN 0..9 LOOP
            v_global_idx := (v_s_idx - 1) * 10 + v_idx_t;
            IF NOT EXISTS (SELECT 1 FROM public.personal WHERE dni = v_dni_seq) THEN
                SELECT id INTO v_tipo_menu_id FROM public.tipos_menu WHERE nombre = v_menu_nombres[((v_s_idx - 1 + v_idx_t) % 3) + 1] LIMIT 1;
                INSERT INTO public.personal (dni, nombre, apellido, estado, fecha_creacion, fecha_modificacion, fecha_eliminacion, tipo_personal_id, tipo_menu_id, sector_id)
                VALUES (
                    v_dni_seq,
                    v_nombres_extra[(v_global_idx % array_length(v_nombres_extra, 1)) + 1],
                    v_apellidos_extra[((v_global_idx + v_s_idx - 1) % array_length(v_apellidos_extra, 1)) + 1],
                    v_sector_activo, v_ahora_tz, v_ahora_tz, NULL, v_tipo_pers_id, v_tipo_menu_id, v_sector_id
                );
                v_created := v_created + 1;
            END IF;
            INSERT INTO _seed_personal_sector VALUES (v_sec, v_p_idx, v_dni_seq);
            v_p_idx := v_p_idx + 1;
            v_dni_seq := v_dni_seq + 1;
        END LOOP;
    END LOOP;

    -- 4 extra de Quirófano (30000400..30000403)
    SELECT id, activo INTO v_sector_id, v_sector_activo FROM public.sectores WHERE nombre = 'Quirófano' LIMIT 1;
    FOR v_p_idx IN 0..3 LOOP
        IF NOT EXISTS (SELECT 1 FROM public.personal WHERE dni = v_dni_seq + v_p_idx) THEN
            SELECT id INTO v_tipo_menu_id FROM public.tipos_menu WHERE nombre = v_menu_nombres[(v_p_idx % 3) + 1] LIMIT 1;
            INSERT INTO public.personal (dni, nombre, apellido, estado, fecha_creacion, fecha_modificacion, fecha_eliminacion, tipo_personal_id, tipo_menu_id, sector_id)
            VALUES (
                v_dni_seq + v_p_idx,
                v_nombres_extra[((v_p_idx + 4) % array_length(v_nombres_extra, 1)) + 1],
                v_apellidos_extra[((v_p_idx + 6) % array_length(v_apellidos_extra, 1)) + 1],
                v_sector_activo, v_ahora_tz, v_ahora_tz, NULL, v_tipo_pers_id, v_tipo_menu_id, v_sector_id
            );
            v_created := v_created + 1;
        END IF;
        INSERT INTO _seed_personal_sector VALUES ('Quirófano', 31 + v_p_idx, v_dni_seq + v_p_idx);
    END LOOP;

    -- 20 Residentes extra (30000700..30000719)
    SELECT id INTO v_tipo_pers_id FROM public.tipos_personal WHERE nombre = 'Residente' LIMIT 1;
    FOR v_p_idx IN 0..19 LOOP
        IF NOT EXISTS (SELECT 1 FROM public.personal WHERE dni = 30000700 + v_p_idx) THEN
            SELECT id INTO v_tipo_menu_id FROM public.tipos_menu WHERE nombre = v_menu_nombres[(v_p_idx % 3) + 1] LIMIT 1;
            INSERT INTO public.personal (dni, nombre, apellido, estado, fecha_creacion, fecha_modificacion, fecha_eliminacion, tipo_personal_id, tipo_menu_id, sector_id)
            VALUES (
                30000700 + v_p_idx,
                v_nombres_extra[((v_p_idx + 7) % array_length(v_nombres_extra, 1)) + 1],
                v_apellidos_extra[((v_p_idx + 3) % array_length(v_apellidos_extra, 1)) + 1],
                true, v_ahora_tz, v_ahora_tz, NULL, v_tipo_pers_id, v_tipo_menu_id, NULL
            );
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Cálculo de turno actual y ventanas de entrega de hoy
    FOR v_idx_t IN 1..4 LOOP
        v_t := v_orden_turnos[v_idx_t];
        v_t_ini := (v_horarios->v_t->>'inicio')::time;
        v_t_fin := (v_horarios->v_t->>'fin')::time;
        IF v_t_ini < v_t_fin AND v_hora >= v_t_ini AND v_hora < v_t_fin THEN
            v_turno_actual := v_t;
            EXIT;
        ELSIF v_t_ini > v_t_fin AND (
            (v_t_fin = time '00:00:00' AND v_hora >= v_t_ini)
            OR (v_t_fin > time '00:00:00' AND (v_hora >= v_t_ini OR v_hora < v_t_fin))
        ) THEN
            v_turno_actual := v_t;
            EXIT;
        END IF;
    END LOOP;
    IF v_turno_actual IS NULL THEN
        v_turno_actual := 'cena';
        FOR v_idx_t IN 1..4 LOOP
            IF (v_horarios->(v_orden_turnos[v_idx_t])->>'inicio')::time <= v_hora THEN
                v_turno_actual := v_orden_turnos[v_idx_t];
            END IF;
        END LOOP;
    END IF;

    v_en_madrugada := (v_turno_actual = 'cena' AND v_hora < (v_horarios->'desayuno'->>'inicio')::time);
    v_idx_actual := array_position(v_orden_turnos, v_turno_actual);
    v_inst_aut_hoy := LEAST(v_ahora, v_hoy + time '05:30:00');

    FOR v_idx_t IN 1..4 LOOP
        v_t := v_orden_turnos[v_idx_t];
        v_t_ini := (v_horarios->v_t->>'inicio')::time;
        v_t_fin := (v_horarios->v_t->>'fin')::time;
        v_comida_actual := initcap(v_t);
        IF v_t = v_turno_actual THEN
            v_w_ini := CASE WHEN v_en_madrugada THEN v_hoy + time '00:00:00' ELSE v_hoy + v_t_ini END;
            v_w_ini := LEAST(v_w_ini, v_ahora);
            v_ventanas := v_ventanas || jsonb_build_object(v_comida_actual, jsonb_build_object('ini', v_w_ini, 'fin', v_ahora));
            IF v_w_ini < v_inst_aut_hoy THEN
                v_inst_aut_hoy := v_w_ini;
            END IF;
        ELSIF NOT v_en_madrugada AND v_idx_t < v_idx_actual THEN
            v_w_ini := v_hoy + v_t_ini;
            v_w_fin := CASE WHEN v_t_fin = time '00:00:00' THEN (v_hoy + 1) + time '00:00:00' ELSE v_hoy + v_t_fin END;
            v_w_fin := LEAST(v_ahora, v_w_fin - interval '1 minute');
            v_w_ini := LEAST(v_w_ini, v_w_fin);
            v_ventanas := v_ventanas || jsonb_build_object(v_comida_actual, jsonb_build_object('ini', v_w_ini, 'fin', v_w_fin));
            IF v_w_ini < v_inst_aut_hoy THEN
                v_inst_aut_hoy := v_w_ini;
            END IF;
        END IF;
    END LOOP;

    -- ------------------------------------------------------------------
    -- 1. HOY
    -- ------------------------------------------------------------------
    v_q_equipo := jsonb_build_object(
        'Desayuno', (
            SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (
                SELECT 0 AS ord, 30000001 AS d UNION ALL SELECT 1, 30000002 UNION ALL SELECT 2, 9123456 UNION ALL SELECT 3, 30000714
                UNION ALL SELECT 10 + orden, dni FROM _seed_personal_sector WHERE sector_nombre = 'Quirófano' AND orden BETWEEN 1 AND 20
            ) s
        ),
        'Almuerzo', (
            SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (
                SELECT 0 AS ord, 30000001 AS d UNION ALL SELECT 1, 30000002 UNION ALL SELECT 2, 9123456
                UNION ALL SELECT 10 + orden, dni FROM _seed_personal_sector WHERE sector_nombre = 'Quirófano' AND orden BETWEEN 1 AND 26
            ) s
        ),
        'Merienda', (
            SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (
                SELECT 0 AS ord, 30000001 AS d UNION ALL SELECT 1, 30000002 UNION ALL SELECT 2, 9123456 UNION ALL SELECT 3, 30000004 UNION ALL SELECT 4, 30000700
                UNION ALL SELECT 10 + orden, dni FROM _seed_personal_sector WHERE sector_nombre = 'Quirófano' AND orden BETWEEN 1 AND 18
            ) s
        ),
        'Cena', (
            SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (
                SELECT 0 AS ord, 30000001 AS d UNION ALL SELECT 1, 30000002 UNION ALL SELECT 2, 9123456 UNION ALL SELECT 3, 30000004 UNION ALL SELECT 4, 30000701
                UNION ALL SELECT 10 + orden, dni FROM _seed_personal_sector WHERE sector_nombre = 'Quirófano' AND orden BETWEEN 1 AND 16
            ) s
        )
    );
    v_created := v_created + pg_temp._seed_registrar_pedidos(
        'Quirófano', ARRAY[v_hoy], v_q_equipo, 'Autorizado', 'diaria', NULL, 'quirofano_hoy', v_inst_aut_hoy, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora
    );

    -- Sectores operativos hoy
    FOR r IN SELECT * FROM (VALUES
        (1, 'Pediatría', ARRAY[30000006, 30000715], 12, true),
        (2, 'Neurocirugía', ARRAY[30000716], 10, true),
        (3, 'Laboratorio de Guardia', ARRAY[30000717], 10, true),
        (4, 'Hemoterapia', ARRAY[30000718], 9, true),
        (5, 'Rayos', ARRAY[]::integer[], 9, true),
        (6, 'Intendencia', ARRAY[]::integer[], 9, true),
        (7, 'Alimentación', ARRAY[]::integer[], 10, false)
    ) AS t(s_idx, sector_nombre, res_dnis, cant_fijos, con_entregas)
    LOOP
        v_q_equipo := '{}'::jsonb;
        FOR v_comida_actual IN SELECT unnest(ARRAY['Desayuno', 'Almuerzo', 'Merienda', 'Cena']) LOOP
            SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) INTO v_dnis_json FROM (
                SELECT orden AS ord, dni AS d FROM _seed_personal_sector
                WHERE sector_nombre = r.sector_nombre AND orden < r.cant_fijos
                UNION ALL
                SELECT 100 + u.ord, u.d FROM unnest(r.res_dnis) WITH ORDINALITY AS u(d, ord)
                WHERE v_comida_actual <> 'Almuerzo' OR r.sector_nombre = 'Pediatría'
                UNION ALL
                SELECT 200, 30000702 WHERE v_comida_actual = 'Desayuno' AND r.sector_nombre = 'Pediatría'
                UNION ALL
                SELECT 201, 30000703 WHERE v_comida_actual = 'Cena' AND r.sector_nombre = 'Neurocirugía'
            ) q;
            v_q_equipo := v_q_equipo || jsonb_build_object(v_comida_actual, v_dnis_json);
        END LOOP;

        v_created := v_created + pg_temp._seed_registrar_pedidos(
            r.sector_nombre, ARRAY[v_hoy], v_q_equipo, 'Autorizado', 'diaria', NULL, 'sector_hoy', v_inst_aut_hoy,
            CASE WHEN (r.s_idx % 2) = 1 THEN 'alimentacion.turno@hospital.gob.ar' ELSE 'alimentacion@hospital.gob.ar' END,
            v_hoy, v_ahora
        );
    END LOOP;

    -- Residentes hoy (14 almuerzos)
    SELECT jsonb_build_object('Almuerzo', (
        SELECT jsonb_agg(jsonb_build_object('dni', 30000700 + i) ORDER BY i) FROM generate_series(0, 13) i
    )) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos(
        'Residentes', ARRAY[v_hoy], v_q_equipo, 'Autorizado', 'diaria', NULL, 'all', v_inst_aut_hoy, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora
    );

    -- Encolar lotes de entrega de hoy
    v_comida_actual := initcap(v_turno_actual);
    FOR r IN
        SELECT DISTINCT sector_nombre, comida_nombre,
            CASE sector_nombre
                WHEN 'Quirófano' THEN 0 WHEN 'Pediatría' THEN 1 WHEN 'Neurocirugía' THEN 2
                WHEN 'Laboratorio de Guardia' THEN 3 WHEN 'Hemoterapia' THEN 4 WHEN 'Rayos' THEN 5
                WHEN 'Intendencia' THEN 6 WHEN 'Residentes' THEN 8 ELSE 9
            END AS s_idx
        FROM _seed_solicitudes_creadas
        WHERE dia = v_hoy AND autorizada IS TRUE AND sector_nombre <> 'Alimentación'
    LOOP
        SELECT array_agg(solicitud_id ORDER BY id) INTO v_aut_ids
        FROM _seed_solicitudes_creadas
        WHERE dia = v_hoy AND sector_nombre = r.sector_nombre AND comida_nombre = r.comida_nombre AND autorizada IS TRUE;

        IF r.comida_nombre <> v_comida_actual THEN
            v_corte := GREATEST(1, (array_length(v_aut_ids, 1) * 2) / 3);
            v_aut_ids := v_aut_ids[1:v_corte];
            IF COALESCE(array_length(v_aut_ids, 1), 0) >= 4 THEN
                v_mitad := array_length(v_aut_ids, 1) / 2;
                INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES
                    (r.comida_nombre, v_aut_ids[1:1], false, 0),
                    (r.comida_nombre, v_aut_ids[2:v_mitad], false, 0),
                    (r.comida_nombre, v_aut_ids[(v_mitad + 1):array_length(v_aut_ids, 1)], true, r.s_idx);
            ELSIF COALESCE(array_length(v_aut_ids, 1), 0) > 0 THEN
                v_mitad := GREATEST(1, array_length(v_aut_ids, 1) / 2);
                INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES
                    (r.comida_nombre, v_aut_ids[1:v_mitad], false, 0);
                IF array_length(v_aut_ids, 1) > v_mitad THEN
                    INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES
                        (r.comida_nombre, v_aut_ids[(v_mitad + 1):array_length(v_aut_ids, 1)], true, r.s_idx);
                END IF;
            END IF;
        ELSE
            SELECT array_agg(solicitud_id ORDER BY id) INTO v_cand_ids
            FROM _seed_solicitudes_creadas
            WHERE dia = v_hoy AND sector_nombre = r.sector_nombre AND comida_nombre = r.comida_nombre
              AND autorizada IS TRUE AND dni NOT IN (30000001, 30000002, 9123456, 8765432);
            IF COALESCE(array_length(v_cand_ids, 1), 0) > 0 THEN
                IF r.sector_nombre = 'Quirófano' THEN
                    IF array_length(v_cand_ids, 1) >= 1 THEN INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[1:1], false, 0); END IF;
                    IF array_length(v_cand_ids, 1) >= 2 THEN INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[2:LEAST(3, array_length(v_cand_ids, 1))], false, 0); END IF;
                    IF array_length(v_cand_ids, 1) >= 4 THEN INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[4:LEAST(5, array_length(v_cand_ids, 1))], true, 0); END IF;
                ELSIF r.sector_nombre = 'Pediatría' THEN
                    IF array_length(v_cand_ids, 1) >= 1 THEN INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[1:1], false, 0); END IF;
                    IF array_length(v_cand_ids, 1) >= 2 THEN INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[2:LEAST(3, array_length(v_cand_ids, 1))], false, 0); END IF;
                ELSIF r.sector_nombre IN ('Neurocirugía', 'Hemoterapia') THEN
                    IF array_length(v_cand_ids, 1) >= 1 THEN INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[1:1], false, 0); END IF;
                    IF array_length(v_cand_ids, 1) >= 2 THEN INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[2:2], true, CASE WHEN r.sector_nombre = 'Hemoterapia' THEN 1 ELSE 0 END); END IF;
                ELSIF r.sector_nombre = 'Laboratorio de Guardia' THEN
                    INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[1:LEAST(2, array_length(v_cand_ids, 1))], false, 0);
                ELSIF r.sector_nombre IN ('Rayos', 'Intendencia') THEN
                    INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[1:1], false, 0);
                ELSIF r.sector_nombre = 'Residentes' THEN
                    IF array_length(v_cand_ids, 1) >= 1 THEN INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[1:1], false, 0); END IF;
                    IF array_length(v_cand_ids, 1) >= 2 THEN INSERT INTO _seed_lotes_hoy (comida_nombre, sol_ids, es_tercero, t_idx) VALUES (r.comida_nombre, v_cand_ids[2:LEAST(3, array_length(v_cand_ids, 1))], true, 2); END IF;
                END IF;
            END IF;
        END IF;
    END LOOP;

    -- Registrar entregas reales de hoy respetando ventanas activas
    FOR v_idx_t IN 1..4 LOOP
        v_comida_actual := initcap(v_orden_turnos[v_idx_t]);
        IF NOT (v_ventanas ? v_comida_actual) THEN
            CONTINUE;
        END IF;
        v_w_ini := (v_ventanas->v_comida_actual->>'ini')::timestamp;
        v_w_fin := (v_ventanas->v_comida_actual->>'fin')::timestamp;
        SELECT COUNT(*) INTO v_lotes_total FROM _seed_lotes_hoy WHERE comida_nombre = v_comida_actual;
        v_lote_idx := 0;
        FOR r IN SELECT * FROM _seed_lotes_hoy WHERE comida_nombre = v_comida_actual ORDER BY id LOOP
            v_inst := pg_temp._seed_instante_en_ventana(v_w_ini, v_w_fin, v_lote_idx, v_lotes_total);
            IF r.es_tercero THEN
                v_created := v_created + pg_temp._seed_registrar_entrega(
                    r.sol_ids, v_inst, NULL,
                    v_tercero_dnis[(r.t_idx % 4) + 1], v_tercero_noms[(r.t_idx % 4) + 1], v_tercero_apes[(r.t_idx % 4) + 1],
                    'comedor.turno@hospital.gob.ar'
                );
            ELSE
                SELECT personal_id INTO v_resp_id FROM public.solicitudes WHERE id = r.sol_ids[1];
                SELECT estado INTO v_resp_estado FROM public.personal WHERE id = v_resp_id;
                IF NOT COALESCE(v_resp_estado, false) THEN
                    SELECT id INTO v_resp_id FROM public.personal WHERE dni = 30000001 LIMIT 1;
                END IF;
                v_created := v_created + pg_temp._seed_registrar_entrega(
                    r.sol_ids, v_inst, v_resp_id, NULL, NULL, NULL, 'comedor@hospital.gob.ar'
                );
            END IF;
            v_lote_idx := v_lote_idx + 1;
        END LOOP;
    END LOOP;

    -- Pedidos Confirmado y Rechazado hoy
    v_q_equipo := '{}'::jsonb;
    FOR v_comida_actual IN SELECT unnest(ARRAY['Desayuno', 'Almuerzo', 'Merienda', 'Cena']) LOOP
        SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) INTO v_dnis_json FROM (
            SELECT orden AS ord, dni AS d FROM _seed_personal_sector WHERE sector_nombre = 'Médicos Internos' AND orden < 13
            UNION ALL SELECT 100, 30000719 WHERE v_comida_actual <> 'Almuerzo'
        ) q;
        v_q_equipo := v_q_equipo || jsonb_build_object(v_comida_actual, v_dnis_json);
    END LOOP;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Médicos Internos', ARRAY[v_hoy], v_q_equipo, 'Confirmado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_build_object(
        'Desayuno', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre = 'Esterilización' AND orden < 8),
        'Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre = 'Esterilización' AND orden < 8),
        'Merienda', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre = 'Esterilización' AND orden < 8)
    ) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Esterilización', ARRAY[v_hoy], v_q_equipo, 'Confirmado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_build_object(
        'Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre = 'Mantenimiento' AND orden < 8),
        'Cena', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre = 'Mantenimiento' AND orden < 6)
    ) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Mantenimiento', ARRAY[v_hoy], v_q_equipo, 'Rechazado', 'diaria', 'Reorganización de guardia nocturna y stock de dietas especiales.', 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    -- ------------------------------------------------------------------
    -- 2. FUTURO
    -- ------------------------------------------------------------------
    SELECT jsonb_build_object(
        'Desayuno', (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000001 d UNION ALL SELECT 1, 30000002 UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Quirófano' AND orden BETWEEN 1 AND 18) q),
        'Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000001 d UNION ALL SELECT 1, 30000002 UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Quirófano' AND orden BETWEEN 1 AND 18) q),
        'Merienda', (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000001 d UNION ALL SELECT 1, 30000002 UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Quirófano' AND orden BETWEEN 1 AND 18) q),
        'Cena',     (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000001 d UNION ALL SELECT 1, 30000002 UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Quirófano' AND orden BETWEEN 1 AND 18) q)
    ) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Quirófano', ARRAY[v_hoy + 1], v_q_equipo, 'Confirmado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_object_agg(c, (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Pediatría' AND orden < 12))
    INTO v_q_equipo FROM unnest(ARRAY['Desayuno', 'Almuerzo', 'Merienda', 'Cena']) c;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Pediatría', ARRAY[v_hoy + 1], v_q_equipo, 'Confirmado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_object_agg(c, (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Médicos Internos' AND orden < 12))
    INTO v_q_equipo FROM unnest(ARRAY['Desayuno', 'Almuerzo', 'Merienda', 'Cena']) c;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Médicos Internos', ARRAY[v_hoy + 1], v_q_equipo, 'Autorizado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_build_object(
        'Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Neurocirugía' AND orden < 10),
        'Cena', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Neurocirugía' AND orden < 8)
    ) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Neurocirugía', ARRAY[v_hoy + 1], v_q_equipo, 'Confirmado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_build_object('Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Laboratorio de Guardia' AND orden < 8)) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Laboratorio de Guardia', ARRAY[v_hoy + 1], v_q_equipo, 'Rechazado', 'diaria', 'Pedido duplicado con programación de guardia.', 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_build_object(
        'Desayuno', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Hemoterapia' AND orden < 8),
        'Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Hemoterapia' AND orden < 8)
    ) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Hemoterapia', ARRAY[v_hoy + 1], v_q_equipo, 'Autorizado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    -- Días futuros (>= +2) y programaciones periódicas
    v_dias_arr := pg_temp._seed_generar_fechas('semanal', v_hoy + 2, v_hoy + 16);
    SELECT jsonb_build_object(
        'Desayuno', (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000001 d UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Quirófano' AND orden BETWEEN 1 AND 13) q),
        'Merienda', (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000001 d UNION ALL SELECT 1, 30000004 UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Quirófano' AND orden BETWEEN 1 AND 11) q),
        'Cena',     (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000001 d UNION ALL SELECT 1, 30000002 UNION ALL SELECT 2, 30000004 UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Quirófano' AND orden BETWEEN 1 AND 9) q)
    ) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Quirófano', v_dias_arr, v_q_equipo, 'Confirmado', 'semanal', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_object_agg(c, (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000001 d UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Quirófano' AND orden BETWEEN 1 AND 15) q))
    INTO v_q_equipo FROM unnest(ARRAY['Desayuno', 'Almuerzo', 'Merienda', 'Cena']) c;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Quirófano', ARRAY[v_hoy + 3], v_q_equipo, 'Autorizado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_object_agg(c, (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000001 d UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Quirófano' AND orden BETWEEN 1 AND 13) q))
    INTO v_q_equipo FROM unnest(ARRAY['Desayuno', 'Almuerzo', 'Merienda', 'Cena']) c;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Quirófano', ARRAY[v_hoy + 4], v_q_equipo, 'Confirmado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_build_object(
        'Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Médicos Internos' AND orden < 11),
        'Cena', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Médicos Internos' AND orden < 9)
    ) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Médicos Internos', ARRAY[v_hoy + 2, v_hoy + 4], v_q_equipo, 'Confirmado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_build_object(
        'Desayuno', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Pediatría' AND orden < 10),
        'Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Pediatría' AND orden < 10)
    ) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Pediatría', ARRAY[v_hoy + 2], v_q_equipo, 'Confirmado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_build_object('Cena', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Pediatría' AND orden < 7)) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Pediatría', ARRAY[v_hoy + 3], v_q_equipo, 'Rechazado', 'diaria', 'Cobertura reducida por jornada institucional.', 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    v_dias_arr := pg_temp._seed_generar_fechas('semanal', v_hoy + 2, v_hoy + 23);
    SELECT jsonb_build_object(
        'Desayuno', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Laboratorio de Guardia' AND orden < 8),
        'Cena', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Laboratorio de Guardia' AND orden < 8)
    ) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Laboratorio de Guardia', v_dias_arr, v_q_equipo, 'Confirmado', 'semanal', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    v_dias_arr := pg_temp._seed_generar_fechas('semanal', v_hoy + 3, v_hoy + 17);
    SELECT jsonb_build_object('Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Hemoterapia' AND orden < 8)) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Hemoterapia', v_dias_arr, v_q_equipo, 'Autorizado', 'semanal', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_build_object('Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Rayos' AND orden < 8)) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Rayos', ARRAY[v_hoy + 2], v_q_equipo, 'Confirmado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    SELECT jsonb_build_object('Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Esterilización' AND orden < 8)) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Esterilización', ARRAY[v_hoy + 3], v_q_equipo, 'Confirmado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    v_dias_arr := pg_temp._seed_generar_fechas('mensual', v_hoy + 25, v_hoy + 56);
    SELECT jsonb_build_object('Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Intendencia' AND orden < 8)) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Intendencia', v_dias_arr, v_q_equipo, 'Confirmado', 'mensual', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);

    -- ------------------------------------------------------------------
    -- 3. HISTÓRICO: últimos 14 días + últimos 3 meses
    -- ------------------------------------------------------------------
    FOR r IN SELECT * FROM (VALUES
        (0,  'Quirófano', ARRAY[-1, -2, -3, -5, -6, -7, -8, -10, -12, -14], 22, 'Autorizado'),
        (1,  'Quirófano', ARRAY[-4], 12, 'Confirmado'),
        (2,  'Quirófano', ARRAY[-9], 10, 'Rechazado'),
        (3,  'Pediatría', ARRAY[-1, -2, -4, -7, -10, -13], 12, 'Autorizado'),
        (4,  'Pediatría', ARRAY[-6], 8, 'Rechazado'),
        (5,  'Médicos Internos', ARRAY[-1, -3, -5, -8, -11, -14], 12, 'Autorizado'),
        (6,  'Médicos Internos', ARRAY[-2], 10, 'Confirmado'),
        (7,  'Neurocirugía', ARRAY[-1, -4, -7, -11], 10, 'Autorizado'),
        (8,  'Laboratorio de Guardia', ARRAY[-2, -5, -9, -12], 10, 'Autorizado'),
        (9,  'Hemoterapia', ARRAY[-1, -6, -13], 9, 'Autorizado'),
        (10, 'Rayos', ARRAY[-3, -8, -14], 9, 'Autorizado'),
        (11, 'Intendencia', ARRAY[-2, -7, -11], 8, 'Autorizado'),
        (12, 'Alimentación', ARRAY[-1, -5, -10], 8, 'Autorizado'),
        (13, 'Esterilización', ARRAY[-4, -9], 8, 'Autorizado'),
        (14, 'Mantenimiento', ARRAY[-3, -12], 8, 'Autorizado')
    ) AS t(s_idx, sector_nombre, offsets, cant, estado_ped)
    LOOP
        SELECT array_agg(v_hoy + o) INTO v_dias_arr FROM unnest(r.offsets) o;
        v_q_equipo := jsonb_build_object(
            'Desayuno', (
                SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (
                    SELECT orden AS ord, dni AS d FROM _seed_personal_sector WHERE sector_nombre = r.sector_nombre AND orden < r.cant
                    UNION ALL SELECT 100, 30000002 WHERE r.sector_nombre = 'Quirófano' AND r.estado_ped = 'Autorizado'
                ) q
            ),
            'Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre = r.sector_nombre AND orden < r.cant),
            'Merienda', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre = r.sector_nombre AND orden < GREATEST(4, r.cant - 2)),
            'Cena', (
                SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (
                    SELECT orden AS ord, dni AS d FROM _seed_personal_sector WHERE sector_nombre = r.sector_nombre AND orden < GREATEST(4, r.cant - 3)
                    UNION ALL SELECT 100, 30000004 WHERE r.sector_nombre = 'Quirófano' AND r.estado_ped = 'Autorizado'
                ) q
            )
        );
        DELETE FROM _seed_solicitudes_creadas;
        v_created := v_created + pg_temp._seed_registrar_pedidos(
            r.sector_nombre, v_dias_arr, v_q_equipo, r.estado_ped, 'diaria',
            CASE WHEN r.estado_ped = 'Rechazado' THEN 'Pedido histórico vencido antes de la confirmación final.' ELSE NULL END,
            CASE WHEN r.estado_ped = 'Autorizado' THEN 'hist_last1' ELSE 'all' END,
            NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora
        );
        IF r.estado_ped = 'Autorizado' THEN
            FOR v_hist_rec IN SELECT DISTINCT dia FROM _seed_solicitudes_creadas ORDER BY dia LOOP
                v_c_idx := 0;
                FOR v_comida_actual IN SELECT DISTINCT comida_nombre FROM _seed_solicitudes_creadas WHERE dia = v_hist_rec.dia ORDER BY comida_nombre LOOP
                    SELECT array_agg(solicitud_id ORDER BY id) INTO v_aut_ids
                    FROM _seed_solicitudes_creadas WHERE dia = v_hist_rec.dia AND comida_nombre = v_comida_actual AND autorizada IS TRUE;
                    IF COALESCE(array_length(v_aut_ids, 1), 0) > 0 THEN
                        v_corte := (array_length(v_aut_ids, 1) * 3) / 4;
                        IF v_corte > 0 THEN
                            v_aut_ids := v_aut_ids[1:v_corte];
                            SELECT v_ini, v_fin INTO v_w_ini, v_w_fin FROM pg_temp._seed_ventana_dia_pasado(v_hist_rec.dia, v_comida_actual, v_horarios);
                            v_inst := pg_temp._seed_instante_en_ventana(v_w_ini, v_w_fin, v_c_idx, 4);
                            SELECT personal_id INTO v_resp_id FROM public.solicitudes WHERE id = v_aut_ids[1];
                            SELECT estado INTO v_resp_estado FROM public.personal WHERE id = v_resp_id;
                            IF (EXTRACT(DAY FROM (v_hist_rec.dia + v_c_idx))::integer % 2) = 0 AND COALESCE(v_resp_estado, false) THEN
                                v_created := v_created + pg_temp._seed_registrar_entrega(v_aut_ids, v_inst, v_resp_id, NULL, NULL, NULL, 'comedor@hospital.gob.ar');
                            ELSE
                                v_t_idx := ((r.s_idx + v_c_idx) % 4) + 1;
                                v_created := v_created + pg_temp._seed_registrar_entrega(v_aut_ids, v_inst, NULL, v_tercero_dnis[v_t_idx], v_tercero_noms[v_t_idx], v_tercero_apes[v_t_idx], 'comedor.noche@hospital.gob.ar');
                            END IF;
                        END IF;
                    END IF;
                    v_c_idx := v_c_idx + 1;
                END LOOP;
            END LOOP;
        END IF;
    END LOOP;

    -- Residentes históricos (días -1,-2,-3,-5,-7,-10,-14)
    DELETE FROM _seed_solicitudes_creadas;
    SELECT array_agg(v_hoy - d) INTO v_dias_arr FROM unnest(ARRAY[1, 2, 3, 5, 7, 10, 14]) d;
    SELECT jsonb_build_object('Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', 30000700 + i) ORDER BY i) FROM generate_series(0, 13) i)) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Residentes', v_dias_arr, v_q_equipo, 'Autorizado', 'diaria', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);
    FOR v_hist_rec IN SELECT DISTINCT dia FROM _seed_solicitudes_creadas ORDER BY dia LOOP
        SELECT array_agg(solicitud_id ORDER BY id) INTO v_aut_ids FROM _seed_solicitudes_creadas WHERE dia = v_hist_rec.dia AND autorizada IS TRUE;
        v_corte := (COALESCE(array_length(v_aut_ids, 1), 0) * 4) / 5;
        IF v_corte > 0 THEN
            v_aut_ids := v_aut_ids[1:v_corte];
            SELECT v_ini, v_fin INTO v_w_ini, v_w_fin FROM pg_temp._seed_ventana_dia_pasado(v_hist_rec.dia, 'Almuerzo', v_horarios);
            v_inst := pg_temp._seed_instante_en_ventana(v_w_ini, v_w_fin, 0, 1);
            SELECT personal_id INTO v_resp_id FROM public.solicitudes WHERE id = v_aut_ids[1];
            SELECT estado INTO v_resp_estado FROM public.personal WHERE id = v_resp_id;
            IF (EXTRACT(DAY FROM v_hist_rec.dia)::integer % 2) = 0 AND COALESCE(v_resp_estado, false) THEN
                v_created := v_created + pg_temp._seed_registrar_entrega(v_aut_ids, v_inst, v_resp_id, NULL, NULL, NULL, 'comedor@hospital.gob.ar');
            ELSE
                v_created := v_created + pg_temp._seed_registrar_entrega(v_aut_ids, v_inst, NULL, v_tercero_dnis[3], v_tercero_noms[3], v_tercero_apes[3], 'comedor.noche@hospital.gob.ar');
            END IF;
        END IF;
    END LOOP;

    -- Históricos de 3 meses anteriores (mensuales Pediatría + Médicos Internos, y semanales Quirófano)
    v_mes_ant := date_trunc('month', v_hoy)::date - 1;
    v_primer_mes := date_trunc('month', v_mes_ant)::date;
    FOR v_idx_t IN 1..2 LOOP
        v_primer_mes := date_trunc('month', v_primer_mes - 1)::date;
    END LOOP;

    DELETE FROM _seed_solicitudes_creadas;
    v_dias_arr := pg_temp._seed_generar_fechas('mensual', v_primer_mes, date_trunc('month', v_mes_ant)::date);
    SELECT jsonb_build_object(
        'Desayuno', (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000005 d UNION ALL SELECT 1, 30000006 UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Pediatría' AND orden BETWEEN 1 AND 8) q),
        'Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000005 d UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Pediatría' AND orden BETWEEN 1 AND 8) q)
    ) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Pediatría', v_dias_arr, v_q_equipo, 'Autorizado', 'mensual', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);
    FOR v_hist_rec IN SELECT DISTINCT dia FROM _seed_solicitudes_creadas ORDER BY dia LOOP
        v_c_idx := 0;
        FOR v_comida_actual IN SELECT DISTINCT comida_nombre FROM _seed_solicitudes_creadas WHERE dia = v_hist_rec.dia ORDER BY comida_nombre LOOP
            SELECT array_agg(solicitud_id ORDER BY id) INTO v_aut_ids FROM _seed_solicitudes_creadas WHERE dia = v_hist_rec.dia AND comida_nombre = v_comida_actual AND autorizada IS TRUE;
            IF COALESCE(array_length(v_aut_ids, 1), 0) > 0 THEN
                SELECT v_ini, v_fin INTO v_w_ini, v_w_fin FROM pg_temp._seed_ventana_dia_pasado(v_hist_rec.dia, v_comida_actual, v_horarios);
                v_inst := pg_temp._seed_instante_en_ventana(v_w_ini, v_w_fin, v_c_idx, 2);
                SELECT personal_id INTO v_resp_id FROM public.solicitudes WHERE id = v_aut_ids[1];
                SELECT estado INTO v_resp_estado FROM public.personal WHERE id = v_resp_id;
                IF (EXTRACT(DAY FROM (v_hist_rec.dia + v_c_idx))::integer % 2) = 0 AND COALESCE(v_resp_estado, false) THEN
                    v_created := v_created + pg_temp._seed_registrar_entrega(v_aut_ids, v_inst, v_resp_id, NULL, NULL, NULL, 'comedor@hospital.gob.ar');
                ELSE
                    v_t_idx := ((1 + v_c_idx) % 4) + 1;
                    v_created := v_created + pg_temp._seed_registrar_entrega(v_aut_ids, v_inst, NULL, v_tercero_dnis[v_t_idx], v_tercero_noms[v_t_idx], v_tercero_apes[v_t_idx], 'comedor.noche@hospital.gob.ar');
                END IF;
            END IF;
            v_c_idx := v_c_idx + 1;
        END LOOP;
    END LOOP;

    DELETE FROM _seed_solicitudes_creadas;
    v_dias_arr := pg_temp._seed_generar_fechas('mensual', v_primer_mes + 9, date_trunc('month', v_mes_ant)::date + 9);
    SELECT jsonb_build_object('Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', dni) ORDER BY orden) FROM _seed_personal_sector WHERE sector_nombre='Médicos Internos' AND orden < 10)) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Médicos Internos', v_dias_arr, v_q_equipo, 'Autorizado', 'mensual', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);
    FOR v_hist_rec IN SELECT DISTINCT dia FROM _seed_solicitudes_creadas ORDER BY dia LOOP
        SELECT array_agg(solicitud_id ORDER BY id) INTO v_aut_ids FROM _seed_solicitudes_creadas WHERE dia = v_hist_rec.dia AND autorizada IS TRUE;
        v_corte := (COALESCE(array_length(v_aut_ids, 1), 0) * 4) / 5;
        IF v_corte > 0 THEN
            v_aut_ids := v_aut_ids[1:v_corte];
            SELECT v_ini, v_fin INTO v_w_ini, v_w_fin FROM pg_temp._seed_ventana_dia_pasado(v_hist_rec.dia, 'Almuerzo', v_horarios);
            v_inst := pg_temp._seed_instante_en_ventana(v_w_ini, v_w_fin, 0, 1);
            SELECT personal_id INTO v_resp_id FROM public.solicitudes WHERE id = v_aut_ids[1];
            SELECT estado INTO v_resp_estado FROM public.personal WHERE id = v_resp_id;
            IF (EXTRACT(DAY FROM v_hist_rec.dia)::integer % 2) = 0 AND COALESCE(v_resp_estado, false) THEN
                v_created := v_created + pg_temp._seed_registrar_entrega(v_aut_ids, v_inst, v_resp_id, NULL, NULL, NULL, 'comedor@hospital.gob.ar');
            ELSE
                v_created := v_created + pg_temp._seed_registrar_entrega(v_aut_ids, v_inst, NULL, v_tercero_dnis[4], v_tercero_noms[4], v_tercero_apes[4], 'comedor.noche@hospital.gob.ar');
            END IF;
        END IF;
    END LOOP;

    DELETE FROM _seed_solicitudes_creadas;
    v_dias_arr := pg_temp._seed_generar_fechas('semanal', v_hoy - 35, v_hoy - 21);
    SELECT jsonb_build_object('Almuerzo', (SELECT jsonb_agg(jsonb_build_object('dni', d) ORDER BY ord) FROM (SELECT 0 ord, 30000001 d UNION ALL SELECT 10+orden, dni FROM _seed_personal_sector WHERE sector_nombre='Quirófano' AND orden BETWEEN 1 AND 14) q)) INTO v_q_equipo;
    v_created := v_created + pg_temp._seed_registrar_pedidos('Quirófano', v_dias_arr, v_q_equipo, 'Autorizado', 'semanal', NULL, 'all', NULL, 'alimentacion@hospital.gob.ar', v_hoy, v_ahora);
    FOR v_hist_rec IN SELECT DISTINCT dia FROM _seed_solicitudes_creadas ORDER BY dia LOOP
        SELECT array_agg(solicitud_id ORDER BY id) INTO v_aut_ids FROM _seed_solicitudes_creadas WHERE dia = v_hist_rec.dia AND autorizada IS TRUE;
        v_corte := (COALESCE(array_length(v_aut_ids, 1), 0) * 4) / 5;
        IF v_corte > 0 THEN
            v_aut_ids := v_aut_ids[1:v_corte];
            SELECT v_ini, v_fin INTO v_w_ini, v_w_fin FROM pg_temp._seed_ventana_dia_pasado(v_hist_rec.dia, 'Almuerzo', v_horarios);
            v_inst := pg_temp._seed_instante_en_ventana(v_w_ini, v_w_fin, 0, 1);
            SELECT personal_id INTO v_resp_id FROM public.solicitudes WHERE id = v_aut_ids[1];
            SELECT estado INTO v_resp_estado FROM public.personal WHERE id = v_resp_id;
            IF (EXTRACT(DAY FROM v_hist_rec.dia)::integer % 2) = 0 AND COALESCE(v_resp_estado, false) THEN
                v_created := v_created + pg_temp._seed_registrar_entrega(v_aut_ids, v_inst, v_resp_id, NULL, NULL, NULL, 'comedor@hospital.gob.ar');
            ELSE
                v_created := v_created + pg_temp._seed_registrar_entrega(v_aut_ids, v_inst, NULL, v_tercero_dnis[1], v_tercero_noms[1], v_tercero_apes[1], 'comedor.noche@hospital.gob.ar');
            END IF;
        END IF;
    END LOOP;

    -- Persona dada de baja visible en históricos (Inés Histórica, dni 30000900)
    v_dia_hist := v_hoy - 40;
    IF EXTRACT(DAY FROM v_dia_hist)::integer IN (1, 10) THEN
        v_dia_hist := v_hoy - 41;
    END IF;
    SELECT id INTO v_menu_gen_id FROM public.tipos_menu WHERE nombre = 'General' LIMIT 1;
    IF NOT EXISTS (
        SELECT 1 FROM _seed_pedidos_previos pp
        JOIN public.sectores s ON s.id = pp.sector_id
        WHERE s.nombre = 'Pediatría' AND pp.fecha_pedido = v_dia_hist
    ) THEN
        SELECT id INTO v_sector_id FROM public.sectores WHERE nombre = 'Pediatría' LIMIT 1;
        SELECT id INTO v_user_id FROM public.users WHERE lower(email) = 'jefe.pediatria@hospital.gob.ar' LIMIT 1;
        SELECT id INTO v_comida_id FROM public.tipos_comida WHERE nombre = 'Cena' LIMIT 1;
        SELECT id INTO v_p_idx FROM public.personal WHERE dni = 30000900 LIMIT 1;
        IF v_sector_id IS NOT NULL AND v_user_id IS NOT NULL AND v_p_idx IS NOT NULL THEN
            INSERT INTO public.pedidos (fecha_pedido, fecha_creacion, fecha_modificacion, fecha_eliminacion, sector_id, usuario_id, estado_id, programacion_id, motivo_rechazo)
            VALUES (v_dia_hist, (v_dia_hist + time '05:30:00')::timestamptz, (v_dia_hist + time '05:30:00')::timestamptz, NULL, v_sector_id, v_user_id, (SELECT id FROM public.estados WHERE nombre = 'Autorizado' LIMIT 1), NULL, NULL)
            RETURNING id INTO v_pedido_id;
            v_created := v_created + 1;
            INSERT INTO public.solicitudes (estado, fecha_eliminacion, pedido_id, personal_id, tipo_comida_id, tipo_menu_id)
            VALUES (false, NULL, v_pedido_id, v_p_idx, v_comida_id, v_menu_gen_id)
            RETURNING id INTO v_sol_hist_id;
            v_created := v_created + 1;
            INSERT INTO public.autorizaciones (solicitud_id, autorizada, fecha_autorizacion, user_id)
            VALUES (v_sol_hist_id, true, v_dia_hist + time '06:00:00', (SELECT id FROM public.users WHERE lower(email) = 'alimentacion@hospital.gob.ar' LIMIT 1));
            v_created := v_created + 1;
        END IF;
    END IF;

    RAISE NOTICE 'Seed completado: % registros nuevos.', v_created;
END $$;

-- =============================================================================
-- 4. Sincronización final de secuencias
-- =============================================================================

SELECT pg_catalog.setval('public.autorizaciones_id_seq', COALESCE((SELECT MAX(id) FROM public.autorizaciones), 1), (SELECT COUNT(*) > 0 FROM public.autorizaciones));
SELECT pg_catalog.setval('public.cupos_id_seq', COALESCE((SELECT MAX(id) FROM public.cupos), 1), (SELECT COUNT(*) > 0 FROM public.cupos));
SELECT pg_catalog.setval('public.entregas_id_seq', COALESCE((SELECT MAX(id) FROM public.entregas), 1), (SELECT COUNT(*) > 0 FROM public.entregas));
SELECT pg_catalog.setval('public.estados_id_seq', COALESCE((SELECT MAX(id) FROM public.estados), 1), (SELECT COUNT(*) > 0 FROM public.estados));
SELECT pg_catalog.setval('public.operaciones_id_seq', COALESCE((SELECT MAX(id) FROM public.operaciones), 1), (SELECT COUNT(*) > 0 FROM public.operaciones));
SELECT pg_catalog.setval('public.pedidos_id_seq', COALESCE((SELECT MAX(id) FROM public.pedidos), 1), (SELECT COUNT(*) > 0 FROM public.pedidos));
SELECT pg_catalog.setval('public.permisos_id_seq', COALESCE((SELECT MAX(id) FROM public.permisos), 1), (SELECT COUNT(*) > 0 FROM public.permisos));
SELECT pg_catalog.setval('public.personal_id_seq', COALESCE((SELECT MAX(id) FROM public.personal), 1), (SELECT COUNT(*) > 0 FROM public.personal));
SELECT pg_catalog.setval('public.programaciones_pedidos_id_seq', COALESCE((SELECT MAX(id) FROM public.programaciones_pedidos), 1), (SELECT COUNT(*) > 0 FROM public.programaciones_pedidos));
SELECT pg_catalog.setval('public.roles_id_seq', COALESCE((SELECT MAX(id) FROM public.roles), 1), (SELECT COUNT(*) > 0 FROM public.roles));
SELECT pg_catalog.setval('public.sectores_id_seq', COALESCE((SELECT MAX(id) FROM public.sectores), 1), (SELECT COUNT(*) > 0 FROM public.sectores));
SELECT pg_catalog.setval('public.solicitudes_id_seq', COALESCE((SELECT MAX(id) FROM public.solicitudes), 1), (SELECT COUNT(*) > 0 FROM public.solicitudes));
SELECT pg_catalog.setval('public.tipos_comida_id_seq', COALESCE((SELECT MAX(id) FROM public.tipos_comida), 1), (SELECT COUNT(*) > 0 FROM public.tipos_comida));
SELECT pg_catalog.setval('public.tipos_menu_id_seq', COALESCE((SELECT MAX(id) FROM public.tipos_menu), 1), (SELECT COUNT(*) > 0 FROM public.tipos_menu));
SELECT pg_catalog.setval('public.tipos_operacion_id_seq', COALESCE((SELECT MAX(id) FROM public.tipos_operacion), 1), (SELECT COUNT(*) > 0 FROM public.tipos_operacion));
SELECT pg_catalog.setval('public.tipos_personal_id_seq', COALESCE((SELECT MAX(id) FROM public.tipos_personal), 1), (SELECT COUNT(*) > 0 FROM public.tipos_personal));
SELECT pg_catalog.setval('public.users_id_seq', COALESCE((SELECT MAX(id) FROM public.users), 1), (SELECT COUNT(*) > 0 FROM public.users));

COMMIT;
