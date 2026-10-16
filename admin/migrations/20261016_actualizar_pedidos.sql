-- Actualización aditiva; conserva pedidos, solicitudes, autorizaciones y entregas.
BEGIN;
SET LOCAL lock_timeout = '5s';

ALTER TABLE pedidos
    ADD COLUMN IF NOT EXISTS programacion_id INTEGER
        REFERENCES programaciones_pedidos(id);

-- El usuario confirmó como Regular la solicitud histórica sin clasificación.
ALTER TABLE solicitudes
    ADD COLUMN IF NOT EXISTS estado BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS fecha_eliminacion TIMESTAMPTZ,
    ALTER COLUMN entrega_id DROP NOT NULL;

ALTER TABLE solicitudes ALTER COLUMN estado DROP DEFAULT;

-- El detalle de pedidos consulta el estado del catálogo de menús.
ALTER TABLE tipos_menu
    ADD COLUMN IF NOT EXISTS activo BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE tipos_menu ALTER COLUMN activo DROP DEFAULT;

-- Cambian los nombres del catálogo; se conservan los IDs y sus referencias.
UPDATE estados SET nombre = 'Confirmado' WHERE nombre = 'Pendiente';
UPDATE estados SET nombre = 'Autorizado' WHERE nombre = 'Aprobado';

COMMIT;
