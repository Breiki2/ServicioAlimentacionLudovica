# Autorización de pedidos (Ampliaciones de la API, Etapa 2)

## `GET /api/authorizations/{request_id}` — detalle para autorizar

- **Rol(es):** Servicio de Alimentación (Bearer).
- **Salida 200:** además de las solicitudes y las cantidades pedidas y autorizadas, el pedido incluye:
  - `fecha_modificacion`: versión del pedido, que el cliente reenvía al autorizar;
  - `solo_lectura`: `true` si la fecha del pedido es anterior a la del servidor;
  - `tiene_entregas`: `true` si alguna comida ya fue entregada.

  Cada solicitud incluye `condicion` (`regular`, `excepcion` o `null` para almuerzos de residentes) y `entregada`.
- **Errores:** 401 sin token, 403 para otros roles, 404 si el pedido no existe.

## `PUT /api/authorizations/{request_id}` — autorización nominada

- **Rol(es):** Servicio de Alimentación (Bearer).
- **Cambio sobre la Etapa 1:** se agrega `fecha_modificacion`, que es obligatoria, y no se autorizan pedidos de días anteriores.
- **Entrada (JSON):**
  - `fecha_modificacion`: la versión que devolvió el detalle, en ISO 8601. Si llega sin zona horaria, se interpreta como UTC.
  - `solicitudes`: una decisión `{solicitud_id, autorizada}` por **cada** solicitud activa del pedido, por persona y comida.
- **Reglas de negocio:**
  - Solo pedidos confirmados de la fecha actual o futura.
  - Cada decisión se registra como una autorización nueva, con el usuario y la fecha y hora del servidor. Las solicitudes y las cantidades pedidas no se modifican.
  - Al guardar, el pedido pasa a `Autorizado` y recibe una nueva `fecha_modificacion`.
- **Salida 200:** el detalle actualizado del pedido, con su versión nueva.
- **Errores:**
  - 400 si falta `fecha_modificacion` o es inválida, si las decisiones están mal formadas, si falta la decisión de alguna solicitud o si se incluyen solicitudes ajenas al pedido.
  - 401 sin token; 403 para otros roles; 404 si el pedido no existe.
  - 409 si el pedido ya fue autorizado o rechazado, o si es de un día anterior. El estado del pedido se evalúa antes que el cuerpo.
  - 409 si `fecha_modificacion` no coincide con la actual (otro usuario o el Jefe modificó el pedido después de abrirlo). La respuesta incluye la `fecha_modificacion` vigente y no se registra ninguna decisión.

## `POST /api/authorizations/{request_id}/reject` — rechazo con motivo

- **Rol(es):** Servicio de Alimentación (Bearer).
- **Cambio sobre la Etapa 1:** el motivo pasa a ser obligatorio y no se rechazan pedidos de días anteriores.
- **Entrada (JSON):** `motivo`, texto de 3 a 255 caracteres; los espacios repetidos se normalizan. `fecha_modificacion` es opcional: si se envía, debe coincidir con la versión vigente.
- **Reglas de negocio:**
  - Solo pedidos confirmados de la fecha actual o futura.
  - Se agrega una decisión "no autorizada" por solicitud, con usuario y fecha y hora del servidor. Las decisiones anteriores quedan como historial.
  - El pedido pasa a `Rechazado`, guarda `motivo_rechazo` y recibe una nueva `fecha_modificacion`.
  - Para dejar sin efecto un pedido ya autorizado se corrige su autorización (PUT), no se rechaza.
- **Salida 200:** el detalle del pedido con `motivo_rechazo`. El motivo también se devuelve en `GET /api/requests/{request_id}` para el Jefe de Servicio.
- **Errores:**
  - 400 si falta el motivo o no cumple la longitud.
  - 401 sin token; 403 para otros roles; 404 si el pedido no existe.
  - 409 si el pedido es de un día anterior, ya fue rechazado o ya fue autorizado.
  - 409 si se envió `fecha_modificacion` y no coincide con la actual (el pedido cambió mientras se revisaba).

**Base de datos:** se agrega la columna `pedidos.motivo_rechazo` (VARCHAR(255), admite NULL). Las bases existentes deben recrearse con `reset-db` + `seed-db`.
