# Ponytail, lazy senior dev mode

Skill instalada a nivel proyecto en `.agents/skills/ponytail/SKILL.md` (fuente: https://github.com/DietrichGebert/ponytail). En toda tarea de código, carga la skill `ponytail` y aplica sus reglas: el cambio más chico que resuelve la tarea completa, y cerrar la respuesta con lo que se omitió o no se verificó y el riesgo a tener en cuenta. Niveles: lite, full (por defecto), ultra.


# AGENTS.md — Proyecto Ludovica (Grupo 23)

Referencia general del proyecto. Las historias de usuario puntuales se pasan en cada tarea; este archivo describe el contexto, la arquitectura, el modelo de datos y las reglas transversales.

## Criterios de evaluación: referencia central y cumplimiento obligatorio

**Toda evaluación del código y del estado del proyecto debe contrastarse, en primer lugar, con los criterios de esta rúbrica (39 criterios de Etapa 1 y 46 criterios de Etapa 2). Es imperativo cumplir completamente todos los ítems correspondientes al alcance de la entrega.** La rúbrica se utiliza junto con el DOCX de la consigna y las historias de usuario: la tabla no reemplaza sus reglas de negocio ni permite omitir requisitos que no tengan una fila propia.

Fuente: [CRITERIOS PS.xlsx](CRITERIOS%20PS.xlsx), hoja **Hoja 1**, tabla **B5:H44** (Etapa 1) y hoja **Hoja 2**, tabla **B5:H51** (Etapa 2). Título original: **RÚBRICA DE EVALUACIÓN Y VERIFICACIÓN DE PROYECTOS**. Subtítulo: *Sistema de auditoría de calidad, cumplimiento y verificación integral por etapas*.

### Etapa 1 (Hoja 1)

Se transcriben los 39 criterios, categorías, escalas de logro y puntajes de la planilla, cuya suma máxima es **100.0 puntos**. Las columnas **Verificado** y **Puntaje Obtenido** conservan los valores originales del archivo: todos están en 0. El resumen de origen muestra **✔ 0 de 39**, **0.0 / 100.0 pts** y **calificación final 0 %**. Estos valores son el estado inicial de la planilla; **no son una calificación del proyecto actual**. La columna Nivel de Logro enumera las opciones de evaluación, no un resultado seleccionado.

#### Tabla completa de la rúbrica — Etapa 1

| N° | Categoría | Criterio de Evaluación | Verificado | Nivel de Logro | Puntos Máx. | Puntaje Obtenido |
| --- | --- | --- | --- | --- | --- | --- |
| CRI-01 | Código y Estilo | El código está escrito siguiendo las guías de estilo de Python. | 0 | Nulo (0) \| Incompleto (1) \| Parcial (2) \| Bien (3) \| Completo (4) | 4.0 | 0 |
| CRI-02 | Código y Documentación | El código Python está documentado utilizando docstrings. | 0 | Nulo (0) \| Incompleto (1) \| Completo (2) | 2.0 | 0 |
| CRI-03 | Validaciones | Se realizaron validaciones de entrada del lado del cliente (campos requeridos, formatos, longitudes, confirmación de contraseña, etc.). | 0 | Nulo (0) \| Incompleto (1) \| Completo (2) | 2.0 | 0 |
| CRI-04 | Validaciones | Se realizaron validaciones del lado del servidor en un módulo aparte que reciba los datos de entrada y devuelve el resultado de las validaciones | 0 | Nulo (0) \| Incompleto (1) \| Mayoría (2) \| Completo (3) | 3.0 | 0 |
| CRI-05 | Frontend y Estructura | Tuvieron en cuenta los conceptos de Semántica Web proporcionada por HTML5. | 0 | Nulo (0) \| Completo (2) | 2.0 | 0 |
| CRI-06 | Backend y Logging | Implementa registro básico de eventos y errores (logs) en el backend | 0 | No implementado (0) \| Completo (2) | 2.0 | 0 |
| CRI-07 | Frontend y Plantillas | ¿Implementa el layout mediante una plantilla base de Jinja extendida por todas las vistas de la aplicación privada, con menú de navegación que indica la sección activa y barra superior con nombre/logo, nombre y apellido del usuario y menú de cuenta (ver perfil, cerrar sesión)? | 0 | No (0) \| Incompleto (1) \| Completo (3) | 3.0 | 0 |
| CRI-08 | Frontend y Mensajería | ¿Incorpora un mecanismo común para mostrar los mensajes (información, confirmación, advertencia, error) generados por Flask? | 0 | No (0) \| Completo (1) | 1.0 | 0 |
| CRI-09 | Gestión de Usuarios | ¿Realizó el CRUD de usuarios con los campos mínimos solicitados (email, nombre, apellido, DNI, contraseña, activo, rol, sector, etc? Valida unicidad del mail. ? | 0 | No (0) \| Regular (1) \| Parcial (2) \| Completo (4) | 4.0 | 0 |
| CRI-10 | Gestión de Usuarios | ¿Se pueden realizar búsquedas sobre los usuarios por email, nombre/apellido, DNI, activo, rol y sector, con filtros combinables? | 0 | No (0) \| Regular (1) \| Bien (2) \| Satisfactorio (3) | 3.0 | 0 |
| CRI-11 | Gestión de Usuarios | ¿El resultado de la búsqueda está paginado y puede ordenarse por los criterios especificados ? | 0 | No (0) \| Regular (1) \| Satisfactorio (2) | 2.0 | 0 |
| CRI-12 | Gestión de Usuarios | ¿Permite activar/bloquear un usuario? El usuario bloqueado no puede iniciar sesión y los administradores no pueden ser bloqueados. | 0 | No (0) \| Regular (1) \| Satisfactorio (2) | 2.0 | 0 |
| CRI-13 | Seguridad y Permisos | ¿Implementa el uso de permisos adecuado siguiendo el patrón módulo acción para los mismos? | 0 | No (0) \| Regular (1) \| Bien (2) \| Completo (4) | 4.0 | 0 |
| CRI-14 | Seguridad y Autenticación | Implementa la autenticación de forma segura y manual (sin Flask-Login), por ej, contraseñas con hash seguro, sesiones del lado del servidor con Flask-Session, cookies seguras con expiración y cierre de sesión. | 0 | No (0) \| Regular (2) \| Satisfactorio (4) | 4.0 | 0 |
| CRI-15 | Gestión de Sectores | ¿Realizó el CRUD de sectores con los campos mínimos solicitados, validando la unicidad del nombre? | 0 | No (0) \| Regular (1) \| Completo (3) | 3.0 | 0 |
| CRI-16 | Gestión de Sectores | ¿Permite asociar uno o más Jefes de Servicio a un sector, validando que existan, que tengan rol Jefe de Servicio y que no estén asociados a otro sector? | 0 | No (0) \| Regular (1) \| Satisfactorio (2) | 2.0 | 0 |
| CRI-17 | Gestión de Sectores | ¿Se pueden realizar búsquedas por nombre, estado y Jefe de Servicio asignado, con resultados paginados y ordenables (asc/desc) por nombre y fecha de creación? | 0 | No (0) \| Regular (1) \| Satisfactorio (2) | 2.0 | 0 |
| CRI-18 | Gestión de Sectores | No permite eliminar un sector con personal, usuarios o pedidos asociados (se desactiva), ni desactivar un sector con usuarios activos; la desactivación conserva los registros históricos. | 0 | No (0) \| Satisfactorio (1) | 1.0 | 0 |
| CRI-19 | Gestión de Personal | ¿Realizó el CRUD de personal con los campos mínimos solicitados, validando la unicidad del DNI y las reglas de Personal Fijo (un único sector) y Residente (sin sector asignado)? | 0 | No (0) \| Regular (1) \| Parcial (2) \| Completo (3) | 3.0 | 0 |
| CRI-20 | Gestión de Personal | Los tipos de personal y los tipos de menú se almacenan en tablas independientes relacionadas mediante clave foránea y se precargan por migraciones o scripts. El tipo de menú de la persona queda asociado a su ficha. | 0 | No (0) \| Regular (1) \| Satisfactorio (2) | 2.0 | 0 |
| CRI-21 | Gestión de Personal | ¿Se pueden realizar búsquedas por DNI, nombre/apellido, sector, tipo de personal y estado, con resultados paginados y ordenables por apellido y nombre, DNI y fecha de creación? | 0 | No (0) \| Regular (1) \| Satisfactorio (2) | 2.0 | 0 |
| CRI-22 | Gestión de Personal | Implementa la importación masiva mediante CSV con un formato definido, validando cada registro e informando los registros procesados, importados y rechazados con el motivo de cada error. | 0 | No (0) \| Regular (1) \| Parcial (2) \| Completo (4) | 4.0 | 0 |
| CRI-23 | Gestión de Personal | No permite eliminar personas con pedidos o entregas asociados (se marcan como inactivas); una persona inactiva no puede incorporarse a nuevos pedidos pero sigue visible en los históricos. | 0 | No (0) \| Satisfactorio (1) | 1.0 | 0 |
| CRI-24 | Gestión de Cupos | ¿Realizó el CRUD de cupos con los campos mínimos solicitados (sector, tipo de comida, cantidad de comensales)? | 0 | No (0) \| Regular (1) \| Parcial (2) \| Completo (3) | 3.0 | 0 |
| CRI-25 | Gestión de Cupos | Valida que la cantidad sea mayor que cero, que el sector exista y esté activo | 0 | No (0) \| Regular (1) \| Satisfactorio (2) | 2.0 | 0 |
| CRI-26 | Gestión de Cupos | ¿Se pueden realizar búsquedas por sector y tipo de comida, con resultados paginados y ordenables por sector? | 0 | No (0) \| Satisfactorio (1) | 1.0 | 0 |
| CRI-27 | Gestión de Cupos | La modificación de un cupo no altera retroactivamente la condición Regular/Excepción de pedidos ya registrados, autorizados o entregados. | 0 | No (0) \| Satisfactorio (1) | 1.0 | 0 |
| CRI-28 | Configuración del Sistema | Permite configurar la cantidad de elementos por página y todos los listados del sistema respetan ese valor. | 0 | No (0) \| Regular (1) \| Satisfactorio (2) | 2.0 | 0 |
| CRI-29 | Configuración del Sistema | Permite deshabilitar el sitio por mantenimiento mostrando un mensaje configurable. | 0 | No (0) \| Regular (1) \| Satisfactorio (2) | 2.0 | 0 |
| CRI-30 | Configuración del Sistema | La configuración sólo puede ser modificada por un usuario con rol Administrador. | 0 | No (0) \| Satisfactorio (1) | 1.0 | 0 |
| CRI-31 | API y Endpoints | Autenticación: implementa login, logout y consulta del usuario autenticado (/api/auth/me) mediante token, validando su vigencia y expiración. | 0 | No (0) \| Regular (1) \| Parcial (2) \| Completo (4) | 4.0 | 0 |
| CRI-32 | API y Endpoints | Seguridad y manejo de errores: todos los endpoints (salvo login) están protegidos, se rechaza con 401 antes de evaluar reglas de negocio, los permisos por rol se verifican en el propio endpoint (403) y se devuelven los códigos HTTP correctos (400, 401, 403, 404, 409) con el detalle del error en JSON. | 0 | No (0) \| Regular (1) \| Parcial (2) \| Completo (4) | 4.0 | 0 |
| CRI-33 | API y Endpoints | Endpoints de datos generales: sectores (activos por defecto, detalle incluyendo inactivos), tipos de menú, tipos de personal y configuración. | 0 | No (0) \| Regular (1) \| Completo (2) | 2.0 | 0 |
| CRI-34 | API y Endpoints | Endpoints de personal: búsqueda y CRUD respetando el alcance del Jefe de Servicio forzado por el backend (su sector + residentes), creación/modificación de Residentes sólo por Servicio de Alimentación, baja lógica cuando hay históricos y 409 ante DNI duplicado. | 0 | No (0) \| Regular (1) \| Parcial (2) \| Completo (4) | 4.0 | 0 |
| CRI-35 | API y Endpoints | Endpoints de pedidos: CRUD de pedidos nominados por comida (desayuno, almuerzo, merienda, cena) con periodicidad diaria/semanal/mensual, sector tomado del usuario autenticado, validación de personas (sector, residente, inactiva), sin solicitudes duplicadas y modificación/eliminación sólo en estado confirmado. | 0 | No (0) \| Regular (1) \| Parcial (2) \| Completo (4) | 4.0 | 0 |
| CRI-36 | API y Endpoints | Clasifica automáticamente cada solicitud como Regular o Excepción según el cupo del sector y la recalcula al modificar el pedido. | 0 | No (0) \| Regular (1) \| Completo (2) | 2.0 | 0 |
| CRI-37 | API y Endpoints | Endpoints de autorización: listado y detalle para Servicio de Alimentación, autorización nominada (individual o masiva) por persona y tipo de comida, rechazo de pedidos, y cantidades pedidas y autorizadas diferenciadas sin sobrescribir el pedido original. | 0 | No (0) \| Regular (1) \| Parcial (2) \| Completo (4) | 4.0 | 0 |
| CRI-38 | API y Endpoints | Endpoints de comidas autorizadas y entregas: consulta por fecha, DNI, nombre/apellido, sector o tipo de comida; registro de entregas de una o varias personas con responsable del retiro; impide entregar dos veces la misma comida (409); fecha, hora y usuario se registran en el servidor. | 0 | No (0) \| Regular (1) \| Parcial (2) \| Completo (4) | 4.0 | 0 |
| CRI-39 | API y Endpoints | Endpoints de resúmenes: pedidos, autorizaciones y entregas (incluido /api/deliveries/summary) con los filtros y agrupamientos solicitados, limitados al propio sector para el Jefe de Servicio. | 0 | No (0) \| Regular (1) \| Completo (2) | 2.0 | 0 |

### Etapa 2 (Hoja 2)

Se transcriben los 46 criterios, categorías, escalas de logro y puntajes de la hoja **Hoja 2** (tabla **B5:H51**), cuya suma máxima es **100.0 puntos**. Las columnas **Verificado** y **Puntaje Obtenido** conservan los valores originales del archivo: todos están en 0. El resumen de origen muestra **✔ 0 de 46**, **0.0 / 100.0 pts** y **calificación final 0 %**. Estos valores son el estado inicial de la planilla; **no son una calificación del proyecto actual**. La columna Nivel de Logro enumera las opciones de evaluación, no un resultado seleccionado.

#### Tabla completa de la rúbrica — Etapa 2

| N° | Categoría | Criterio de Evaluación | Verificado | Nivel de Logro | Puntos Máx. | Puntaje Obtenido |
| --- | --- | --- | --- | --- | --- | --- |
| CRI-01 | Pautas Generales | El código Python nuevo o modificado del backend sigue las guías de estilo y está documentado con docstrings. | 0 | Nulo (0) \| Cumple parcialmente en el código (1) \| Completo en todo el código (2) | 2.0 | 0 |
| CRI-02 | Pautas Generales | Se realizaron validaciones de entrada del lado del cliente en la aplicación VueJS. | 0 | Nulo (0) \| Incompleto (1) \| Completo en todas las entradas de datos (2) | 2.0 | 0 |
| CRI-03 | Pautas Generales | Todas las vistas son web responsive y se visualizan de forma correcta en distintos dispositivos. (Al menos deben contemplar 3 resoluciones distintas: < 767px (móviles) ; 768px – 1024px (tablets) ; > 1025px (portátiles y escritorio) | 0 | Nulo (0) \| Incompleto (1) \| Completo en todas las vistas de la aplicación (3) | 3.0 | 0 |
| CRI-04 | Pautas Generales | Accesibilidad: controles aptos para uso táctil, contraste suficiente, todos los campos con etiqueta, fechas en formato dd/mm/aaaa y textos en español. | 0 | Nulo (0) \| Incompleto (1) \| Completo en todos los campos requeridos (2) | 2.0 | 0 |
| CRI-05 | Pautas Generales | Tuvieron en cuenta los conceptos de Semántica Web proporcionada por HTML5 en los templates de los componentes Vue. | 0 | No (0) \| Completo (1) | 1.0 | 0 |
| CRI-06 | Arquitectura Frontend | Proyecto creado con Vite y Vue.js 3.5.x, organizado por módulo (carga, autorización, entrega, reportes), separando vistas, componentes reutilizables y servicios de acceso a la API. | 0 | Nulo (0) \| Incompleto (2) \| Completo (4) | 4.0 | 0 |
| CRI-07 | Arquitectura Frontend | Utiliza Vue Router y cada ruta declara los roles que pueden acceder a ella. | 0 | Nulo (0) \| Incompleto (1) \| Completo (2) | 2.0 | 0 |
| CRI-08 | Login y Manejo de Sesión | Implementa el login con email y contraseña contra la API, guarda el token, obtiene los datos con GET /api/auth/me y redirige a la pantalla inicial de cada rol. | 0 | No (0) \| Incompleto (1.5) \| Completo (3) | 3.0 | 0 |
| CRI-09 | Login y Manejo de Sesión | Implementa el login con Google (Google Identity Services): envía el ID token a POST /api/auth/google, que verifica firma, emisor, audiencia y vencimiento, no confía en un email enviado por el cliente, no crea usuarios y toma el Client ID de variables de entorno. | 0 | No (0) \| Incompleto (1.5) \| Completo (3) | 3.0 | 0 |
| CRI-10 | Login y Manejo de Sesión | Impide el acceso a usuarios con rol Administrador, bloqueados o no registrados (incluido el login con Google), mostrando un mensaje claro. | 0 | Nulo (0) \| Implementado correctamente (1) | 1.0 | 0 |
| CRI-11 | Login y Manejo de Sesión | Ante un 401 cierra la sesión local y redirige al login conservando la ruta de destino; el logout usa POST /api/auth/logout y elimina el token y los datos del usuario del cliente. | 0 | No (0) \| Incompleto (1) \| Completo (2) | 2.0 | 0 |
| CRI-12 | Login y Manejo de Sesión | Protege todas las rutas, salvo el login, con guards de navegación que verifican la sesión y el rol, y muestra una página de acceso denegado. | 0 | No (0) \| Incompleto (1.5) \| Completo (3) | 3.0 | 0 |
| CRI-13 | Layout y Navegación | Layout base con menú que muestra solo las opciones del rol e indica la sección activa, y barra superior con nombre o logo, nombre y apellido, rol, sector (Jefe de Servicio) y cerrar sesión; el menú se colapsa en pantallas chicas. | 0 | Nulo (0) \| Incompleto (1) \| Completo (2) | 2.0 | 0 |
| CRI-14 | Layout y Navegación | Mecanismo común para mensajes de información, confirmación, advertencia y error, con indicadores de carga y mensajes de estado vacío. | 0 | Nulo (0) \| Incompleto (1) \| Completo (2) | 2.0 | 0 |
| CRI-15 | Manejo de Errores y Validaciones | Valida en el cliente, antes de enviar, campos requeridos, formatos (DNI, fechas, email) y rangos, mostrando el mensaje junto a cada campo. | 0 | Nulo (0) \| Incompleto (1) \| Completo (2) | 2.0 | 0 |
| CRI-16 | Manejo de Errores y Validaciones | Muestra los errores de la API según su código: 400 junto a los campos, 401 al login, 403 sin permisos, 404 recurso inexistente, 409 informa el conflicto y recarga los datos, 503 pantalla de mantenimiento, errores de red o 500 con mensaje genérico y reintento. | 0 | Nulo (0) \| Incompleto (1.5) \| Completo (3) | 3.0 | 0 |
| CRI-17 | Manejo de Errores y Validaciones | Pide confirmación antes de las operaciones irreversibles (eliminar o rechazar un pedido, confirmar una autorización o una entrega) y deshabilita los botones mientras la solicitud está en curso. | 0 | Nulo (0) \| Incompleto (1) \| Completo (2) | 2.0 | 0 |
| CRI-18 | Módulo Carga de Pedidos | Al ingresar lista el personal activo del sector y permite agregar, editar o eliminar fichas de Personal Fijo; el sector lo determina la API y la interfaz no permite elegir otro. | 0 | Nulo (0) \| Con Faltantes (1) \| Mayormente completo (2) \| Funcionalidad completa (3) | 3.0 | 0 |
| CRI-19 | Módulo Carga de Pedidos | Permite buscar residentes por nombre, apellido o DNI e incorporarlos al pedido, informando el 409 cuando ya tienen la misma comida en la fecha (en otro sector). | 0 | Nulo (0) \| Cumple con faltantes (1) \| Completo todas las búsquedas (2) | 2.0 | 0 |
| CRI-20 | Módulo Carga de Pedidos | Permite seleccionar desayuno, almuerzo, merienda y cena de forma independiente por persona, muestra el tipo de menú precargado sin permitir modificarlo, y ofrece acciones masivas (una comida para todos, todas las comidas para una persona). | 0 | Nulo (0) \| Con Faltantes (1) \| Mayormente completo (2) \| Funcionalidad completa (3) | 3.0 | 0 |
| CRI-21 | Módulo Carga de Pedidos | Carga por periodicidad diaria, semanal o mensual con exclusión de días puntuales: genera un pedido por día, muestra el detalle por día antes de confirmar y, ante un 409 por fechas con pedido, informa esas fechas y ofrece editar el pedido existente. | 0 | Nulo (0) \| Con Faltantes (1) \| Mayormente completo (2) \| Funcionalidad completa (3) | 3.0 | 0 |
| CRI-22 | Módulo Carga de Pedidos | Muestra el cupo del sector y, durante la carga, los totales por comida y tipo de menú con la cantidad de solicitudes Regulares y de Excepción, marcando las personas que quedan como Excepción y mostrando la condición que devuelve la API. | 0 | Nulo (0) \| Incompleto (1) \| Completo (2) | 2.0 | 0 |
| CRI-23 | Módulo Carga de Pedidos | Consulta de pedidos actuales e históricos con filtros por fechas, comida, menú y estado; el detalle muestra lo autorizado como solo lectura, separado de lo pedido, y el motivo si fue rechazado. | 0 | Nulo (0) \| Parcialmente (1) \| Completo (2) | 2.0 | 0 |
| CRI-24 | Módulo Carga de Pedidos | Respeta el horario de corte: lo muestra, no ofrece fechas pasadas ni con el corte vencido y solo permite modificar o eliminar pedidos confirmados antes del corte. | 0 | Nulo (0) \| Cumple (1) | 1.0 | 0 |
| CRI-25 | Módulo Autorización | Vistas diaria y semanal con navegación entre períodos, calendario que marca los días con pedidos (GET /api/authorization-dates), filtros por sector, comida, menú, condición y estado, y pedidos pendientes claramente identificados. | 0 | Nulo (0) \| Incompleto (1) \| Con faltantes (2) \| Funcionalidad completa (3) | 3.0 | 0 |
| CRI-26 | Módulo Autorización | Detalle por persona y comida con tipo de menú y condición; autorización individual y masiva con accesos rápidos (todas las regulares, pedido completo) y resumen de totales pedidos y a autorizar antes de confirmar. | 0 | Nulo (0) \| Incompleto (1) \| Con faltantes (2) \| Funcionalidad completa (3) | 3.0 | 0 |
| CRI-27 | Módulo Autorización | Rechazo de pedidos con motivo obligatorio; corrección de autorizaciones de la fecha actual o futura sin entregas, registrando usuario, fecha y hora; días anteriores en modo solo lectura. | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-28 | Módulo Autorización | Muestra cantidades pedidas y autorizadas por separado, calculadas desde las solicitudes nominadas (sin carga manual de totales), con totales por sector, fecha, comida y tipo de menú. | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-29 | Módulo Autorización | Gestión de cupos por sector y tipo de comida: listar, crear y modificar. | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-30 | Módulo Autorización | Genera en una sola acción el almuerzo autorizado de los residentes activos para una fecha o rango, con exclusiones, en el sector Residentes, sin consumir cupos e informando los omitidos. | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-31 | Módulo Autorización | Exporta a CSV, respetando los filtros, el detalle de personas autorizadas y los totales por sector, comida y tipo de menú. | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-32 | Módulo Entregas | Vista a pantalla completa sin menú ni opciones ajenas, con flujo lineal (buscar, revisar, confirmar) y acceso discreto a las entregas del turno, los totales del día y el cierre de sesión. | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-33 | Módulo Entregas | Controles táctiles de al menos 48 x 48 px con separación suficiente, textos legibles a un brazo de distancia, sin depender de hover, menús pequeños ni doble clic; optimizada para tablet en orientación horizontal y vertical. | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-34 | Módulo Entregas | Teclado numérico propio (0–9, borrar, limpiar, buscar) que evita el teclado del sistema operativo y valida el DNI mientras se escribe. | 0 | Nulo (0) \| Funcionalidad completa (1) | 1.0 | 0 |
| CRI-35 | Módulo Entregas | Muestra destacada la comida en curso según los horarios configurados, con cambio manual, e indica el estado de cada comida con color, ícono y texto (pendiente, entregada, no autorizada). | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-36 | Módulo Entregas | Búsqueda por DNI, por nombre o apellido y por sector (personas con comidas pendientes), permitiendo incluir varias personas en una misma operación. | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-37 | Módulo Entregas | Operación de retiro: selección de comidas por persona, responsable del retiro (persona incluida o tercero con DNI y nombre), resumen antes de confirmar y mensaje claro de éxito o error; ante un 409 indica qué persona y comida ya fueron entregadas; no envía ni permite cambiar el tipo de menú. | 0 | Nulo (0) \| Incompleto (1.5) \| Funcionalidad completa (3) | 3.0 | 0 |
| CRI-38 | Módulo Entregas | Vuelve automáticamente a la búsqueda tras confirmar y tras un tiempo sin actividad, mantiene la sesión durante el turno e informa en pantalla la pérdida de conexión con la API (healthcheck). | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-39 | Módulo Reportes | Filtros por rango de fechas, sector, comida, menú, estado y condición, e indicadores mínimos: pedidas regulares y por excepción, autorizadas, entregadas y las diferencias pedidas–autorizadas y autorizadas–entregadas. | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-40 | Módulo Reportes | Reportes agrupados por día, semana o mes, sector, tipo de comida y tipo de menú, con los almuerzos de residentes agrupados como Residentes. | 0 | Nulo (0) \| Incompleto (1) \| Funcionalidad completa (2) | 2.0 | 0 |
| CRI-41 | Módulo Reportes | Gráficos mínimos (pedidas vs autorizadas vs entregadas, distribución por sector, distribución por tipo de menú y evolución en el período) acompañados de tablas con el detalle de los datos. | 0 | Nulo (0) \| Incompleto (1.5) \| Funcionalidad completa (3) | 3.0 | 0 |
| CRI-42 | Módulo Reportes | Los totales se calculan en el backend y la exportación CSV coincide con lo que se muestra en pantalla para los mismos filtros. | 0 | Nulo (0) \| Funcionalidad completa (1) | 1.0 | 0 |
| CRI-43 | Mantenimiento y Configuración | Al iniciar consulta GET /api/configuration (sin autenticación) y usa sus parámetros: registros por página, horarios de cada comida y horario de corte. | 0 | Nulo (0) \| Implementado correctamente (2) | 2.0 | 0 |
| CRI-44 | Mantenimiento y Configuración | Ante un 503 muestra la pantalla de mantenimiento con el mensaje configurado, sin permitir operar, y al finalizar permite volver a operar sin perder la sesión si el token sigue vigente. | 0 | Nulo (0) \| Implementado correctamente (1) | 1.0 | 0 |
| CRI-45 | Ampliaciones de la API | Implementa los endpoints nuevos y los cambios de esta etapa (auth/google, configuration pública y 503, authorization-dates, resident-lunches, horario de corte, condición en resúmenes, formato=csv, responsable del retiro, entre otros) con los mismos criterios de autenticación, permisos y manejo de errores. | 0 | Nulo (0) \| Incompleto (1.5) \| Funcionalidad completa (3) | 3.0 | 0 |
| CRI-46 | Ampliaciones de la API | Documenta los endpoints nuevos o modificados en la sección Ampliaciones de la API, con el mismo formato que en la Etapa 1. | 0 | Nulo (0) \| Documentado correctamente (1) | 1.0 | 0 |

### Uso obligatorio en evaluaciones y cambios

1. Antes de ejecutar comandos, identificar los criterios `CRI-XX` (indicando etapa cuando corresponda) afectados por la tarea y contrastarlos con el código actual y los pendientes. Esta comprobación forma parte de la reevaluación exigida en la sección siguiente.
2. En una evaluación integral, recorrer los ítems de la etapa correspondiente (**39 ítems** en Etapa 1 / **46 ítems** en Etapa 2), sin omitir backend, frontend, validaciones, permisos, datos históricos o integración. Para cada criterio, registrar estado (**cumple**, **parcial**, **no cumple** o **no verificado**), evidencia concreta, forma de comprobación y lo que falta. Si una tarea revisa solo un módulo, declarar ese alcance y no presentar el resultado como una evaluación integral.
3. No marcar un criterio como cumplido porque exista un modelo, endpoint o template, ni porque pasen tests de otro alcance. Comprobar todos los componentes y reglas de su texto, incluidos permisos, entradas inválidas, casos límite y funcionamiento desde la interfaz cuando corresponda.
4. Vincular los hallazgos y pendientes a sus IDs `CRI-XX`. Un criterio parcial sigue pendiente hasta completar sus condiciones; los componentes ya resueltos se retiran de la lista de trabajo únicamente con evidencia.
5. Mantener esta tabla como referencia de evaluación: **no borrar un criterio cuando se resuelva**. Lo que se actualiza es su evaluación y la lista de pendientes, conservando siempre el texto, escala y puntaje de origen.
6. Priorizar los incumplimientos de la rúbrica en las recomendaciones y verificaciones. El objetivo es el cumplimiento completo de cada ítem aplicable; no compensar un requisito incumplido con puntos de otros criterios ni considerar suficiente alcanzar solamente un puntaje de aprobación.
7. Si se informa un puntaje, usar exclusivamente los valores de la escala de cada fila y respaldarlos con evidencia. No inventar notas ni interpretar los ceros originales como resultados de una auditoría. La cobertura total de una revisión y el cumplimiento total son comprobaciones diferentes.
8. Determinar el alcance por etapa contra el enunciado. Justificar expresamente cualquier ítem que se considere fuera de alcance; no excluir la API operativa de Etapa 1 porque sus pantallas Vue se entreguen en Etapa 2.
9. Al verificar una corrección, comprobar los criterios relacionados para evitar regresiones y actualizar este archivo. Distinguir lo confirmado por pruebas de lo inspeccionado y de lo todavía no verificado.

### Correspondencia con el informe de pendientes

Esta correspondencia permite localizar las áreas del informe actual; no asigna estados ni puntajes nuevos.

| Criterios | Área del informe que debe contrastarse |
| --- | --- |
| CRI-01, CRI-02 | P3: estilo Python, docstrings y documentación del código. |
| CRI-03, CRI-04 | P1: entradas, errores y validadores separados; validación en cliente de la administración HTML. |
| CRI-05, CRI-07, CRI-08 | Administración HTML: semántica, plantilla base, navegación, cuenta y mensajes comunes. |
| CRI-06 | P3: registro de eventos y errores en el backend. |
| CRI-09 a CRI-12 | P1: usuarios, altas, edición, bajas, búsquedas, paginación y bloqueo. |
| CRI-13, CRI-14 | P1: permisos por acción y autenticación segura de la administración. |
| CRI-15 a CRI-18 | P1: sectores, jefes, búsquedas y retiro con asociaciones e historial. |
| CRI-19 a CRI-23 | P1: personal, catálogos, búsquedas, CSV y baja; P2: impedir pedidos nuevos para personas inactivas. |
| CRI-24 a CRI-27 | P2: CRUD y búsquedas de cupos, validaciones y conservación de Regular/Excepción al cambiar cupos. |
| CRI-28 a CRI-30 | P1: configuración, paginación aplicada, mantenimiento y edición exclusiva de Administrador. |
| CRI-31 a CRI-39 | P1/P2: tokens, seguridad y errores JSON, datos generales, personal, pedidos, clasificación por cupo, autorizaciones, entregas y resúmenes. |

## Regla de trabajo: reevaluación antes de ejecutar comandos

Por pedido del usuario, antes de ejecutar cualquier comando se debe reevaluar el estado actual del proyecto y contrastarlo con el informe de pendientes de este archivo.

1. Revisar la evidencia disponible de la tarea y los cambios recientes. Si hace falta información, el siguiente comando debe inspeccionar el código, las rutas, los tests o la base correspondiente antes de realizar una modificación que dependa de esa información.
2. Comprobar los criterios de la rúbrica y los pendientes contra la implementación actual, especialmente los del módulo que se va a tocar. Identificar los IDs `CRI-XX` correspondientes. No asumir que una observación de una revisión anterior sigue vigente.
3. Si un punto ya está resuelto, retirarlo de la lista de pendientes y actualizar el estado del módulo en este archivo, sin borrar su criterio de la tabla de referencia. Si está resuelto parcialmente, conservar solamente lo que falta. La existencia de un archivo o una tabla, por sí sola, no demuestra que una funcionalidad esté completa.
4. Después de los cambios y su verificación, actualizar el informe con el resultado comprobado. Distinguir una inspección estática de una prueba ejecutada y registrar las limitaciones de la comprobación.
5. Reutilizar evidencia reciente que siga siendo válida; no es necesario repetir toda la auditoría ni toda la suite antes de cada comando. Si cambió el código o la base relevante, volver a comprobar ese alcance.

Esta regla no autoriza cambios ajenos a la tarea ni reinicios de base de datos sin una instrucción del usuario. El informe es una lista de trabajo mantenida con evidencia, no una certificación permanente de cumplimiento.

## Regla de trabajo: consulta del grafo de conocimiento (graphify)

El repositorio mantiene localmente un grafo de conocimiento en `graphify-out/` (`graph.json`, `graph.html`, `GRAPH_REPORT.md`). Los artefactos generados están ignorados y no deben stagearse ni commitearse.

1. **Consulta antes de explorar:** Ante cualquier duda o tarea sobre arquitectura, flujos entre módulos, dependencias o trazabilidad de modelos, el agente **debe consultar primero el grafo** mediante `graphify query "<pregunta>"` (o `graphify path "<A>" "<B>"`, `graphify explain "<nodo>"`, o inspeccionando `graphify-out/graph.json` y `graphify-out/GRAPH_REPORT.md`), antes de hacer búsquedas masivas (`grep`/`find`) o lecturas archivo por archivo a ciegas.
2. **Actualización incremental:** Al finalizar modificaciones no triviales en el código o modelos, el agente puede ejecutar `graphify update .` (o dejar que el hook `post-commit` lo reconstruya) para mantener el grafo local sincronizado sin costo de tokens.
3. **Solo local:** Nunca agregar ni incluir archivos de `graphify-out/` en un commit. El hook únicamente actualiza estos artefactos; no crea commits.

## Regla de trabajo: frontend con shadcn-vue y Tailwind CSS

El frontend de la Etapa 2 (Vite + Vue 3.5.x) utiliza **Tailwind CSS + `shadcn-vue`** como sistema único de interfaz. El lockfile actual resuelve `shadcn-vue@2.9.0`, `reka-ui@2.11.0` y Tailwind CSS `4.3.5`.

1. **Respetar el stack:** No instalar ni mezclar Vuetify ni otras librerías de componentes UI. Usar exclusivamente los componentes de `shadcn-vue` (sobre `reka-ui` y Tailwind CSS).
2. **No inventar ni reescribir componentes base:** Los componentes de UI (`button`, `input`, `label`, `dialog`, `table`, `select`, `badge`, `calendar`, etc.) **deben obtenerse siempre mediante el CLI oficial de la versión usada** (`npx shadcn-vue@2.9.0 init` para la configuración inicial y `npx shadcn-vue@2.9.0 add <componente>` para cada componente). Está prohibido escribir o recrear "de memoria" los componentes de `src/components/ui/`.
3. **Reutilizar antes de agregar:** Antes de crear o pedir un componente UI, revisar `src/components/ui/` y `components.json` para reutilizar los ya instalados. Si `npx shadcn-vue@2.9.0 add` requiere acceso a red y está bloqueado por el sandbox, solicitar la ejecución con red o pedir al usuario que lo ejecute en lugar de improvisar un reemplazo manual.
4. **Personalización y composición:** Para ajustar estilos, textos en español o requisitos de accesibilidad/uso táctil (p. ej. controles `>= 48 x 48 px` en Entregas), editar directamente el componente en `src/components/ui/` o pasar clases Tailwind; armar los componentes de negocio de cada módulo (`carga`, `autorizacion`, `entrega`, `reportes`) componiendo las primitivas de `src/components/ui/`.

### Estado de dependencias del portal — verificado 16/11/2026

- La actualización de shadcn queda registrada en `portal/package.json`, `portal/package-lock.json` y `portal/components.json`: el paquete efectivo es `shadcn-vue@2.9.0`, sobre `reka-ui@2.11.0`, con la configuración `reka-nova`.
- Se agregaron overrides para `decode-uri-component`, `deepmerge`, `glob` y `zod` como mitigación de vulnerabilidades transitivas. Esto no equivale a una resolución completa.
- Con el lockfile actual, `npm audit` en `portal/` informa **11 vulnerabilidades**: 7 altas, 3 moderadas y 1 baja. `npm audit --omit=dev` todavía informa **4 altas**, en la cadena `stylus` → `css` → `source-map-resolve` → `decode-uri-component`.
- No marcar la seguridad de dependencias como resuelta ni ejecutar `npm audit fix --force` sin revisar los cambios mayores. Antes de actualizar el stack, comprobar `npm audit`, `npm ls` y `npm run build`.

### Unificación visual de Servicio de Alimentación — 19/11/2026

Las vistas de Autorización, detalle, Cupos, Almuerzos de residentes y Reportes reutilizan un encabezado y una superficie de panel. Los gráficos usan tokens de color para sus series y las acciones usan las variantes existentes de `Button` (`blue`, `red` y `outline`) que ya usa Pedidos. La vista y las variantes de botones de Pedidos se conservaron sin cambios en este alcance. `git diff --check` no encontró errores; no se ejecutaron pruebas, build ni revisión visual en navegador. Esto solo registra el refactor visual: Etapa 2 CRI-03/04/05 y los criterios funcionales de estos módulos no se reevaluaron ni se certifican con esta inspección.

### Ajustes de Servicio de Alimentación — 19/11/2026

- **CRI-13 a CRI-17, CRI-25 a CRI-28 y CRI-30, Etapa 2.** Búsqueda nominada y orden en el listado paginado y en el detalle, selector de fechas por calendario, validación inmediata y revisión de residentes antes de la lista. La corrección puede dejar el pedido con cero comidas autorizadas, conserva el historial y bloquea cambios de la comida en servicio. El portal usa Toast para avisos de operación y conserva los mensajes junto al campo cuando hay errores de validación.
- **CRI-39 a CRI-42, Etapa 2.** Indicadores y gráficos tienen secciones propias. La tabla de totales agrupados empieza cerrada. La prueba de Chrome con API simulada comprobó apertura, agrupaciones, coincidencia del CSV, reintento y ausencia de desbordes en 390, 900 y 1440 px.
- **CRI-45 y CRI-46, Etapa 2.** Se documentaron los parámetros del listado y el calendario, y el bloqueo horario en el detalle y la corrección. Chrome con PostgreSQL local verificó el ingreso, la búsqueda y el orden del listado y la validación de fechas. Se usó una respuesta simulada para verificar la cancelación y su Toast en el navegador sin modificar pedidos de demostración. Alcance limitado a estos ajustes.
- Verificación técnica. Build del portal y 89 pruebas de Autorizaciones aprobados. La suite completa obtuvo 381 aprobadas y tres fallos reproducidos también en el `HEAD` previo a los cambios. Dos pruebas esperan autenticación en `/api/health` y una espera fechas semanales en la programación de pedidos. Estos casos quedan fuera de los ajustes de Alimentación.
- **Confirmación y presentación, CRI-03, CRI-04, CRI-05, CRI-17, CRI-25 y CRI-30 de Etapa 2.** La revisión de almuerzos abre una confirmación con período e incluidos/excluidos antes de enviar. Chrome con API simulada comprobó la cancelación sin enviar, la devolución del foco, un único POST tras confirmar y el bloqueo del envío durante la carga. El listado de pedidos se revisó con datos locales en 320, 390, 900, 1025 y 1440 px. Se verificó la tabla de escritorio y las tarjetas móviles.
- **Ajuste visual del modal y las acciones de residentes, CRI-03 y CRI-04 de Etapa 2.** Build aprobado. Chrome comprobó que el pie queda visible y sin desplazamiento en seis tamaños de ventana, incluido 320 × 250 px. Se comprobó negrita en ambas acciones y contraste de 5,23 para el texto blanco de Excluir en tema claro y oscuro.
- **Dos columnas y Select de shadcn, CRI-03, CRI-04 y CRI-39 a CRI-42 de Etapa 2.** Desde 1025 px, la selección y la revisión de residentes muestran dos columnas. Los filtros y agrupaciones de Reportes y los controles de orden del detalle de Autorizaciones usan Select. Build aprobado. Chrome con API simulada verificó columnas, orden con ratón y teclado, aplicación y borrado de filtros, y coincidencia entre tablas y CSV.
- **Agrupación combinada y PDF, CRI-39 a CRI-42 y CRI-45/46 de Etapa 2.** Indicadores acepta varios criterios ordenados; JSON, CSV y PDF comparten los agregados del backend. Build aprobado y 100 pruebas de Reportes y listado de Autorizaciones aprobadas. Chrome con API simulada verificó selección múltiple, aplicación y reintento conservando formato y agrupación aplicados. Chrome con PostgreSQL local descargó un PDF de 13 páginas. Se extrajeron y cotejaron 249 filas y el total con el JSON, y se verificaron los encabezados repetidos y la presentación horizontal.

### Implementacion backend para Etapa 2 — verificada 16/11/2026

- `GET /api/configuration` es publico y devuelve paginacion, horarios de desayuno/almuerzo/merienda/cena, hora de corte y mantenimiento. El formulario de Ajustes y el seed guardan esos valores.
- `Pedido` representa un sector y una fecha. `Solicitud` guarda la comida, el menu y la condicion Regular/Excepcion. La alta periodica acepta comidas independientes por persona, exclusiones y valida fechas/corte antes de una unica transaccion.
- `Entrega` agrupa varias solicitudes de distintas comidas y personas. El responsable puede ser personal registrado o un tercero con DNI, nombre y apellido; el menu se obtiene siempre de la autorizacion y la fecha la fija el servidor.
- Se agregaron pruebas focalizadas en `admin/tests/web/test_pedidos_contrato_etapa2.py`, `admin/tests/web/test_entregas_contrato_etapa2.py` y `admin/tests/web/pedidos_fixture.py`. La suite actual pasa: **218 pruebas aprobadas** y 22 avisos preexistentes de `Result.tuples()` en consultas de sectores.

## Informe del estado actual y pendientes — revisión 16/11/2026

### HU-30, HU-31 y HU-32 — Kiosco de entregas y horarios continuos 24h — 17/11/2026

Se implementó la vista principal del kiosco (`portal/src/modules/entrega/views/KioscoView.vue`), el teclado numérico táctil (`portal/src/modules/entrega/components/TecladoNumericoDni.vue`), la lógica de turnos/validaciones/agrupación (`portal/src/modules/entrega/kiosco.ts`) y los métodos de sectores/comidas en `portal/src/modules/entrega/services/entregaService.ts`. En el backend se actualizaron `DEFAULT_HORARIOS_COMIDA` (`06:00–11:00`, `11:00–15:00`, `15:00–19:00`, `19:00–06:00`), `admin/src/core/seed.py` y `validar_configuracion` (`admin/src/core/configuracion/validators.py`) para exigir cobertura continua de 24 horas sin huecos ni solapamientos entre comidas.

El kiosco calcula el turno actual con los horarios de `GET /api/configuration`, permite avanzar manualmente un solo turno por encima del calculado sin opción de retroceder, lista inicialmente al personal con comidas pendientes del turno activo, habilita búsqueda por DNI (con teclado propio `>= 56 × 56 px`, `inputmode="none"` y validación de 7–8 dígitos sin cero inicial que evita consultar si es inválido), por nombre/apellido y por sector (filtrando personas con pendientes y selección múltiple), muestra solo identificación (`Apellido, Nombre`, `DNI`, `Sector`) y las cuatro comidas del día con menú y estado (`Pendiente`, `Entregada`, `No autorizada`) mediante texto, ícono y color, impide seleccionar comidas no autorizadas o de otros turnos, e incluye confirmación de retiro con responsable incluido o tercero contra `POST /api/deliveries` y manejo de `409` por persona/comida.

Verificación ejecutada: `node src/modules/entrega/kiosco.test.mjs` aprobado; `npm run build` (`vue-tsc --build` + Vite) aprobado; suite backend `.venv/bin/pytest -q -p no:cacheprovider` en SQLite con **349 pruebas aprobadas** y 22 avisos preexistentes de `Result.tuples()`. Contrastado en alcance parcial de Etapa 2 con `CRI-01`, `CRI-02`, `CRI-03`, `CRI-04`, `CRI-05`, `CRI-15`, `CRI-16`, `CRI-17`, `CRI-33`, `CRI-34`, `CRI-35`, `CRI-36`, `CRI-37` y `CRI-43` (sin certificación integral del módulo ni de `CRI-38` healthcheck/inactividad). No se ejecutaron pruebas de navegador contra API real/PostgreSQL ni se reevaluó `my_database`.

### HU Reportes — exportación CSV y reintento — 17/11/2026

Se revisó la exportación común ya implementada para las cinco tablas. La API sigue generando CSV de sus agregados, con filtros y agrupación aplicados, sin paginación. Se completó la recuperación en la vista: aviso con foco para que sea visible aun al descargar desde el final de la página, botón Reintentar exportación que conserva tipo de reporte/agrupación del intento fallido y los filtros aplicados, indicador de generación y bloqueo de acciones concurrentes. No se retiran los resultados ni se aplica la selección pendiente al reintentar. Una nueva consulta válida limpia el aviso y el intento anterior. No se cambiaron endpoints, servicios de dominio, seed, esquema ni dependencias.

Verificación de esta HU: build/tipos aprobados; Chrome con API simulada mantiene paridad de cinco tablas y seis agrupaciones e incorpora errores HTTP 500 y de red, sin descargas inválidas, foco del aviso, resultados conservados, reintentos para indicadores y gráficos con URL/archivo iguales al intento fallido aun con filtros pendientes, y botones/filtros bloqueados durante una descarga retenida. Chrome móvil con API local/PostgreSQL verificó error 500 y desconexión inyectados solamente en la petición CSV; al reintentar contra la API real, ambos archivos coinciden con las tablas y el aviso se retira. Se reutiliza la evidencia vigente de 346 pruebas backend y 44 pruebas de Reportes en PostgreSQL de la HU anterior; no se volvió a ejecutar la suite backend porque su código no cambió.

Etapa 2 CRI-42 confirmado para las exportaciones existentes; CRI-39 conserva la evidencia de filtros e indicadores. CRI-14/16: estados de generación/error y recuperación comprobados en este flujo; no es certificación integral de la mensajería ni de todas las pantallas. Documentación actualizada en `admin/docs/api-reportes.md`; el grafo sigue sin extraer SQL por dependencia ausente.

### HU Reportes — indicadores y seis agrupaciones — 17/11/2026

Se agregaron indicadores del período y una tabla seleccionable por día, semana, mes, sector, comida o menú. El nuevo `GET /api/summaries/indicators` usa las mismas validaciones y consulta de dominio de Reportes, exclusivo de Alimentación. Devuelve pedidas, regulares, excepciones, sin condición, autorizadas, entregadas y las diferencias pedidas−autorizadas y autorizadas−entregadas; los conteos y ambas diferencias, globales y por grupo, se calculan en el backend. Su CSV incluye los mismos ocho campos. Los gráficos y CSV existentes mantienen sus tres totales, y la agrupación de indicadores es independiente de la evolución temporal. Selección pendiente, aplicación, borrado y exportación mantienen el contrato de la HU de filtros.

Los almuerzos generados ya pertenecen al sector del pedido Residentes con condición NULL: se agrupan allí sin consumir cupo ni sumarse a regulares/excepciones. Se normaliza su etiqueta a Residentes ante diferencias de capitalización; no se reagrupan personas según cambios posteriores de su ficha. Se conserva el sector original de residentes solicitados por un Jefe desde otro sector. No hubo migración, modificación del seed ni altas de negocio en `my_database` para esta HU.

Verificado: build/tipos aprobados; **346 pruebas** de backend en SQLite, 22 avisos preexistentes. Las **44 pruebas de Reportes** también pasaron en PostgreSQL 16 sobre una base temporal retirada al terminar: desglose y diferencias aditivos, CSV iguales a JSON, permisos/errores, vacío, semanas de lunes a domingo, cambio de año/mes y generación real de almuerzos seguida de un cambio de ficha. Chrome con API simulada verificó ocho indicadores, seis agrupaciones, total del período del backend, CSV de la tabla nueva, cero sin datos y conservación de los cuatro gráficos/exportaciones. Chrome con PostgreSQL real verificó indicadores (46 pedidas, 43 regulares, 3 excepciones, 0 sin condición, 35 autorizadas, 9 entregadas, diferencias 11 y 26), las seis tablas y sus CSV, y tres resoluciones (390/900/1440 px), sin desbordes de página tras ajustar los canvas al viewport. La tabla ancha permite desplazamiento horizontal y encabezados en varias líneas.

Etapa 2 CRI-39: filtros e indicadores confirmados en este alcance; CRI-40: seis agrupaciones y Residentes confirmados, incluso mediante generación real en PostgreSQL; CRI-42: totales y cinco exportaciones de las tablas existentes comprobados, sin sumas en el navegador; CRI-45/46: este endpoint documentado en `admin/docs/api-reportes.md` y probado. No es una evaluación integral de las demás ampliaciones ni del proyecto. La evidencia de falta de indicadores/agrupación por comida de la HU anterior queda superada; sigue fuera de este alcance el agrupamiento específico por condición del enunciado, no solicitado en esta HU. El grafo conserva la limitación de extracción SQL por dependencia ausente.

### HU Reportes — filtros y exportación común — 17/11/2026

Verificación remota previa: `origin/dev` publicado en `c9bd25e` contiene el merge de estadísticas y seed; `feature/manejo_reportes` partió de ese commit, sin cambios pendientes. Se implementaron filtros combinables de fechas, sector, comida, menú, estado del pedido y condición histórica de la solicitud. Regular/Excepción no incluyen valores NULL; Todas sí los incluye, sin reclasificarlos. Las consultas aplican todos los filtros sobre las mismas solicitudes y cuentan únicamente la última decisión de autorización. El escenario 2 de la HU llegó truncado: se tomó como aceptación que un rango inválido informe junto a las fechas, no consulte ni retire resultados anteriores.

`GET /api/summaries/reports` devuelve juntos pedidas/autorizadas/entregadas, con etiquetas por grupo y CSV de los mismos agregados. Es exclusivo de Alimentación; rango cerrado obligatorio para CSV, sin paginación. Los resúmenes anteriores incorporan estado/condición, conservando sus roles y el contrato de exportación histórica de autorizaciones. El portal ahora realiza tres consultas comunes en vez de seis separadas y cada gráfico exporta su tabla. Exportar utiliza los filtros aplicados, aunque haya selección pendiente; Borrar filtros también restablece estado y condición. Documentación en `admin/docs/api-reportes.md` y enlace desde README. Sin migraciones ni dependencias nuevas.

Evidencia: `npm run build` aprobado; suite completa de backend: **331 pruebas**, 22 avisos preexistentes. Incluye 29 casos nuevos de filtros, mismos registros nominados, NULL, última autorización, rangos/valores inválidos, roles, CSV/JSON y fórmulas. Se corrigieron dos expectativas antiguas que trataban configuration como privada y se añadió un test de sus campos públicos, sin cambiar ese endpoint. Chrome con API simulada a 390/900/1440 px verificó las cuatro tablas y gráficos, selección pendiente, aplicación/borrado de seis filtros, exportación de las cuatro tablas y uso de filtros aplicados al exportar; sin desbordes. Chrome con API real/PostgreSQL verificó estado autorizado + excepción: 46/35/9 sin esos filtros frente a 3/1/0 filtrados, cuatro CSV iguales a sus tablas, reset y rango inválido conservando resultados.

Estado de criterios, limitado a esta HU: Etapa 2 CRI-39 **parcial** (los seis filtros ya están implementados y comprobados; quedan indicadores de regulares/excepciones y diferencias para la HU correspondiente); CRI-42 **cumple para las cuatro tablas existentes**, con totales de backend y CSV equivalentes; CRI-41 conserva la evidencia de gráficos y tablas, sin auditoría integral; CRI-45/46 cubren estos endpoints y su documentación, no certifican todas las ampliaciones. Etapa 1 CRI-32/39: autenticación/permisos/reglas de filtros comprobados en este alcance, sin reevaluación integral. Los pendientes históricos de rechazo de estado/condición y ausencia de CSV de estas tablas quedan retirados; no se dan por implementados el agrupamiento/desglose por condición ni indicadores nuevos.

### Navegación de Cupos y Residentes — 17/11/2026

Se reemplazó el enlace «← Autorización» de ambas vistas por un enlace RouterLink presentado con el Button existente: texto visible «Volver», sin flecha, fondo de marca, separación del título y altura mínima de 48 px. Conserva destino `/autorizacion` y nombre accesible «Volver a Autorización». Build/tipos aprobados; Chrome con API real verificó texto, altura y retorno desde ambas pantallas en móvil, con inspección de captura. CRI-04/CRI-13 de Etapa 2: ajuste confirmado en estas dos vistas, sin evaluación integral de accesibilidad ni del resto de la navegación.

### Ajustes de filtros y dona en Reportes — 17/11/2026

Se eliminó el watcher que vaciaba los resultados al editar filtros. La selección queda pendiente hasta pulsar Aplicar filtros, con aviso de cambios sin aplicar y período de la consulta visible. Los gráficos y sus tablas se conservan durante una consulta y si falla; los controles se deshabilitan durante la carga. Borrar filtros restaura desde el primer día del mes hasta la fecha de entrada, todos los sectores/comidas/menús y agrupamiento diario, y vuelve a consultar. La comparación de pedidas/autorizadas/entregadas usa una dona de los tres totales originales de la API y conserva su tabla; se aclara que las etapas se superponen, sin inventar cantidades excluyentes ni porcentajes.

Comprobado: build y tipos, prueba assert de agregados, Chrome con API simulada a 390/900/1440 px (sin desbordes; tipo doughnut, etiquetas y valores de Chart.js coinciden con la tabla; seleccionar no consulta ni desconecta canvas; aplicar consulta y actualiza valores; borrar restaura controles/consulta/valores). Siguen pasando vacío, fechas inválidas y error/reintento. Chrome con API real verificó selección sin borrar resultados, aplicación por sector (46/35/9 generales frente a 3/0/0 filtrados) y restauración con Borrar filtros, sin errores JS. Evidencia reproducible en `portal/tests/reportes-graficos.mjs` para los casos simulados. CRI-39/41/42 de Etapa 2: corrección confirmada en este alcance; siguen pendientes filtros estado/condición, CSV general y evaluación funcional integral. No hubo cambios de backend, datos ni dependencias. El grafo se actualizó con sus limitaciones conocidas de extracción SQL y símbolos.

### Seed adaptado y base local cargada — 17/11/2026

Se corrigió el seed canónico `admin/src/core/seed.py` para conservar por completo los pedidos que ya existían al iniciar la carga (incluidas bajas lógicas), mientras agrupa las cuatro comidas de los casos nuevos en un pedido por sector/fecha. Repetir el seed ya no crea entregas huérfanas ni reasigna retiros. Los rechazos nuevos incluyen motivo y las comidas del pedido autorizado de demostración tienen decisiones explícitas. `schema_main.sql` fue reemplazado por una copia SQL del esquema actual y sus datos ficticios, generada en PostgreSQL aislado: 20 tablas, índices, constraints y secuencias; ejecución transaccional exclusivamente sobre una base vacía. Las fechas del archivo son fijas (17/11/2026 como referencia); `seed-db` genera fechas relativas al ejecutarse. No es una migración ni un script repetible sobre tablas existentes. Cuentas y comandos documentados en `admin/README.md`.

Pruebas ejecutadas: 8 casos de seed/sectores en SQLite (3 avisos preexistentes), incluidos snapshot de todas las tablas tras repetir la carga con una baja y un retiro editado, y rollback ante fallo. En PostgreSQL 16 aislado se ejecutó seed dos veces (327 altas y luego 0), se restauró `schema_main.sql` en otra base vacía y se repitió el seed Python sobre esa copia (0 altas). Se cargó finalmente `my_database` con seed-db y se repitió sin altas: 12 usuarios, 59 personas, 12 sectores, 44 cupos, 14 pedidos, 64 solicitudes, 50 decisiones de autorización y 10 operaciones de entrega. Los pedidos abarcan 01/08–03/12/2026; 5 Confirmados, 8 Autorizados y 1 Rechazado.

Login/me/logout de Alimentación y diez resúmenes agrupados por sector, menú, día, semana y mes respondieron correctamente contra API real; sus totales coinciden con SQL: 64 comidas pedidas, 42 autorizadas y 15 entregadas para todo el conjunto. Chrome contra API real verificó cuatro gráficos y tabla del período actual hasta hoy (46 pedidas, 35 autorizadas, 9 entregadas). Ambas bases de verificación se retiraron después de las pruebas; la base local cargada se conserva.

Etapa 1 CRI-20: precarga de tipos y menú confirmada en este seed; no certifica todos los flujos de personal. CRI-24/27/35–39 de Etapa 1 y CRI-21/27/37/39–43/45 de Etapa 2: datos compatibles y resúmenes reales comprobados en el alcance descrito, sin evaluación funcional integral. Los pendientes de filtros estado/condición, CSV general, residentes sin cupo y otras reglas no se dan por resueltos por tener datos. La sección de base vacía de abajo describe el estado previo a esta carga. No se probó ejecución concurrente del seed ni todas las pantallas.

### Base local regenerada por autorización del usuario — 17/11/2026

Se regeneraron las tablas de `my_database` en `proyecto_ludovica-db-1` a partir de los modelos actuales, sin seed. Antes se guardó un respaldo PostgreSQL custom en `C:\Users\MatiasE\.codex\backups\ludovica\my_database-20261117-025205.dump` (53.265 bytes; catálogo leído con `pg_restore --list`, sin ensayo de restauración). Se reflejó el esquema real para eliminar las tablas en su orden de dependencias y se creó el metadata nuevo en una transacción. Una primera comprobación rechazó una diferencia textual equivalente de TIMESTAMP y revirtió toda la transacción; la ejecución final normalizó ambos tipos con el dialecto PostgreSQL y confirmó correctamente.

Comprobado mediante asserts: 20 tablas, 108 columnas, tipos/nulabilidad, PK, FK, UNIQUE, nombres de índices y su unicidad, y nombres de CHECK coinciden con los modelos. Todas las tablas quedaron vacías. Backend iniciado por proxy local 55451; `GET /api/configuration` responde 200 y devuelve horarios y corte por defecto; el portal en 5173 responde 200. Se confirmó que usuarios, pedidos y configuración tienen cero filas tras la prueba. No hay cuentas de acceso hasta preparar un seed.

La auditoría de esquema viejo de la sección siguiente queda como evidencia anterior a esta regeneración: sus diferencias estructurales y el error 500 de configuration ya no describen la base local vigente. Los datos históricos se conservan únicamente en el respaldo. Esto no certifica las reglas funcionales ni todos los criterios de Etapa 1/Etapa 2; faltan seed, prueba de restauración e integración funcional con datos. `schema_main.sql` contiene DDL sin INSERT/COPY y no se ejecutó; el seed de aplicación existente está en `admin/src/core/seed.py`, pendiente de revisar contra los modelos nuevos.

### Auditoría del esquema local — 17/11/2026

Comparación estructural completa de las 20 tablas de `my_database` en PostgreSQL 16.11 (contenedor `proyecto_ludovica-db-1`, conexión por proxy local 55451) contra `BaseModel.metadata` de la rama actual. Se usaron transacciones `REPEATABLE READ, READ ONLY`, comprobando `transaction_read_only=on`, sin iniciar la fábrica Flask ni ejecutar DDL, seed o reset. Evidencia local en `.tmp/auditoria-esquema-20261117.json`, `.tmp/auditoria-datos-20261117.json` y `.tmp/auditoria-integridad-20261117.json`.

- Existen todas las tablas: 95 columnas reales frente a 108 esperadas; faltan 14 y sobra una respecto al modelo. Nueve horarios faltan en `configuracion`; tres campos del responsable faltan en `entregas`; faltan `pedidos.motivo_rechazo` y `solicitudes.tipo_comida_id`. `pedidos.tipo_comida_id` permanece en la base vieja.
- `pedidos.fecha_pedido` sigue como TIMESTAMP sin zona, frente a DATE en el modelo; `entregas.personal_id` y `solicitudes.estado` siguen NOT NULL, frente a nullable en el código. Faltan unicidad sector/comida en cupos, nombre de menú, pedido activo por sector/fecha y solicitud activa por pedido/persona/comida; falta la FK de comida en solicitudes. Las 20 PK coinciden; las otras columnas comparadas no difieren en tipo/nulabilidad. No se observaron diferencias de server defaults fuera de las secuencias de PK; los defaults de horarios del modelo son de ORM, no defaults SQL ni migraciones.
- Los índices de usuarios tienen otra forma física: `uq_user_email_activo` usa email directo, pero existe otro índice sobre lower(email), por lo que la unicidad insensible a mayúsculas ya está cubierta. CHECK de configuración y programación tienen formulaciones SQL equivalentes. Los restantes 13 esquemas de tablas no presentan diferencias estructurales relevantes en esta comparación.
- Datos: 8 usuarios, 6 personas, 3 pedidos (06/10–07/10/2026), una solicitud, una autorización y una entrega. Sin duplicados de cupos/menús/pedidos por sector y día ni solicitudes duplicadas tras la adaptación prevista. Las 25 FK existentes no tienen huérfanos; 17 secuencias revisadas no colisionan con los IDs presentes. No hay constraints sin validar, triggers de usuario, vistas ni RLS en public.
- La comida de la solicitud existente puede copiarse de su pedido. El responsable de la entrega tiene una ficha existente con DNI/nombre/apellido, aunque esos valores actuales no certifican cómo eran en la fecha de retiro. Los pedidos 2 y 3 no tienen solicitudes: conservar su comida histórica antes de retirar la columna vieja. Las tres fechas guardan hora 12:00, que se perdería al convertir a DATE; el pedido 3 está Rechazado sin motivo histórico recuperable en una columna del esquema viejo. No inventar solicitudes ni motivos para rellenar estos casos.

Evaluación parcial por estructura, no certificación funcional: Etapa 1 CRI-24/25 (unicidad de cupos), CRI-35/37/38/39 (pedidos, rechazo, entregas y resúmenes), y Etapa 2 CRI-21/24/27/30/37/40/43/45 mantienen pendientes de migración o verificación real. La API devuelve 500 en configuration por columnas ausentes. `ensure_created()` solo invoca `create_all`: no adapta tablas existentes. Esta auditoría no aplicó migraciones ni reevaluó todos los requisitos de permisos, validadores o interfaces; los hallazgos anteriores de ausencia de endpoints no deben confundirse con el estado estructural confirmado aquí.

### Reportes — gráficos (16/11/2026)

Al cambiar de rama faltaba Chart.js en el manifiesto: se registró `chart.js@^4.6.1` como dependencia de producción. Se comprobó coincidencia entre manifiesto, lockfile e instalación mediante assert y `npm ls`; el resto de dependencias directas se resuelve sin faltantes. Npm advierte que algunas herramientas existentes requieren Node >=24.15.0 en la rama 24, frente a 24.12.0 instalado; no se actualizaron otras dependencias ni se reevaluó su seguridad.

Alcance: HU de gráficos, no auditoría integral. La vista utiliza agregados sin paginación de `/api/summaries/authorizations` y `/api/summaries/deliveries`, con fecha, sector, comida y menú comunes. Presenta comparación de pedidas/autorizadas/entregadas, distribución por sector y menú, evolución diaria/semanal/mensual y una tabla desplegable por gráfico alimentada por las mismas filas. Tras la corrección del 17/11 conserva los resultados al editar filtros y los actualiza con Aplicar filtros; dispone de borrado de filtros, carga, vacío y error con reintento.

| Criterio Etapa 2 | Estado y evidencia de este alcance | Pendiente |
| --- | --- | --- |
| CRI-39 | Cumple en el alcance de filtros e indicadores: seis filtros y ocho indicadores, con backend, Chrome y PostgreSQL verificados el 17/11. | Sin evaluación integral de otras HU. |
| CRI-40 | Cumple en las seis agrupaciones y Residentes: tabla por día/semana/mes/sector/comida/menú, límites temporales y generación real comprobados en PostgreSQL y Chrome. | Sin evaluación integral del módulo de generación de residentes. |
| CRI-41 | Cumple en los escenarios simulados: Chrome verificó cuatro canvas y los valores de las cuatro tablas, período vacío, filtros, fechas inválidas y error/reintento; revisión visual y ausencia de desbordes a 390/900/1440 px. Prueba assert de unión de agregados por identificador y detección de vacío aprobada. | Falta comprobar integración con API real/PostgreSQL; no se certifica el módulo completo. |
| CRI-42 | Cumple para las cinco tablas existentes: totales y diferencias calculados en backend y CSV coincidentes con pantalla, incluidos indicadores agrupados, comprobados con API real el 17/11. | No se evaluaron futuras tablas o exportaciones ajenas a estas HU. |

Compilación y tipos aprobados con `npm run build`. Pruebas conservadas en `portal/src/modules/reportes/datosGraficos.test.mjs` y `portal/tests/reportes-graficos.mjs` (requiere Playwright externo y servidor local). Se ejecutó `graphify update .`: actualiza código, pero advierte falta de `tree_sitter_sql` y archivos sin símbolos; no verifica semántica de SQL ni documentación.

### Evaluación general

Este informe debe contrastarse con la rúbrica de Etapa 1 (`CRI-01` a `CRI-39`) y la de Etapa 2 (`CRI-01` a `CRI-46`) incorporadas arriba. La revisión anterior no asignó puntajes por criterio; las comprobaciones y limitaciones registradas siguen siendo la evidencia disponible, sin dar por evaluados ítems que todavía no se verificaron.

**El backend completo de la Etapa 1 todavía no está casi terminado.** Hay una base funcional de autenticación, usuarios, sectores, personal y ajustes, pero faltan los servicios y endpoints del circuito principal de comidas. Tener los modelos de pedidos, solicitudes, autorizaciones y entregas no equivale a tener esas funcionalidades implementadas.

La Etapa 1 incluye tanto la administración privada en Flask/Jinja como la API para los roles operativos. Las pantallas Vue pertenecen a la Etapa 2; los endpoints que consumirán esas pantallas ya son parte de la primera entrega. No se asigna un porcentaje de avance porque los módulos pendientes tienen tamaños y complejidades diferentes.

### Implementado y comprobado; no mantener como pendiente

| Área | Estado comprobado |
| --- | --- |
| Persistencia | PostgreSQL accesible; 17 tablas. Los nombres de tablas y columnas coinciden con el metadata actual de SQLAlchemy después del reinicio y seed realizados en la tarea anterior. Esto no verifica por sí solo todas las restricciones ni las reglas del enunciado. |
| Autenticación básica | Login manual, hash con bcrypt, rechazo de usuarios bloqueados al iniciar sesión, logout y consulta del usuario mediante sesión. Flask-Session guarda sesiones en el servidor; cookies HttpOnly/SameSite y expiración de una hora configuradas. |
| Usuarios | Gestión HTML en `/users`, con altas, edición, filtros y bajas; ya migrada antes de los fixes de API del 11/10. La suite comprueba validaciones de alta y que la edición general tampoco desactive administradores. Sigue pendiente completar historial y transacciones de alta/baja. `/api/users` no está registrado. |
| Sectores | Gestión Jinja en `/sectors`, separada de las consultas JSON `/api/sectors`. Asignación de jefes y formularios cubiertos por pruebas web. La API lista activos por defecto y permite detalle de inactivos; Alimentación/Comedor consultan sectores, y el Jefe solo personal de su sector. Sigue pendiente comprobar personal asociado al retirar sectores. |
| Personal | DNI, estado, menú y sector presentes; índice único parcial de DNI. Servicios de alta y edición con validaciones, duplicados y reglas Fijo/Residente. Listado filtrado, ordenado y paginado; el Jefe consulta su sector y residentes. |
| Baja de personal | Permisos de Administrador, Alimentación y Jefe de su propio sector; el Jefe no puede retirar residentes. Con solicitudes o entregas se desactiva y conserva el historial; sin historial se hace baja lógica. Manejo de inexistentes, conflictos y rollback. Corrección cubierta por tests. |
| Ajustes | `/settings` usa sesión administrativa; `/api/configuration` es pública y devuelve paginación, horarios, corte y mantenimiento. Sectores, personal y usuarios leen la paginación configurable. Mantenimiento bloquea la API operativa con 503 y el mensaje guardado, después de validar el token; autenticación/configuración permanecen disponibles. Comprobado mediante el cliente Flask. |
| Catálogos | Tablas y datos iniciales existentes. `GET /api/menu-types` y `GET /api/personnel-types` devuelven los catálogos completos en JSON para los tres roles operativos con Bearer. El CRUD administrativo sigue siendo opcional. |
| API e identidad | Todas las operaciones de la API registrada, salvo login, requieren Bearer; las cookies HTML no autentican la API. Cada endpoint verifica sus roles. Firma, expiración, bloqueo, eliminación y rol vigente se revalidan; `/api/auth/me` incluye sector. Logout persiste la revocación en `tokens_revocados`, probado entre dos instancias con SQLite. Tabla nueva creada al arrancar Flask; no se reinició ni modificó la base de desarrollo en esta tarea. |

### Verificacion HU-26 del portal (16/11/2026)

Se agregaron consulta y alta de cupos en el portal y el catalogo autenticado `/api/meal-types`. Pruebas ejecutadas: 27 casos de cupos y catalogo y 60 de seguridad API en SQLite; compilacion del portal y comprobacion de validacion de cantidad. CRI-24 a CRI-26 de Etapa 1 y CRI-29 de Etapa 2 siguen parciales: falta verificar la interfaz y la integracion real, orden configurable y PostgreSQL. La modificación de cupos se incorporó después, como se detalla en HU-27. No se realizo una evaluacion integral.

### Verificación HU-27 del portal (16/11/2026)

Se agregó edición de cantidad de cupos, conservando sector y comida. Una prueba en Chrome con API simulada comprobó validación de cantidad, rechazo por límite y actualización de un sector inactivo en móvil; 30 pruebas SQLite de cupos y pedidos comprobaron límites, permisos y conservación de la clasificación histórica. El frontend compiló. CRI-25 y CRI-27 de Etapa 1 y CRI-29 de Etapa 2 no se certifican integralmente: faltan integración del portal con API real, verificación visual en otras resoluciones y PostgreSQL. La edición del portal deja de ser pendiente; siguen pendientes el orden configurable y la verificación integral del CRUD.

### Avance parcial HU-29 del portal (16/11/2026)

La vista permite cargar residentes activos, excluir personas y revisar fechas y selección. Se comprobó la validación de fechas y, con Chrome y API simulada, paginación de residentes y exclusiones en móvil. CRI-30 y CRI-45 de Etapa 2 siguen pendientes: no existe `POST /api/resident-lunches`, no se generan ni autorizan almuerzos y falta integrar el modelo de pedidos y condición sin cupo con los reportes, las consultas y la prevención concurrente de duplicados entre sectores. No se comprobó con API real ni PostgreSQL.

Se agregó la validación del contrato `fecha_inicio`, `fecha_fin` y `excluidos`, con ocho pruebas unitarias ejecutadas. Aún no está conectada a una ruta ni a persistencia: no implica que la generación esté disponible. La inspección detectó 89 referencias al tipo de comida del pedido en backend; la migración debe conservar referencias históricas y adaptar sus consumidores antes de habilitar el circuito.

En una corrección posterior, la creación y modificación de pedidos bloquean las fichas de personal en orden y rechazan residentes con la misma comida y fecha en otro sector, informando el conflicto. La prueba SQLite cubre alta y edición; pasaron 162 pruebas de pedidos, comidas autorizadas, seguridad y validación. En PostgreSQL 16 del contenedor, una prueba con base temporal aislada ejecutó dos altas simultáneas de la misma persona/comida en sectores distintos: respuestas 201 y 409, con una sola solicitud persistida. Falta aplicar y verificar la misma coordinación en la futura generación de almuerzos y otros casos concurrentes; el endpoint y la migración continúan pendientes. La base temporal y el proxy usados para la prueba se retiraron sin modificar `my_database`.

Se implementó posteriormente `POST /api/resident-lunches` con confirmación desde el portal, omisiones nominadas y un SQL aditivo para permitir condición nula. La migración y 14 pruebas del endpoint/validación pasaron en PostgreSQL aislado, incluidas dos generaciones simultáneas y generación concurrente con un pedido de otro sector; 291 pruebas relacionadas pasaron en SQLite (dos pruebas PostgreSQL omitidas). Chrome con API simulada verificó confirmación, conflicto y resultado. **Sigue parcial:** la migración aditiva no se aplicó a `my_database`; el modelo general continúa por comida en vez de por sector y fecha; los resúmenes no discriminan condiciones y falta integración del portal con API real. No se verificaron todas las restricciones del sector Residentes ni se certifica CRI-30/CRI-40/CRI-45.

### Avance HU-28: exportaciones de autorización (16/11/2026)

Se agregaron filtros y descargas de detalle y totales autorizados en el portal, CSV sin paginación y un desglose JSON equivalente por sector, comida y menú. Las consultas respetan filtros y roles, y neutralizan fórmulas en celdas de texto. Pasaron 167 pruebas relacionadas en SQLite y 37 en PostgreSQL aislado; Chrome con API simulada verificó ambas descargas y filtros en móvil. La compilación pasó. CRI-31 de Etapa 2 permanece parcial: el listado de autorizaciones sigue en construcción, falta verificar integración con API real y no se completó la exportación general de todos los agrupamientos y resúmenes de la consigna. La prueba PostgreSQL usó una base temporal retirada al terminar, sin alterar `my_database`.

### Revisión de HU 26–29 frente a origin/dev (16/11/2026)

Tras `git fetch origin dev`, HEAD y origin/dev apuntan a `49bfe5e`. Las vistas del portal están en el remoto, pero el catálogo `/api/meal-types`, los endpoints CSV y `/api/resident-lunches` con su migración solo están en cambios locales sin confirmar. En consecuencia, las HU no están integradas de punta a punta en el remoto. En el espacio local se ejecutaron 79 pruebas relacionadas en SQLite (2 pruebas PostgreSQL omitidas) y compiló el portal; no se probó el conjunto contra una API remota real. En `my_database`, `solicitudes.estado` sigue siendo NOT NULL: la migración de residentes no está aplicada. La HU-29 mantiene pendientes la adaptación general de pedidos por fecha y la discriminación de condiciones en resúmenes; la HU-28 no cuenta aún con listado interactivo completo. No se realizó auditoría integral de la rúbrica.

### Verificación HU-20 y HU-21 del portal — listado de autorización (16/11/2026)

Alcance: `GET /api/authorization-dates` (nuevo), campo `solo_lectura` y filtro `condicion` en `GET /api/authorizations`, y el componente `ListadoAutorizaciones.vue` en `/autorizacion`. Rama `feature/autorizacion-listado`. Documentación en `admin/docs/api-authorization-dates.md`. No es una evaluación integral.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-25 E2 | parcial | Vistas diaria y semanal; Anterior/Siguiente saltan solo entre días con pedidos; calendario mensual que marca días con datos y cantidad de pendientes (`/api/authorization-dates`); filtros por sector, comida, menú, condición y estado; pendientes destacados con color, ícono y texto. | El calendario compone las primitivas de `ui/calendar` de shadcn-vue (agregado con `shadcn-vue@2.9.0 add calendar`). Anterior/Siguiente solo ven una ventana de un año alrededor de la fecha (comentario `shortcut:`). |
| CRI-27 E2 | parcial | Pedidos de días anteriores llegan con `solo_lectura` calculado con la fecha del servidor; la interfaz muestra aviso y etiqueta y no ofrece acciones. | El backend todavía no responde 409 al autorizar o rechazar días anteriores; queda para las HU de autorización y rechazo. |
| CRI-28 E1 | cumple para este listado | Paginación configurada con filtros combinados; test con un elemento por página. | — |
| CRI-37 E1 / CRI-45 E2 | parcial | `authorization-dates`: rango obligatorio de hasta 366 días, conteo de pendientes, autorizados y rechazados por fecha, 400/401/403. Listado con `condicion` (todas, regular o excepción), menú y condición evaluados sobre una misma solicitud, y `regulares`/`excepciones` en las cantidades pedidas. El validador base no cambió para no aceptar `condicion` en resúmenes ni entregas. | Detalle, autorización y rechazo desde el portal pendientes. |
| CRI-03/04/05 E2 | parcial | Semántica (`fieldset`/`legend`, `table` con `caption` y `th scope`, `nav`, `aside`, `dl`), etiquetas en todos los filtros, controles de 48 px de alto, fechas dd/mm/aaaa y tabla que pasa a tarjetas debajo de 767 px. | En 320 px las celdas del calendario quedan de ~40 px de ancho para evitar scroll horizontal. Revisión visual hecha solo por el usuario, sin auditoría responsive formal. |

- Pruebas: 41 en `tests/web/test_autorizaciones_listado_api.py`; suite completa con **492 aprobadas** y el fallo preexistente de `test_seed_integral::test_csv_de_demostracion_informa_altas_y_rechazos` (CSV de `admin/demo/` eliminado en `1abdd34`). `node src/modules/autorizacion/periodos.test.mjs`, `vue-tsc` y `vite build` sin errores con el lockfile actualizado de `dev`.
- PostgreSQL 16 (contenedor `docker-compose.yaml`): consultas de solo lectura comprobaron el calendario, los filtros por estado y condición, los conteos, `solo_lectura` y los errores 400/403. No se modificaron datos ni se ejecutaron seed, reset o migraciones.
- Revisión de código: HU-20 aprobada en la segunda ronda (se corrigieron los días solo con rechazados en el calendario y los controles de menos de 48 px); HU-21 aprobada en la primera.
- Adaptación al modelo de la Etapa 2 (`4e088f1`): los tests de las HU-20 y 21, eliminados por `df0c308`, se recrearon con un pedido por sector y fecha (45 pruebas). Se corrigió el listado: la cantidad por comida tomaba solo un menú, los menús se repetían por comida y las autorizadas por comida repetían las pedidas. Ahora el listado muestra todas las comidas del pedido.

### Verificación HU-22 a HU-25 del portal — autorización: detalle, autorizar, rechazar y corregir (16/11/2026)

Alcance: detalle `GET /api/authorizations/{id}`, `PUT /api/authorizations/{id}` (autorización y corrección), `POST /api/authorizations/{id}/reject`, la vista `DetalleAutorizacionView.vue` (`/autorizacion/pedidos/:id`) y "Totales del período" en el listado. Rama `feature/autorizacion-detalle`. Contrato documentado en `admin/docs/api-autorizacion-pedidos.md`. No es una evaluación integral.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-37 E1 / CRI-26 y CRI-28 E2 | cumple en el alcance probado | Detalle por persona y comida con menú histórico, condición y decisión; cantidades pedidas y autorizadas separadas y calculadas desde las solicitudes. Autorización individual y masiva (regulares, pedido completo, por comida y por persona) con resumen de pedidas y a autorizar antes del diálogo de confirmación. Totales del período por sector, fecha, comida y menú desde `/api/summaries/authorizations`. | Los totales no admiten filtros de estado ni de condición (el endpoint de resúmenes no los acepta todavía). |
| CRI-27 E2 | cumple en el alcance probado | Rechazo con motivo obligatorio de 3 a 255 caracteres, validado en cliente y servidor, que se guarda en `pedidos.motivo_rechazo` y se devuelve también en `GET /api/requests/{id}`. Corrección de pedidos autorizados de hoy o futuro sin entregas: solo se registran las decisiones que cambian, con usuario y fecha y hora, y las anteriores quedan como historial. Días anteriores en solo lectura, con 409 en el backend. | — |
| CRI-16 y CRI-17 E2 | cumple en el alcance probado | `fecha_modificacion` es obligatoria en el PUT y opcional en el reject: 409 si el pedido cambió, con aviso y recarga en el portal. Diálogos de confirmación (`alert-dialog` de shadcn) para autorizar, corregir y rechazar, y botones deshabilitados durante el envío. | En SQLite la versión tiene precisión de segundos (comentario `shortcut:`). |
| CRI-45 y CRI-46 E2 | parcial | Ampliaciones implementadas y documentadas: versión, días anteriores, corrección, motivo de rechazo. | El resto de las ampliaciones de la Etapa 2 corresponde a otras HU. |

- Pruebas: 35 en `tests/web/test_autorizaciones_detalle_api.py` (fábrica de pedidos reutilizable), 45 en el listado; suite completa con **298 aprobadas**. `vue-tsc` y `vite build` sin errores.
- PostgreSQL 16 (Docker, recreado con `reset-db` + `seed-db` por pedido del usuario): se comprobaron detalle, autorización con versión nueva, versión vieja con 409, rechazo (400 sin motivo, 200 con motivo, 409 al repetir, el Jefe ve el motivo), corrección (200 y 409 con entregas). Concurrencia: con las solicitudes bloqueadas por otra conexión, la corrección esperó 2,1 s; la corrección y `POST /api/deliveries` se serializan sobre las mismas filas.
- **Base de datos:** se agregó la columna `pedidos.motivo_rechazo` (VARCHAR(255) NULL), también en `schema_main.sql`. Sin migración: las bases existentes deben recrearse con `reset-db` + `seed-db`; si no, fallan las consultas de pedidos.
- Componentes de shadcn agregados con `shadcn-vue@2.9.0 add` (calendar, alert-dialog, checkbox, textarea). El CLI se ejecuta desde fuera de `portal/` con `--cwd`, porque el override de `zod` 4.6.7 lo rompe dentro, y se revierten los cambios que hace en `package.json`, `base.css` y `button/*`. `@internationalized/date` (del calendario) sigue sin declararse en `portal/package.json`.
- Revisión de código: HU-22, HU-23 y HU-25 aprobadas en la segunda ronda (menú histórico por comida y etiqueta accesible; documentación del PUT; bloqueo de solicitudes contra la carrera con entregas). HU-24 aprobada en la primera.

### Pendientes obligatorios, por prioridad

#### P1 — cerrar reglas e integración de los módulos existentes

- [ ] **Permisos por acción (CRI-13):** agregar `Permiso.codigo`, la asociación rol–permiso y su verificación por `modulo_accion`. Los endpoints disponibles ya verifican roles vigentes mediante Bearer; falta revalidar el usuario vigente de las sesiones HTML para bloqueo, eliminación y cambios de rol, además del modelo de permisos por acción.
- [ ] **Entradas y errores (CRI-04, CRI-32):** ampliar la revisión a las reglas y transacciones todavía pendientes. Login ya valida objetos y tipos en `core/auth/validators.py`; la API registrada devuelve JSON también en errores HTTP y autentica antes de reglas de negocio. No extrapolar las pruebas a endpoints aún no implementados.
- [ ] **Alta de usuarios (CRI-09):** incluir el `flush()` y la asociación de sector dentro del manejo de `IntegrityError` de `crear_usuario`, con rollback ante conflictos previos al commit. Validadores, normalización, duplicados, rol y sector ya existen y fueron comprobados por la suite HTML.
- [ ] **Baja de usuarios (CRI-09, CRI-12):** consultar todo el historial y desactivar cuando haya pedidos, autorizaciones, entregas u operaciones. La baja actual solo contempla pedidos pendientes del Jefe y luego hace baja lógica. Rechazar usuarios ya eliminados y corregir resultados fallidos de baja. La protección de administradores en la edición ya está comprobada; no mantenerla como pendiente.
- [ ] **Retiro de sectores:** incluir `Personal.sector_id` en `core/sectores/queries.py:tiene_asociaciones`. Hoy solo consulta jefes y pedidos y puede dar de baja lógica un sector con personal asociado. La docstring que afirma que Personal no tiene sector también está desactualizada.
- [ ] **API de personal (CRI-34):** completar la comprobación integral de ediciones, integridad e históricos en PostgreSQL. Bearer, alta de Jefe/Alimentación, sector forzado, prohibición de residentes para Jefe, consulta individual, personal por sector y filtros inválidos están cubiertos por tests. El parámetro `fecha` se valida, pero la consulta por sector usa la ficha actual: falta definir/comprobar asignaciones temporales para consultar otras fechas sin simular historial inexistente.

La importación CSV administrativa se conserva en `GET /staff` y `POST /staff/import`, con validación por fila e informe, cubierta por pruebas. `/api/personnel/import` se retiró de la API operativa; no requiere tokens de Administrador. La paginación configurable y el modo mantenimiento ya se aplican a los listados y endpoints disponibles.

#### P2 — implementar el circuito de comidas y su API de Etapa 1

- [ ] **Cupos (CRI-24 a CRI-27):** el modelo `Cupo` está registrado y `seed_database` crea idempotentemente cantidad 25 para cada sector activo no eliminado y cada `TipoComida` existente. La API ya tiene creación, detalle, listado y modificación para Servicio de Alimentación; la cantidad positiva, la unicidad sector/comida, la edición de un cupo de sector inactivo y el límite por unión de autorizaciones/entregas del día de modificación están comprobados en SQLite. Siguen pendientes el orden configurable, la comprobación integral en PostgreSQL y el resto de reglas del CRUD.
- [ ] **Regular/Excepción (CRI-27, CRI-36):** clasificación del alta y recálculo del PUT probados en SQLite y PostgreSQL aislado. La edición excluye al propio pedido al contar ocupación y conserva las clasificaciones de otros pedidos. Concurrencia PostgreSQL comprobada para reemplazos simultáneos y duplicados entre pedidos: un solo Regular por cupo y sin inclusiones duplicadas. Modificar cupo conserva clasificaciones anteriores hasta editar el pedido. Falta verificar integralmente las restricciones y el resto del circuito.
- [ ] **Modelo de solicitudes:** el modelo actual agrupa `Pedido` por sector/fecha y guarda comida, menú, condición y entrega en `Solicitud`. La base se recrea con `reset-db` + `seed_database`; falta actualizar la suite histórica que construye el modelo anterior.
- [ ] **Pedidos (CRI-35):** la implementación actual acepta comidas independientes por persona, periodicidad, exclusiones, validación de corte, alta atómica y un pedido por sector/fecha. La suite SQLite actual pasa; falta certificar PostgreSQL/concurrencia.
- [ ] **Autorizaciones (CRI-37):** están implementados el listado paginado y filtrable en `GET /api/authorizations`, el detalle en `GET /api/authorizations/<request_id>`, la autorización nominada en `PUT /api/authorizations/<request_id>` y el rechazo total en `POST /api/authorizations/<request_id>/reject`. El listado expone solo fechas/semanas con pedidos que cumplen los filtros y deriva cantidades de las solicitudes nominadas. El PUT exige una decisión por solicitud activa y conserva los datos originales. Siguen pendientes unicidad por solicitud y verificación integral/concurrente en PostgreSQL; `Autorizacion.solicitud_id` no es único y fecha/operador permiten NULL. El modelo tampoco tiene un campo para persistir el motivo opcional de rechazo.
- [ ] **Entregas (CRI-38, CRI-39):** implementadas la consulta de comidas autorizadas, el retiro multi-comida por persona, responsables registrados o terceros, el resumen, listado y detalle. El servidor toma fecha y menú, bloquea solicitudes y evita registros parciales. La suite SQLite actual pasa; falta verificar PostgreSQL.
- [ ] **Resúmenes (CRI-39):** implementados `GET /api/summaries/requests`, `/api/summaries/authorizations`, `/api/summaries/deliveries` y `GET /api/deliveries/summary`. Tests SQLite verifican totales, diferencias, filtros, agrupamientos e históricos. Sigue pendiente verificación integral en PostgreSQL.
- [ ] **API pendiente:** las familias principales de pedidos, autorizaciones, cupos, comidas autorizadas, entregas y resúmenes ya están registradas. Lo pendiente es la verificación integral, PostgreSQL y los contratos que todavía no cubre la Etapa 2 del portal.

| Familia | Faltante actual |
| --- | --- |
| Pedidos | POST, GET, PUT y DELETE implementados; suite SQLite actual aprobada; falta certificar PostgreSQL y concurrencia. |
| Autorizaciones | `/api/authorizations`: listado paginado, detalle, autorización nominada y rechazo total implementados; faltan pruebas de integración y restricciones de unicidad en base de datos. |
| Cupos | `GET|POST|PUT /api/quotas`: consultas, creación y modificación implementadas; faltan orden configurable y verificación integral en PostgreSQL. |
| Comidas autorizadas | `GET /api/authorized-meals` y `GET /api/authorized-meals/{person_id}` implementados y probados (SQLite y PostgreSQL con seed); ver verificación del 15/10. |
| Entregas | `POST /api/deliveries` multi-comida, resumen, listado y detalle implementados; suite SQLite actual aprobada; falta verificar PostgreSQL. |
| Resúmenes | Rutas `/api/summaries/{requests,authorizations,deliveries}` y `/api/deliveries/summary` implementadas y probadas; falta PostgreSQL. |

### Verificación del 16/10/2026 — administración HTML de Personal

Alcance: integración de las funcionalidades existentes de Personal en la app
administrativa Flask/Jinja. Se agregó el listado `/staff` con filtros por DNI,
nombre/apellido, estado, tipo de personal y sector; orden por apellido/nombre,
DNI o fecha; paginación configurable; alta, edición y retiro; y enlaces a la
importación existente. No se agregó filtro por tipo de menú ni se modificó
`core/personal/services.py` para incorporarlo.

La importación conserva el resumen de procesadas, importadas y rechazadas, y
ahora rotula el detalle como **Personas no importadas**, explicando que cada
fila fue rechazada y mostrando el motivo de no importación.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-03 | parcial | Formularios HTML de alta/edición usan `required`, límites, patrón de DNI y selector de sector dependiente del tipo. | La validación completa sigue estando en servidor; no se realizó auditoría visual responsive integral. |
| CRI-04 | parcial | El controller reutiliza `validar_personal` mediante los servicios existentes y `validar_filtros_personal` para el listado. | No se certificaron todas las transacciones del módulo en PostgreSQL. |
| CRI-05, CRI-07, CRI-08 | parcial | Las nuevas vistas extienden `layout.html`, usan navegación activa, mensajes Flask y tablas HTML semánticas. | Falta revisión visual responsive completa del panel. |
| CRI-19 | parcial | CRUD HTML conectado a `crear_personal`, `modificar_personal` y `soft_delete_personal`; DNI único y reglas Fijo/Residente permanecen en el dominio. | No se asigna cumplimiento completo sin comprobación integral de reglas e históricos en PostgreSQL. |
| CRI-20 | cumple en el alcance comprobado | El formulario selecciona tipo de personal y tipo de menú desde los catálogos existentes y muestra el menú asociado en el listado. | No se auditaron nuevamente migraciones ni seed. |
| CRI-21 | cumple en el alcance comprobado | Filtros combinables, orden y paginación usan los servicios existentes; la paginación respeta configuración. | Verificación realizada con SQLite y pruebas web focalizadas. |
| CRI-22 | cumple en el alcance comprobado | La pantalla conserva el resumen CSV y diferencia claramente filas importadas de personas no importadas con sus motivos. 5 pruebas web focalizadas pasan. | No se comprobó el flujo contra PostgreSQL. |
| CRI-23 | parcial | El botón de retiro reutiliza la baja lógica existente y conserva el historial según corresponda. | Falta comprobación integral de nuevos pedidos e históricos en PostgreSQL. |

### Verificación HU-08 a HU-11 — personal del Jefe de Servicio en el portal (16/11/2026)

Se implementó en Pedidos la consulta paginada del personal activo que la API habilita para el Jefe (Personal Fijo de su sector y Residentes), con tipo de menú, alta y edición inline y retiro con confirmación. Solo se muestran acciones de gestión para Personal Fijo. El backend fuerza el sector al crear y valida el alcance al editar o retirar. La ficha valida DNI, nombre, apellido y menú en cliente y muestra errores/conflictos de la API.

Comprobación: `npm run build` en `portal/` pasó (type-check y bundle de producción); `git diff --check` no reportó errores. No se ejecutaron pruebas automatizadas ni se verificó el flujo en navegador o contra una API real.

Alcance de rúbrica: Etapa 2 CRI-18 queda parcial porque se implementó únicamente la gestión de personal de estas historias, no el flujo completo de carga de pedidos; no se evaluaron otras HU. Etapa 1 CRI-19, CRI-21 y CRI-23 conservan sus estados y límites registrados para la administración/API; esta vista no agrega búsqueda y no certifica reglas históricas. CRI-34 conserva pendiente la verificación integral en PostgreSQL indicada arriba.

Corrección posterior de HU-08: se quitó el filtro de tipo Personal Fijo del listado, que excluía Residentes activos aunque la API los incluye en el alcance del Jefe. `npm run build` pasó después de la corrección; sigue pendiente la comprobación interactiva con datos reales.

### Ajuste visual de personal y tema global del portal (16/11/2026)

Pedidos permite filtrar el listado activo por todos, Personal Fijo o Residente; ambas categorías tienen etiqueta visible y solo el Personal Fijo ofrece edición/retiro. Se pulieron las filas y el filtro para distinguir mejor cada registro. El tema persistente usa la clave compartida `ludovica-tema`, respeta el modo del sistema y sincroniza `data-theme` con `.dark` para los tokens shadcn. El toggle está disponible en layout autenticado, kiosco, login, mantenimiento y página no encontrada.

Comprobación: `npm run build` pasó (type-check y bundle) y `git diff --check` no reportó errores. CRI-03, CRI-04, CRI-13 y CRI-18 de Etapa 2 siguen parciales: no se hizo revisión visual interactiva ni se completaron los demás requisitos de esos criterios.

Corrección de alineamiento: las filas de personal usan tres columnas de igual ancho; identidad queda a la izquierda, menú centrado y acciones a la derecha. La confirmación de retiro permanece dentro de su columna. `npm run build` y `git diff --check` pasaron. No se comprobó visualmente en navegador.

### Corrección del login con correo del portal (16/11/2026)

El formulario ahora llama al store de autenticación, que usa `POST /api/auth/login` y `GET /api/auth/me`; conserva rutas internas de retorno o usa la ruta inicial del rol. La vista presenta errores 400/401 y usa mensajes globales para 403 y fallos de red/servidor. Si falla `/me` después de recibir el token, se limpia la sesión local. Se quitó el acceso Google deshabilitado; no se implementó autenticación Google. La solicitud de navegador a `/auth/login` en `localhost:5173` permitió identificar que faltaba `portal/.env`; se creó el archivo ignorado por Git con `VITE_API_URL=http://localhost:5000/api`.

Comprobación: `npm run build` en `portal/` pasó (type-check y bundle). Una consulta a `localhost:5000/api/auth/login` recibió respuesta JSON 401 y cabecera CORS para `localhost:5173`, confirmando que Flask responde en ese origen; no se probó el POST con credenciales ni el flujo en navegador. Hay que reiniciar Vite para que cargue el `.env`. Etapa 2 CRI-08 y CRI-10 siguen parciales hasta probar la sesión e incluyen Google en el alcance completo de la rúbrica; CRI-11/12 y Etapa 1 CRI-31/32 no se reevaluaron integralmente.

Pruebas: `poetry run pytest -q -p no:cacheprovider tests/web/test_personal_import_web.py`:
**5 aprobadas**. Comprobación relacionada: importación, bajas y seguridad API:
**75 aprobadas**, con un aviso preexistente de `Result.tuples()`.

### Verificación del 26/10/2026 - nombres en la importación CSV

Alcance: cambio del formato del CSV administrativo para resolver `tipo_personal`,
`tipo_menu` y `sector` por nombre, sin modificar los contratos de la API ni las
pantallas de demostración. Se mantiene la regla de ignorar el sector de los
Residentes y se rechaza la cabecera anterior basada en IDs.

- Los nombres se normalizan quitando espacios exteriores, agrupando espacios
  internos e ignorando mayúsculas/minúsculas antes de resolver los catálogos.
- Los sectores inexistentes o inactivos siguen pasando por las validaciones del
  servicio existente; no se agregaron migraciones ni cambios de esquema.
- `tests/core/test_personal_import.py` y `tests/web/test_personal_import_web.py`:
  **10 pruebas aprobadas**.
- La comprobación estática de los archivos modificados no reportó errores y
  `git diff --check` no encontró errores de espacios.

Límite: no se ejecutó la suite completa ni una comprobación contra PostgreSQL.

### Verificación del 16/10/2026 — seed SQL completo para pgAdmin

Alcance: alternativa de carga manual desde Query Tool, solicitada por el usuario
sin acceso a la consola del servidor. Mismos escenarios y criterios de datos
CRI-09 a CRI-12, CRI-15 a CRI-30 y CRI-31 a CRI-39 del seed integral; no se realizó
una auditoría completa de los 39 criterios ni se asignan puntajes.

- `admin/demo/seed_integral_pgadmin.sql` es un archivo PostgreSQL completo,
  independiente de Python y de extensiones. Incluye hashes bcrypt compatibles
  con el login actual y las mismas cuentas/escenarios que el seed Python.
- Requiere el esquema ORM actual en `public`. Solo crea tablas temporales de
  trabajo, retiradas al confirmar; no crea/migra las tablas de negocio. No hay
  `TRUNCATE`, bajas ni modificación de registros preexistentes. La vinculación
  de entregas afecta exclusivamente solicitudes del pedido recién creado.
- Transacción única con bloqueo de escrituras en las tablas involucradas y
  timeout de cinco segundos para obtenerlo. Conflictos y errores revierten
  todas las altas; no se fuerza la reasignación de un DNI/email existente.
- Repetición sin duplicados, IDs asignados desde 500 y conservación de ediciones,
  bajas, cupos, configuración, asociaciones de Jefes y contraseñas comprobadas.
  Omite circuitos existentes o incompatibles y muestra el recuento de pedidos
  agregados/omitidos. No modifica datos incompletos dejados por versiones anteriores.
- Ejecución real del archivo completo en PostgreSQL **18 local temporal**:
  12 usuarios, 12 sectores, 59 personas, 44 cupos, 17 pedidos y 64 solicitudes.
  Totales de hoy 40/30/6 y diferencias 10/24. Nominaciones, historial de menús,
  decisiones y relaciones de retiros comprobados con las pruebas del seed integral.
- Recorridos HTTP con las cuentas SQL verifican login real, bloqueo, 401/403,
  paginación, resúmenes, modificación, autorización y registro de entrega con
  409 al repetir. Interoperabilidad comprobada en ambos sentidos: SQL después
  del seed Python y Python después del SQL no agregan ni modifican registros.
- Fechas relativas comprobadas con primero de año y marzo después de febrero
  bisiesto. El script utiliza `CURRENT_DATE` de PostgreSQL e imprime fecha y zona
  horaria para comparar con la aplicación antes de consultar los resúmenes.
- Las diez pruebas de `admin/tests/core/test_seed_sql_pgadmin.py` requieren
  `LUDOVICA_SEED_SQL_TEST_URL`, limitado a un servidor de prueba local en puerto
  55439 y usuario `seed_sql`. Cada caso crea y elimina una base propia
  `codex_seed_sql_<uuid>`; sin esa variable se omiten expresamente.
- Verificación: las diez pruebas SQL pasaron en PostgreSQL. Suite completa con
  esa variable: **441 aprobadas y un error de preparación** por permisos en
  `C:\Temporal\pytest-of-MatiasE`; la única prueba afectada
  (`test_logout_sigue_revocado_en_otra_instancia`) se repitió con los permisos
  correspondientes y pasó (**1 aprobada**). Quedan comprobados los **442 casos**,
  con 22 avisos preexistentes de `Result.tuples()`. No se modificó código por ese
  error del directorio temporal. `git diff --check` sin errores de espacios.
- README y guía de demostración actualizados con el archivo, ejecución completa
  en pgAdmin, resultados esperados y recuperación mediante `ROLLBACK` ante error.
- El clúster de pruebas local se detuvo y su directorio temporal se retiró al
  terminar; no se dejó un servicio PostgreSQL nuevo funcionando.

Límites: no se ejecutó SQL sobre la base de desarrollo ni sobre la cátedra, ni se
modificaron modelos, servicios, configuración de producción o datos del servidor.
Las cifras exactas se refieren a una base nueva; los registros previos se conservan.
Las contraseñas incluidas son públicas y están destinadas a la evaluación.

### Verificación del 16/10/2026 — seed integral para demostración

Alcance: generación de datos ficticios, conservación de registros previos y
recorridos con las cuentas generadas. Se contrastaron los datos con los criterios
CRI-09 a CRI-12, CRI-15 a CRI-30 y CRI-31 a CRI-39 y los catálogos de la consigna.
No es una evaluación integral ni una declaración de cumplimiento de esos criterios.

- En SQLite inicialmente vacío: 12 usuarios de los cuatro roles, uno bloqueado;
  12 sectores (11 activos); 59 personas; Residentes sin sector; cuatro comidas,
  tres menús y 44 cupos de 25. Datos suficientes para comprobar paginación.
- 17 pedidos y 64 solicitudes, sin pedidos vacíos ni nominaciones duplicadas
  para persona/fecha/comida. Programaciones diarias, semanales y mensuales con
  fechas relativas, incluyendo cambio de año y febrero bisiesto.
- Ejemplos confirmados editables, autorización parcial, rechazo total, tres
  excepciones por cupo en el almuerzo de hoy, entregas individuales/grupales del
  mismo pedido, operador y responsable. Toda solicitud entregada tiene decisión
  positiva y toda decisión referencia usuario y fecha. Histórico de persona
  inactiva conserva General aunque su ficha actual indica Celíaco.
- Recorridos HTTP con login real: panel administrativo y listado; rechazo del
  usuario bloqueado; Bearer requerido aun con sesión HTML; paginación de pedidos;
  403 por sector ajeno; PUT nominativo, autorización parcial y 409 al intentar
  editar después; entrega pendiente con 201 y repetición con 409.
- Resúmenes del día inicial comprobados por HTTP: 40 pedidas, 30 autorizadas y
  6 entregadas; diferencias 10 y 24. El Jefe de Quirófano ve 35 pedidas.
  `/api/deliveries/summary` responde 200 con las credenciales de Comedor.
- Repetir el seed el mismo día devuelve cero altas y conserva todas las tablas,
  incluso después de ediciones, bajas, decisiones y entregas reales del recorrido.
  Conserva cupos, contraseñas, bloqueos, configuración y asociaciones previas de
  Jefes; localiza emails sin distinguir mayúsculas. Un fallo simulado de commit
  revierte todas las altas y conserva los registros anteriores.
- La importación CSV administrativa en `/staff/import` acepta la cabecera
  `dni,nombre,apellido,estado,tipo_personal,tipo_menu,sector` y resuelve los
  nombres de los catálogos internamente. Ignora mayúsculas/minúsculas y espacios
  redundantes; el formato anterior basado en IDs se rechaza. Para Residentes el
  sector informado se ignora y se persiste como NULL.
- Guía por rol, casos y criterios en `admin/demo/GUIA_DEMOSTRACION.md`, vinculada
  desde `admin/README.md`. Se conserva el comando público `seed-db`.
- Pruebas: `poetry run pytest -q -p no:cacheprovider --tb=short`: **432 aprobadas**,
  incluidas **9 nuevas**; 22 avisos preexistentes de `Result.tuples()`. También
  pasaron los tests previos de cupos y sector inactivo. `git diff --check` sin
  errores de espacios.

Límites: solo se cargaron bases SQLite aisladas de pruebas. No había contenedor
PostgreSQL activo; no se verificó esta carga en PostgreSQL ni en la cátedra.
No se ejecutaron seed/reset o migraciones sobre datos de desarrollo/producción.
La carga no modifica circuitos preexistentes, aunque fueran incompletos en un seed
anterior. No agrega permisos efectivos ni eventos de auditoría ficticios: CRI-13
y los pendientes de CRI-06 siguen requiriendo implementación/comprobación propia.
Las contraseñas públicas se destinan exclusivamente al entorno de evaluación.

### Verificación del 16/10/2026 — migración y concurrencia de pedidos en PostgreSQL

Actualización de la verificación inicial del PUT: PostgreSQL está disponible.
Alcance CRI-04, CRI-27, CRI-32, CRI-35 y CRI-36; no es una auditoría integral.

- Respaldo previo completo: `C:/Temporal/ludovica_esquema_fd542346e93d4d4bbbb2b708c4db4278/antes_migracion_pedidos.dump` (52 560 bytes).
- Migración `admin/migrations/20261016_actualizar_pedidos.sql` aplicada en transacción y repetida para comprobar idempotencia: agrega `pedidos.programacion_id` y su FK, `solicitudes.estado` obligatorio, `solicitudes.fecha_eliminacion`, `tipos_menu.activo` y permite NULL en `solicitudes.entrega_id`. El usuario confirmó la única solicitud histórica como Regular (`false`); los menús existentes quedan activos. Los catálogos `Pendiente`/`Aprobado` pasan a `Confirmado`/`Autorizado`, conservando IDs.
- Comparación de todas las tablas antes/después: se conservan conjuntos de registros, IDs y valores anteriores, salvo los nombres de estados explícitamente alineados. Se mantienen 3 pedidos, 1 solicitud, 1 autorización y 1 entrega. Las tablas/columnas de los 20 modelos registrados están presentes; esto no certifica todas las restricciones ni los tipos de cada campo.
- Lectura ORM de los tres pedidos reales comprobada sin escrituras ni errores por columnas ausentes. No se ejecutó seed/reset ni se borraron registros.
- PostgreSQL aislado: `tests/web/test_pedidos_api.py`, **59 pruebas aprobadas**. Se ejecutaron con `search_path` exclusivo de un esquema temporal, creado y eliminado para esta comprobación, sin usar tablas de desarrollo.
- Concurrencia real observada mediante `pg_stat_activity` (esperas de bloqueo): dos PUT del mismo pedido devuelven **[200, 200]**, con un reemplazo final completo, dos solicitudes y clasificación **[Regular, Excepción]**, sin mezclas; autorización mientras un PUT espera el pedido devuelve **[200, 409]** y conserva el historial; dos PUT de pedidos distintos intentando incluir la misma persona/comida/fecha devuelven **[200, 409]**, con una sola inclusión nueva y sin exceso de Regulares.
- Esquemas temporales eliminados y ausencia de `codex_put_*` verificada. Se reutiliza la suite SQLite reciente de **410 aprobadas**: son 59 pruebas repetidas en otro motor, no 59 casos nuevos.
- Pendiente: comprobación integral del resto del CRUD y restricciones del circuito. Esta evidencia reemplaza la limitación de Docker/PostgreSQL no disponible del apartado inicial siguiente.

### Verificación del 16/10/2026 — reemplazo completo de personas de un pedido

Alcance: `PUT /api/requests/{request_id}`, validación compartida de personas,
exclusión del propio pedido al calcular cupo/duplicados y bloqueo compartido
con DELETE. El usuario aclaró que el PUT reemplaza la lista completa de
personas. Se adoptó `{"personas": [id, ...]}`, no vacía, conservando fecha,
comida, sector y programación. No es una evaluación integral.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-04 | cumple en el alcance probado | Validador separado reutiliza la validación de personas del POST. Rechaza cuerpo inválido, lista ausente/vacía, repetidos, booleanos, IDs inválidos o excesivamente largos y campos de solo lectura, con 400 JSON. Validación de personas activas, Fijo del sector y Residentes reutilizada del alta. | El manejo de IDs largos se corrigió en el módulo pedidos; no se extrapola al validador de autorizaciones/resúmenes observado anteriormente. |
| CRI-32 | cumple para este endpoint en SQLite | Jefe con Bearer; demás roles 403 antes de cuerpo/recurso; nuevo PUT incluido en recorrido automático de 401. Pedido ajeno/sector inactivo/sin asociación 403, inexistente/eliminado/ID fuera del rango de BD 404, estado incompatible/historial/duplicado 409. | No se verificó despliegue PostgreSQL. |
| CRI-35 | parcial | PUT mantiene identidad y fecha/comida del pedido, cambia solamente sus personas, conserva solicitudes/menús que permanecen, retira lógicamente las omitidas y crea las nuevas. Repetición del mismo PUT conserva IDs. Devuelve detalle completo con cantidades por comida/menú y campo separado de autorizadas. Tests de rollback ante errores de commit e integridad. Otro pedido de la programación no cambia. | Solo se editan Confirmados sin autorizaciones ni entregas; pedidos revisados se consultan mediante GET. Falta comprobación integral del CRUD y PostgreSQL. |
| CRI-36, CRI-27 | parcial | Recálculo según cupo actual y orden de la lista recibida, excluyendo las solicitudes del propio pedido. Tests verifican que no se cuenta a sí mismo y que respeta otras solicitudes Regulares sin cambiarlas. Se mantienen pruebas previas de que editar cupo no recalcula históricos. | Bloqueo de cupo y pedido implementado; concurrencia pendiente de ejecución en PostgreSQL. |
| CRI-06 | parcial | Errores de integridad y persistencia del PUT registrados con logging y rollback. | No se registra el evento exitoso en Operacion, como en los módulos existentes. |

- Pruebas focalizadas: `poetry run pytest tests/web/test_pedidos_api.py tests/web/test_api_seguridad.py -q -p no:cacheprovider --tb=short`: **119 aprobadas**, un aviso preexistente.
- Suite completa: `poetry run pytest -q -p no:cacheprovider --tb=short`: **410 aprobadas**, 22 avisos preexistentes de `Result.tuples()`.
- Inspección de bloqueos: PUT toma el pedido con `FOR UPDATE` y refresca la fila, coordinándose con autorización/rechazo; DELETE usa el mismo bloqueo. Cupos se bloquean con el helper del POST. Docker no está activo, por lo que no se ejecutó una comprobación concurrente real en PostgreSQL.
- No se modificaron modelos, dependencias ni datos de desarrollo; no se ejecutaron migraciones, seed/reset ni cambios en otras fechas de una programación.

### Verificación del 15/10/2026 — consulta de comidas autorizadas

Alcance: `GET /api/authorized-meals` y `GET /api/authorized-meals/{person_id}`
(módulo nuevo `core/comidas_autorizadas/` y `web/api/comidas_autorizadas.py`).
No incluye el registro de entregas.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-38 | parcial | Consulta por fecha, DNI parcial, nombre/apellido parcial, sector y comida; solo pedidos `Autorizado` con última decisión positiva por solicitud; informa menú de la solicitud, `entregada`, `fecha_entrega` y totales autorizadas/entregadas/pendientes. Por persona: fecha opcional (hoy por defecto), 404 inexistente o eliminada, inactiva visible. 34 tests en `test_comidas_autorizadas_api.py`. | Falta registro de entregas (`/api/deliveries`) y su no duplicación (409). |
| CRI-04 | cumple en el alcance probado | Validador separado reutiliza `validar_filtros_autorizacion`; 400 sin filtros de búsqueda, con solo `page`, filtros desconocidos o valores inválidos. | Búsqueda de nombre sensible a acentos, igual que personal. |
| CRI-28 | cumple para este listado | Usa `obtener_elementos_por_pagina`; test con página de un elemento y totales sobre todo el filtro. | — |
| CRI-32 | cumple para estos endpoints | Comedor y Alimentación; Jefe y Administrador 403; 401 antes de validar; incluido en el recorrido de `test_api_seguridad.py`. | — |

- Suite completa: **326 aprobadas**, 22 avisos preexistentes de `Result.tuples()`. Prueba manual en PostgreSQL tras `reset-db` + `seed-db`: 400 sin filtros, 200 por fecha/DNI/persona, 404 persona inexistente.
- Revisión de código: una ronda, aprobada. Sugerencias no aplicadas por coherencia con personal: `ilike` sin escapar `%`/`_` y página fuera de rango devuelve lista vacía.

### Verificación del 15/10/2026 — registro de entregas

Alcance: `POST /api/deliveries` (módulo nuevo `core/entregas/`,
`web/api/entregas.py` y `bloquear_solicitudes_autorizadas` en
`core/comidas_autorizadas/queries.py`). No incluye listado, detalle ni
`/api/deliveries/summary`.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-38 | parcial | Retiro individual o grupal de la comida de hoy con responsable (persona activa, puede no tener comida propia); menú por persona validado contra la solicitud; 400 sin autorización vigente o menú distinto, 409 si ya retiró (400 prioriza con errores mixtos); sin registros parciales; fecha/hora/operador del servidor y 400 si el cliente los envía; persona pedida en dos sectores retira una vez y se marcan todas sus solicitudes. Solo asigna `Solicitud.entrega_id`. 31 tests en `test_entregas_api.py`. | Faltan `GET /api/deliveries`, `/{id}` y `/api/deliveries/summary`. |
| CRI-32 | cumple para este endpoint | Solo Sector Comedor; demás roles 403; 401 antes de validar el cuerpo; incluido en `test_api_seguridad.py`. | — |
| CRI-04 | cumple en el alcance probado | Validador separado del cuerpo JSON: IDs, lista no vacía, personas repetidas, campos desconocidos o del servidor. | Sin tope de personas por retiro. |
| CRI-06 | parcial | Errores de persistencia con `logging.exception` y rollback, como autorizaciones. | No se registra en `Operacion`, igual que el resto de módulos. |

- Concurrencia en PostgreSQL: `with_for_update(of=Solicitud)`; prueba manual con dos hilos retirando lo mismo: **[201, 409]**. También 409, 400 y 201 con responsable externo. La base se restauró con `reset-db` + `seed-db`.
- Suite completa: **357 aprobadas**, 22 avisos preexistentes. Revisión de código: una ronda, aprobada; se aplicó informar el menú que coincide con el entregado y líneas ≤ 79. Persona inactiva con comida autorizada hoy puede retirarla (la autorización ya existe).

### Verificación del 14/10/2026 — resúmenes de pedidos y autorizaciones, agrupamientos

Alcance: HU de `GET /api/summaries/requests` y
`GET /api/summaries/authorizations`, filtros compartidos con entregas y
agrupamientos. La HU recibida como `PUT /api/requests/{request_id}` solo
describe consulta de detalle, sin cuerpo ni cambios; se pidió aclaración y
no se agregó un PUT que simule modificar datos.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-04 | cumple en el alcance probado | Validador separado admite `agrupamiento=dia\|semana\|mes\|sector\|comida\|tipo_menu` y los filtros existentes. Tests de agrupamientos inválidos con 400 JSON. | Se admite un agrupamiento por petición; los nombres concretos del parámetro y sus valores se definieron aquí porque la HU no los especifica. |
| CRI-32 | cumple para estos endpoints en SQLite | Pedidos permite Alimentación/Jefe; autorizaciones y entregas solo Alimentación. Tests de 403 previo a filtros y recorrido Bearer de todas las rutas. El servicio fuerza el sector del Jefe y devuelve 403 ante sector ajeno, inactivo o sin asociación. | No se comprobó despliegue PostgreSQL. |
| CRI-39 | parcial | Consulta compartida cuenta comidas pedidas, última autorización y solicitudes entregadas. Respuestas separan campos y diferencias globales/por grupo. Tests de los seis agrupamientos en las tres rutas, filtros combinados, totales vacíos, semanas de lunes a domingo y límites de mes/año. | Falta PostgreSQL y `/api/deliveries/summary`. No se implementó el registro de entregas. |
| CRI-35 | parcial | Test del GET detalle existente verifica personas, estado y cantidades por comida/menú, con pedidas y autorizadas separadas; 403 para pedido ajeno y 404 para inexistente. | PUT pendiente de contrato de entrada y operación real; no se certifica modificación ni todo el CRUD. |

- Sin agrupamiento se conservan las respuestas anteriores de entregas. Pedidos devuelve `pedidas`; autorizaciones devuelve `pedidas`, `autorizadas`, `diferencia`; entregas devuelve `autorizadas`, `entregadas`, `diferencia`.
- Con agrupamiento se agregan `agrupamiento` y `grupos`. `grupo` es la fecha ISO del día, lunes de la semana o primer día del mes, o el ID de sector/comida/menú. Los filtros de fecha se aplican a `Pedido.fecha_pedido`; el menú y el sector son los guardados en solicitud/pedido.
- Pruebas focalizadas: **130 aprobadas** (70 de resúmenes/detalle y 60 de seguridad), un aviso preexistente. Suite completa: **279 aprobadas**, 22 avisos preexistentes de `Result.tuples()`.
- No se modificaron modelos ni datos de desarrollo; no se agregaron dependencias ni se ejecutaron seed/reset o migraciones. Esta verificación actualiza los pendientes de filtros y agrupamientos registrados en el apartado anterior de entregas.

### Verificación del 14/10/2026 — resumen de entregas

Alcance: `GET /api/summaries/deliveries`, registro del Blueprint, validación
de filtros y consulta de cantidades. No es una evaluación integral.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-04 | cumple en el alcance probado | Validador separado reutiliza fechas e IDs de autorizaciones; rechaza filtros desconocidos, fecha/rango simultáneos, rango invertido, IDs inválidos, estado y paginación. Tests HTTP con 400 JSON. | Contrastar filtros exactos con la HU del resumen de pedidos; se asumieron fecha/rango, sector, comida y menú. |
| CRI-32 | cumple para este endpoint en SQLite | Bearer obligatorio y rol exclusivo Servicio de Alimentación; 401/403 antes de validar filtros. Registro incluido en el recorrido automático de seguridad de todas las rutas. | Sin comprobación del despliegue PostgreSQL. |
| CRI-39 | parcial | Devuelve `autorizadas`, `entregadas` y `diferencia` sobre el mismo conjunto de solicitudes. Usa la última decisión por ID, como el módulo de autorizaciones; cuenta solicitudes con entrega, incluyendo retiros grupales, y devuelve ceros sin datos. Tests verifican filtros combinados, exclusión de pedidos/solicitudes eliminados y conservación de históricos con fichas/sectores inactivos o modificados. | Faltan otros resúmenes y agrupamientos de sus HU. Las fechas filtran `Pedido.fecha_pedido`, no el timestamp del retiro. No se implementó el registro de entregas (CRI-38). |

- Pruebas focalizadas: `poetry run pytest tests/web/test_resumenes_api.py tests/web/test_api_seguridad.py -q -p no:cacheprovider --tb=short`: **85 aprobadas** (25 nuevas y 60 de seguridad), un aviso preexistente de `Result.tuples()`.
- Suite completa: `poetry run pytest -q -p no:cacheprovider --tb=short`: **234 aprobadas**, 22 avisos preexistentes de `Result.tuples()` en sectores.
- No se modificaron modelos ni datos de desarrollo, ni se ejecutaron seed/reset o migraciones. Consultas sin commit; no se agregó un servicio intermediario ni dependencias.

### Verificación del 13/10/2026 — rechazo de pedidos

Alcance: `POST /api/authorizations/<request_id>/reject` y separación entre
controller, servicio y consultas. Contraste estático con CRI-32, CRI-37 y los
pendientes de trazabilidad de CRI-06; no es una evaluación integral.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-32 | parcial | El endpoint exige Bearer y rol Servicio de Alimentación mediante `roles_required`; el servicio responde en JSON con 404 para pedido inexistente y 409 para estados incompatibles o previamente autorizados. Revisado por inspección del código. | No se ejecutaron pruebas de integración para autenticación, roles ni códigos HTTP. |
| CRI-37 | parcial | Rechazo de pedido implementado: estado `Rechazado`, denegación de solicitudes y registro de usuario/fecha en la transacción. Pedido y solicitudes permanecen disponibles como historial. Queries separadas en `core/authorizations/queries.py`. | No se verificó con tests ni contra PostgreSQL; faltan las demás operaciones de autorización. El motivo no se persiste porque el modelo no ofrece un campo. |
| CRI-06 | parcial | Los errores de persistencia del rechazo se registran con logging; usuario y fecha del rechazo quedan asociados a las solicitudes. | No se registra el evento exitoso en `Operacion`; sigue pendiente logging consistente de eventos del sistema. |

### Verificación del 13/10/2026 — autorización nominada de pedidos

Alcance: `PUT /api/authorizations/<request_id>`, validación de decisiones,
autorizaciones persistidas y respuesta con cantidades. Contraste estático con
CRI-32, CRI-35, CRI-37 y la trazabilidad de CRI-06; no es evaluación integral.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-32 | parcial | Ruta protegida con Bearer y rol Servicio de Alimentación. El servicio define 404, 409 y errores de entrada/pertenencia 400 en JSON. Revisión estática del controller, validador y servicio. | No se ejecutaron pruebas de integración para roles, estados ni contratos JSON. |
| CRI-37 | parcial | Acepta decisiones nominadas por `solicitud_id`, exige pertenencia al pedido y una decisión para cada solicitud activa, guarda usuario/fecha y devuelve solicitudes/personas autorizadas y totales calculados. Actualiza el pedido a `Autorizado`. | No se ejecutaron tests ni se comprobó PostgreSQL/concurrencia; sigue pendiente unicidad en base de datos. El listado fue añadido después y se registra en su apartado. |
| CRI-35 | parcial | La respuesta de autorización deriva las decisiones de las solicitudes existentes y conserva sus datos originales. | No implementa modificación del pedido ni cubre todo el ciclo de pedidos. |
| CRI-06 | parcial | Registra usuario y fecha por decisión nominada; los errores se envían a logging. | No registra el evento exitoso en `Operacion`. |

### Verificación del 13/10/2026 — detalle del pedido para autorización

Alcance: `GET /api/authorizations/<request_id>`, acceso por rol y serialización
de personas/solicitudes con cantidades por comida y menú. Contraste estático con
CRI-32 y CRI-37; no es una evaluación integral.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-32 | parcial | Ruta protegida por Bearer y Servicio de Alimentación; servicio devuelve 404 JSON para pedidos inexistentes. Inspección estática del controller y servicio. | No se ejecutaron pruebas de rol, códigos HTTP ni serialización. |
| CRI-37 | parcial | Serializador común entrega personas y solicitudes, cantidades pedidas/autorizadas por comida y menú, y diferencia autorizadas, no autorizadas y pendientes. | No se ejecutaron tests ni se verificó el resultado contra PostgreSQL. El listado fue incorporado y se registra en la verificación posterior. |

### Verificación del 13/10/2026 — listado de pedidos para autorización

Alcance: `GET /api/authorizations`, filtros, paginación, fechas con pedidos y
cantidades agregadas desde solicitudes nominadas. Contraste estático con
CRI-32 y CRI-37; no es evaluación integral.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-32 | parcial | Ruta protegida por Bearer y Servicio de Alimentación; validador rechaza filtros inválidos con 400 JSON. Inspección estática del endpoint. | No se ejecutaron pruebas de permisos, filtros o paginación. |
| CRI-37 | parcial | Filtros de fecha/rango, sector, comida, menú y estado; paginación configurable; devuelve pedidos confirmados/autorizados por defecto y fechas/semanas existentes según los filtros. Agrega cantidades pedidas y última autorización por persona/menú. | No se ejecutaron tests ni se comprobó rendimiento/integridad en PostgreSQL. |

#### P3 — trazabilidad, coherencia y cierre técnico

- [ ] **Historial y logging:** registrar las operaciones reales con usuario y timestamp en servidor dentro de la transacción correspondiente. Existen `Operacion` y `TipoOperacion`, pero los servicios no registran sus cambios allí. Ya hay logging de algunos errores; falta cubrir eventos relevantes y errores de forma consistente, sin datos sensibles.
- [x] **Seed y estados — generación comprobada el 16/10:** el seed integral crea Residentes sin sector y pedidos nominados no vacíos, con estados `Confirmado`, `Autorizado` y `Rechazado`. Incluye periodicidades, excepciones, decisiones negativas/positivas, entregas individuales/grupales e historial con menú conservado. Verificación de integridad, idempotencia, rollback, CSV y recorridos HTTP en SQLite; alternativa SQL e interoperabilidad de ambos seeds comprobadas en PostgreSQL 18 temporal. Guía en `admin/demo/GUIA_DEMOSTRACION.md` y archivo `admin/demo/seed_integral_pgadmin.sql`. Conserva datos previos: no corrige residentes o pedidos incompletos que ya hubiera creado una versión anterior del seed. No se ejecutó sobre la base de desarrollo ni la de la cátedra.
- [ ] **Modelo de referencia:** `schema_main.sql` actualizado al ORM y con datos ficticios el 17/11/2026, restauración comprobada en PostgreSQL aislado. Sigue pendiente documentar las asociaciones equivalentes elegidas y corregir los nombres de relaciones `Pedido.Sector`, `Usuario` y `Estado` para mantener las convenciones.
- [ ] **Capas y documentación del código:** completar docstrings y revisar PEP 8. Mover consultas que aún están en servicios/controladores a `queries.py` y separar los endpoints JSON de los controladores de presentación. Compartir las reglas de negocio entre HTML y API.
- [ ] **Verificación de los requisitos:** ampliar pruebas a altas/ediciones/bajas de usuarios, permisos y tokens, CSV, personal asociado al retirar sectores y circuito completo. Incluir pruebas de integridad y concurrencia en PostgreSQL para restricciones y entregas duplicadas. La suite actual verifica solo una parte del alcance.
- [ ] **Preparación de entrega:** agregar `.env.example` sin secretos, completar instalación/configuración/ejecución/tests en README y validar ejecución con el entorno de la cátedra. Preparar el versionado `v1.x.x` solicitado; los tags actuales son `v0.1.0` y `v0.2.0`.

### Administración HTML y alcance del frontend

- [x] Completar las pantallas Jinja de listado, alta y edición de personal. Login, usuarios, ajustes, sectores, tipos de menú e importación CSV ya están registrados y comprobados mediante el cliente Flask; resta la revisión visual responsive de las vistas finales.
- [x] Implementado el enlace `/menu-types` (CRUD completo de tipos de menú con estado activo/inactivo y protección de historial) y corregida la visualización del rol mediante `current_user.rol or current_user.role` en `layout.html`.
- [ ] Verificar validación en cliente, feedback y adaptación a los tres tamaños de pantalla en las vistas finales.

Las interfaces Vue de Jefe, Alimentación y Comedor quedan para Etapa 2. No confundir su ausencia con la falta de su API en Etapa 1. El CRUD de tipos de menú/personal es opcional: la falta de sus pantallas no bloquea por sí sola la entrega; si se ofrecen enlaces, deben funcionar o retirarse de la navegación.

### Evidencia histórica de la revisión del 10/10 (no describe los fixes posteriores)

- Se contrastaron el DOCX de Etapa 1, la documentación y las implementaciones actuales de modelos, servicios, consultas, validadores, registro de rutas y templates. No se modificó código de aplicación ni se reinició la base durante esta auditoría.
- Suite ejecutada: **27 tests aprobados** en SQLite en memoria; tres avisos de deprecación de `Result.tuples()` en consultas de sectores. No implica cobertura completa ni valida concurrencia en PostgreSQL.
- Inspección de PostgreSQL de solo lectura: **17 tablas**, sin diferencias de nombres de tablas/columnas respecto del metadata de los modelos actuales. No se auditaron exhaustivamente índices, restricciones ni todos los datos históricos.
- Con el cliente de Flask se comprobó `/` sin sesión = 200, alta de usuario sin sesión = 401, login con `{}` = `AttributeError`, formulario de sector con Administrador = `BuildError`, listado HTML `/api/sectors/list` = 200 y enlaces administrativos indicados = 404.
- La lista debe actualizarse con cada tarea según la regla inicial. Retirar un pendiente solamente después de comprobar el comportamiento correspondiente.

### HU Histórico de pedidos — presentación del detalle — 19/11/2026

En el modal, las celdas muestran chips coloreados con el valor de menú, condición y autorización mediante un componente compartido. Se inspeccionó la limpieza del bloqueo de scroll al cerrar, desmontar y reemplazar el módulo durante desarrollo. El endpoint de detalle inspeccionado devuelve las solicitudes activas sin paginación. CRI-23 sigue parcial: no se revalidó el flujo funcional completo ni PostgreSQL. No se reprodujo el problema de scroll en navegador; queda pendiente su comprobación interactiva.

### Asignación masiva de comidas — 19/11/2026

Los cuatro botones se declaran en orden desayuno, almuerzo, merienda y cena, con variantes reutilizables de `Button` que definen directamente los colores y hover de ambos temas. El catálogo de comidas sigue utilizándose para cupos y selección por persona. `npm run build` pasó; falta comprobar la interacción y los colores en navegador. Etapa 2 CRI-04 y CRI-20 no se evaluaron integralmente.

### Edición de pedidos — alineación y contraste de comidas — 20/11/2026

En `EditarPedidoModal.vue`, la tabla usa anchos fijos, ancho mínimo con desplazamiento horizontal y checkbox centrado dentro de cada celda. El diseño inicial de checks grandes y personalizados fue reemplazado el 20/11 por inputs nativos de 18×18 px iguales a los de creación; ver la verificación siguiente. La inspección inicial no incluyó build ni navegador. CRI-20 continúa pendiente de evaluación funcional integral y CRI-04 de accesibilidad/responsividad completa.

### Edición de pedidos — scroll, Escape y checkbox — 20/11/2026

El editor permite cerrar con Escape (salvo durante el guardado). Los checks son inputs nativos de 18×18 px, como en la creación de pedidos, con color de acento y foco visible. Se corrigió una carrera de restauración: el contenedor de pedidos ahora es dueño único del overflow durante el detalle y la edición; los modales hijos ya no capturan/restauran estilos de scroll. Inspección estática de CRI-04 y CRI-20; no se ejecutó build ni se probó en navegador, incluidos el scroll táctil y el ciclo de cierre.

### Acceso denegado — volver al inicio — 20/11/2026

El botón resuelve la sesión con `auth.cargarUsuario()` al hacer clic y navega con `router.replace` a `RUTA_INICIAL` según el rol; si no hay sesión recuperable, va al login. Mantiene `variant="blue"` y `size="touch"`. Inspección estática relacionada con Etapa 2 CRI-07/CRI-12; no se ejecutó build ni se comprobó navegación en navegador.

### Carga de pedidos — excluir personas en conflicto — 20/11/2026

La confirmación ahora interpreta el error normalizado del cliente HTTP (`status`, `mensaje`, `errores`), que antes se leía como respuesta Axios y ocultaba los detalles del 409. Al recibir `errores.conflictos`, quita del payload a cada persona afectada, desmarca sus comidas, informa sus nombres y permite confirmar el resto; si no quedan personas, deshabilita la confirmación. Se reemplazaron las menciones visibles a la API por mensajes del sistema, incluido el estado del servidor. `npm run build` pasó (type-check y build de Vite). Etapa 2 CRI-16 y CRI-21 siguen pendientes de prueba funcional con un conflicto real y revisión integral.

### Listado de autorización — columna de persona de referencia — 20/11/2026

Se quitó la columna “Persona de referencia”, su dato del tipo local de fila y sus estilos responsive. La tabla conserva fecha, sector, estado, viandas pedidas y acción. Inspección estática relacionada con Etapa 2 CRI-25/CRI-28; no se ejecutó build ni se verificó visualmente.

### Autorización — confirmación de rechazo — 20/11/2026

El botón de rechazo se ubicó junto a Desmarcar todo y abre un diálogo con motivo obligatorio y confirmación. El diálogo se amplió, con ancho adaptable y scroll para pantallas pequeñas. Inspección estática de Etapa 2 CRI-03/CRI-04/CRI-17/CRI-27; queda pendiente comprobar la interacción, el tamaño y la respuesta del servidor en navegador.

### Personal — colores de identificación — 19/11/2026

Las iniciales y el chip de Personal Fijo usan verde más visible; Residente usa violeta diferenciado, con colores específicos para ambos temas. El chip de tipo de menú usa texto blanco sobre verde en modo oscuro. Etapa 2 CRI-04 sigue sin evaluación integral; falta comprobar visualmente los colores en navegador.

### Verificación del 11/10/2026 — separación HTML/API y autenticación Bearer

Alcance: controllers registrados, identidad, permisos por rol, formato de
respuesta, rutas administrativas de sectores y consultas generales/personales.
Se leyó la consigna DOCX, especialmente la sección API y las reglas de roles.
No es una evaluación integral de los 39 criterios ni una calificación.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-01, CRI-02 | parcial | Archivos Python modificados revisados con Black, límite de 79 columnas; funciones nuevas de seguridad, consultas y endpoints con docstrings. | No se auditó estilo ni documentación de todo el repositorio. |
| CRI-04 | parcial | Login y filtros de la API validan estructura/tipos en módulos de core; tests de entradas inválidas, IDs fuera de rango y cuerpos JSON. | Revisar el resto de validadores y transacciones, especialmente alta/baja administrativa de usuarios. |
| CRI-07, CRI-08 | parcial | Cliente Flask comprueba pantallas administrativas de login, usuarios, ajustes, sectores, personal e importación. Personal extiende `layout.html` y usa mensajes comunes. | Revisión visual responsive y revisión integral del rol en layout. |
| CRI-13 | parcial | Todas las operaciones registradas de API verifican el rol vigente del usuario del token; tests de Comedor, alcance de Jefe, cookies adulteradas y cambio de rol. Panel restringido a sesión Administrador. | Falta implementar permisos persistidos `modulo_accion` y revalidar sesiones HTML contra el usuario vigente. |
| CRI-14 | parcial | Se conserva Flask-Session para HTML. Inspección de configuración confirma Secure en producción, secreto aleatorio de desarrollo y secreto de entorno de al menos 32 bytes en producción; test de rechazo de clave débil. | No se ejecutó despliegue HTTPS; resta revalidación de sesiones HTML. |
| CRI-15 a CRI-18 | parcial | Pantallas de sectores separadas en `/sectors`; suite conserva asignación de jefes, rechazos y conservación de asociaciones. GET del formulario ya no falla por el nombre del Blueprint. | Personal asociado al retirar sectores y revisión integral del módulo, incluida interfaz responsive. |
| CRI-19 a CRI-23 | parcial | CRUD HTML, CSV, filtros, orden, paginación y baja con históricos están conectados a los servicios existentes; pruebas web y de dominio focalizadas pasan. | Comprobación integral de reglas/históricos en PostgreSQL y validación completa de nuevos pedidos. |
| CRI-28 | parcial | Sectores y personal usan `obtener_elementos_por_pagina()`; tests verifican página de un elemento. Usuarios ya usaba ese servicio y su suite pasa. | Verificar cada listado futuro del circuito de comidas cuando se implemente. |
| CRI-29, CRI-30 | cumple en el alcance implementado | Tests de configuración HTML exclusiva de Administrador y de mantenimiento con los tres roles, mensaje configurable y orden 401 antes de 503. | Verificación ejecutada con cliente Flask/SQLite, sin despliegue Vue o PostgreSQL. |
| CRI-31 | cumple en pruebas SQLite | Login devuelve token usable sin cookies; me incluye sector; firma ajena, claims inválidos, expiración, bloqueo/eliminación y logout se comprueban. Revocación persistente validada entre dos instancias con base SQLite temporal compartida. | No se verificó el arranque ni la tabla nueva en PostgreSQL de desarrollo. |
| CRI-32 | parcial | Cada operación de API registrada se recorre sin token y con sesión sola: 401 JSON sin redirección. Matriz de respuestas JSON, permisos 403, recursos 404, entradas 400, duplicado 409 y errores 405/413. Preflight CORS no ejecuta negocio. | Familias de comidas todavía no implementadas; no extrapolar esta cobertura a CRI-35 a CRI-39. |
| CRI-33 | cumple en pruebas SQLite | Sectores activos/todos y detalle inactivo; catálogos completos; configuración, todos con Bearer y roles del DOCX. | Sin verificación del despliegue ni datos actuales de PostgreSQL. |
| CRI-34 | parcial | Listado/detalle, alta por Jefe y Alimentación, sector forzado, Residentes, bajas históricas, filtros inválidos y prohibiciones de modificación probados. | Revisión integral de ediciones válidas e integridad PostgreSQL; consulta temporal de personal por sector usa la ficha actual, sin historial de asignaciones por fecha. |

- Suite final: **153 pruebas aprobadas**, `poetry run pytest -q -p no:cacheprovider --tb=short`. Permanecen 22 avisos preexistentes de deprecación de `Result.tuples()` en consultas de sectores.
- Las bases de prueba son SQLite en memoria, más una SQLite temporal aislada para dos instancias. No se ejecutó seed/reset ni se modificó la base de desarrollo. La tabla `tokens_revocados` se agrega mediante `ensure_created()` al próximo arranque normal de Flask.
- Inspección de `web/api`: no contiene consultas de sesión, renderizado Jinja, flash ni redirecciones. La gestión de usuarios HTML ya estaba migrada en el commit `49c4ef5`; esta tarea conservó ese trabajo.
- Las rutas HTML antiguas de sectores dentro de `/api` y `/api/personnel/import` devuelven 404 JSON con un token válido; sus acciones administrativas permanecen en `/sectors` y `/staff/import`.
- La rúbrica original conserva sus 39 filas y sus valores de origen. No se asignaron puntos.

### Verificación del 12/10/2026 — creación periódica de pedidos

Alcance: `POST /api/requests`, validadores del cuerpo, expansión de fechas,
reglas de sector/personal/cupo, persistencia de solicitudes y registro de ruta.
No es una evaluación integral de `CRI-04`, `CRI-32` ni `CRI-35/36`.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-04 | parcial | El módulo `core/pedidos/validators.py` valida objeto JSON, periodicidad, fecha o rango, una lista común de personas y una lista de comidas; rechaza IDs/comidas repetidos y el formato anterior por comida. | Falta ampliar cobertura de entradas inválidas y definir/documentar el máximo de 366 fechas en el contrato de API. |
| CRI-32 | parcial | La ruta exige Bearer y rol Jefe mediante `roles_required`; el test de seguridad recorre las rutas registradas y obtiene 401 sin token. | No se verificó despliegue; errores de esquema en una BD existente dependen de aplicar migración. |
| CRI-35 | parcial | POST crea programación, pedidos fecha-comida y solicitudes en transacción. Recibe una lista común de personas y la aplica a cada comida indicada. Tests comprueban el contrato, rechazo del formato anterior, repetidos, sector autenticado, personal inactivo/Fijo ajeno, residentes, duplicados y cupo faltante. | GET/listado/detalle/PUT/DELETE siguen pendientes. No se probó concurrencia PostgreSQL. |
| CRI-36 | parcial | `Solicitud.estado` es booleano según el modelo: `False` = Regular y `True` = Excepción. Test de API verifica estado persistido `[False, True]` para cupo 1 y dos personas, y que solicitudes Regulares anteriores consumen cupo. | La comprobación concurrente se ejecutó solo en SQLite secuencial, no en PostgreSQL. CRUD de cupos pendiente. |

- Pruebas: `poetry run pytest tests/web/test_pedidos_api.py -q` (**12 aprobadas**); `poetry run pytest tests/web/test_api_seguridad.py -q` (**60 aprobadas**); `poetry run pytest tests/core/test_seed_cupos.py -q` (**1 aprobada**); suite completa `poetry run pytest -q -p no:cacheprovider --tb=short` (**166 aprobadas**, 22 avisos preexistentes de `Result.tuples()` en consultas de sectores).
- Seed de cupos: verifica un cupo de cantidad 25 por sector activo no eliminado y por tipo de comida, incluso catálogos añadidos fuera del seed; excluye sectores inactivos, conserva cantidades existentes y no duplica filas al repetirse. No se ejecutó `reset-db` ni `seed-db` contra la base local.
- Refactor de `core/pedidos/services.py`: `crear_pedido` quedó como orquestador con helpers separados para sector/cupos, personal, duplicados y persistencia; se conserva el mapeo booleano de `Solicitud.estado`, los errores HTTP y el commit único. La prueba focalizada y la suite se ejecutaron después del refactor con los resultados indicados arriba.
- La revisión estática confirma que la asignación de `Solicitud.estado` coincide con el tipo/comentario del modelo. No se modificó ese modelo en esta tarea.
- No se ejecutó la base PostgreSQL ni se aplicó DDL. `schema_main.sql` es una referencia desactualizada: declara `solicitudes.entrega_id NOT NULL` y no incluye `solicitudes.estado` ni `pedidos.programacion_id`. `ensure_created()` no altera tablas existentes; antes de desplegar, hay que comprobar el esquema real y aplicar una migración aditiva si esos cambios todavía no están allí.
- La revisión independiente encontró el riesgo anterior y no pudo certificar el esquema instalado. El agente local `revisor-codigo` no está registrado en el entorno; se usó una revisión genérica de solo lectura.

### Verificación estática del 12/10/2026 — borrado de pedidos

Alcance: `DELETE /api/requests/{request_id}`, obtención del pedido y sus
solicitudes, control del sector y estado, y preservación de autorizaciones y
entregas. No es una evaluación integral de `CRI-32` ni `CRI-35`.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-32 | parcial | Inspección estática: la ruta mantiene `roles_required(ROL_JEFE_SERVICIO)` y devuelve el resultado JSON/status del servicio. Los diagnósticos del editor no reportan errores en `services.py` ni `queries.py`. | No se ejecutaron pruebas HTTP de 401/403/404/409 ni errores de integridad. |
| CRI-35 | parcial | `delete_pedido` obtiene el sector activo sin acceder a `.id` si no existe, distingue pedido inexistente y sector ajeno, valida `Confirmado`, rechaza solicitudes con autorización o entrega y marca solicitudes y pedido como eliminados lógicamente en una transacción con un solo commit y rollback. El modelo `Solicitud` incorpora `SoftDeleteMixin`; las lecturas operativas de pedidos excluyen solicitudes eliminadas y las consultas de historial las conservan. | Inspección estática solamente; no se agregaron ni ejecutaron tests. Falta migrar `solicitudes.fecha_eliminacion` en bases existentes y verificar concurrencia/integridad en PostgreSQL. |

### Verificación estática del 12/10/2026 — nombres de estados de pedidos

Alcance: nombres de estados en el seed, consultas, servicios, validadores y
fixture del endpoint de pedidos. Relacionado con `CRI-35` y `CRI-37`; no es una
evaluación integral de esos criterios.

- Se alinearon los estados usados por el código con `Confirmado`, `Autorizado`
  y `Rechazado`. Las búsquedas, filtros, serialización y reglas de borrado ya no
  traducen desde `Pendiente` o `Aprobado`.
- La fixture de `tests/web/test_pedidos_api.py` ahora crea `Confirmado`.
- Verificación estática: búsqueda de los literales y referencias antiguas en
  `src` y `tests`; no quedan usos de nombres de estados `Pendiente` o `Aprobado`.
- No se ejecutaron pruebas; no se modificó ni reinició la base de datos. Datos
  previamente sembrados en una base existente no se migraron con este cambio.

- Archivos modificados: `admin/src/core/models/solicitud.py`, `admin/src/core/pedidos/services.py` y `admin/src/core/pedidos/queries.py`. No se agregaron archivos de prueba.

### Verificación del 13/10/2026 — CRUD administrativo de tipos de menú y rol en layout

Alcance: CRUD completo de tipos de menú (`/menu-types`), validadores del lado del
servidor, modelo con estado activo/inactivo, templates Jinja HTML5 accesibles,
protección de integridad referencial con desactivación vs eliminación física,
decorador `@admin_required` y soporte de `current_user.rol` en `layout.html`.
Criterios contrastados: `CRI-01`, `CRI-02`, `CRI-03`, `CRI-04`, `CRI-05`,
`CRI-06`, `CRI-07`, `CRI-08`, `CRI-13`, `CRI-14`, `CRI-20` y `CRI-28`.

- Suite ejecutada: **190 pruebas aprobadas** (0 fallas, 22 advertencias preexistentes de `Result.tuples()` en sectores):
  `poetry run pytest -q -p no:cacheprovider --tb=short`.
- Se incorporaron 24 pruebas automatizadas nuevas en `tests/core/test_tipos_menu.py`
  (validadores, normalización, colisión de nombres activos/inactivos, retiro con
  y sin asociaciones) y `tests/web/test_tipos_menu_controller.py` (control de
  acceso 401/302 para no autenticados, 403 para roles operativos, listado con
  búsqueda y filtros de estado activo/inactivo, altas, ediciones y confirmación
  de retiro/eliminación).
- Se garantizó en `ensure_created()` la creación aditiva de la columna `activo`
  en `tipos_menu` para PostgreSQL sin requerir reinicios destructivos.

## Actualizacion verificada - CRUD cupos en /api 13/10/2026

- CRI-24 y CRI-25: parcialmente implementados. `POST /api/quotas` crea cupos para Servicio de Alimentacion, valida cantidad positiva, sector activo y tipo de comida existente.
- CRI-32: la nueva ruta usa Bearer, rol vigente y respuestas JSON; las pruebas focalizadas y la suite completa pasaron.
- `GET /api/quotas/<cupo_id>` implementado para Servicio de Alimentacion, Jefe de Servicio y Sector Comedor. Devuelve 404 si no existe y limita al Jefe a su sector, con 403 para cupos ajenos. La cobertura focalizada de cupos queda en 14 pruebas aprobadas.
- La restriccion `uq_cupo_sector_comida` impide duplicar cupos vigentes para el mismo sector y tipo de comida. El seed existente ya es idempotente y no duplica filas.
- `GET /api/quotas` implementado para los tres roles operativos. Acepta filtros por `sector_id`, `tipo_comida_id` y `page`, respeta la paginacion configurada y limita al Jefe de Servicio a su propio sector; un filtro de otro sector devuelve 403.
- Sigue pendiente el resto del CRUD, orden configurable y la verificacion de historiales al modificar cupos.

## Verificacion del 13/10/2026 — listado de cupos

Alcance: `GET /api/quotas` y el uso de `ROLES_OPERATIVOS` en las consultas de cupos. Contraste con CRI-24, CRI-25, CRI-26, CRI-28 y CRI-32; no es una evaluacion integral.

| Criterio | Estado | Evidencia y comprobacion | Pendiente o limite |
| --- | --- | --- | --- |
| CRI-24 | parcial | El listado devuelve sector, comida y cantidad mediante la serializacion existente de `Cupo`. Pruebas focalizadas aprobadas. | El CRUD completo sigue pendiente. |
| CRI-26 | parcial | `GET /api/quotas` filtra por sector y comida y pagina con el valor de configuracion. Pruebas de filtros y paginacion aprobadas. | Falta orden configurable; actualmente ordena por sector. |
| CRI-28 | parcial | El servicio reutiliza `obtener_elementos_por_pagina`; la pagina fuera de rango se ajusta a la ultima. | No se ejecuto la suite completa del sistema. |
| CRI-32 | cumple para este endpoint | Bearer y rol operativo se validan antes de filtros; filtros invalidos devuelven 400 y el alcance ajeno del Jefe devuelve 403 en JSON. `test_cupos_api.py`: 19 aprobadas; `test_api_seguridad.py`: 60 aprobadas. | No certifica otros endpoints ni despliegue PostgreSQL. |

La inspeccion estatica no informo errores en los cinco archivos modificados. La prueba de seguridad mantiene un warning preexistente de `Result.tuples()` en consultas de sectores.

## Verificacion del 14/10/2026 - PUT de cupos

Alcance: `PUT /api/quotas/{quota_id}`, modificación de cupos y su efecto sobre solicitudes ya registradas. Contraste con CRI-24, CRI-25, CRI-27, CRI-32 y la regresión de CRI-36; no es una evaluación integral.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-24 | parcial | El PUT permite modificar sector, tipo de comida y cantidad para Servicio de Alimentación y devuelve el cupo actualizado. `test_cupos_api.py` cubre alta, permisos, validaciones, conflicto y sector inactivo. | El CRUD de cupos aún no tiene orden configurable y no se verificó en PostgreSQL. |
| CRI-25 | cumple en el alcance probado | Reutiliza `validar_cupo`; rechaza cantidad no positiva, sector inexistente/inactivo al cambiar de sector y tipo de comida inexistente. También rechaza reducir la cantidad por debajo de la unión de solicitudes autorizadas o entregadas para el sector y comida en la fecha del servidor, contando cada solicitud una sola vez. Un cupo ya asociado a un sector inactivo puede editarse sin reactivar el sector. | Pruebas focalizadas ejecutadas sobre SQLite. |
| CRI-27 | cumple en el alcance probado | La modificación solo actualiza `Cupo`; una prueba crea una solicitud Regular y otra Excepción, modifica el cupo y verifica que ambas clasificaciones permanezcan iguales. | No se probó concurrencia ni PostgreSQL. |
| CRI-32 | cumple para este endpoint | `roles_required(ROL_SERVICIO_ALIMENTACION)` valida Bearer y rol antes de la lógica; devuelve 400, 403, 404 y 409 en JSON según el caso. | No certifica otros endpoints ni despliegue PostgreSQL. |

Pruebas ejecutadas: `poetry run pytest tests/core/test_seed_cupos.py tests/web/test_cupos_api.py tests/web/test_pedidos_api.py` - **45 aprobadas**. Incluye regresiones para unión sin duplicados y reducción cuando los compromisos pertenecen a días anteriores. El seed deja para hoy un pedido de Desayuno de Quirófano con 2 solicitudes autorizadas y entregadas; el cupo inicial es 25 y reducirlo a 1 debe responder 400. Diagnósticos de los archivos de código y pruebas modificados: sin errores.

## Contexto

Trabajo integrador de la cursada 2026 (Proyecto de Software, UNLP). Cliente: **Servicio de Alimentación y Dietética del Hospital de Niños "Sor María Ludovica"**.

El sistema digitaliza el circuito de comidas para el personal del hospital, que hoy se hace en papel:

1. **Solicitud**: cada sector declara, de forma nominada, quién come (desayuno, almuerzo, merienda, cena).
2. **Autorización**: el Servicio de Alimentación revisa y autoriza o rechaza cada solicitud.
3. **Entrega**: el Sector Comedor verifica la autorización y registra quién retiró la comida.

Hay que mantener separadas las cantidades **pedidas, autorizadas y entregadas**, guardar el historial de operaciones (fecha, hora, usuario) y conservar la trazabilidad completa.

### Etapas

- **Etapa 1 (entrega 16/10/2026)**: aplicación privada de administración (Flask + Jinja), modelo de datos y API JSON. Versionar como `v1.x.x`.
- **Etapa 2**: frontend en Vue.js 3 para los tres roles operativos, que consume la API.

### Roles

| Rol                          | Responsabilidad                                                                                                                         |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| **Administrador**            | Usuarios, roles, sectores, personal, tipos de menú y parámetros. Es el único que usa la app privada. Puede crear otros administradores. |
| **Jefe de Servicio**         | Carga y consulta los pedidos de **su** sector. Está asociado a un único sector, y un sector puede tener varios jefes.                   |
| **Servicio de Alimentación** | Autoriza o rechaza pedidos (de a uno o en forma masiva) y administra los cupos.                                                         |
| **Sector Comedor**           | Consulta las autorizaciones y registra entregas (vista tipo kiosco para tablet, búsqueda por DNI).                                      |

Catálogos predefinidos, cada uno en su propia tabla con FK:

- **Tipos de comida**: Desayuno, Almuerzo, Merienda, Cena.
- **Tipos de menú**: General, Vegetariano, Celíaco.
- **Tipos de personal**: Residente, Personal Fijo.
- **Estados de pedido**: confirmado, autorizado, rechazado.

## Estructura del repositorio

```
proyecto/
│
├── AGENTS.md                         # Guía para agentes de IA que trabajen sobre el repo
├── README.md                         # Instalación, ejecución y documentación general
├── pyproject.toml                    # Dependencias y configuración del proyecto (Poetry)
├── poetry.lock                       # Versiones exactas de dependencias
├── .gitignore
├── .env.example                     # Variables necesarias, SIN secretos reales
│
├── src/
│   │
│   ├── core/                         # 🧠 EL CEREBRO
│   │   │                             # Datos, persistencia y reglas de negocio.
│   │   │                             # NO conoce request, render_template ni HTML.
│   │   │
│   │   ├── __init__.py
│   │   │
│   │   ├── database.py              # db, BaseModel, mixins comunes
│   │   │
│   │   ├── constants.py             # Constantes globales del dominio
│   │   │
│   │   ├── exceptions.py            # Excepciones propias del dominio
│   │   │
│   │   ├── models/                   # 🗄️ MODELOS SQLAlchemy
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── rol.py
│   │   │   ├── permiso.py
│   │   │   ├── sector.py
│   │   │   ├── personal.py
│   │   │   ├── tipo_personal.py
│   │   │   ├── tipo_menu.py
│   │   │   └── ...
│   │   │
│   │   ├── auth/                     # 🔐 DOMINIO DE AUTENTICACIÓN
│   │   │   ├── __init__.py           # Fachada pública del módulo
│   │   │   ├── services.py           # Login, hash y verificación de contraseña
│   │   │   └── permissions.py        # Verificación de roles/permisos
│   │   │
│   │   ├── users/                    # 👤 DOMINIO DE USUARIOS
│   │   │   ├── __init__.py
│   │   │   ├── queries.py            # SELECT: buscar, filtrar, listar
│   │   │   ├── services.py           # Crear, editar, bloquear, eliminar
│   │   │   └── validators.py         # Validaciones propias de usuarios
│   │   │
│   │   ├── sectores/                 # 🏥 DOMINIO DE SECTORES
│   │   │   ├── __init__.py
│   │   │   ├── queries.py
│   │   │   ├── services.py
│   │   │   └── validators.py
│   │   │
│   │   ├── personal/                 # 👥 DOMINIO DE PERSONAL
│   │   │   ├── __init__.py
│   │   │   ├── queries.py
│   │   │   ├── services.py
│   │   │   └── validators.py
│   │   │
│   │   ├── tipos_personal/           # Tipos/categorías de personal
│   │   │   ├── __init__.py
│   │   │   ├── queries.py
│   │   │   └── services.py
│   │   │
│   │   └── tipos_menu/               # 🍽️ General, vegetariano, celíaco, etc.
│   │       ├── __init__.py
│   │       ├── queries.py
│   │       └── services.py
│   │
│   │
│   └── web/                          # 🌐 CAPA WEB / FLASK
│       │                              # HTTP, sesiones, Blueprints y presentación.
│       │
│       ├── __init__.py               # create_app() — Application Factory
│       ├── config.py                 # Configuración por entorno
│       ├── extensions.py             # Inicialización de extensiones Flask
│       │
│       ├── controllers/              # 🎮 CONTROLADORES HTML / JINJA
│       │   ├── __init__.py           # Registro central de Blueprints
│       │   ├── home.py
│       │   ├── auth.py               # /auth/login, /auth/logout, /auth/me
│       │   ├── users.py              # /users/...
│       │   ├── sectores.py           # /sectors/... (HTML administrativo)
│       │   ├── configuracion.py      # /settings
│       │   └── personal_admin.py     # /staff y /staff/import
│       │
│       ├── api/                      # 🔌 API JSON
│       │   ├── __init__.py           # Registro de Blueprints de la API
│       │   ├── auth.py               # Bearer; nunca usa session["user"]
│       │   ├── sectores.py
│       │   ├── personal.py
│       │   ├── configuracion.py
│       │   └── catalogos.py
│       │
│       ├── decorators.py             # login_required, permission_required, etc.
│       │
│       ├── templates/                # 🎨 VISTAS JINJA
│       │   ├── layout.html           # Layout base común
│       │   ├── home.html
│       │   │
│       │   ├── auth/
│       │   │   └── login.html
│       │   │
│       │   ├── users/
│       │   │   ├── index.html
│       │   │   ├── form.html
│       │   │   └── show.html
│       │   │
│       │   ├── sectores/
│       │   │   ├── index.html
│       │   │   ├── form.html
│       │   │   └── show.html
│       │   │
│       │   ├── personal/
│       │   │   ├── index.html
│       │   │   ├── form.html
│       │   │   └── show.html
│       │   │
│       │   ├── tipos_personal/
│       │   │   ├── index.html
│       │   │   └── form.html
│       │   │
│       │   └── tipos_menu/
│       │       ├── index.html
│       │       └── form.html
│       │
│       └── static/                   # 📦 ARCHIVOS ESTÁTICOS
│           ├── css/
│           │   └── app.css
│           ├── js/
│           │   └── app.js
│           └── img/
│
├── tests/                             # 🧪 TESTS
│   ├── __init__.py
│   ├── conftest.py                   # Fixtures comunes
│   │
│   ├── core/
│   │   ├── test_auth.py
│   │   ├── test_users.py
│   │   ├── test_sectores.py
│   │   └── ...
│   │
│   └── web/
│       ├── test_auth.py
│       ├── test_users.py
│       ├── test_sectores.py
│       └── ...
│
├── scripts/                           # 🛠️ Scripts auxiliares
│   ├── seed.py                       # Datos iniciales: roles, permisos, admin, etc.
│   └── ...
│
└── migrations/                       # 🗃️ Migraciones de BD
    └── ...                            # Si el proyecto utiliza Alembic/Flask-Migrate
```

Arquitectura MVC en capas: `web` (controladores y vistas) → `core/<modulo>/services.py` (lógica de negocio) → `core/<modulo>/queries.py` (consultas SQLAlchemy) → `core/models`. Las validaciones de servidor tienen que ir **en un módulo aparte** que reciba los datos y devuelva el resultado (requisito del enunciado).

## Comandos

Desde `admin/`:

```bash
docker compose -f ../docker-compose.yaml up -d                        # base de datos (para Linux con Docker)
poetry run flask --app 'web:create_app' seed-db                       # seed de base de datos (se debe tirar en windows antes del reset-db para que se levante la db bien)
poetry install
poetry run flask --app 'web:create_app' run --debug                   # servidor de desarrollo
poetry run flask --app 'web:create_app' reset-db                      # drop_all + create_all de todos los modelos
poetry run pytest                                                     # tests (grupo de dependencias "test")
```

## Stack y dependencias

- Flask 3.1, **flask-sqlalchemy-lite** (no flask-sqlalchemy: se usa `db.session` / `db.engine`, sin `Model.query`), SQLAlchemy 2.x con `Mapped`/`mapped_column`, psycopg 3, python-dotenv.
- La configuración usa `SQLALCHEMY_ENGINES = {'default': ...}` (formato de flask-sqlalchemy-lite).
- Flask-Session y bcrypt ya están incorporados. Existe logging de algunos errores; los pendientes de cobertura de eventos y trazabilidad están en el informe de estado.
- **Prohibido**: Flask-Login o cualquier librería que abstraiga el login completo. El login se implementa a mano.
- Servidor de la cátedra: Python 3.14.4, Poetry 2.4.1, PostgreSQL 16, nginx.

## Convenciones de código

- Código, nombres de dominio, docstrings y mensajes en **español** (tablas en plural: `sectores`, `users`, `tipos_menu`, …).
- PEP 8 y **docstrings en todo el código Python** (obligatorio).
- Modelos: heredan de `BaseModel` + mixins de `core/database.py`:
  - `TimestampMixin` → `fecha_creacion`, `fecha_modificacion` (con `onupdate`).
  - `CreationTimestampMixin` → solo `fecha_creacion` (entidades inmutables, por ejemplo logs).
  - `SoftDeleteMixin` → `fecha_eliminacion`, `is_deleted`, `delete()`, `restore()`.
  - Unicidad que respeta el soft delete: índice único parcial `WHERE fecha_eliminacion IS NULL` (ver `Sector`, `User`).
  - Todo modelo nuevo se registra en `core/models/__init__.py` (si no, `reset_db` no lo crea).
- Templates: extienden `layout.html`, definen `title` y `content` y, opcionalmente, `{% set active_page = "<id>" %}` (ids: `home`, `users`, `sectors`, `staff`, `menu_types`, `settings`). Rutas del menú: `/users`, `/sectors`, `/staff`, `/menu-types`, `/settings`, `/profile`, `/logout`.
- Mensajes al usuario: `flash(msg, categoria)` con categorías `info`, `success`, `warning`, `error` (`danger` se mapea a `error`).
- `current_user` en templates sale de `session["user"]` y utiliza `id`, `nombre`, `apellido`, `email`, `rol`, conforme al login actual.
- Git: commits convencionales (`feat(scope): ...`, `fix(...)`), ramas `feature/<nombre>` → `dev` → `main`.

## Modelo de datos (modelo físico v3)

```
usuario            (id, correo_electrónico, contraseña, estado, fecha_creación, fecha_última_modificación, dni, nombre, apellido, id_rol FK)
personal           (id, estado, fecha_creación, fecha_última_modificación, dni, nombre, apellido, id_tipo_de_personal FK, id_tipo_de_menú FK)
rol                (id, nombre)
permiso            (id, código, descripción)
rol_permiso        (id_rol FK, id_permiso FK)                       PK compuesta
sector             (id, nombre, descripción, estado, fecha_creación, fecha_última_modificación)
personal_sector    (id_personal FK PK, id_sector FK)                → personal 0..1 sector; sector 0..N personal
jefe_sector        (id_usuario FK PK, id_sector FK)                 → usuario 0..1 sector; sector 0..N jefes
tipo_de_personal   (id, nombre)
tipo_de_menú       (id, nombre)
tipo_de_comida     (id, nombre)
estado             (id, nombre)                                     estados del pedido
cupo               (id, cantidad_máxima_de_comensales, fecha_creación, fecha_última_modificación, id_sector FK, id_tipo_de_comida FK)
pedido             (id, fecha_creación, fecha_última_modificación, fecha_de_pedido, id_sector FK, id_estado FK, id_usuario FK, id_tipo_de_comida FK)
solicitud          (id, id_pedido FK, id_personal FK, id_tipo_de_menú FK)   → 1 persona dentro de un pedido; el menú se copia de la ficha
autorización       (id, autorizada, fecha, hora, id_solicitud FK, id_usuario FK)   → solicitud 0..1 autorización
entrega            (id, fecha, hora, id_personal FK = quien retira, id_usuario FK = operador del comedor)
solicitud_entrega  (id_solicitud FK PK, id_entrega FK)              → una entrega cubre 1..N solicitudes; una solicitud se entrega a lo sumo una vez
historial_de_operación (id, fecha, hora, id_usuario FK, id_tipo_de_operación FK)
tipo_de_operación  (id, nombre)
```

Relaciones clave del modelo lógico: un pedido es de un sector, un tipo de comida y una fecha, y está conformado por 1..N solicitudes. Cada solicitud corresponde a una persona y conserva su tipo de menú. Un sector define 0..N cupos (uno por tipo de comida).

**¡Importante!**: comprobar siempre la estructura actual de cada entidad directamente en `admin/src/core/models`; el esquema de arriba es una referencia de diseño. En el código actual los usuarios y sectores usan `activo`; Personal conserva `estado`.

### Diferencias entre el modelo físico y el código actual (hay que corregirlas)

- Los pendientes vigentes del modelo se mantienen en el informe inicial: cupos, condición Regular/Excepción, permisos por rol, solicitudes sin entrega, unicidad de autorizaciones y coherencia de referencias.
- `Personal` ya tiene `dni`, índice único parcial y `estado`. Su pertenencia a un único sector está representada por `Personal.sector_id` nullable, sin necesidad de agregar `personal_sector` solo para reproducir el dibujo.
- La asociación entre solicitudes y entregas está representada por `Solicitud.entrega_id` y `Entrega.solicitudes`; puede conservarse ese diseño si se permite NULL hasta la entrega y se cumplen las reglas de trazabilidad y no duplicación. No considerar una tabla intermedia ausente como un faltante funcional por sí solo.
- `jefe_sector` existe como `jefes_sector` en `core/models/jefe_sector.py`, expuesta como `Sector.jefes`.
- Si un modelo tiene una `relationship()` mal configurada, pueden fallar todas las consultas del ORM, porque `core.models` importa todos los modelos juntos. En esta revisión no se reprodujeron fallas de configuración del mapper.

### Patrón de módulo de dominio (ejemplo: `core/sectores/`)

- `validators.py` → `validar_x(...)` devuelve `(datos_normalizados, errores: dict[campo, mensaje])`.
- `queries.py` → solo lecturas con `db.session` + `select()`, sin `commit()`.
- `services.py` → orquesta: valida, chequea reglas (unicidad, jefes válidos), modifica y hace `commit()` (o `rollback()` ante `IntegrityError`). Devuelve `(entidad | None, errores)`. La clave `"general"` en `errores` es para errores que no son de un campo.
- `web/controllers/<modulo>.py` → Blueprint registrado en `web/controllers/__init__.py` (`register_blueprints`) y protegido con `@admin_required` (`web/decorators.py`: 401 sin sesión, 403 si `session["user"]["rol"] != "Administrador"`). Re-renderiza el form con 400 y los errores por campo, o hace `flash` + redirect si salió bien (POST/Redirect/GET). Si la entidad no existe, 404.
- `web/templates/<modulo>/form.html` → un único formulario para alta y edición.
- Nombres de roles: constantes en `core/constants.py` (`ROL_ADMINISTRADOR`, `ROL_JEFE_SERVICIO`, …), que deben coincidir con `roles.nombre` y con lo que el login guarde en `session["user"]["rol"]`.
- `fecha_modificacion` usa `onupdate`, que solo se dispara si cambia alguna columna de la fila. Si solo cambian relaciones (por ejemplo, los jefes), hay que asignarla a mano con `func.now()`.
- **Asociar algo nuevo a un sector** (personal, usuario Jefe, pedido, cupo): obtener el sector con `core.sectores.services.obtener_sector_utilizable(sector_id)`, que rechaza sectores inexistentes, eliminados o inactivos. No usar `get_sector_by_id` para esto.
- **Retiro de sectores**: `retirar_sector` debe hacer baja lógica (`fecha_eliminacion`) si no tiene asociaciones y, si las tiene, desactivarlo. Se deben comprobar jefes, pedidos y personal mediante `Personal.sector_id`; la comprobación de personal continúa pendiente en `queries.tiene_asociaciones`, según el informe inicial.

## Reglas de negocio transversales

- **Autenticación obligatoria** en toda la app privada. La app privada es solo para Administradores. Se verifica el permiso en cada módulo o acción.
- **Permisos** con el patrón `modulo_accion` (`user_index`, `user_new`, `user_update`, `user_destroy`, `user_show`; análogo para `sector_*`, etc.). Roles y permisos pueden cargarse por seed/BD, sin interfaz.
- Usuarios bloqueados no pueden iniciar sesión. Los Administradores no se pueden bloquear.
- Cookies de sesión seguras y con expiración. Las contraseñas nunca se muestran en formularios, listados, logs ni respuestas de la API.
- **Validar en cliente y en servidor**. Los errores se muestran con feedback claro.
- Listados del admin: búsqueda con filtros combinables, orden ascendente o descendente, **paginación del lado del servidor (máx. 25 por página, o el valor configurado en Ajustes)**.
- **Borrado**: no se elimina nada que tenga historial asociado (pedidos, autorizaciones, entregas, personal o usuarios), sino que se desactiva. La desactivación no borra registros históricos.
- Las entidades inactivas (sector, persona) no se usan en asignaciones nuevas, pero siguen visibles en el histórico.
- Los cambios en las fichas (sector o menú de una persona, cupos) **no** modifican pedidos, autorizaciones ni entregas ya registrados.
- Fecha, hora y usuario de las operaciones se completan en el servidor, nunca los manda el cliente.

### Resumen por módulo (Etapa 1)

- **Usuarios**: CRUD con email único. Campos: email, nombre, apellido, DNI, contraseña, activo, rol y sector (este último solo para Jefe de Servicio, que tiene un único sector). Si cambia el rol de un jefe, se quita la asociación con el sector. No se puede asociar un usuario a un sector inactivo. En la edición, la contraseña vacía conserva la actual. Filtros: email, nombre/apellido, DNI, activo, rol, sector. Orden: fecha de creación, apellido/nombre, email.
- **Sectores**: CRUD con nombre único. Campos: nombre, descripción, activo, fechas. Se asignan Jefes de Servicio (en el servidor se valida que existan, que tengan rol Jefe y que no estén en otro sector). No se puede eliminar si tiene personal, usuarios o pedidos (en ese caso, se desactiva). No se puede desactivar con usuarios activos. Filtros: nombre, estado, jefe asignado. Orden: nombre, fecha de creación. Ejemplos para el seed: Medicos Internos, Quirofano, Intendencia, Laboratorio De Guardia, Hemoterapia, Alimentacion, Direccion, Neurocirugia, etc. (lista completa en el docx).
- **Personal**: CRUD + importación CSV (informa procesados, importados y rechazados con el motivo). DNI único. El Personal Fijo tiene un único sector y el Residente no tiene sector (puede pedirse desde cualquier sector). Cada persona tiene un menú predeterminado. Filtros: DNI, nombre/apellido, sector, tipo, estado. Orden: apellido/nombre, DNI, fecha de creación.
- **Cupos** (API, Servicio de Alimentación): por sector y tipo de comida, cantidad > 0. No pueden coexistir dos cupos vigentes para el mismo par sector/comida, ni crearse para un sector inactivo. Las personas cargadas hasta llenar el cupo son *Regulares* y las que exceden son *Excepción*. El menú no afecta el cupo.
- **Ajustes**: elementos por página, modo mantenimiento y su mensaje. Solo los edita el Administrador.
- **Layout**: ya implementado en `templates/layout.html` (sidebar con sección activa, topbar con usuario y menú de cuenta, mensajes flash).

## API (Etapa 1, la consume Vue en la Etapa 2)

JSON sobre HTTP con token Bearer. Fuera del login, todo devuelve **401 antes que cualquier otra regla**, y el permiso por rol se verifica en el propio endpoint. Códigos estándar: 400 para datos inválidos, 401, 403, 404, 409 para conflictos o duplicados. El sector del Jefe de Servicio **siempre se toma del usuario autenticado**, nunca del cliente.

Endpoints guía (pueden ajustarse):

- `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me`
- `GET /api/sectors[?estado=activo|todos]`, `GET /api/sectors/{id}` (Alimentación y Comedor; el Jefe recibe 403), `GET /api/sectors/{id}/personnel`
- `GET /api/menu-types`, `GET /api/personnel-types`, `GET /api/configuration`
- `GET|POST /api/personnel`, `GET|PUT|DELETE /api/personnel/{id}`
- `GET|POST /api/requests`, `GET|PUT|DELETE /api/requests/{id}` (Jefe de Servicio; solo se modifican pedidos en estado confirmado)
- `GET /api/authorizations`, `GET|PUT /api/authorizations/{id}`, `POST /api/authorizations/{id}/reject`
- `GET|POST /api/quotas`, `GET|PUT /api/quotas/{id}`
- `GET /api/authorized-meals`, `GET /api/authorized-meals/{person_id}`
- `GET|POST /api/deliveries`, `GET /api/deliveries/{id}`, `GET /api/deliveries/summary`
- `GET /api/summaries/{requests,authorizations,deliveries}`

El detalle de roles, entradas, salidas y errores de cada endpoint está en `Etapa1_Trabajo Integrador_2026.docx`.

## Requisitos técnicos del enunciado

- Python, JS, HTML5 semántico, CSS3 (se permite Bootstrap, Bulma o Tailwind) y PostgreSQL, en MVC.
- Todo el acceso a la BD pasa por SQLAlchemy (nada de SQL crudo con datos del usuario).
- Diseño responsive con tres cortes: < 767px, 768–1024px, > 1025px.
- Logging básico de eventos y errores.
- Dependencias con versiones definidas en `pyproject.toml` (Poetry) y `package.json`.

## Arquitectura del proyecto

La aplicación utiliza una separación inspirada en MVC.

### `src/core`

Contiene el dominio de la aplicación, las reglas de negocio y el acceso a
persistencia.

El código dentro de `core`:

- NO debe importar `request`, `session`, `redirect`, `render_template` ni otros
  objetos HTTP de Flask.
- NO debe generar HTML.
- NO debe depender de formularios.
- Debe poder probarse independientemente de una petición HTTP.

### `src/core/models`

Contiene exclusivamente los modelos SQLAlchemy que representan las entidades
persistidas.

Los modelos pueden definir:

- columnas;
- relaciones;
- restricciones;
- propiedades relacionadas con la entidad.

No deben contener lógica HTTP ni presentación.

### `queries.py`

Contiene operaciones de lectura sobre la base de datos.

Ejemplos:

- obtener un usuario por ID;
- buscar un sector por nombre;
- listar usuarios;
- filtrar sectores;
- realizar consultas paginadas.

Las funciones de `queries.py` no deben realizar `commit()`.

### `services.py`

Contiene operaciones de negocio que modifican estado.

Ejemplos:

- crear usuario;
- modificar sector;
- bloquear usuario;
- cambiar rol;
- eliminar una entidad.

Los servicios:

1. reciben datos ya extraídos del request;
2. validan reglas de negocio;
3. utilizan `queries` y los modelos;
4. realizan la operación;
5. controlan la transacción cuando corresponda;
6. devuelven un resultado entendible por el controlador.

### `validators.py`

Contiene validaciones reutilizables del dominio.

No reemplaza las restricciones de integridad de la base de datos.

Las validaciones de aplicación y las restricciones de base de datos son
complementarias.

---

## Capa web

### `src/web/controllers`

Contiene los Blueprints correspondientes a la aplicación HTML/Jinja.

Un controlador debe limitarse principalmente a:

1. interpretar el request;
2. convertir los datos recibidos;
3. verificar autenticación/autorización;
4. invocar una operación de `core`;
5. traducir el resultado a una respuesta HTTP;
6. renderizar un template o redirigir.

No debe contener consultas SQL ni reglas complejas de negocio.

### `src/web/api`

Contiene los Blueprints que exponen la API JSON.

La API utiliza la misma lógica de `core` que la aplicación HTML.

No se deben duplicar reglas de negocio entre `controllers` y `api`.

Ejemplo:

```
HTML ─────┐
          ├──> core.users.services.crear_usuario(...)
API ──────┘
```

### `src/web/templates`

Contiene solamente presentación.

Los templates pueden:

- mostrar datos;
- recorrer colecciones;
- mostrar errores;
- decidir qué componentes visuales mostrar.

Los templates NO deben:

- ejecutar consultas;
- modificar la base de datos;
- implementar reglas de negocio;
- considerarse un mecanismo de autorización.

Ocultar un botón no reemplaza una validación de permisos en el servidor.

---

## Dependencias entre capas

La dirección esperada de las dependencias es:

```
HTTP Request
     │
     ▼
Controller / API
     │
     ▼
Core / Services
     │
     ├────► Queries
     │
     ▼
   Models
     │
     ▼
PostgreSQL
```

Para respuestas HTML:

```
Controller
     │
     ▼
  Template
     │
     ▼
HTTP Response
```

No debe existir una dependencia en sentido contrario desde `core` hacia `web`.

---

## Autenticación y autorización

La autenticación se implementa manualmente utilizando sesiones.

No utilizar `flask-login`.

Las sesiones se almacenan del lado del servidor utilizando Flask-Session.

La autenticación responde a:

> ¿Quién es el usuario?

La autorización responde a:

> ¿Puede este usuario realizar esta operación?

Todas las operaciones restringidas deben validar permisos en el backend.

---

## Base de datos

La aplicación utiliza:

- PostgreSQL;
- SQLAlchemy como ORM.

Las restricciones importantes deben protegerse también en la base de datos
cuando sea posible.

Ejemplos:

- correo de usuario único;
- nombre de sector único;
- claves foráneas;
- campos obligatorios.

Una validación previa en Python NO reemplaza una restricción de integridad.

---

## Transacciones

Las operaciones que modifican datos deben representar una unidad de trabajo.

Ante un error:

```
rollback
```

Ante una operación exitosa:

```
commit
```

No realizar commits parciales si una única operación de negocio necesita
modificar varias entidades.

---

## Convenciones importantes

- Los nombres de módulos Python utilizan `snake_case`.
- Los Blueprints se organizan por módulo funcional.
- Los templates reflejan la organización de los controladores.
- No duplicar reglas de negocio.
- No colocar secretos en el repositorio.
- No versionar `.env`.
- Sí versionar `.env.example`.
- Sí versionar `pyproject.toml` y `poetry.lock`.
- No versionar `.venv`.
- Preferir `url_for()` a escribir URLs manualmente en templates.
- Validar siempre en servidor aunque exista validación HTML/JavaScript.
- Después de un POST exitoso que modifica datos, preferir POST/Redirect/GET.

## Commit Types Cheatsheet

**Before suggesting a commit type, think carefully about what the change actually does.** Do not default to `feat`. Use `fix` for behavior corrections, `refactor` for restructuring without behavior changes, `style` for cosmetic/formatting only, etc.

Use this reference when creating git commits:

- **feat** – New feature or functionality
- **fix** – Fix a bug in production code
- **perf** – Performance improvements
- **refactor** – Code restructuring without behavior change
- **style** – Formatting and cosmetic changes only
- **test** – Adding or modifying tests
- **docs** – Documentation changes
- **build** – Build process or dependencies (production)
- **ci** – CI/CD configuration changes
- **chore** – Maintenance tasks (dev dependencies, .gitignore, etc.)
- **revert** – Revert a previous commit

Examples:
```
feat(ui): add dark mode toggle
fix: correct null pointer handling
refactor: extract utility functions
chore: organize project structure
```

> When asked for a commit message, always follow this standard: `type(scope): description` in lowercase Spanish.

---
