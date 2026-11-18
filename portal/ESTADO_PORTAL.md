# Estado del portal (Etapa 2) — 17/11/2026

Resumen acumulado del portal Vue y su integración con la API. Las secciones históricas de abajo conservan el contexto de las tareas anteriores; el estado vigente se agrega por HU.

## Avance HU-18 y HU-19 — modificar y eliminar un pedido confirmado (18/11/2026)

- El detalle (`DetallePedidoModal.vue`) muestra los días de una serie periódica y permite abrir cada uno. Se edita y elimina **un día por vez**.
- Los botones "Editar" y "Eliminar" aparecen solo si la API informa `modificable` (confirmado, antes del corte y sin historial); si no, se muestra un aviso de solo lectura.
- `EditarPedidoModal.vue` (nuevo) permite marcar comidas por persona y agregar personal fijo o residentes. Al guardar muestra el detalle con la condición Regular/Excepción recalculada. Ante un 409 por cambio concurrente avisa y recarga; un conflicto de personas (residente pedido en otro sector) se muestra sin perder la edición.
- Eliminar un día pide confirmación (`alert-dialog`) y usa `DELETE /api/requests/{id}?alcance=dia`. El botón "Cancelar pedido" del listado sigue retirando toda la serie.
- Contrato en `admin/docs/api-pedidos-detalle.md`. Verificación: 10 pruebas backend nuevas y `npm run build` aprobados. No se probó en navegador ni contra PostgreSQL.

## Avance HU-14 y HU-17 — consulta y periodicidad de pedidos (Jefe de Servicio)

- **HU-17 (Consulta de pedidos e históricos):**
  - Implementado `ListadoPedidos.vue` con filtros combinables por rango de fechas (desde/hasta), tipo de comida, tipo de menú y estado (`confirmado`, `autorizado`, `rechazado`).
  - Muestra tarjetas de pedidos con fecha, estado (`EstadoPedido`), badge si es periódico, totales y desglose por comida.
  - Implementado `DetallePedidoModal.vue` accesible con desglose nominativo de personas y viandas, motivo de rechazo visible si fue rechazado, y visualización clara de cantidades autorizadas como solo lectura.
  - Permite cancelar pedidos en estado `confirmado` antes del horario de corte, con confirmación previa e interacción bloqueada durante el envío.
- **HU-14 (Periodicidad y fechas en carga de pedidos):**
  - Implementado `FormularioPedido.vue` con soporte para periodicidad diaria, semanal y mensual.
  - Permite exclusión de días específicos (francos/feriados) dentro del período.
  - Consulta y muestra el horario de corte (`stores/config.ts`) y valida que no se carguen pedidos pasados ni con corte vencido.
  - Muestra los cupos del sector vs. solicitudes en tiempo real indicando visualmente las viandas que van a Excepción.
  - Manejo del error 409 por fechas con pedidos existentes informando las fechas en conflicto.
- **Estructura y refactor:**
  - `PedidosView.vue` unificado con sistema de pestañas accesibles (`Histórico de Pedidos`, `Nuevo Pedido`, `Personal del Sector`).
  - Gestión de fichas de personal modularizada en `PersonalSector.vue` conservando la funcionalidad previa sin regresiones.
- **Verificación:** `npm run build` (`vue-tsc --build` y Vite) verificado y aprobado sin errores.

## Avance HU-30, HU-31 y HU-32 — Kiosco de entregas (17/11/2026)

- **Horarios continuos 24h en backend:** `DEFAULT_HORARIOS_COMIDA` (`06:00–11:00`, `11:00–15:00`, `15:00–19:00`, `19:00–06:00`), `seed.py` y `validar_configuracion` ahora exigen continuidad cíclica de las cuatro comidas sin huecos ni solapamientos.
- **Turno y selector de momento de comida (`HU-32`):** `KioscoView.vue` calcula el turno en curso desde `GET /api/configuration` (`horarios_comida`, soportando rangos nocturnos) y ofrece cuatro pestañas (`Desayuno`, `Almuerzo`, `Merienda`, `Cena`) con la comida actual seleccionada por defecto (`En curso`). Las otras tres pestañas permiten consultar las solicitudes de esa comida del día en modo solo lectura (sin selección ni registro de entregas).
- **Consulta paginada por comida y filtros (`HU-30`, `HU-31`):** Cada pestaña, búsqueda o cambio de página realiza una única consulta paginada contra `GET /api/authorized-meals` filtrando por `tipo_comida_id` (y `solo_pendientes=true` por defecto en la pestaña operable, con opción `Incluir entregadas`, o al filtrar por sector). Permite buscar por DNI con `TecladoNumericoDni.vue` (`0–9`, `Borrar`, `Limpiar`, `Buscar`, controles `>= 56 × 56 px`, validación de 7–8 dígitos sin cero inicial que bloquea consultas inválidas), por nombre/apellido y por sector, con paginación (`Anterior`, `Página X de Y`, `Siguiente`) y selección múltiple en la página actual.
- **Tarjetas y retiro (`HU-32` + `POST /api/deliveries`):** Cada tarjeta muestra solo datos de identificación (`Apellido, Nombre`, `DNI`, `Sector`) y el estado de la comida de la pestaña (`Pendiente` o `Entregada`) mediante color, ícono y texto. Solo se pueden seleccionar y entregar solicitudes pendientes de la pestaña operable (`En curso`). El diálogo de retiro permite responsable incluido o tercero (en retiros grupales), muestra resumen previo, registra contra `POST /api/deliveries`, detalla conflictos `409` por persona/comida recargando datos y vuelve a la búsqueda tras confirmar.
- **Verificación:** `node src/modules/entrega/kiosco.test.mjs` aprobado; `npm run build` (`vue-tsc --build` + Vite) aprobado; backend `pytest` en `tests/web/test_comidas_autorizadas_api.py`, `tests/web/test_entregas_contrato_etapa2.py`, `tests/web/test_api_seguridad.py` y `tests/core/test_seed_esquema_actual.py`. Pendiente verificación visual en navegador con API real/PostgreSQL.

## Avance HU-36 — actividad del turno

- El kiosco tiene un acceso discreto a `Actividad` desde `KioskLayout.vue`.
- El panel consulta `GET /api/deliveries` y `GET /api/deliveries/summary` para mostrar entregas, responsables, comidas y totales autorizados/entregados/pendientes del día.
- Incluye carga, error con reintento, estado vacío y cierre accesible del panel.
- El cierre de sesión está dentro del panel y requiere confirmación; la entrada y salida usan una transición lateral breve con soporte para `prefers-reduced-motion`.
- La vista principal de búsqueda y confirmación del kiosco continúa pendiente para HU-33 y HU-34.
- Verificación: `npm run build` pasó con `vue-tsc` y Vite.

## Endpoints de la API

## Correcciones HU-14/HU-17

- El formulario de pedidos conserva el límite mínimo de la fecha de fin según la fecha de inicio y corrige el valor inválido al editar el rango.
- Se ajustaron textos de cupos, menú, horario de corte y pestañas para el tema oscuro.
- El detalle muestra periodicidad, período, días incluidos y fechas excluidas; los totales de una programación agrupan todas sus fechas.
- La compilación del portal pasó con `npm.cmd run build`.

### Conectados (se llaman hoy desde la app)
- `GET /api/configuration`: se llama al iniciar la app (`stores/config.ts`) y ahora es público.
- `GET /api/auth/me`: lo llama el guard del router (`router/index.ts`) cuando hay token en `sessionStorage`, para obtener el rol y redirigir.
- `POST /api/auth/logout`: lo llama el botón "Cerrar sesión" del layout común y del kiosco.
  - Solo es alcanzable con una sesión, y hoy no hay forma de obtenerla desde la UI porque el login es una maqueta.

### Definidos en servicios, todavía sin uso desde ninguna vista
- **Auth** (`services/authService.ts`): `POST /api/auth/login`.
  - El store `auth` ya tiene `login()`, pero la vista de login no lo llama.
- **Pedidos** (`modules/pedidos/services/pedidosService.ts`):
  - `GET|POST /api/requests`, `GET|PUT|DELETE /api/requests/{id}`
  - `GET /api/sectors/{id}/personnel`, `GET|POST /api/personnel`, `PUT|DELETE /api/personnel/{id}`
  - `GET /api/quotas`, `GET /api/menu-types`, `GET /api/summaries/requests`
- **Autorización** (`modules/autorizacion/services/autorizacionService.ts`):
  - `GET /api/authorizations`, `GET|PUT /api/authorizations/{id}`, `POST /api/authorizations/{id}/reject`
  - `GET|POST /api/quotas`, `PUT /api/quotas/{id}`
  - `GET /api/sectors`, `GET /api/menu-types`, `GET /api/summaries/authorizations`
- **Entrega** (`modules/entrega/services/entregaService.ts`):
  - `GET /api/authorized-meals`, `GET /api/authorized-meals/{person_id}`
  - `POST|GET /api/deliveries`, `GET /api/deliveries/{id}`, `GET /api/deliveries/summary`
- **Reportes** (`modules/reportes/services/reportesService.ts`):
  - `GET /api/summaries/{requests|authorizations|deliveries}`, `GET /api/deliveries/summary`
  - `GET /api/sectors`, `GET /api/menu-types`

### Pedidos por el enunciado y todavía inexistentes en el backend
- `POST /api/auth/google`
- `GET /api/authorization-dates`
- `POST /api/resident-lunches`
- `GET /api/health`, para el aviso de conexión del kiosco
- Además hay que modificar varios endpoints existentes:
  - corte horario y 409 por fecha en pedidos;
  - corrección de autorizaciones y motivo de rechazo;
  - responsable tercero en entregas;
  - condición Regular/Excepción y `formato=csv` en los resúmenes;
  - cambio de modelo: un pedido por sector y fecha.
- El detalle y el orden propuesto quedaron registrados como análisis pendiente, sin ejecutar.

## Qué es maqueta y qué es real

### Maqueta o placeholder
- **Login** (`views/LoginView.vue`): solo visual, sin conexión a la API.
  - El envío del formulario no hace nada.
  - El botón de Google está deshabilitado.
  - "Mostrar/Ocultar contraseña" sí funciona.
- **Vistas de los módulos** (`PedidosView`, `AutorizacionView`, `ReportesView`, `KioscoView`): título y estado "Módulo en construcción".
- **Kiosco:** el acceso discreto de la esquina solo ofrece cerrar sesión. Faltan las entregas del turno y los totales del día.

### Implementado y funcionando
- **Cliente HTTP único** (`api/http.ts`, axios):
  - URL base desde `VITE_API_URL` y token Bearer en cada solicitud.
  - Errores normalizados:
    - 401: cierra la sesión y va al login conservando la ruta.
    - 503: muestra la pantalla de mantenimiento con el mensaje del Administrador, conservando la sesión.
    - 403, 404, red y 500: muestran un mensaje.
    - 400 y 409: los resuelve cada vista.
- **Router:** cada ruta declara sus roles. Los guards controlan sesión y rol, y llevan a cada rol a su pantalla inicial:
  - Jefe de Servicio → `/pedidos`
  - Servicio de Alimentación → `/autorizacion` y `/reportes`
  - Sector Comedor → `/kiosco`
  - Hay vistas de acceso denegado, mantenimiento y página no encontrada.
- **Sesión:** token en `sessionStorage`, que sobrevive a una recarga del kiosco y se pierde al cerrar la pestaña. Los nombres de rol coinciden con `admin/src/core/constants.py`.
- **Layout común:**
  - Barra superior con el logo, "Hospital de Niños Sor María Ludovica", nombre y apellido, rol y sector del Jefe, y botón de cerrar sesión.
  - Menú según el rol, con la sección activa marcada. En móvil pasa a una barra inferior.
- **Layout de kiosco:** pantalla completa, sin menú.
- **Componentes comunes:** mensajes (información, confirmación, advertencia y error), indicador de carga y estado vacío.

## Diseño
- **`Design/DESIGN.md`:** adaptado de la referencia de Toggl a la paleta verde del admin.
  - Colores: Pino `#0A2E2C`, Verde Ludovica `#176B68` y Menta `#5CC2BA`, con una tabla de continuidad con los tokens del admin.
  - Incluye los contrastes WCAG verificados y el modo oscuro.
- **Tipografía única en todo el portal:** Plus Jakarta Sans. La jerarquía se arma solo con peso, tamaño y tracking.
- **Variables CSS** en `src/assets/styles/tokens.css`, con modo oscuro por preferencia del sistema o por `data-theme`.
- **Login:** estilo minimalista y sin aspecto de landing.
  - Logo y nombre del hospital en la esquina superior izquierda.
  - Etiqueta "Portal del Servicio de Alimentación".
  - Formulario, roles con acceso y aviso para pedir el alta al Administrador.
  - Foto del hospital en verde, sin texto: a la derecha en escritorio, como franja en tablet y oculta en móvil.

## Estructura del proyecto
- Se eliminó el template de bienvenida de Vite.
- Se agregó `axios` 1.13.2, con versión fija.
- `.env.example` incluye `VITE_API_URL` y `VITE_GOOGLE_CLIENT_ID`, y `.env` quedó ignorado por git.
- `README.md` y el idioma o título de `index.html` quedaron sin cambios: solo se agregaron las fuentes.
- Estructura de carpetas en `src/`:

```
api/ services/ stores/ router/ layouts/ components/ views/ constants/
modules/{pedidos,autorizacion,entrega,reportes}/{views,components,services}
assets/styles/ assets/img/   (logo y foto copiados de admin/static)
```

## Verificación
- `npm run build` (incluye `vue-tsc`): sin errores.
- Playwright, con la API simulada:
  - guards y redirección por rol;
  - acceso denegado;
  - token vencido al recargar, que vuelve al login conservando la ruta;
  - 503 con el mensaje configurado.
- Sin desbordamiento horizontal entre 320 y 1440 px, en tema claro y oscuro.
- Revisión de código según CLAUDE.md, tres tareas en total:
  - **Scaffold:** se corrigieron un bloqueante (el mensaje de mantenimiento) y dos problemas importantes (la ruta en el 401 inicial y la navegación tras el logout). Aprobado en la segunda ronda.
  - **Login rediseñado:** se corrigieron dos problemas de accesibilidad (el botón de mostrar la contraseña y el contraste de los bordes de los campos). Aprobado en la segunda ronda.
  - **Reubicación de la marca:** aprobado en la primera ronda.
- No se probó contra el backend real.

## Próximos pasos sugeridos
1. **Login real:** conectar `useAuthStore().login`, mostrar errores por campo y redirigir con `?redirect`.
2. **Backend:** aplicar las ampliaciones de la API, empezando por el cambio de modelo de pedidos y por `GET /api/configuration` público.
3. **Módulos:** implementar los cuatro módulos sobre los servicios ya definidos.
