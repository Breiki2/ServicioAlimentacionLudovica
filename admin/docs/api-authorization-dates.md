# Fechas con pedidos para autorización

`GET /api/authorization-dates` — días del rango que tienen pedidos, para marcar el calendario y navegar solo entre ellos en las vistas diaria y semanal.

- **Rol(es):** Servicio de Alimentación (Bearer).
- **Entrada (query):** `fecha_desde` y `fecha_hasta` obligatorios (`AAAA-MM-DD`, rango inclusivo de hasta 366 días). Opcionales: `sector_id`, `tipo_comida_id`, `tipo_menu_id`, `condicion` (`todas`, `regular` o `excepcion`) y `estado` (`confirmado`, `autorizado` o `rechazado`). Sin `estado` se cuentan los tres.
- **Salida 200:** `hoy` (fecha del servidor) y `fechas`, ordenadas, con `fecha`, `pendientes` (confirmados), `autorizados` y `rechazados`. Un rango sin pedidos devuelve `fechas: []`. Los pedidos eliminados o sin solicitudes activas no se cuentan.
- **Errores:** 400 si falta el rango, es inválido o supera 366 días, o si se envía un filtro no admitido (incluidos `fecha` y `page`); 401 sin token; 403 para otros roles.

## Cambio en `GET /api/authorizations`

- Cada pedido del listado incluye `solo_lectura`: `true` cuando su fecha es anterior a la fecha del servidor. La interfaz no ofrece autorizar ni rechazar esos pedidos.
- Nuevo filtro opcional `condicion` (`todas`, `regular` o `excepcion`; 400 ante otro valor). Se combina con los demás filtros y con la paginación configurada. Un pedido aparece si alguna de sus solicitudes activas cumple a la vez el tipo de menú y la condición pedidos.
- `cantidades_pedidas` agrega `regulares` y `excepciones`. Las solicitudes sin condición (almuerzos de residentes) solo cuentan en `total`.
