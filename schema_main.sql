-- Proyecto Ludovica: esquema actual y datos ficticios de demostración.
-- Generado desde los modelos SQLAlchemy y core.seed.seed_database el 17/11/2026.
-- Ejecutar completo SOLO en una base PostgreSQL vacía; no es una migración.
-- Para cargar o repetir datos en la base existente: flask --app web:create_app seed-db.
-- Este snapshot fija las fechas de demostración; seed-db calcula fechas al ejecutarse.
-- Cuentas públicas de prueba: alimentacion@hospital.gob.ar / demo1234;
-- admin@hospital.gob.ar / admin1234; comedor@hospital.gob.ar / demo1234.

BEGIN;
--
-- PostgreSQL database dump
--


-- Dumped from database version 16.11 (Debian 16.11-1.pgdg13+1)
-- Dumped by pg_dump version 16.11 (Debian 16.11-1.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: autorizaciones; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.autorizaciones (
    id integer NOT NULL,
    autorizada boolean NOT NULL,
    fecha_autorizacion timestamp without time zone,
    solicitud_id integer NOT NULL,
    user_id integer
);


--
-- Name: autorizaciones_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.autorizaciones_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: autorizaciones_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.autorizaciones_id_seq OWNED BY public.autorizaciones.id;


--
-- Name: configuracion; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.configuracion (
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


--
-- Name: cupos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.cupos (
    id integer NOT NULL,
    cantidad integer NOT NULL,
    sector_id integer NOT NULL,
    tipo_comida_id integer NOT NULL
);


--
-- Name: cupos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.cupos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: cupos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.cupos_id_seq OWNED BY public.cupos.id;


--
-- Name: entregas; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.entregas (
    id integer NOT NULL,
    fecha timestamp with time zone NOT NULL,
    personal_id integer,
    responsable_dni character varying(20) NOT NULL,
    responsable_nombre character varying(50) NOT NULL,
    responsable_apellido character varying(50) NOT NULL,
    usuario_id integer NOT NULL
);


--
-- Name: entregas_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.entregas_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: entregas_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.entregas_id_seq OWNED BY public.entregas.id;


--
-- Name: estados; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.estados (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL
);


--
-- Name: estados_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.estados_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: estados_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.estados_id_seq OWNED BY public.estados.id;


--
-- Name: jefes_sector; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.jefes_sector (
    usuario_id integer NOT NULL,
    sector_id integer NOT NULL
);


--
-- Name: operaciones; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.operaciones (
    id integer NOT NULL,
    user_id integer NOT NULL,
    tipo_operacion_id integer NOT NULL,
    fecha_creacion timestamp with time zone NOT NULL
);


--
-- Name: operaciones_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.operaciones_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: operaciones_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.operaciones_id_seq OWNED BY public.operaciones.id;


--
-- Name: pedidos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.pedidos (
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


--
-- Name: pedidos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.pedidos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: pedidos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.pedidos_id_seq OWNED BY public.pedidos.id;


--
-- Name: permisos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.permisos (
    id integer NOT NULL,
    descripcion character varying(50) NOT NULL
);


--
-- Name: permisos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.permisos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: permisos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.permisos_id_seq OWNED BY public.permisos.id;


--
-- Name: personal; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.personal (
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


--
-- Name: personal_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.personal_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: personal_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.personal_id_seq OWNED BY public.personal.id;


--
-- Name: programaciones_pedidos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.programaciones_pedidos (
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


--
-- Name: programaciones_pedidos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.programaciones_pedidos_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: programaciones_pedidos_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.programaciones_pedidos_id_seq OWNED BY public.programaciones_pedidos.id;


--
-- Name: roles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.roles (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL
);


--
-- Name: roles_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.roles_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: roles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.roles_id_seq OWNED BY public.roles.id;


--
-- Name: sectores; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.sectores (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL,
    descripcion character varying(255) NOT NULL,
    activo boolean NOT NULL,
    fecha_creacion timestamp with time zone NOT NULL,
    fecha_modificacion timestamp with time zone NOT NULL,
    fecha_eliminacion timestamp with time zone
);


--
-- Name: sectores_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.sectores_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: sectores_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.sectores_id_seq OWNED BY public.sectores.id;


--
-- Name: solicitudes; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.solicitudes (
    id integer NOT NULL,
    pedido_id integer NOT NULL,
    personal_id integer NOT NULL,
    tipo_comida_id integer NOT NULL,
    entrega_id integer,
    tipo_menu_id integer NOT NULL,
    estado boolean,
    fecha_eliminacion timestamp with time zone
);


--
-- Name: solicitudes_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.solicitudes_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: solicitudes_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.solicitudes_id_seq OWNED BY public.solicitudes.id;


--
-- Name: tipos_comida; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tipos_comida (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL
);


--
-- Name: tipos_comida_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.tipos_comida_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: tipos_comida_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.tipos_comida_id_seq OWNED BY public.tipos_comida.id;


--
-- Name: tipos_menu; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tipos_menu (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL,
    activo boolean NOT NULL
);


--
-- Name: tipos_menu_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.tipos_menu_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: tipos_menu_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.tipos_menu_id_seq OWNED BY public.tipos_menu.id;


--
-- Name: tipos_operacion; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tipos_operacion (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL
);


--
-- Name: tipos_operacion_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.tipos_operacion_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: tipos_operacion_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.tipos_operacion_id_seq OWNED BY public.tipos_operacion.id;


--
-- Name: tipos_personal; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tipos_personal (
    id integer NOT NULL,
    nombre character varying(50) NOT NULL
);


--
-- Name: tipos_personal_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.tipos_personal_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: tipos_personal_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.tipos_personal_id_seq OWNED BY public.tipos_personal.id;


--
-- Name: tokens_revocados; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tokens_revocados (
    jti character varying(36) NOT NULL,
    expiracion timestamp with time zone NOT NULL
);


--
-- Name: users; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.users (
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


--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: autorizaciones id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.autorizaciones ALTER COLUMN id SET DEFAULT nextval('public.autorizaciones_id_seq'::regclass);


--
-- Name: cupos id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cupos ALTER COLUMN id SET DEFAULT nextval('public.cupos_id_seq'::regclass);


--
-- Name: entregas id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.entregas ALTER COLUMN id SET DEFAULT nextval('public.entregas_id_seq'::regclass);


--
-- Name: estados id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.estados ALTER COLUMN id SET DEFAULT nextval('public.estados_id_seq'::regclass);


--
-- Name: operaciones id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operaciones ALTER COLUMN id SET DEFAULT nextval('public.operaciones_id_seq'::regclass);


--
-- Name: pedidos id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pedidos ALTER COLUMN id SET DEFAULT nextval('public.pedidos_id_seq'::regclass);


--
-- Name: permisos id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.permisos ALTER COLUMN id SET DEFAULT nextval('public.permisos_id_seq'::regclass);


--
-- Name: personal id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.personal ALTER COLUMN id SET DEFAULT nextval('public.personal_id_seq'::regclass);


--
-- Name: programaciones_pedidos id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.programaciones_pedidos ALTER COLUMN id SET DEFAULT nextval('public.programaciones_pedidos_id_seq'::regclass);


--
-- Name: roles id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roles ALTER COLUMN id SET DEFAULT nextval('public.roles_id_seq'::regclass);


--
-- Name: sectores id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sectores ALTER COLUMN id SET DEFAULT nextval('public.sectores_id_seq'::regclass);


--
-- Name: solicitudes id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solicitudes ALTER COLUMN id SET DEFAULT nextval('public.solicitudes_id_seq'::regclass);


--
-- Name: tipos_comida id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_comida ALTER COLUMN id SET DEFAULT nextval('public.tipos_comida_id_seq'::regclass);


--
-- Name: tipos_menu id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_menu ALTER COLUMN id SET DEFAULT nextval('public.tipos_menu_id_seq'::regclass);


--
-- Name: tipos_operacion id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_operacion ALTER COLUMN id SET DEFAULT nextval('public.tipos_operacion_id_seq'::regclass);


--
-- Name: tipos_personal id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_personal ALTER COLUMN id SET DEFAULT nextval('public.tipos_personal_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Data for Name: autorizaciones; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (1, true, '2026-11-17 02:56:54.555749', 1, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (2, true, '2026-11-17 02:56:54.555749', 2, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (3, true, '2026-11-17 02:56:54.555749', 3, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (4, true, '2026-11-17 02:56:54.555749', 4, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (5, true, '2026-11-17 02:56:54.555749', 5, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (6, true, '2026-11-17 02:56:54.555749', 6, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (7, true, '2026-11-17 02:56:54.555749', 7, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (8, true, '2026-11-17 02:56:54.555749', 8, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (9, true, '2026-11-17 02:56:54.555749', 9, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (10, true, '2026-11-17 02:56:54.555749', 10, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (11, true, '2026-11-17 02:56:54.555749', 11, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (12, true, '2026-11-17 02:56:54.555749', 12, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (13, true, '2026-11-17 02:56:54.555749', 13, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (14, true, '2026-11-17 02:56:54.555749', 14, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (15, true, '2026-11-17 02:56:54.555749', 15, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (16, true, '2026-11-17 02:56:54.555749', 16, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (17, true, '2026-11-17 02:56:54.555749', 17, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (18, true, '2026-11-17 02:56:54.555749', 18, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (19, true, '2026-11-17 02:56:54.555749', 19, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (20, true, '2026-11-17 02:56:54.555749', 20, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (21, true, '2026-11-17 02:56:54.555749', 21, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (22, true, '2026-11-17 02:56:54.555749', 22, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (23, true, '2026-11-17 02:56:54.555749', 23, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (24, true, '2026-11-17 02:56:54.555749', 24, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (25, true, '2026-11-17 02:56:54.555749', 25, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (26, true, '2026-11-17 02:56:54.555749', 26, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (27, true, '2026-11-17 02:56:54.555749', 27, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (28, true, '2026-11-17 02:56:54.555749', 28, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (29, false, '2026-11-17 02:56:54.555749', 29, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (30, false, '2026-11-17 02:56:54.555749', 30, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (31, true, '2026-11-17 02:56:54.555749', 31, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (32, true, '2026-11-17 02:56:54.555749', 32, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (33, false, '2026-11-17 02:56:54.555749', 33, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (34, true, '2026-11-17 02:56:54.555749', 34, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (35, true, '2026-11-17 02:56:54.555749', 35, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (36, false, '2026-11-17 02:56:54.555749', 39, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (37, false, '2026-11-17 02:56:54.555749', 40, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (38, true, '2026-11-09 12:00:00', 52, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (39, false, '2026-11-09 12:00:00', 53, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (40, true, '2026-11-10 12:00:00', 54, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (41, false, '2026-11-10 12:00:00', 55, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (42, true, '2026-11-11 12:00:00', 56, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (43, false, '2026-11-11 12:00:00', 57, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (44, true, '2026-08-01 12:00:00', 58, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (45, true, '2026-08-01 12:00:00', 59, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (46, true, '2026-09-01 12:00:00', 60, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (47, true, '2026-09-01 12:00:00', 61, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (48, true, '2026-10-01 12:00:00', 62, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (49, true, '2026-10-01 12:00:00', 63, 9);
INSERT INTO public.autorizaciones (id, autorizada, fecha_autorizacion, solicitud_id, user_id) VALUES (50, true, '2026-10-08 12:00:00', 64, 9);


--
-- Data for Name: configuracion; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.configuracion (id, elementos_por_pagina, modo_mantenimiento, mensaje_mantenimiento, hora_corte_pedidos, hora_inicio_desayuno, hora_fin_desayuno, hora_inicio_almuerzo, hora_fin_almuerzo, hora_inicio_merienda, hora_fin_merienda, hora_inicio_cena, hora_fin_cena, fecha_creacion, fecha_modificacion) VALUES (1, 10, false, '', '18:00:00', '07:00:00', '09:00:00', '12:00:00', '14:00:00', '16:00:00', '18:00:00', '20:00:00', '22:00:00', '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00');


--
-- Data for Name: cupos; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (1, 25, 7, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (2, 25, 7, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (3, 25, 7, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (4, 25, 7, 4);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (5, 25, 10, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (6, 25, 10, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (7, 25, 10, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (8, 25, 10, 4);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (9, 25, 8, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (10, 25, 8, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (11, 25, 8, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (12, 25, 8, 4);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (13, 25, 6, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (14, 25, 6, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (15, 25, 6, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (16, 25, 6, 4);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (17, 25, 5, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (18, 25, 5, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (19, 25, 5, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (20, 25, 5, 4);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (21, 25, 11, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (22, 25, 11, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (23, 25, 11, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (24, 25, 11, 4);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (25, 25, 2, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (26, 25, 2, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (27, 25, 2, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (28, 25, 2, 4);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (29, 25, 4, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (30, 25, 4, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (31, 25, 4, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (32, 25, 4, 4);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (33, 25, 3, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (34, 25, 3, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (35, 25, 3, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (36, 25, 3, 4);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (37, 25, 1, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (38, 25, 1, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (39, 25, 1, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (40, 25, 1, 4);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (41, 25, 9, 1);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (42, 25, 9, 2);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (43, 25, 9, 3);
INSERT INTO public.cupos (id, cantidad, sector_id, tipo_comida_id) VALUES (44, 25, 9, 4);


--
-- Data for Name: entregas; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.entregas (id, fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id) VALUES (1, '2026-11-17 02:56:54.555749+00', 1, '30000001', 'Mariana', 'López', 11);
INSERT INTO public.entregas (id, fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id) VALUES (2, '2026-11-17 02:56:54.555749+00', 2, '30000002', 'Andrés', 'Ríos', 11);
INSERT INTO public.entregas (id, fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id) VALUES (3, '2026-11-17 02:56:54.555749+00', 7, '30000100', 'Valentina', 'Acosta', 11);
INSERT INTO public.entregas (id, fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id) VALUES (4, '2026-11-17 02:56:54.555749+00', 36, '30000129', 'Tomás', 'Escobar', 11);
INSERT INTO public.entregas (id, fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id) VALUES (5, '2026-11-09 12:00:00+00', 1, '30000001', 'Mariana', 'López', 11);
INSERT INTO public.entregas (id, fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id) VALUES (6, '2026-11-10 12:00:00+00', 1, '30000001', 'Mariana', 'López', 11);
INSERT INTO public.entregas (id, fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id) VALUES (7, '2026-11-11 12:00:00+00', 1, '30000001', 'Mariana', 'López', 11);
INSERT INTO public.entregas (id, fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id) VALUES (8, '2026-08-01 12:00:00+00', 5, '30000005', 'Joaquín', 'Morales', 11);
INSERT INTO public.entregas (id, fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id) VALUES (9, '2026-09-01 12:00:00+00', 5, '30000005', 'Joaquín', 'Morales', 11);
INSERT INTO public.entregas (id, fecha, personal_id, responsable_dni, responsable_nombre, responsable_apellido, usuario_id) VALUES (10, '2026-10-01 12:00:00+00', 5, '30000005', 'Joaquín', 'Morales', 11);


--
-- Data for Name: estados; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.estados (id, nombre) VALUES (1, 'Confirmado');
INSERT INTO public.estados (id, nombre) VALUES (2, 'Autorizado');
INSERT INTO public.estados (id, nombre) VALUES (3, 'Rechazado');


--
-- Data for Name: jefes_sector; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.jefes_sector (usuario_id, sector_id) VALUES (3, 1);
INSERT INTO public.jefes_sector (usuario_id, sector_id) VALUES (4, 2);
INSERT INTO public.jefes_sector (usuario_id, sector_id) VALUES (5, 3);
INSERT INTO public.jefes_sector (usuario_id, sector_id) VALUES (6, 1);
INSERT INTO public.jefes_sector (usuario_id, sector_id) VALUES (7, 1);
INSERT INTO public.jefes_sector (usuario_id, sector_id) VALUES (8, 5);


--
-- Data for Name: operaciones; Type: TABLE DATA; Schema: public; Owner: -
--



--
-- Data for Name: pedidos; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (1, '2026-11-17', 1, 1, 3, 2, NULL, NULL, '2026-11-17 00:00:00+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (2, '2026-11-17', 2, 2, 4, 1, NULL, NULL, '2026-11-17 00:00:00+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (3, '2026-11-17', 3, 3, 5, 3, 'Pedido de demostración rechazado por planificación.', NULL, '2026-11-17 00:00:00+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (4, '2026-11-18', 4, 1, 3, 1, NULL, NULL, '2026-11-17 02:56:54.555749+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (5, '2026-11-19', 5, 1, 3, 1, NULL, NULL, '2026-11-17 02:56:54.555749+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (6, '2026-11-26', 5, 1, 3, 1, NULL, NULL, '2026-11-17 02:56:54.555749+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (7, '2026-12-03', 5, 1, 3, 1, NULL, NULL, '2026-11-17 02:56:54.555749+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (8, '2026-11-09', 6, 1, 3, 2, NULL, NULL, '2026-11-09 00:00:00+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (9, '2026-11-10', 6, 1, 3, 2, NULL, NULL, '2026-11-10 00:00:00+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (10, '2026-11-11', 6, 1, 3, 2, NULL, NULL, '2026-11-11 00:00:00+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (11, '2026-08-01', 7, 3, 5, 2, NULL, NULL, '2026-08-01 00:00:00+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (12, '2026-09-01', 7, 3, 5, 2, NULL, NULL, '2026-09-01 00:00:00+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (13, '2026-10-01', 7, 3, 5, 2, NULL, NULL, '2026-10-01 00:00:00+00', '2026-11-17 05:56:54.579299+00');
INSERT INTO public.pedidos (id, fecha_pedido, programacion_id, sector_id, usuario_id, estado_id, motivo_rechazo, fecha_eliminacion, fecha_creacion, fecha_modificacion) VALUES (14, '2026-10-08', 8, 3, 5, 2, NULL, NULL, '2026-10-08 00:00:00+00', '2026-11-17 05:56:54.579299+00');


--
-- Data for Name: permisos; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.permisos (id, descripcion) VALUES (1, 'user_index');
INSERT INTO public.permisos (id, descripcion) VALUES (2, 'user_new');
INSERT INTO public.permisos (id, descripcion) VALUES (3, 'user_update');
INSERT INTO public.permisos (id, descripcion) VALUES (4, 'user_destroy');
INSERT INTO public.permisos (id, descripcion) VALUES (5, 'user_show');
INSERT INTO public.permisos (id, descripcion) VALUES (6, 'sector_index');
INSERT INTO public.permisos (id, descripcion) VALUES (7, 'sector_new');
INSERT INTO public.permisos (id, descripcion) VALUES (8, 'sector_update');
INSERT INTO public.permisos (id, descripcion) VALUES (9, 'sector_destroy');
INSERT INTO public.permisos (id, descripcion) VALUES (10, 'sector_show');
INSERT INTO public.permisos (id, descripcion) VALUES (11, 'personal_index');
INSERT INTO public.permisos (id, descripcion) VALUES (12, 'personal_new');
INSERT INTO public.permisos (id, descripcion) VALUES (13, 'personal_update');
INSERT INTO public.permisos (id, descripcion) VALUES (14, 'personal_destroy');
INSERT INTO public.permisos (id, descripcion) VALUES (15, 'personal_show');
INSERT INTO public.permisos (id, descripcion) VALUES (16, 'pedido_index');
INSERT INTO public.permisos (id, descripcion) VALUES (17, 'pedido_new');
INSERT INTO public.permisos (id, descripcion) VALUES (18, 'pedido_update');
INSERT INTO public.permisos (id, descripcion) VALUES (19, 'pedido_destroy');
INSERT INTO public.permisos (id, descripcion) VALUES (20, 'pedido_show');
INSERT INTO public.permisos (id, descripcion) VALUES (21, 'autorizacion_index');
INSERT INTO public.permisos (id, descripcion) VALUES (22, 'autorizacion_update');
INSERT INTO public.permisos (id, descripcion) VALUES (23, 'entrega_index');
INSERT INTO public.permisos (id, descripcion) VALUES (24, 'entrega_new');
INSERT INTO public.permisos (id, descripcion) VALUES (25, 'config_index');
INSERT INTO public.permisos (id, descripcion) VALUES (26, 'config_update');


--
-- Data for Name: personal; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (1, 30000001, 'Mariana', 'López', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (2, 30000002, 'Andrés', 'Ríos', true, 2, 2, NULL, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (3, 30000003, 'Facundo', 'Quiroga', true, 1, 3, 2, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (4, 30000004, 'Sofía', 'Albarracín', true, 2, 1, NULL, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (5, 30000005, 'Joaquín', 'Morales', true, 1, 1, 3, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (6, 30000006, 'Clara', 'Vidal', true, 2, 2, NULL, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (7, 30000100, 'Valentina', 'Acosta', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (8, 30000101, 'Mateo', 'Acosta', true, 1, 2, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (9, 30000102, 'Camila', 'Acosta', true, 1, 3, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (10, 30000103, 'Nicolás', 'Acosta', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (11, 30000104, 'Julieta', 'Acosta', true, 1, 2, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (12, 30000105, 'Tomás', 'Acosta', true, 1, 3, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (13, 30000106, 'Valentina', 'Benítez', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (14, 30000107, 'Mateo', 'Benítez', true, 1, 2, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (15, 30000108, 'Camila', 'Benítez', true, 1, 3, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (16, 30000109, 'Nicolás', 'Benítez', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (17, 30000110, 'Julieta', 'Benítez', true, 1, 2, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (18, 30000111, 'Tomás', 'Benítez', true, 1, 3, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (19, 30000112, 'Valentina', 'Castro', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (20, 30000113, 'Mateo', 'Castro', true, 1, 2, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (21, 30000114, 'Camila', 'Castro', true, 1, 3, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (22, 30000115, 'Nicolás', 'Castro', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (23, 30000116, 'Julieta', 'Castro', true, 1, 2, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (24, 30000117, 'Tomás', 'Castro', true, 1, 3, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (25, 30000118, 'Valentina', 'Díaz', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (26, 30000119, 'Mateo', 'Díaz', true, 1, 2, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (27, 30000120, 'Camila', 'Díaz', true, 1, 3, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (28, 30000121, 'Nicolás', 'Díaz', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (29, 30000122, 'Julieta', 'Díaz', true, 1, 2, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (30, 30000123, 'Tomás', 'Díaz', true, 1, 3, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (31, 30000124, 'Valentina', 'Escobar', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (32, 30000125, 'Mateo', 'Escobar', true, 1, 2, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (33, 30000126, 'Camila', 'Escobar', true, 1, 3, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (34, 30000127, 'Nicolás', 'Escobar', true, 1, 1, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (35, 30000128, 'Julieta', 'Escobar', true, 1, 2, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (36, 30000129, 'Tomás', 'Escobar', true, 1, 3, 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (37, 30000202, 'Elena', 'Benítez 1', true, 1, 2, 2, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (38, 30000203, 'Pablo', 'Benítez 1', true, 1, 3, 2, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (39, 30000204, 'Elena', 'Castro 2', true, 1, 3, 3, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (40, 30000205, 'Pablo', 'Castro 2', true, 1, 1, 3, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (41, 30000206, 'Elena', 'Díaz 3', true, 1, 1, 4, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (42, 30000207, 'Pablo', 'Díaz 3', true, 1, 2, 4, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (43, 30000208, 'Elena', 'Escobar 4', true, 1, 2, 5, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (44, 30000209, 'Pablo', 'Escobar 4', true, 1, 3, 5, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (45, 30000210, 'Elena', 'Acosta 5', true, 1, 3, 6, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (46, 30000211, 'Pablo', 'Acosta 5', true, 1, 1, 6, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (47, 30000212, 'Elena', 'Benítez 6', true, 1, 1, 7, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (48, 30000213, 'Pablo', 'Benítez 6', true, 1, 2, 7, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (49, 30000214, 'Elena', 'Castro 7', true, 1, 2, 8, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (50, 30000215, 'Pablo', 'Castro 7', true, 1, 3, 8, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (51, 30000216, 'Elena', 'Díaz 8', true, 1, 3, 9, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (52, 30000217, 'Pablo', 'Díaz 8', true, 1, 1, 9, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (53, 30000218, 'Elena', 'Escobar 9', true, 1, 1, 10, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (54, 30000219, 'Pablo', 'Escobar 9', true, 1, 2, 10, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (55, 30000220, 'Elena', 'Acosta 10', true, 1, 2, 11, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (56, 30000221, 'Pablo', 'Acosta 10', true, 1, 3, 11, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (57, 30000900, 'Inés', 'Histórica', false, 1, 3, 3, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (58, 30000901, 'Bruno', 'Sin pedidos', false, 2, 1, NULL, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.personal (id, dni, nombre, apellido, estado, tipo_personal_id, tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (59, 30000902, 'Eva', 'Disponible', true, 2, 1, NULL, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);


--
-- Data for Name: programaciones_pedidos; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.programaciones_pedidos (id, periodicidad, fecha_inicio, fecha_fin, sector_id, usuario_id, fecha_creacion) VALUES (1, 'diaria', '2026-11-17', '2026-11-17', 1, 3, '2026-11-17 00:00:00+00');
INSERT INTO public.programaciones_pedidos (id, periodicidad, fecha_inicio, fecha_fin, sector_id, usuario_id, fecha_creacion) VALUES (2, 'diaria', '2026-11-17', '2026-11-17', 2, 4, '2026-11-17 00:00:00+00');
INSERT INTO public.programaciones_pedidos (id, periodicidad, fecha_inicio, fecha_fin, sector_id, usuario_id, fecha_creacion) VALUES (3, 'diaria', '2026-11-17', '2026-11-17', 3, 5, '2026-11-17 00:00:00+00');
INSERT INTO public.programaciones_pedidos (id, periodicidad, fecha_inicio, fecha_fin, sector_id, usuario_id, fecha_creacion) VALUES (4, 'diaria', '2026-11-18', '2026-11-18', 1, 3, '2026-11-17 02:56:54.555749+00');
INSERT INTO public.programaciones_pedidos (id, periodicidad, fecha_inicio, fecha_fin, sector_id, usuario_id, fecha_creacion) VALUES (5, 'semanal', '2026-11-19', '2026-12-03', 1, 3, '2026-11-17 02:56:54.555749+00');
INSERT INTO public.programaciones_pedidos (id, periodicidad, fecha_inicio, fecha_fin, sector_id, usuario_id, fecha_creacion) VALUES (6, 'diaria', '2026-11-09', '2026-11-11', 1, 3, '2026-11-09 00:00:00+00');
INSERT INTO public.programaciones_pedidos (id, periodicidad, fecha_inicio, fecha_fin, sector_id, usuario_id, fecha_creacion) VALUES (7, 'mensual', '2026-08-01', '2026-10-01', 3, 5, '2026-08-01 00:00:00+00');
INSERT INTO public.programaciones_pedidos (id, periodicidad, fecha_inicio, fecha_fin, sector_id, usuario_id, fecha_creacion) VALUES (8, 'diaria', '2026-10-08', '2026-10-08', 3, 5, '2026-10-08 00:00:00+00');


--
-- Data for Name: roles; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.roles (id, nombre) VALUES (1, 'Administrador');
INSERT INTO public.roles (id, nombre) VALUES (2, 'Jefe de Servicio');
INSERT INTO public.roles (id, nombre) VALUES (3, 'Servicio de Alimentación');
INSERT INTO public.roles (id, nombre) VALUES (4, 'Sector Comedor');


--
-- Data for Name: sectores; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (1, 'Quirófano', 'Área quirúrgica central.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (2, 'Médicos Internos', 'Internación clínica.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (3, 'Pediatría', 'Atención pediátrica general.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (4, 'Neurocirugía', 'Neurocirugía infantil.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (5, 'Laboratorio de Guardia', 'Análisis de emergencias.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (6, 'Intendencia', 'Maestranza e intendencia.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (7, 'Alimentación', 'Alimentación y dietética.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (8, 'Hemoterapia', 'Medicina transfusional.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (9, 'Rayos', 'Diagnóstico por imágenes.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (10, 'Esterilización', 'Preparación de materiales.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (11, 'Mantenimiento', 'Mantenimiento hospitalario.', true, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.sectores (id, nombre, descripcion, activo, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (12, 'Sector en Refacción', 'Inactivo, sin asociaciones iniciales.', false, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);


--
-- Data for Name: solicitudes; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (1, 1, 1, 1, 1, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (2, 1, 2, 1, 2, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (7, 1, 11, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (8, 1, 12, 2, NULL, 3, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (9, 1, 13, 2, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (10, 1, 14, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (11, 1, 15, 2, NULL, 3, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (12, 1, 16, 2, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (13, 1, 17, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (14, 1, 18, 2, NULL, 3, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (15, 1, 19, 2, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (16, 1, 20, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (17, 1, 21, 2, NULL, 3, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (18, 1, 22, 2, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (19, 1, 23, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (20, 1, 24, 2, NULL, 3, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (21, 1, 25, 2, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (22, 1, 26, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (23, 1, 27, 2, NULL, 3, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (24, 1, 28, 2, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (25, 1, 29, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (26, 1, 30, 2, NULL, 3, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (27, 1, 31, 2, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (28, 1, 32, 2, NULL, 2, true, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (29, 1, 33, 2, NULL, 3, true, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (30, 1, 34, 2, NULL, 1, true, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (3, 1, 7, 2, 3, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (4, 1, 8, 2, 4, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (5, 1, 9, 2, 4, 3, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (6, 1, 10, 2, 4, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (31, 1, 1, 3, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (32, 1, 2, 3, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (33, 1, 4, 3, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (34, 1, 1, 4, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (35, 1, 2, 4, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (36, 2, 3, 2, NULL, 3, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (37, 2, 4, 2, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (38, 2, 6, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (39, 3, 5, 4, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (40, 3, 6, 4, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (41, 4, 1, 2, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (42, 4, 2, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (43, 5, 1, 4, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (44, 5, 2, 4, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (45, 5, 4, 4, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (46, 6, 1, 4, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (47, 6, 2, 4, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (48, 6, 4, 4, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (49, 7, 1, 4, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (50, 7, 2, 4, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (51, 7, 4, 4, NULL, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (53, 8, 2, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (52, 8, 1, 2, 5, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (55, 9, 2, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (54, 9, 1, 2, 6, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (57, 10, 2, 2, NULL, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (56, 10, 1, 2, 7, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (58, 11, 5, 1, 8, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (59, 11, 6, 1, 8, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (60, 12, 5, 1, 9, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (61, 12, 6, 1, 9, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (62, 13, 5, 1, 10, 1, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (63, 13, 6, 1, 10, 2, false, NULL);
INSERT INTO public.solicitudes (id, pedido_id, personal_id, tipo_comida_id, entrega_id, tipo_menu_id, estado, fecha_eliminacion) VALUES (64, 14, 57, 4, NULL, 1, false, NULL);


--
-- Data for Name: tipos_comida; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.tipos_comida (id, nombre) VALUES (1, 'Desayuno');
INSERT INTO public.tipos_comida (id, nombre) VALUES (2, 'Almuerzo');
INSERT INTO public.tipos_comida (id, nombre) VALUES (3, 'Merienda');
INSERT INTO public.tipos_comida (id, nombre) VALUES (4, 'Cena');


--
-- Data for Name: tipos_menu; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.tipos_menu (id, nombre, activo) VALUES (1, 'General', true);
INSERT INTO public.tipos_menu (id, nombre, activo) VALUES (2, 'Vegetariano', true);
INSERT INTO public.tipos_menu (id, nombre, activo) VALUES (3, 'Celíaco', true);


--
-- Data for Name: tipos_operacion; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.tipos_operacion (id, nombre) VALUES (1, 'Creación');
INSERT INTO public.tipos_operacion (id, nombre) VALUES (2, 'Edición');
INSERT INTO public.tipos_operacion (id, nombre) VALUES (3, 'Eliminación');
INSERT INTO public.tipos_operacion (id, nombre) VALUES (4, 'Autorización');
INSERT INTO public.tipos_operacion (id, nombre) VALUES (5, 'Entrega');


--
-- Data for Name: tipos_personal; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.tipos_personal (id, nombre) VALUES (1, 'Personal Fijo');
INSERT INTO public.tipos_personal (id, nombre) VALUES (2, 'Residente');


--
-- Data for Name: tokens_revocados; Type: TABLE DATA; Schema: public; Owner: -
--



--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (1, 40000000, 'demo@example.com', '$2b$12$s8eyov6bS74gYIX/xgKJp.V3PzNoovXCIMq2qFizweZBBokUsDyvy', true, 'Administrador', 'General', 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (2, 40000001, 'admin@hospital.gob.ar', '$2b$12$lcx4nMa8L8FxdrHBSH2tsehg8d6mbYjI12LZIJWc1.lrYBYV.0YEm', true, 'Martín', 'Gómez', 1, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (3, 40000002, 'jefe.quirofano@hospital.gob.ar', '$2b$12$t5kML03KYTr3JsKzS4nZfu6YgX2M92IsDVYuJbi27FEwRBXBKjLWK', true, 'Laura', 'Ferrer', 2, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (4, 40000003, 'jefe.internos@hospital.gob.ar', '$2b$12$zovoFAEtJroEs/TClsMGauS0vRIKRmp4bogMkAdIO4VKam8.S1SIS', true, 'Carlos', 'Bilardo', 2, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (5, 40000004, 'jefe.pediatria@hospital.gob.ar', '$2b$12$rlSEAIY6bJ5UHrfDRlHYzuVoKq7SUJWdqpm.Y6w6x/Ni.9rlOHLES', true, 'Lucía', 'Méndez', 2, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (6, 40000005, 'jefe.bloqueado@hospital.gob.ar', '$2b$12$MYSgOYKdy2Fu7ZvA0JtJ2eq1Fr46JHkfEfWoydnpnL1hRCdo96HK2', false, 'Esteban', 'Paredes', 2, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (7, 40000006, 'jefe.quirofano.turno@hospital.gob.ar', '$2b$12$CkQrEiZfc4wyuq5I5nEC2.OhQv4xBT199unqkloxcs4FjuXSqgbXS', true, 'Ana', 'Torres', 2, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (8, 40000007, 'jefe.laboratorio@hospital.gob.ar', '$2b$12$G6Zs59nttdbd6I0JBzjIWO/zRJwHAXchS.Y2zmAYLktPEM8meTn3K', true, 'Diego', 'Suárez', 2, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (9, 40000010, 'alimentacion@hospital.gob.ar', '$2b$12$I6FSWTSf9LrAU8ZejpxISO.YtFnkK3Bc0nNct/hZkrmYKh6LtOCsW', true, 'Patricia', 'Dietista', 3, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (10, 40000011, 'alimentacion.turno@hospital.gob.ar', '$2b$12$zMEFd.Ro8ZUsEID4z9rsuu8U8pitM6fo.V4tHRoD/egHpTpCvlThC', true, 'Paula', 'Vega', 3, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (11, 40000020, 'comedor@hospital.gob.ar', '$2b$12$gBkBb7yzAMtELYK1LQUwxuRXuU2OVRPVXBe9Za629XQlGHwq2wTtO', true, 'Roberto', 'Operador', 4, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);
INSERT INTO public.users (id, dni, email, password_hash, activo, nombre, apellido, rol_id, fecha_creacion, fecha_modificacion, fecha_eliminacion) VALUES (12, 40000021, 'comedor.turno@hospital.gob.ar', '$2b$12$O5OYe0RbPUgFfiHci6CFPuUd.GnkdoP5Q.tgmD2UcIJfFTH.Lnagm', true, 'Gabriela', 'Ramos', 4, '2026-11-17 05:56:54.579299+00', '2026-11-17 05:56:54.579299+00', NULL);


--
-- Name: autorizaciones_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.autorizaciones_id_seq', 50, true);


--
-- Name: cupos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.cupos_id_seq', 44, true);


--
-- Name: entregas_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.entregas_id_seq', 10, true);


--
-- Name: estados_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.estados_id_seq', 3, true);


--
-- Name: operaciones_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.operaciones_id_seq', 1, false);


--
-- Name: pedidos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.pedidos_id_seq', 14, true);


--
-- Name: permisos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.permisos_id_seq', 26, true);


--
-- Name: personal_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.personal_id_seq', 59, true);


--
-- Name: programaciones_pedidos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.programaciones_pedidos_id_seq', 8, true);


--
-- Name: roles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.roles_id_seq', 4, true);


--
-- Name: sectores_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.sectores_id_seq', 12, true);


--
-- Name: solicitudes_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.solicitudes_id_seq', 64, true);


--
-- Name: tipos_comida_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.tipos_comida_id_seq', 4, true);


--
-- Name: tipos_menu_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.tipos_menu_id_seq', 3, true);


--
-- Name: tipos_operacion_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.tipos_operacion_id_seq', 5, true);


--
-- Name: tipos_personal_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.tipos_personal_id_seq', 2, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.users_id_seq', 12, true);


--
-- Name: autorizaciones autorizaciones_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.autorizaciones
    ADD CONSTRAINT autorizaciones_pkey PRIMARY KEY (id);


--
-- Name: configuracion configuracion_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.configuracion
    ADD CONSTRAINT configuracion_pkey PRIMARY KEY (id);


--
-- Name: cupos cupos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cupos
    ADD CONSTRAINT cupos_pkey PRIMARY KEY (id);


--
-- Name: entregas entregas_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.entregas
    ADD CONSTRAINT entregas_pkey PRIMARY KEY (id);


--
-- Name: estados estados_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.estados
    ADD CONSTRAINT estados_pkey PRIMARY KEY (id);


--
-- Name: jefes_sector jefes_sector_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jefes_sector
    ADD CONSTRAINT jefes_sector_pkey PRIMARY KEY (usuario_id);


--
-- Name: operaciones operaciones_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operaciones
    ADD CONSTRAINT operaciones_pkey PRIMARY KEY (id);


--
-- Name: pedidos pedidos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pedidos
    ADD CONSTRAINT pedidos_pkey PRIMARY KEY (id);


--
-- Name: permisos permisos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.permisos
    ADD CONSTRAINT permisos_pkey PRIMARY KEY (id);


--
-- Name: personal personal_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.personal
    ADD CONSTRAINT personal_pkey PRIMARY KEY (id);


--
-- Name: programaciones_pedidos programaciones_pedidos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.programaciones_pedidos
    ADD CONSTRAINT programaciones_pedidos_pkey PRIMARY KEY (id);


--
-- Name: roles roles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_pkey PRIMARY KEY (id);


--
-- Name: sectores sectores_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.sectores
    ADD CONSTRAINT sectores_pkey PRIMARY KEY (id);


--
-- Name: solicitudes solicitudes_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solicitudes
    ADD CONSTRAINT solicitudes_pkey PRIMARY KEY (id);


--
-- Name: tipos_comida tipos_comida_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_comida
    ADD CONSTRAINT tipos_comida_pkey PRIMARY KEY (id);


--
-- Name: tipos_menu tipos_menu_nombre_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_menu
    ADD CONSTRAINT tipos_menu_nombre_key UNIQUE (nombre);


--
-- Name: tipos_menu tipos_menu_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_menu
    ADD CONSTRAINT tipos_menu_pkey PRIMARY KEY (id);


--
-- Name: tipos_operacion tipos_operacion_nombre_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_operacion
    ADD CONSTRAINT tipos_operacion_nombre_key UNIQUE (nombre);


--
-- Name: tipos_operacion tipos_operacion_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_operacion
    ADD CONSTRAINT tipos_operacion_pkey PRIMARY KEY (id);


--
-- Name: tipos_personal tipos_personal_nombre_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_personal
    ADD CONSTRAINT tipos_personal_nombre_key UNIQUE (nombre);


--
-- Name: tipos_personal tipos_personal_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tipos_personal
    ADD CONSTRAINT tipos_personal_pkey PRIMARY KEY (id);


--
-- Name: tokens_revocados tokens_revocados_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tokens_revocados
    ADD CONSTRAINT tokens_revocados_pkey PRIMARY KEY (jti);


--
-- Name: cupos uq_cupo_sector_comida; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cupos
    ADD CONSTRAINT uq_cupo_sector_comida UNIQUE (sector_id, tipo_comida_id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: uq_pedido_sector_fecha_activo; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_pedido_sector_fecha_activo ON public.pedidos USING btree (sector_id, fecha_pedido) WHERE (fecha_eliminacion IS NULL);


--
-- Name: uq_personal_dni_activo; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_personal_dni_activo ON public.personal USING btree (dni) WHERE (fecha_eliminacion IS NULL);


--
-- Name: uq_sector_nombre_activo; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_sector_nombre_activo ON public.sectores USING btree (lower((nombre)::text)) WHERE (fecha_eliminacion IS NULL);


--
-- Name: uq_solicitud_pedido_persona_comida_activa; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_solicitud_pedido_persona_comida_activa ON public.solicitudes USING btree (pedido_id, personal_id, tipo_comida_id) WHERE (fecha_eliminacion IS NULL);


--
-- Name: uq_user_dni_activo; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_user_dni_activo ON public.users USING btree (dni) WHERE (fecha_eliminacion IS NULL);


--
-- Name: uq_user_email_activo; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX uq_user_email_activo ON public.users USING btree (lower((email)::text)) WHERE (fecha_eliminacion IS NULL);


--
-- Name: autorizaciones autorizaciones_solicitud_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.autorizaciones
    ADD CONSTRAINT autorizaciones_solicitud_id_fkey FOREIGN KEY (solicitud_id) REFERENCES public.solicitudes(id);


--
-- Name: autorizaciones autorizaciones_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.autorizaciones
    ADD CONSTRAINT autorizaciones_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: cupos cupos_sector_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cupos
    ADD CONSTRAINT cupos_sector_id_fkey FOREIGN KEY (sector_id) REFERENCES public.sectores(id);


--
-- Name: cupos cupos_tipo_comida_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cupos
    ADD CONSTRAINT cupos_tipo_comida_id_fkey FOREIGN KEY (tipo_comida_id) REFERENCES public.tipos_comida(id);


--
-- Name: entregas entregas_personal_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.entregas
    ADD CONSTRAINT entregas_personal_id_fkey FOREIGN KEY (personal_id) REFERENCES public.personal(id);


--
-- Name: entregas entregas_usuario_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.entregas
    ADD CONSTRAINT entregas_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.users(id);


--
-- Name: jefes_sector jefes_sector_sector_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jefes_sector
    ADD CONSTRAINT jefes_sector_sector_id_fkey FOREIGN KEY (sector_id) REFERENCES public.sectores(id);


--
-- Name: jefes_sector jefes_sector_usuario_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.jefes_sector
    ADD CONSTRAINT jefes_sector_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.users(id);


--
-- Name: operaciones operaciones_tipo_operacion_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operaciones
    ADD CONSTRAINT operaciones_tipo_operacion_id_fkey FOREIGN KEY (tipo_operacion_id) REFERENCES public.tipos_operacion(id);


--
-- Name: operaciones operaciones_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.operaciones
    ADD CONSTRAINT operaciones_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id);


--
-- Name: pedidos pedidos_estado_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pedidos
    ADD CONSTRAINT pedidos_estado_id_fkey FOREIGN KEY (estado_id) REFERENCES public.estados(id);


--
-- Name: pedidos pedidos_programacion_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pedidos
    ADD CONSTRAINT pedidos_programacion_id_fkey FOREIGN KEY (programacion_id) REFERENCES public.programaciones_pedidos(id);


--
-- Name: pedidos pedidos_sector_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pedidos
    ADD CONSTRAINT pedidos_sector_id_fkey FOREIGN KEY (sector_id) REFERENCES public.sectores(id);


--
-- Name: pedidos pedidos_usuario_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pedidos
    ADD CONSTRAINT pedidos_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.users(id);


--
-- Name: personal personal_sector_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.personal
    ADD CONSTRAINT personal_sector_id_fkey FOREIGN KEY (sector_id) REFERENCES public.sectores(id);


--
-- Name: personal personal_tipo_menu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.personal
    ADD CONSTRAINT personal_tipo_menu_id_fkey FOREIGN KEY (tipo_menu_id) REFERENCES public.tipos_menu(id);


--
-- Name: personal personal_tipo_personal_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.personal
    ADD CONSTRAINT personal_tipo_personal_id_fkey FOREIGN KEY (tipo_personal_id) REFERENCES public.tipos_personal(id);


--
-- Name: programaciones_pedidos programaciones_pedidos_sector_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.programaciones_pedidos
    ADD CONSTRAINT programaciones_pedidos_sector_id_fkey FOREIGN KEY (sector_id) REFERENCES public.sectores(id);


--
-- Name: programaciones_pedidos programaciones_pedidos_usuario_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.programaciones_pedidos
    ADD CONSTRAINT programaciones_pedidos_usuario_id_fkey FOREIGN KEY (usuario_id) REFERENCES public.users(id);


--
-- Name: solicitudes solicitudes_entrega_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solicitudes
    ADD CONSTRAINT solicitudes_entrega_id_fkey FOREIGN KEY (entrega_id) REFERENCES public.entregas(id);


--
-- Name: solicitudes solicitudes_pedido_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solicitudes
    ADD CONSTRAINT solicitudes_pedido_id_fkey FOREIGN KEY (pedido_id) REFERENCES public.pedidos(id);


--
-- Name: solicitudes solicitudes_personal_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solicitudes
    ADD CONSTRAINT solicitudes_personal_id_fkey FOREIGN KEY (personal_id) REFERENCES public.personal(id);


--
-- Name: solicitudes solicitudes_tipo_comida_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solicitudes
    ADD CONSTRAINT solicitudes_tipo_comida_id_fkey FOREIGN KEY (tipo_comida_id) REFERENCES public.tipos_comida(id);


--
-- Name: solicitudes solicitudes_tipo_menu_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solicitudes
    ADD CONSTRAINT solicitudes_tipo_menu_id_fkey FOREIGN KEY (tipo_menu_id) REFERENCES public.tipos_menu(id);


--
-- Name: users users_rol_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_rol_id_fkey FOREIGN KEY (rol_id) REFERENCES public.roles(id);


--
-- PostgreSQL database dump complete
--


COMMIT;
