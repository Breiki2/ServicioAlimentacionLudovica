# Fechas con pedidos para autorización

`GET /api/authorization-dates` — días del rango que tienen pedidos, para marcar el calendario y navegar solo entre ellos en las vistas diaria y semanal.

- **Rol(es):** Servicio de Alimentación (Bearer).
- **Entrada (query):** `fecha_desde` y `fecha_hasta` obligatorios (`AAAA-MM-DD`, rango inclusivo de hasta 366 días). Opcionales: `sector_id`, `tipo_comida_id`, `tipo_menu_id`, `condicion` (`todas`, `regular` o `excepcion`), `estado` (`confirmado`, `autorizado` o `rechazado`), `dni`, `nombre` y `apellido`. Sin `estado` se cuentan los tres.
- **Salida 200:** `hoy` (fecha del servidor) y `fechas`, ordenadas, con `fecha`, `pendientes` (confirmados), `autorizados` y `rechazados`. Un rango sin pedidos devuelve `fechas: []`. Los pedidos eliminados o sin solicitudes activas no se cuentan.
- **Errores:** 400 si falta el rango, es inválido o supera 366 días, o si se envía un filtro no admitido (incluidos `fecha` y `page`); 401 sin token; 403 para otros roles.

## Cambio en `GET /api/authorizations`

- Cada pedido del listado incluye `solo_lectura`: `true` cuando su fecha es anterior a la fecha del servidor. La interfaz no ofrece autorizar ni rechazar esos pedidos.
- Nuevo filtro opcional `condicion` (`todas`, `regular` o `excepcion`; 400 ante otro valor). Se combina con los demás filtros y con la paginación configurada. Un pedido aparece si alguna de sus solicitudes activas cumple a la vez el tipo de menú y la condición pedidos.
- `cantidades_pedidas` agrega `regulares` y `excepciones`. Las solicitudes sin condición (almuerzos de residentes) solo cuentan en `total`.
- `dni` (hasta 8 dígitos), `nombre` y `apellido` (hasta 50 caracteres cada uno) admiten búsqueda parcial. Los filtros por persona, comida, menú y condición deben coincidir en la misma solicitud activa. Se devuelven las cantidades del pedido completo.
- `orden` admite `nombre`, `apellido`, `dni`, `fecha`, `sector` o `estado`. `direccion` admite `asc` o `desc`. El valor predeterminado de la API sigue siendo fecha descendente. El portal solicita nombre y apellido ascendente. Cada pedido devuelve la `persona_referencia`, elegida entre las solicitudes que coinciden con los filtros y utilizada para el orden por persona. El orden se aplica antes de paginar. Los parámetros inválidos devuelven 400.
