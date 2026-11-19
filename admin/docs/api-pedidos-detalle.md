# Ampliaciones de la API — detalle, edición y baja de pedidos (HU-18 y HU-19)

Rol: **Jefe de Servicio**, sobre pedidos de su propio sector. Todos los
endpoints exigen Bearer (401 antes de cualquier otra regla) y responden 403
para otros roles o pedidos de otro sector.

## `GET /api/requests/{request_id}` — campos agregados

| Campo | Tipo | Descripción |
| --- | --- | --- |
| `fecha_modificacion` | string ISO 8601 | Versión del pedido. Se envía en el `PUT` para detectar cambios concurrentes. |
| `modificable` | boolean | `true` si el pedido está **confirmado**, **antes del horario de corte** y **sin autorizaciones ni entregas**. Si es `false`, el portal no ofrece editar ni eliminar. |
| `programacion.dias` | lista | Solo en pedidos periódicos: `[{"id": 12, "fecha": "2026-11-20"}, ...]`, con los días activos de la serie, para abrir y editar cada uno. |

## `PUT /api/requests/{request_id}` — versión opcional

Edita **un día** (un pedido). Se mantiene el cuerpo existente y se agrega
`fecha_modificacion`, que es opcional:

```json
{
  "fecha_modificacion": "2026-11-18T14:03:11.204512+00:00",
  "personas": [
    {"person_id": 5, "comidas": ["desayuno", "almuerzo"]}
  ]
}
```

- Si `fecha_modificacion` viene y no coincide con la versión actual, responde
  **409** con `{"error": "...", "errores": {"fecha_modificacion": "<versión actual>"}}`
  y no modifica nada.
- Si el formato no es válido, responde **400** con `errores.fecha_modificacion`.
- Sin el campo, el comportamiento anterior no cambia.
- La respuesta 200 es el detalle del pedido, con la `clasificacion`
  (`regular` / `excepcion`) recalculada para cada solicitud.

## `DELETE /api/requests/{request_id}?alcance=dia`

| Parámetro | Valores | Efecto |
| --- | --- | --- |
| *(sin `alcance`)* | — | Comportamiento existente: si el pedido es parte de una programación, retira **toda la serie**. |
| `alcance` | `dia` | Retira **solo ese pedido**, aunque pertenezca a una serie. Los demás días se conservan. |

- Mismas reglas en ambos casos: el pedido debe estar confirmado, antes del
  corte y sin historial (409 si no). 404 si no existe.
- `alcance` con otro valor: **400** con `errores.alcance`.
- Un Jefe sin sector activo recibe 403 en JSON (antes respondía 500).

Pruebas: `admin/tests/web/test_pedidos_detalle_portal.py`.
