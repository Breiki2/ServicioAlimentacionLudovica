# Exportaciones de autorizaciones

Ambas consultas requieren Bearer de Servicio de Alimentación y un rango inclusivo mediante `fecha_desde` y `fecha_hasta` en formato `AAAA-MM-DD`. Aceptan `sector_id`, `tipo_comida_id`, `tipo_menu_id`, `estado` y `condicion` (`todas`, `regular` o `excepcion`). Exportan el resultado completo, sin paginación; las solicitudes con condición nula se incluyen solo cuando se consultan todas las condiciones.

- `GET /api/authorized-meals?formato=csv`: una fila por persona, fecha, sector y menú histórico, con DNI y las cuatro comidas autorizadas.
- `GET /api/summaries/authorizations?formato=csv&agrupamiento=sector_comida_menu`: cantidad autorizada por sector, comida y menú, junto con sus identificadores. Con los mismos filtros y agrupamiento, sin `formato`, el endpoint devuelve el desglose equivalente en JSON.

Un rango ausente o inválido, formato desconocido o filtro inválido responde 400; sin token responde 401 y los roles sin acceso reciben 403. Los campos de texto potencialmente interpretables como fórmulas de hoja de cálculo se prefijan con apóstrofo en el CSV.

El listado interactivo de autorizaciones todavía está en construcción; estos filtros pertenecen a la sección de exportación y no representan una lista en pantalla.
