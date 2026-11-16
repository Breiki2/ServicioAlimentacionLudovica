# Generación de almuerzos de residentes

`POST /api/resident-lunches` requiere token Bearer y rol Servicio de Alimentación.

Entrada JSON: `fecha_inicio` y `fecha_fin` en formato `AAAA-MM-DD`; `excluidos` es una lista opcional de identificadores de residentes activos. El rango es inclusivo, no admite fechas pasadas y acepta hasta 366 días. Para un día, ambas fechas deben coincidir.

La respuesta 201 contiene `generados` y `omitidos`. Cada omisión informa `person_id`, `nombre`, `apellido`, `fecha` y `motivo`; incluye exclusiones y almuerzos ya asignados. Los almuerzos generados se autorizan de forma nominada, conservan el menú de la persona y no consumen cupos. Repetir una generación no duplica solicitudes.

Responde 400 ante datos inválidos o falta de un sector Residentes activo, 401 sin autenticación, 403 sin rol permitido y 409 ante configuración o pedidos incompatibles. Antes del despliegue debe aplicarse la migración `migrations/20261116_residentes_condicion.sql` sobre una base respaldada y verificada.

La implementación actual aún utiliza el modelo histórico de un pedido por comida; no completa la migración general a un pedido por sector y fecha ni la discriminación de condiciones en resúmenes.
