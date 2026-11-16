-- Permite registrar almuerzos de residentes sin condición Regular/Excepción.
-- No modifica las clasificaciones ya registradas.
BEGIN;
ALTER TABLE solicitudes ALTER COLUMN estado DROP NOT NULL;
COMMIT;
