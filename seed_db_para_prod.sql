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
-- 3. Carga idempotente de catálogos, personal y circuito de comidas (seed-db)
-- =============================================================================

DO $$
DECLARE
    v_ahora timestamp without time zone := localtimestamp;
    v_ahora_tz timestamp with time zone := clock_timestamp();
    v_hoy date := CURRENT_DATE;
    v_created integer := 0;

    r RECORD;
    c RECORD;
    v_rol_id integer;
    v_user_id integer;
    v_user_rol_nombre text;
    v_user_elim timestamp with time zone;
    v_sector_id integer;
    v_sector_activo boolean;
    v_sector_elim timestamp with time zone;
    v_tipo_pers_id integer;
    v_tipo_menu_id integer;

    v_jefe_email text;
    v_jefe_id integer;
    v_jefe_activo boolean;
    v_jefe_elim timestamp with time zone;
    v_jefe_rol text;
    v_jefe_sector_id integer;

    v_alim_id integer;
    v_alim_activo boolean;
    v_alim_elim timestamp with time zone;
    v_alim_rol text;

    v_comedor_id integer;
    v_comedor_activo boolean;
    v_comedor_elim timestamp with time zone;
    v_comedor_rol text;

    v_comida_id integer;
    v_cupo_cant integer;
    v_prog_id integer;
    v_dia date;
    v_invalido boolean;
    v_estado_nombre text;
    v_estado_id integer;
    v_pedido_id integer;
    v_instante timestamp without time zone;
    v_instante_tz timestamp with time zone;

    v_idx integer;
    v_dni integer;
    v_p_id integer;
    v_p_menu_id integer;
    v_sol_id integer;
    v_sol_ids integer[];
    v_aut_id integer;
    v_entrega_id integer;
    v_resp RECORD;
    v_ret_pos integer;
    v_sol_idx integer;
BEGIN
    -- Snapshot de pedidos previos (incluidas bajas lógicas), igual que seed_database()
    CREATE TEMP TABLE _seed_pedidos_previos ON COMMIT DROP AS
    SELECT sector_id, fecha_pedido FROM public.pedidos;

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

    -- Tipos de comida
    FOREACH v_estado_nombre IN ARRAY ARRAY['Desayuno', 'Almuerzo', 'Merienda', 'Cena'] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.tipos_comida WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.tipos_comida (nombre) VALUES (v_estado_nombre);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Tipos de menú
    FOREACH v_estado_nombre IN ARRAY ARRAY['General', 'Vegetariano', 'Celíaco'] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.tipos_menu WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.tipos_menu (nombre, activo) VALUES (v_estado_nombre, true);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Tipos de personal
    FOREACH v_estado_nombre IN ARRAY ARRAY['Personal Fijo', 'Residente'] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.tipos_personal WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.tipos_personal (nombre) VALUES (v_estado_nombre);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Estados
    FOREACH v_estado_nombre IN ARRAY ARRAY['Confirmado', 'Autorizado', 'Rechazado'] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.estados WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.estados (nombre) VALUES (v_estado_nombre);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Tipos de operación
    FOREACH v_estado_nombre IN ARRAY ARRAY['Creación', 'Edición', 'Eliminación', 'Autorización', 'Entrega'] LOOP
        IF NOT EXISTS (SELECT 1 FROM public.tipos_operacion WHERE nombre = v_estado_nombre) THEN
            INSERT INTO public.tipos_operacion (nombre) VALUES (v_estado_nombre);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Sectores
    FOR r IN SELECT * FROM (VALUES
        ('Quirófano', 'Área quirúrgica central.', true),
        ('Médicos Internos', 'Internación clínica.', true),
        ('Pediatría', 'Atención pediátrica general.', true),
        ('Neurocirugía', 'Neurocirugía infantil.', true),
        ('Laboratorio de Guardia', 'Análisis de emergencias.', true),
        ('Intendencia', 'Maestranza e intendencia.', true),
        ('Alimentación', 'Alimentación y dietética.', true),
        ('Hemoterapia', 'Medicina transfusional.', true),
        ('Rayos', 'Diagnóstico por imágenes.', true),
        ('Esterilización', 'Preparación de materiales.', true),
        ('Mantenimiento', 'Mantenimiento hospitalario.', true),
        ('Sector en Refacción', 'Inactivo, sin asociaciones iniciales.', false)
    ) AS t(nombre, descripcion, activo)
    LOOP
        IF NOT EXISTS (SELECT 1 FROM public.sectores WHERE lower(nombre) = lower(r.nombre)) THEN
            INSERT INTO public.sectores (nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion)
            VALUES (r.nombre, r.descripcion, r.activo, v_ahora_tz, v_ahora_tz, NULL);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Cupos (25 por cada sector activo y no eliminado x cada tipo de comida)
    FOR r IN
        SELECT s.id AS sector_id, tc.id AS tipo_comida_id
        FROM public.sectores s
        CROSS JOIN public.tipos_comida tc
        WHERE s.activo IS TRUE AND s.fecha_eliminacion IS NULL
    LOOP
        IF NOT EXISTS (
            SELECT 1 FROM public.cupos
            WHERE sector_id = r.sector_id AND tipo_comida_id = r.tipo_comida_id
        ) THEN
            INSERT INTO public.cupos (cantidad, sector_id, tipo_comida_id)
            VALUES (25, r.sector_id, r.tipo_comida_id);
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Usuarios y asociaciones jefes_sector
    FOR r IN SELECT * FROM (VALUES
        ('demo@example.com', 40000000, 'Administrador', 'General', 'Administrador', NULL, '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true),
        ('admin@hospital.gob.ar', 40000001, 'Martín', 'Gómez', 'Administrador', NULL, '$2b$12$lcx4nMa8L8FxdrHBSH2tsehg8d6mbYjI12LZIJWc1.lrYBYV.0YEm', true),
        ('jefe.quirofano@hospital.gob.ar', 40000002, 'Laura', 'Ferrer', 'Jefe de Servicio', 'Quirófano', '$2b$12$t5kML03KYTr3JsKzS4nZfu6YgX2M92IsDVYuJbi27FEwRBXBKjLWK', true),
        ('jefe.internos@hospital.gob.ar', 40000003, 'Carlos', 'Bilardo', 'Jefe de Servicio', 'Médicos Internos', '$2b$12$zovoFAEtJroEs/TClsMGauS0vRIKRmp4bogMkAdIO4VKam8.S1SIS', true),
        ('jefe.pediatria@hospital.gob.ar', 40000004, 'Lucía', 'Méndez', 'Jefe de Servicio', 'Pediatría', '$2b$12$rlSEAIY6bJ5UHrfDRlHYzuVoKq7SUJWdqpm.Y6w6x/Ni.9rlOHLES', true),
        ('jefe.bloqueado@hospital.gob.ar', 40000005, 'Esteban', 'Paredes', 'Jefe de Servicio', 'Quirófano', '$2b$12$MYSgOYKdy2Fu7ZvA0JtJ2eq1Fr46JHkfEfWoydnpnL1hRCdo96HK2', false),
        ('jefe.quirofano.turno@hospital.gob.ar', 40000006, 'Ana', 'Torres', 'Jefe de Servicio', 'Quirófano', '$2b$12$CkQrEiZfc4wyuq5I5nEC2.OhQv4xBT199unqkloxcs4FjuXSqgbXS', true),
        ('jefe.laboratorio@hospital.gob.ar', 40000007, 'Diego', 'Suárez', 'Jefe de Servicio', 'Laboratorio de Guardia', '$2b$12$G6Zs59nttdbd6I0JBzjIWO/zRJwHAXchS.Y2zmAYLktPEM8meTn3K', true),
        ('alimentacion@hospital.gob.ar', 40000010, 'Patricia', 'Dietista', 'Servicio de Alimentación', NULL, '$2b$12$I6FSWTSf9LrAU8ZejpxISO.YtFnkK3Bc0nNct/hZkrmYKh6LtOCsW', true),
        ('alimentacion.turno@hospital.gob.ar', 40000011, 'Paula', 'Vega', 'Servicio de Alimentación', NULL, '$2b$12$zMEFd.Ro8ZUsEID4z9rsuu8U8pitM6fo.V4tHRoD/egHpTpCvlThC', true),
        ('comedor@hospital.gob.ar', 40000020, 'Roberto', 'Operador', 'Sector Comedor', NULL, '$2b$12$gBkBb7yzAMtELYK1LQUwxuRXuU2OVRPVXBe9Za629XQlGHwq2wTtO', true),
        ('comedor.turno@hospital.gob.ar', 40000021, 'Gabriela', 'Ramos', 'Sector Comedor', NULL, '$2b$12$O5OYe0RbPUgFfiHci6CFPuUd.GnkdoP5Q.tgmD2UcIJfFTH.Lnagm', true)
    ) AS t(email, dni, nombre, apellido, rol_nombre, sector_nombre, password_hash, activo)
    LOOP
        SELECT u.id INTO v_user_id
        FROM public.users u
        WHERE lower(u.email) = lower(r.email)
        LIMIT 1;

        IF v_user_id IS NULL THEN
            SELECT id INTO v_rol_id FROM public.roles WHERE nombre = r.rol_nombre LIMIT 1;
            INSERT INTO public.users (dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion)
            VALUES (r.dni, r.email, r.password_hash, r.activo, r.nombre, r.apellido, v_rol_id, v_ahora_tz, v_ahora_tz, NULL)
            RETURNING id INTO v_user_id;
            v_created := v_created + 1;
        END IF;

        IF r.sector_nombre IS NOT NULL THEN
            SELECT s.id, s.activo, s.fecha_eliminacion
            INTO v_sector_id, v_sector_activo, v_sector_elim
            FROM public.sectores s
            WHERE lower(s.nombre) = lower(r.sector_nombre)
            LIMIT 1;

            SELECT ro.nombre, u.fecha_eliminacion
            INTO v_user_rol_nombre, v_user_elim
            FROM public.users u
            JOIN public.roles ro ON ro.id = u.rol_id
            WHERE u.id = v_user_id;

            IF v_sector_id IS NOT NULL
               AND NOT EXISTS (SELECT 1 FROM public.jefes_sector WHERE usuario_id = v_user_id)
               AND v_user_rol_nombre = 'Jefe de Servicio'
               AND v_user_elim IS NULL
               AND v_sector_activo IS TRUE
               AND v_sector_elim IS NULL
            THEN
                INSERT INTO public.jefes_sector (usuario_id, sector_id)
                VALUES (v_user_id, v_sector_id);
                v_created := v_created + 1;
            END IF;
        END IF;
    END LOOP;

    -- Personal (conserva registros existentes por DNI, incluidas bajas)
    FOR r IN SELECT * FROM (VALUES
        (30000001, 'Mariana', 'López', 'Personal Fijo', 'General', 'Quirófano', true, false),
        (30000002, 'Andrés', 'Ríos', 'Residente', 'Vegetariano', NULL, true, false),
        (30000003, 'Facundo', 'Quiroga', 'Personal Fijo', 'Celíaco', 'Médicos Internos', true, false),
        (30000004, 'Sofía', 'Albarracín', 'Residente', 'General', NULL, true, false),
        (30000005, 'Joaquín', 'Morales', 'Personal Fijo', 'General', 'Pediatría', true, false),
        (30000006, 'Clara', 'Vidal', 'Residente', 'Vegetariano', NULL, true, false),
        (30000100, 'Valentina', 'Acosta', 'Personal Fijo', 'General', 'Quirófano', true, true),
        (30000101, 'Mateo', 'Acosta', 'Personal Fijo', 'Vegetariano', 'Quirófano', true, true),
        (30000102, 'Camila', 'Acosta', 'Personal Fijo', 'Celíaco', 'Quirófano', true, true),
        (30000103, 'Nicolás', 'Acosta', 'Personal Fijo', 'General', 'Quirófano', true, true),
        (30000104, 'Julieta', 'Acosta', 'Personal Fijo', 'Vegetariano', 'Quirófano', true, true),
        (30000105, 'Tomás', 'Acosta', 'Personal Fijo', 'Celíaco', 'Quirófano', true, true),
        (30000106, 'Valentina', 'Benítez', 'Personal Fijo', 'General', 'Quirófano', true, true),
        (30000107, 'Mateo', 'Benítez', 'Personal Fijo', 'Vegetariano', 'Quirófano', true, true),
        (30000108, 'Camila', 'Benítez', 'Personal Fijo', 'Celíaco', 'Quirófano', true, true),
        (30000109, 'Nicolás', 'Benítez', 'Personal Fijo', 'General', 'Quirófano', true, true),
        (30000110, 'Julieta', 'Benítez', 'Personal Fijo', 'Vegetariano', 'Quirófano', true, true),
        (30000111, 'Tomás', 'Benítez', 'Personal Fijo', 'Celíaco', 'Quirófano', true, true),
        (30000112, 'Valentina', 'Castro', 'Personal Fijo', 'General', 'Quirófano', true, true),
        (30000113, 'Mateo', 'Castro', 'Personal Fijo', 'Vegetariano', 'Quirófano', true, true),
        (30000114, 'Camila', 'Castro', 'Personal Fijo', 'Celíaco', 'Quirófano', true, true),
        (30000115, 'Nicolás', 'Castro', 'Personal Fijo', 'General', 'Quirófano', true, true),
        (30000116, 'Julieta', 'Castro', 'Personal Fijo', 'Vegetariano', 'Quirófano', true, true),
        (30000117, 'Tomás', 'Castro', 'Personal Fijo', 'Celíaco', 'Quirófano', true, true),
        (30000118, 'Valentina', 'Díaz', 'Personal Fijo', 'General', 'Quirófano', true, true),
        (30000119, 'Mateo', 'Díaz', 'Personal Fijo', 'Vegetariano', 'Quirófano', true, true),
        (30000120, 'Camila', 'Díaz', 'Personal Fijo', 'Celíaco', 'Quirófano', true, true),
        (30000121, 'Nicolás', 'Díaz', 'Personal Fijo', 'General', 'Quirófano', true, true),
        (30000122, 'Julieta', 'Díaz', 'Personal Fijo', 'Vegetariano', 'Quirófano', true, true),
        (30000123, 'Tomás', 'Díaz', 'Personal Fijo', 'Celíaco', 'Quirófano', true, true),
        (30000124, 'Valentina', 'Escobar', 'Personal Fijo', 'General', 'Quirófano', true, true),
        (30000125, 'Mateo', 'Escobar', 'Personal Fijo', 'Vegetariano', 'Quirófano', true, true),
        (30000126, 'Camila', 'Escobar', 'Personal Fijo', 'Celíaco', 'Quirófano', true, true),
        (30000127, 'Nicolás', 'Escobar', 'Personal Fijo', 'General', 'Quirófano', true, true),
        (30000128, 'Julieta', 'Escobar', 'Personal Fijo', 'Vegetariano', 'Quirófano', true, true),
        (30000129, 'Tomás', 'Escobar', 'Personal Fijo', 'Celíaco', 'Quirófano', true, true),
        (30000202, 'Elena', 'Benítez 1', 'Personal Fijo', 'Vegetariano', 'Médicos Internos', true, true),
        (30000203, 'Pablo', 'Benítez 1', 'Personal Fijo', 'Celíaco', 'Médicos Internos', true, true),
        (30000204, 'Elena', 'Castro 2', 'Personal Fijo', 'Celíaco', 'Pediatría', true, true),
        (30000205, 'Pablo', 'Castro 2', 'Personal Fijo', 'General', 'Pediatría', true, true),
        (30000206, 'Elena', 'Díaz 3', 'Personal Fijo', 'General', 'Neurocirugía', true, true),
        (30000207, 'Pablo', 'Díaz 3', 'Personal Fijo', 'Vegetariano', 'Neurocirugía', true, true),
        (30000208, 'Elena', 'Escobar 4', 'Personal Fijo', 'Vegetariano', 'Laboratorio de Guardia', true, true),
        (30000209, 'Pablo', 'Escobar 4', 'Personal Fijo', 'Celíaco', 'Laboratorio de Guardia', true, true),
        (30000210, 'Elena', 'Acosta 5', 'Personal Fijo', 'Celíaco', 'Intendencia', true, true),
        (30000211, 'Pablo', 'Acosta 5', 'Personal Fijo', 'General', 'Intendencia', true, true),
        (30000212, 'Elena', 'Benítez 6', 'Personal Fijo', 'General', 'Alimentación', true, true),
        (30000213, 'Pablo', 'Benítez 6', 'Personal Fijo', 'Vegetariano', 'Alimentación', true, true),
        (30000214, 'Elena', 'Castro 7', 'Personal Fijo', 'Vegetariano', 'Hemoterapia', true, true),
        (30000215, 'Pablo', 'Castro 7', 'Personal Fijo', 'Celíaco', 'Hemoterapia', true, true),
        (30000216, 'Elena', 'Díaz 8', 'Personal Fijo', 'Celíaco', 'Rayos', true, true),
        (30000217, 'Pablo', 'Díaz 8', 'Personal Fijo', 'General', 'Rayos', true, true),
        (30000218, 'Elena', 'Escobar 9', 'Personal Fijo', 'General', 'Esterilización', true, true),
        (30000219, 'Pablo', 'Escobar 9', 'Personal Fijo', 'Vegetariano', 'Esterilización', true, true),
        (30000220, 'Elena', 'Acosta 10', 'Personal Fijo', 'Vegetariano', 'Mantenimiento', true, true),
        (30000221, 'Pablo', 'Acosta 10', 'Personal Fijo', 'Celíaco', 'Mantenimiento', true, true),
        (30000900, 'Inés', 'Histórica', 'Personal Fijo', 'Celíaco', 'Pediatría', false, false),
        (30000901, 'Bruno', 'Sin pedidos', 'Residente', 'General', NULL, false, false),
        (30000902, 'Eva', 'Disponible', 'Residente', 'General', NULL, true, false)
    ) AS t(dni, nombre, apellido, tipo_personal_nombre, tipo_menu_nombre, sector_nombre, activo_default, hereda_sector)
    LOOP
        IF NOT EXISTS (SELECT 1 FROM public.personal WHERE dni = r.dni) THEN
            SELECT id INTO v_tipo_pers_id FROM public.tipos_personal WHERE nombre = r.tipo_personal_nombre LIMIT 1;
            SELECT id INTO v_tipo_menu_id FROM public.tipos_menu WHERE nombre = r.tipo_menu_nombre LIMIT 1;
            v_sector_id := NULL;
            v_sector_activo := r.activo_default;
            IF r.sector_nombre IS NOT NULL THEN
                SELECT id, activo INTO v_sector_id, v_sector_activo
                FROM public.sectores
                WHERE lower(nombre) = lower(r.sector_nombre)
                LIMIT 1;
            END IF;
            INSERT INTO public.personal (
                dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id,
                sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion
            ) VALUES (
                r.dni, r.nombre, r.apellido,
                CASE WHEN r.hereda_sector THEN COALESCE(v_sector_activo, r.activo_default) ELSE r.activo_default END,
                v_tipo_pers_id, v_tipo_menu_id,
                v_sector_id, v_ahora_tz, v_ahora_tz, NULL
            );
            v_created := v_created + 1;
        END IF;
    END LOOP;

    -- Escenarios de demostración (idénticos a los 11 llamados a `caso(...)` en seed.py)
    FOR c IN SELECT * FROM (VALUES
        (
            1, 'Quirófano', 'Desayuno', ARRAY[v_hoy]::date[],
            ARRAY[30000001, 30000002]::integer[], NULL::text, 2::integer,
            ARRAY[30000001, 30000002]::integer[], ARRAY['1', '2']::text[], 'diaria'
        ),
        (
            2, 'Quirófano', 'Almuerzo', ARRAY[v_hoy]::date[],
            ARRAY[
                30000100, 30000101, 30000102, 30000103, 30000104, 30000105, 30000106,
                30000107, 30000108, 30000109, 30000110, 30000111, 30000112, 30000113,
                30000114, 30000115, 30000116, 30000117, 30000118, 30000119, 30000120,
                30000121, 30000122, 30000123, 30000124, 30000125, 30000126, 30000127
            ]::integer[], NULL::text, 26::integer,
            ARRAY[30000100, 30000129]::integer[], ARRAY['1', '2,3,4']::text[], 'diaria'
        ),
        (
            3, 'Quirófano', 'Merienda', ARRAY[v_hoy]::date[],
            ARRAY[30000001, 30000002, 30000004]::integer[], NULL::text, 2::integer,
            ARRAY[]::integer[], ARRAY[]::text[], 'diaria'
        ),
        (
            4, 'Quirófano', 'Cena', ARRAY[v_hoy]::date[],
            ARRAY[30000001, 30000002]::integer[], NULL::text, 2::integer,
            ARRAY[]::integer[], ARRAY[]::text[], 'diaria'
        ),
        (
            5, 'Médicos Internos', 'Almuerzo', ARRAY[v_hoy]::date[],
            ARRAY[30000003, 30000004, 30000006]::integer[], NULL::text, NULL::integer,
            ARRAY[]::integer[], ARRAY[]::text[], 'diaria'
        ),
        (
            6, 'Pediatría', 'Cena', ARRAY[v_hoy]::date[],
            ARRAY[30000005, 30000006]::integer[], NULL::text, 0::integer,
            ARRAY[]::integer[], ARRAY[]::text[], 'diaria'
        ),
        (
            7, 'Quirófano', 'Almuerzo', ARRAY[v_hoy + 1]::date[],
            ARRAY[30000001, 30000002]::integer[], NULL::text, NULL::integer,
            ARRAY[]::integer[], ARRAY[]::text[], 'diaria'
        ),
        (
            8, 'Quirófano', 'Cena', ARRAY[v_hoy + 2, v_hoy + 9, v_hoy + 16]::date[],
            ARRAY[30000001, 30000002, 30000004]::integer[], NULL::text, NULL::integer,
            ARRAY[]::integer[], ARRAY[]::text[], 'semanal'
        ),
        (
            9, 'Quirófano', 'Almuerzo', ARRAY[v_hoy - 8, v_hoy - 7, v_hoy - 6]::date[],
            ARRAY[30000001, 30000002]::integer[], NULL::text, 1::integer,
            ARRAY[30000001]::integer[], ARRAY['1']::text[], 'diaria'
        ),
        (
            10, 'Pediatría', 'Desayuno',
            ARRAY[
                (date_trunc('month', v_hoy)::date - INTERVAL '3 months')::date,
                (date_trunc('month', v_hoy)::date - INTERVAL '2 months')::date,
                (date_trunc('month', v_hoy)::date - INTERVAL '1 month')::date
            ]::date[],
            ARRAY[30000005, 30000006]::integer[], NULL::text, 2::integer,
            ARRAY[30000005]::integer[], ARRAY['1,2']::text[], 'mensual'
        ),
        (
            11, 'Pediatría', 'Cena', ARRAY[v_hoy - 40]::date[],
            ARRAY[30000900]::integer[], 'General'::text, 1::integer,
            ARRAY[]::integer[], ARRAY[]::text[], 'diaria'
        )
    ) AS t(orden, sector_nombre, comida_nombre, dias, dnis, menu_override, autorizadas, ret_dnis, ret_grupos, periodicidad)
    ORDER BY t.orden
    LOOP
        SELECT s.id, s.activo, s.fecha_eliminacion
        INTO v_sector_id, v_sector_activo, v_sector_elim
        FROM public.sectores s
        WHERE lower(s.nombre) = lower(c.sector_nombre)
        LIMIT 1;

        v_jefe_email := CASE c.sector_nombre
            WHEN 'Quirófano' THEN 'jefe.quirofano@hospital.gob.ar'
            WHEN 'Médicos Internos' THEN 'jefe.internos@hospital.gob.ar'
            WHEN 'Pediatría' THEN 'jefe.pediatria@hospital.gob.ar'
        END;

        SELECT u.id, u.activo, u.fecha_eliminacion, ro.nombre
        INTO v_jefe_id, v_jefe_activo, v_jefe_elim, v_jefe_rol
        FROM public.users u
        JOIN public.roles ro ON ro.id = u.rol_id
        WHERE lower(u.email) = lower(v_jefe_email)
        LIMIT 1;

        SELECT js.sector_id INTO v_jefe_sector_id
        FROM public.jefes_sector js
        WHERE js.usuario_id = v_jefe_id;

        SELECT u.id, u.activo, u.fecha_eliminacion, ro.nombre
        INTO v_alim_id, v_alim_activo, v_alim_elim, v_alim_rol
        FROM public.users u
        JOIN public.roles ro ON ro.id = u.rol_id
        WHERE lower(u.email) = 'alimentacion@hospital.gob.ar'
        LIMIT 1;

        SELECT u.id, u.activo, u.fecha_eliminacion, ro.nombre
        INTO v_comedor_id, v_comedor_activo, v_comedor_elim, v_comedor_rol
        FROM public.users u
        JOIN public.roles ro ON ro.id = u.rol_id
        WHERE lower(u.email) = 'comedor@hospital.gob.ar'
        LIMIT 1;

        IF NOT COALESCE(v_sector_activo, false)
           OR v_sector_elim IS NOT NULL
           OR NOT COALESCE(v_jefe_activo, false)
           OR v_jefe_elim IS NOT NULL
           OR v_jefe_rol IS DISTINCT FROM 'Jefe de Servicio'
           OR v_jefe_sector_id IS DISTINCT FROM v_sector_id
        THEN
            CONTINUE;
        END IF;

        IF c.autorizadas IS NOT NULL AND (
            NOT COALESCE(v_alim_activo, false)
            OR v_alim_elim IS NOT NULL
            OR v_alim_rol IS DISTINCT FROM 'Servicio de Alimentación'
        ) THEN
            CONTINUE;
        END IF;

        IF COALESCE(array_length(c.ret_dnis, 1), 0) > 0 AND (
            NOT COALESCE(v_comedor_activo, false)
            OR v_comedor_elim IS NOT NULL
            OR v_comedor_rol IS DISTINCT FROM 'Sector Comedor'
            OR EXISTS (
                SELECT 1
                FROM unnest(c.ret_dnis) AS rd(dni)
                LEFT JOIN public.personal p ON p.dni = rd.dni
                WHERE p.id IS NULL OR NOT p.estado OR p.fecha_eliminacion IS NOT NULL
            )
        ) THEN
            CONTINUE;
        END IF;

        SELECT id INTO v_comida_id FROM public.tipos_comida WHERE nombre = c.comida_nombre LIMIT 1;
        SELECT cantidad INTO v_cupo_cant FROM public.cupos
        WHERE sector_id = v_sector_id AND tipo_comida_id = v_comida_id LIMIT 1;

        v_prog_id := NULL;

        FOREACH v_dia IN ARRAY c.dias LOOP
            IF EXISTS (
                SELECT 1 FROM _seed_pedidos_previos
                WHERE sector_id = v_sector_id AND fecha_pedido = v_dia
            ) THEN
                CONTINUE;
            END IF;

            -- Validación de participantes e integridad con sector/menú/fecha
            SELECT bool_or(
                p.id IS NULL
                OR p.fecha_eliminacion IS NOT NULL
                OR (v_dia >= v_hoy AND (NOT p.estado OR NOT tm.activo))
                OR (tp.nombre = 'Residente' AND p.sector_id IS NOT NULL)
                OR (tp.nombre = 'Personal Fijo' AND p.sector_id IS DISTINCT FROM v_sector_id)
            ) INTO v_invalido
            FROM unnest(c.dnis) AS ud(dni)
            LEFT JOIN public.personal p ON p.dni = ud.dni
            LEFT JOIN public.tipos_personal tp ON tp.id = p.tipo_personal_id
            LEFT JOIN public.tipos_menu tm ON tm.id = COALESCE(
                (SELECT id FROM public.tipos_menu WHERE nombre = c.menu_override LIMIT 1),
                p.tipo_menu_id
            );

            IF COALESCE(v_invalido, true) THEN
                CONTINUE;
            END IF;

            IF v_prog_id IS NULL THEN
                SELECT id INTO v_prog_id
                FROM public.programaciones_pedidos
                WHERE sector_id = v_sector_id
                  AND usuario_id = v_jefe_id
                  AND periodicidad = c.periodicidad
                  AND fecha_inicio = c.dias[1]
                  AND fecha_fin = c.dias[array_length(c.dias, 1)]
                LIMIT 1;

                IF v_prog_id IS NULL THEN
                    INSERT INTO public.programaciones_pedidos (
                        periodicidad, fecha_inicio, fecha_fin, sector_id, usuario_id, fecha_creacion
                    ) VALUES (
                        c.periodicidad,
                        c.dias[1],
                        c.dias[array_length(c.dias, 1)],
                        v_sector_id,
                        v_jefe_id,
                        LEAST(v_ahora_tz, (c.dias[1]::timestamp)::timestamp with time zone)
                    ) RETURNING id INTO v_prog_id;
                    v_created := v_created + 1;
                END IF;
            END IF;

            v_estado_nombre := CASE
                WHEN c.autorizadas IS NULL THEN 'Confirmado'
                WHEN c.autorizadas > 0 THEN 'Autorizado'
                ELSE 'Rechazado'
            END;
            SELECT id INTO v_estado_id FROM public.estados WHERE nombre = v_estado_nombre LIMIT 1;

            SELECT id INTO v_pedido_id
            FROM public.pedidos
            WHERE sector_id = v_sector_id
              AND fecha_pedido = v_dia
              AND fecha_eliminacion IS NULL
            LIMIT 1;

            IF v_pedido_id IS NULL THEN
                INSERT INTO public.pedidos (
                    fecha_pedido, programacion_id, sector_id, usuario_id, estado_id,
                    motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion
                ) VALUES (
                    v_dia, v_prog_id, v_sector_id, v_jefe_id, v_estado_id,
                    CASE WHEN v_estado_nombre = 'Rechazado'
                         THEN 'Pedido de demostración rechazado por planificación.'
                         ELSE NULL
                    END,
                    NULL,
                    LEAST(v_ahora_tz, (v_dia::timestamp)::timestamp with time zone),
                    v_ahora_tz
                ) RETURNING id INTO v_pedido_id;
                v_created := v_created + 1;
            END IF;

            v_sol_ids := ARRAY[]::integer[];
            v_instante := LEAST(v_ahora, v_dia::timestamp + INTERVAL '12 hours');
            v_instante_tz := v_instante::timestamp with time zone;

            FOR v_idx IN 1..array_length(c.dnis, 1) LOOP
                v_dni := c.dnis[v_idx];
                SELECT p.id,
                       COALESCE(
                           (SELECT id FROM public.tipos_menu WHERE nombre = c.menu_override LIMIT 1),
                           p.tipo_menu_id
                       )
                INTO v_p_id, v_p_menu_id
                FROM public.personal p
                WHERE p.dni = v_dni
                LIMIT 1;

                SELECT id INTO v_sol_id
                FROM public.solicitudes
                WHERE pedido_id = v_pedido_id
                  AND personal_id = v_p_id
                  AND tipo_comida_id = v_comida_id
                LIMIT 1;

                IF v_sol_id IS NULL THEN
                    INSERT INTO public.solicitudes (
                        pedido_id, personal_id, tipo_comida_id, entrega_id,
                        tipo_menu_id, estado, fecha_eliminacion
                    ) VALUES (
                        v_pedido_id, v_p_id, v_comida_id, NULL,
                        v_p_menu_id, ((v_idx - 1) >= v_cupo_cant), NULL
                    ) RETURNING id INTO v_sol_id;
                    v_created := v_created + 1;
                END IF;

                v_sol_ids := array_append(v_sol_ids, v_sol_id);

                IF c.autorizadas IS NOT NULL THEN
                    SELECT id INTO v_aut_id
                    FROM public.autorizaciones
                    WHERE solicitud_id = v_sol_id
                    LIMIT 1;

                    IF v_aut_id IS NULL THEN
                        INSERT INTO public.autorizaciones (
                            autorizada, fecha_autorizacion, solicitud_id, user_id
                        ) VALUES (
                            ((v_idx - 1) < c.autorizadas), v_instante, v_sol_id, v_alim_id
                        );
                        v_created := v_created + 1;
                    END IF;
                END IF;
            END LOOP;

            IF COALESCE(array_length(c.ret_dnis, 1), 0) > 0 THEN
                FOR v_ret_pos IN 1..array_length(c.ret_dnis, 1) LOOP
                    SELECT id, dni::text AS dni_str, nombre, apellido
                    INTO v_resp
                    FROM public.personal
                    WHERE dni = c.ret_dnis[v_ret_pos]
                    LIMIT 1;

                    INSERT INTO public.entregas (
                        fecha, personal_id, responsable_dni,
                        responsable_nombre, responsable_apellido, usuario_id
                    ) VALUES (
                        v_instante_tz, v_resp.id, v_resp.dni_str,
                        v_resp.nombre, v_resp.apellido, v_comedor_id
                    ) RETURNING id INTO v_entrega_id;
                    v_created := v_created + 1;

                    FOREACH v_sol_idx IN ARRAY string_to_array(c.ret_grupos[v_ret_pos], ',')::integer[] LOOP
                        UPDATE public.solicitudes
                        SET entrega_id = v_entrega_id
                        WHERE id = v_sol_ids[v_sol_idx];
                    END LOOP;
                END LOOP;
            END IF;
        END LOOP;
    END LOOP;

    -- Configuración única (id = 1)
    IF NOT EXISTS (SELECT 1 FROM public.configuracion WHERE id = 1) THEN
        INSERT INTO public.configuracion (
            id, elementos_por_pagina, modo_mantenimiento, mensaje_mantenimiento,
            hora_corte_pedidos, hora_inicio_desayuno, hora_fin_desayuno,
            hora_inicio_almuerzo, hora_fin_almuerzo, hora_inicio_merienda,
            hora_fin_merienda, hora_inicio_cena, hora_fin_cena,
            fecha_creacion, fecha_modificacion
        ) VALUES (
            1, 10, false, '',
            '18:00:00', '07:00:00', '09:00:00',
            '12:00:00', '14:00:00', '16:00:00',
            '18:00:00', '20:00:00', '22:00:00',
            v_ahora_tz, v_ahora_tz
        );
        v_created := v_created + 1;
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
