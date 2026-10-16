-- Ludovica: ejecutar TODO este archivo en Query Tool de pgAdmin.
-- Requiere el esquema ORM actual en public; no crea ni migra tablas del sistema.
-- Conserva datos existentes. Las fechas usan CURRENT_DATE de esta conexión.
-- Credenciales de evaluación: demo1234; admin@hospital.gob.ar usa admin1234.
-- Si hay un error, ejecutar ROLLBACK; y corregirlo antes de reintentar.

BEGIN;
SET LOCAL search_path TO public, pg_temp;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '60s';

-- Evita altas duplicadas mientras otra sesión modifica estas mismas tablas.
LOCK TABLE roles, permisos, tipos_comida, tipos_menu, tipos_personal,
    tipos_operacion, estados, sectores, users, jefes_sector, personal, cupos,
    configuracion, programaciones_pedidos, pedidos, solicitudes,
    autorizaciones, entregas IN SHARE ROW EXCLUSIVE MODE;

INSERT INTO roles (nombre)
SELECT v.nombre
FROM (VALUES ('Administrador'), ('Jefe de Servicio'),
    ('Servicio de Alimentación'), ('Sector Comedor')) AS v(nombre)
WHERE NOT EXISTS (SELECT 1 FROM roles r WHERE r.nombre = v.nombre);

INSERT INTO permisos (descripcion)
SELECT v.descripcion
FROM (
    SELECT modulo || '_' || accion AS descripcion
    FROM unnest(ARRAY['user', 'sector', 'personal', 'pedido']) AS m(modulo)
    CROSS JOIN unnest(ARRAY['index', 'new', 'update', 'destroy', 'show']) AS a(accion)
    UNION ALL
    SELECT unnest(ARRAY['autorizacion_index', 'autorizacion_update',
        'entrega_index', 'entrega_new', 'config_index', 'config_update'])
) AS v
WHERE NOT EXISTS (SELECT 1 FROM permisos p WHERE p.descripcion = v.descripcion);

INSERT INTO tipos_comida (nombre)
SELECT v.nombre
FROM (VALUES ('Desayuno'), ('Almuerzo'), ('Merienda'), ('Cena')) AS v(nombre)
WHERE NOT EXISTS (SELECT 1 FROM tipos_comida t WHERE t.nombre = v.nombre);

INSERT INTO tipos_menu (nombre, activo)
SELECT v.nombre, TRUE
FROM (VALUES ('General'), ('Vegetariano'), ('Celíaco')) AS v(nombre)
WHERE NOT EXISTS (SELECT 1 FROM tipos_menu t WHERE t.nombre = v.nombre);

INSERT INTO tipos_personal (nombre)
SELECT v.nombre
FROM (VALUES ('Personal Fijo'), ('Residente')) AS v(nombre)
WHERE NOT EXISTS (SELECT 1 FROM tipos_personal t WHERE t.nombre = v.nombre);

INSERT INTO estados (nombre)
SELECT v.nombre
FROM (VALUES ('Confirmado'), ('Autorizado'), ('Rechazado')) AS v(nombre)
WHERE NOT EXISTS (SELECT 1 FROM estados e WHERE e.nombre = v.nombre);

INSERT INTO tipos_operacion (nombre)
SELECT v.nombre
FROM (VALUES ('Creación'), ('Edición'), ('Eliminación'),
    ('Autorización'), ('Entrega')) AS v(nombre)
WHERE NOT EXISTS (SELECT 1 FROM tipos_operacion t WHERE t.nombre = v.nombre);

INSERT INTO sectores
    (nombre, descripcion, activo, fecha_creacion, fecha_modificacion)
SELECT v.nombre, v.descripcion, v.activo, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM (VALUES
    ('Quirófano', 'Área quirúrgica central.', TRUE),
    ('Médicos Internos', 'Internación clínica.', TRUE),
    ('Pediatría', 'Atención pediátrica general.', TRUE),
    ('Neurocirugía', 'Neurocirugía infantil.', TRUE),
    ('Laboratorio de Guardia', 'Análisis de emergencias.', TRUE),
    ('Intendencia', 'Maestranza e intendencia.', TRUE),
    ('Alimentación', 'Alimentación y dietética.', TRUE),
    ('Hemoterapia', 'Medicina transfusional.', TRUE),
    ('Rayos', 'Diagnóstico por imágenes.', TRUE),
    ('Esterilización', 'Preparación de materiales.', TRUE),
    ('Mantenimiento', 'Mantenimiento hospitalario.', TRUE),
    ('Sector en Refacción', 'Inactivo, sin asociaciones iniciales.', FALSE)
) AS v(nombre, descripcion, activo)
WHERE NOT EXISTS (
    SELECT 1 FROM sectores s WHERE lower(s.nombre) = lower(v.nombre)
);

CREATE TEMP TABLE _seed_usuarios (
    email TEXT, dni INTEGER, nombre TEXT, apellido TEXT, rol TEXT, sector TEXT
) ON COMMIT DROP;

INSERT INTO _seed_usuarios VALUES
    ('demo@example.com', 40000000, 'Administrador', 'General', 'Administrador', NULL),
    ('admin@hospital.gob.ar', 40000001, 'Martín', 'Gómez', 'Administrador', NULL),
    ('jefe.quirofano@hospital.gob.ar', 40000002, 'Laura', 'Ferrer', 'Jefe de Servicio', 'Quirófano'),
    ('jefe.internos@hospital.gob.ar', 40000003, 'Carlos', 'Bilardo', 'Jefe de Servicio', 'Médicos Internos'),
    ('jefe.pediatria@hospital.gob.ar', 40000004, 'Lucía', 'Méndez', 'Jefe de Servicio', 'Pediatría'),
    ('jefe.bloqueado@hospital.gob.ar', 40000005, 'Esteban', 'Paredes', 'Jefe de Servicio', 'Quirófano'),
    ('jefe.quirofano.turno@hospital.gob.ar', 40000006, 'Ana', 'Torres', 'Jefe de Servicio', 'Quirófano'),
    ('jefe.laboratorio@hospital.gob.ar', 40000007, 'Diego', 'Suárez', 'Jefe de Servicio', 'Laboratorio de Guardia'),
    ('alimentacion@hospital.gob.ar', 40000010, 'Patricia', 'Dietista', 'Servicio de Alimentación', NULL),
    ('alimentacion.turno@hospital.gob.ar', 40000011, 'Paula', 'Vega', 'Servicio de Alimentación', NULL),
    ('comedor@hospital.gob.ar', 40000020, 'Roberto', 'Operador', 'Sector Comedor', NULL),
    ('comedor.turno@hospital.gob.ar', 40000021, 'Gabriela', 'Ramos', 'Sector Comedor', NULL);

-- Hashes bcrypt precalculados: no requiere extensiones de PostgreSQL.
INSERT INTO users (dni, email, password_hash, activo, nombre, apellido,
    rol_id, fecha_creacion, fecha_modificacion)
SELECT v.dni, v.email,
    CASE WHEN v.email = 'admin@hospital.gob.ar'
        THEN '$2b$12$6lwpKAzzuq4d/lSOeYLI8e5r/0IDcMfPOfc0BtXs1Jjfz8is3Ru5u'
        ELSE '$2b$12$6lP58uJQW2.C8.Zr/kQbPuweVDdRS/7jSugNZG/J6aV17DLp.IDXq'
    END,
    v.email <> 'jefe.bloqueado@hospital.gob.ar', v.nombre, v.apellido,
    r.id, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM _seed_usuarios v
JOIN LATERAL (
    SELECT id FROM roles WHERE nombre = v.rol ORDER BY id LIMIT 1
) r ON TRUE
WHERE NOT EXISTS (SELECT 1 FROM users u WHERE lower(u.email) = lower(v.email));

INSERT INTO jefes_sector (usuario_id, sector_id)
SELECT u.id, s.id
FROM _seed_usuarios v
JOIN users u ON lower(u.email) = lower(v.email) AND u.fecha_eliminacion IS NULL
JOIN roles r ON r.id = u.rol_id AND r.nombre = 'Jefe de Servicio'
JOIN sectores s ON lower(s.nombre) = lower(v.sector)
    AND s.activo AND s.fecha_eliminacion IS NULL
WHERE NOT EXISTS (SELECT 1 FROM jefes_sector j WHERE j.usuario_id = u.id);

INSERT INTO cupos (cantidad, sector_id, tipo_comida_id)
SELECT 25, s.id, t.id
FROM sectores s CROSS JOIN tipos_comida t
WHERE s.activo AND s.fecha_eliminacion IS NULL
    AND NOT EXISTS (
        SELECT 1 FROM cupos c WHERE c.sector_id = s.id AND c.tipo_comida_id = t.id
    );

CREATE TEMP TABLE _seed_personal (
    dni INTEGER, nombre TEXT, apellido TEXT, tipo TEXT, menu TEXT,
    sector TEXT, activo BOOLEAN
) ON COMMIT DROP;

INSERT INTO _seed_personal VALUES
    (30000001, 'Mariana', 'López', 'Personal Fijo', 'General', 'Quirófano', TRUE),
    (30000002, 'Andrés', 'Ríos', 'Residente', 'Vegetariano', NULL, TRUE),
    (30000003, 'Facundo', 'Quiroga', 'Personal Fijo', 'Celíaco', 'Médicos Internos', TRUE),
    (30000004, 'Sofía', 'Albarracín', 'Residente', 'General', NULL, TRUE),
    (30000005, 'Joaquín', 'Morales', 'Personal Fijo', 'General', 'Pediatría', TRUE),
    (30000006, 'Clara', 'Vidal', 'Residente', 'Vegetariano', NULL, TRUE),
    (30000900, 'Inés', 'Histórica', 'Personal Fijo', 'Celíaco', 'Pediatría', FALSE),
    (30000901, 'Bruno', 'Sin pedidos', 'Residente', 'General', NULL, FALSE),
    (30000902, 'Eva', 'Disponible', 'Residente', 'General', NULL, TRUE);

INSERT INTO _seed_personal
SELECT 30000100 + i,
    (ARRAY['Valentina', 'Mateo', 'Camila', 'Nicolás', 'Julieta', 'Tomás'])[i % 6 + 1],
    (ARRAY['Acosta', 'Benítez', 'Castro', 'Díaz', 'Escobar'])[i / 6 + 1],
    'Personal Fijo', (ARRAY['General', 'Vegetariano', 'Celíaco'])[i % 3 + 1],
    'Quirófano', TRUE
FROM generate_series(0, 29) AS serie(i);

INSERT INTO _seed_personal
SELECT 30000200 + v.indice * 2 + t.turno,
    (ARRAY['Elena', 'Pablo'])[t.turno + 1],
    (ARRAY['Acosta', 'Benítez', 'Castro', 'Díaz', 'Escobar'])[v.indice % 5 + 1]
        || ' ' || v.indice,
    'Personal Fijo',
    (ARRAY['General', 'Vegetariano', 'Celíaco'])[(v.indice + t.turno) % 3 + 1],
    v.sector, TRUE
FROM (VALUES (1, 'Médicos Internos'), (2, 'Pediatría'), (3, 'Neurocirugía'),
    (4, 'Laboratorio de Guardia'), (5, 'Intendencia'), (6, 'Alimentación'),
    (7, 'Hemoterapia'), (8, 'Rayos'), (9, 'Esterilización'),
    (10, 'Mantenimiento')) AS v(indice, sector)
CROSS JOIN generate_series(0, 1) AS t(turno);

INSERT INTO personal (dni, nombre, apellido, estado, tipo_personal_id,
    tipo_menu_id, sector_id, fecha_creacion, fecha_modificacion)
SELECT v.dni, v.nombre, v.apellido,
    v.activo AND (v.tipo = 'Residente' OR (s.activo AND s.fecha_eliminacion IS NULL)),
    tp.id, tm.id, s.id, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM _seed_personal v
JOIN LATERAL (
    SELECT id FROM tipos_personal WHERE nombre = v.tipo ORDER BY id LIMIT 1
) tp ON TRUE
JOIN tipos_menu tm ON tm.nombre = v.menu
LEFT JOIN LATERAL (
    SELECT id, activo, fecha_eliminacion FROM sectores
    WHERE lower(nombre) = lower(v.sector)
    ORDER BY fecha_eliminacion NULLS FIRST, id LIMIT 1
) s ON TRUE
WHERE NOT EXISTS (SELECT 1 FROM personal p WHERE p.dni = v.dni);

INSERT INTO configuracion (id, elementos_por_pagina, modo_mantenimiento,
    mensaje_mantenimiento, fecha_creacion, fecha_modificacion)
SELECT 1, 10, FALSE, '', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
WHERE NOT EXISTS (SELECT 1 FROM configuracion WHERE id = 1);

CREATE TEMP TABLE _seed_casos (
    sector TEXT, comida TEXT, dias DATE[], dnis INTEGER[], autorizadas INTEGER,
    retiros JSONB, periodicidad TEXT, menu_historico TEXT
) ON COMMIT DROP;

INSERT INTO _seed_casos VALUES
    ('Quirófano', 'Desayuno', ARRAY[CURRENT_DATE], ARRAY[30000001, 30000002], 2,
     '[{"responsable":30000001,"personas":[30000001]},
       {"responsable":30000002,"personas":[30000002]}]', 'diaria', NULL),
    ('Quirófano', 'Almuerzo', ARRAY[CURRENT_DATE],
     ARRAY(SELECT generate_series(30000100, 30000127)), 26,
     '[{"responsable":30000100,"personas":[30000100]},
       {"responsable":30000129,"personas":[30000101,30000102,30000103]}]', 'diaria', NULL),
    ('Quirófano', 'Merienda', ARRAY[CURRENT_DATE], ARRAY[30000001,30000002,30000004],
     NULL, '[]', 'diaria', NULL),
    ('Quirófano', 'Cena', ARRAY[CURRENT_DATE], ARRAY[30000001,30000002],
     2, '[]', 'diaria', NULL),
    ('Médicos Internos', 'Almuerzo', ARRAY[CURRENT_DATE], ARRAY[30000003,30000004,30000006],
     NULL, '[]', 'diaria', NULL),
    ('Pediatría', 'Cena', ARRAY[CURRENT_DATE], ARRAY[30000005,30000006],
     0, '[]', 'diaria', NULL),
    ('Quirófano', 'Almuerzo', ARRAY[CURRENT_DATE + 1], ARRAY[30000001,30000002],
     NULL, '[]', 'diaria', NULL),
    ('Quirófano', 'Cena', ARRAY[CURRENT_DATE + 2, CURRENT_DATE + 9, CURRENT_DATE + 16],
     ARRAY[30000001,30000002,30000004], NULL, '[]', 'semanal', NULL),
    ('Quirófano', 'Almuerzo', ARRAY[CURRENT_DATE - 8, CURRENT_DATE - 7, CURRENT_DATE - 6],
     ARRAY[30000001,30000002], 1,
     '[{"responsable":30000001,"personas":[30000001]}]', 'diaria', NULL),
    ('Pediatría', 'Desayuno', ARRAY[
        (date_trunc('month', CURRENT_DATE) - INTERVAL '3 months')::DATE,
        (date_trunc('month', CURRENT_DATE) - INTERVAL '2 months')::DATE,
        (date_trunc('month', CURRENT_DATE) - INTERVAL '1 month')::DATE],
     ARRAY[30000005,30000006], 2,
     '[{"responsable":30000005,"personas":[30000005,30000006]}]', 'mensual', NULL),
    ('Pediatría', 'Cena', ARRAY[CURRENT_DATE - 40], ARRAY[30000900],
     1, '[]', 'diaria', 'General');

DO $seed$
DECLARE
    caso RECORD;
    participante RECORD;
    retiro JSONB;
    dia DATE;
    sector_id_real INTEGER;
    jefe_id_real INTEGER;
    alimentacion_id INTEGER;
    comedor_id INTEGER;
    comida_id INTEGER;
    cupo_cantidad INTEGER;
    programacion_id_real INTEGER;
    pedido_id_real INTEGER;
    solicitud_id_real INTEGER;
    entrega_id_real INTEGER;
    responsable_id INTEGER;
    estado_id_real INTEGER;
    instante TIMESTAMP;
    filas INTEGER;
    creados INTEGER := 0;
    omitidos INTEGER := 0;
BEGIN
    SELECT u.id INTO alimentacion_id
    FROM users u JOIN roles r ON r.id = u.rol_id
    WHERE lower(u.email) = 'alimentacion@hospital.gob.ar'
        AND u.activo AND u.fecha_eliminacion IS NULL
        AND r.nombre = 'Servicio de Alimentación';
    SELECT u.id INTO comedor_id
    FROM users u JOIN roles r ON r.id = u.rol_id
    WHERE lower(u.email) = 'comedor@hospital.gob.ar'
        AND u.activo AND u.fecha_eliminacion IS NULL AND r.nombre = 'Sector Comedor';

    FOR caso IN SELECT * FROM _seed_casos LOOP
        SELECT s.id INTO sector_id_real FROM sectores s
        WHERE lower(s.nombre) = lower(caso.sector)
            AND s.activo AND s.fecha_eliminacion IS NULL;
        SELECT u.id INTO jefe_id_real
        FROM _seed_usuarios v JOIN users u ON lower(u.email) = lower(v.email)
        JOIN roles r ON r.id = u.rol_id
        JOIN jefes_sector j ON j.usuario_id = u.id
        WHERE v.sector = caso.sector
            AND v.email IN ('jefe.quirofano@hospital.gob.ar',
                'jefe.internos@hospital.gob.ar', 'jefe.pediatria@hospital.gob.ar')
            AND u.activo AND u.fecha_eliminacion IS NULL
            AND r.nombre = 'Jefe de Servicio' AND j.sector_id = sector_id_real;

        IF sector_id_real IS NULL OR jefe_id_real IS NULL
            OR (caso.autorizadas IS NOT NULL AND alimentacion_id IS NULL)
            OR (jsonb_array_length(caso.retiros) > 0 AND comedor_id IS NULL)
            OR EXISTS (
                SELECT 1 FROM jsonb_array_elements(caso.retiros) retiro_datos
                WHERE NOT EXISTS (
                    SELECT 1 FROM personal p
                    WHERE p.dni = (retiro_datos->>'responsable')::INTEGER
                        AND p.estado AND p.fecha_eliminacion IS NULL
                )
            )
        THEN
            omitidos := omitidos + cardinality(caso.dias);
            CONTINUE;
        END IF;

        SELECT t.id INTO comida_id FROM tipos_comida t WHERE t.nombre = caso.comida;
        SELECT c.cantidad INTO cupo_cantidad FROM cupos c
        WHERE c.sector_id = sector_id_real AND c.tipo_comida_id = comida_id;
        programacion_id_real := NULL;

        FOREACH dia IN ARRAY caso.dias LOOP
            IF EXISTS (
                SELECT 1 FROM pedidos p WHERE p.sector_id = sector_id_real
                    AND p.tipo_comida_id = comida_id AND p.fecha_pedido::DATE = dia
            ) THEN
                omitidos := omitidos + 1;
                CONTINUE;
            END IF;

            SELECT count(*) INTO filas
            FROM personal p JOIN tipos_personal tp ON tp.id = p.tipo_personal_id
            JOIN tipos_menu tm ON tm.id = p.tipo_menu_id
            WHERE p.dni = ANY(caso.dnis) AND p.fecha_eliminacion IS NULL
                AND (dia < CURRENT_DATE OR (p.estado AND tm.activo))
                AND ((tp.nombre = 'Residente' AND p.sector_id IS NULL)
                    OR (tp.nombre = 'Personal Fijo' AND p.sector_id = sector_id_real));
            IF filas <> cardinality(caso.dnis) THEN
                omitidos := omitidos + 1;
                CONTINUE;
            END IF;

            IF programacion_id_real IS NULL THEN
                SELECT p.id INTO programacion_id_real FROM programaciones_pedidos p
                WHERE p.sector_id = sector_id_real AND p.usuario_id = jefe_id_real
                    AND p.periodicidad = caso.periodicidad
                    AND p.fecha_inicio = caso.dias[1]
                    AND p.fecha_fin = caso.dias[cardinality(caso.dias)]
                ORDER BY p.id LIMIT 1;
                IF programacion_id_real IS NULL THEN
                    INSERT INTO programaciones_pedidos (periodicidad, fecha_inicio,
                        fecha_fin, sector_id, usuario_id, fecha_creacion)
                    VALUES (caso.periodicidad, caso.dias[1],
                        caso.dias[cardinality(caso.dias)], sector_id_real,
                        jefe_id_real, LEAST(LOCALTIMESTAMP, caso.dias[1]::TIMESTAMP))
                    RETURNING id INTO programacion_id_real;
                END IF;
            END IF;

            SELECT e.id INTO estado_id_real FROM estados e
            WHERE e.nombre = CASE WHEN caso.autorizadas IS NULL THEN 'Confirmado'
                WHEN caso.autorizadas = 0 THEN 'Rechazado' ELSE 'Autorizado' END
            ORDER BY e.id LIMIT 1;
            instante := LEAST(LOCALTIMESTAMP, dia + TIME '12:00');
            INSERT INTO pedidos (fecha_pedido, programacion_id, sector_id, usuario_id,
                tipo_comida_id, estado_id, fecha_creacion, fecha_modificacion)
            VALUES (dia::TIMESTAMP, programacion_id_real, sector_id_real, jefe_id_real,
                comida_id, estado_id_real, LEAST(LOCALTIMESTAMP, dia::TIMESTAMP),
                LEAST(LOCALTIMESTAMP, dia::TIMESTAMP))
            RETURNING id INTO pedido_id_real;
            creados := creados + 1;

            FOR participante IN
                SELECT p.id, d.numero,
                    COALESCE(historico.id, p.tipo_menu_id) AS menu_id
                FROM unnest(caso.dnis) WITH ORDINALITY AS d(dni, numero)
                JOIN personal p ON p.dni = d.dni AND p.fecha_eliminacion IS NULL
                LEFT JOIN tipos_menu historico ON historico.nombre = caso.menu_historico
                ORDER BY d.numero
            LOOP
                INSERT INTO solicitudes (pedido_id, personal_id, tipo_menu_id, estado)
                VALUES (pedido_id_real, participante.id, participante.menu_id,
                    participante.numero > cupo_cantidad)
                RETURNING id INTO solicitud_id_real;
                IF caso.autorizadas IS NOT NULL THEN
                    INSERT INTO autorizaciones
                        (autorizada, fecha_autorizacion, solicitud_id, user_id)
                    VALUES (participante.numero <= caso.autorizadas, instante,
                        solicitud_id_real, alimentacion_id);
                END IF;
            END LOOP;

            FOR retiro IN SELECT value FROM jsonb_array_elements(caso.retiros) LOOP
                SELECT p.id INTO responsable_id FROM personal p
                WHERE p.dni = (retiro->>'responsable')::INTEGER
                    AND p.estado AND p.fecha_eliminacion IS NULL;
                INSERT INTO entregas (fecha, personal_id, usuario_id)
                VALUES (instante, responsable_id, comedor_id)
                RETURNING id INTO entrega_id_real;
                -- Solo se actualizan solicitudes del pedido recién insertado.
                UPDATE solicitudes s SET entrega_id = entrega_id_real
                FROM personal p
                WHERE s.pedido_id = pedido_id_real AND p.id = s.personal_id
                    AND s.entrega_id IS NULL
                    AND p.dni IN (
                        SELECT value::INTEGER FROM jsonb_array_elements_text(retiro->'personas')
                    )
                    AND EXISTS (
                        SELECT 1 FROM autorizaciones a
                        WHERE a.solicitud_id = s.id AND a.autorizada
                    );
                GET DIAGNOSTICS filas = ROW_COUNT;
                IF filas <> jsonb_array_length(retiro->'personas') THEN
                    RAISE EXCEPTION 'Retiro incoherente: pedido %, responsable %',
                        pedido_id_real, responsable_id;
                END IF;
            END LOOP;
        END LOOP;
    END LOOP;
    RAISE NOTICE 'Seed completo: % pedidos nuevos; % omitidos por existir o por datos incompatibles.',
        creados, omitidos;
END;
$seed$;

COMMIT;

-- Resultados para comprobar la carga. Son totales de la base, no solo las altas.
SELECT CURRENT_DATABASE() AS base, CURRENT_DATE AS fecha_demo,
    current_setting('TimeZone') AS zona_horaria,
    (SELECT count(*) FROM public.users) AS usuarios,
    (SELECT count(*) FROM public.sectores) AS sectores,
    (SELECT count(*) FROM public.personal) AS personas,
    (SELECT count(*) FROM public.cupos) AS cupos,
    (SELECT count(*) FROM public.pedidos) AS pedidos,
    (SELECT count(*) FROM public.solicitudes) AS solicitudes;

-- Base nueva: 40 pedidas, 30 autorizadas, 6 entregadas, diferencias 10 y 24.
SELECT count(*) AS pedidas,
    count(*) FILTER (WHERE decision.autorizada) AS autorizadas,
    count(s.entrega_id) AS entregadas,
    count(*) - count(*) FILTER (WHERE decision.autorizada) AS diferencia_pedidas_autorizadas,
    count(*) FILTER (WHERE decision.autorizada) - count(s.entrega_id)
        AS diferencia_autorizadas_entregadas
FROM public.solicitudes s JOIN public.pedidos p ON p.id = s.pedido_id
LEFT JOIN LATERAL (
    SELECT a.autorizada FROM public.autorizaciones a
    WHERE a.solicitud_id = s.id ORDER BY a.id DESC LIMIT 1
) decision ON TRUE
WHERE p.fecha_pedido::DATE = CURRENT_DATE
    AND p.fecha_eliminacion IS NULL AND s.fecha_eliminacion IS NULL;
