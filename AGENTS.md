# AGENTS.md — Proyecto Ludovica (Grupo 23)

Referencia general del proyecto. Las historias de usuario puntuales se pasan en cada tarea; este archivo describe el contexto, la arquitectura, el modelo de datos y las reglas transversales.

## Criterios de evaluación: referencia central y cumplimiento obligatorio

**Toda evaluación del código y del estado del proyecto debe contrastarse, en primer lugar, con los 39 criterios de esta rúbrica. Es imperativo cumplir completamente todos los ítems correspondientes al alcance de la entrega.** La rúbrica se utiliza junto con el DOCX de la consigna y las historias de usuario: la tabla no reemplaza sus reglas de negocio ni permite omitir requisitos que no tengan una fila propia.

Fuente: [CRITERIOS PS.xlsx](CRITERIOS%20PS.xlsx), hoja **Hoja 1**, tabla **B5:H44**. Título original: **RÚBRICA DE EVALUACIÓN Y VERIFICACIÓN DE PROYECTOS**. Subtítulo: *Sistema de auditoría de calidad, cumplimiento y verificación integral por etapas*.

Se transcriben los 39 criterios, categorías, escalas de logro y puntajes de la planilla, cuya suma máxima es **100.0 puntos**. Las columnas **Verificado** y **Puntaje Obtenido** conservan los valores originales del archivo: todos están en 0. El resumen de origen muestra **✔ 0 de 39**, **0.0 / 100.0 pts** y **calificación final 0 %**. Estos valores son el estado inicial de la planilla; **no son una calificación del proyecto actual**. La columna Nivel de Logro enumera las opciones de evaluación, no un resultado seleccionado.

### Tabla completa de la rúbrica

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

### Uso obligatorio en evaluaciones y cambios

1. Antes de ejecutar comandos, identificar los criterios `CRI-XX` afectados por la tarea y contrastarlos con el código actual y los pendientes. Esta comprobación forma parte de la reevaluación exigida en la sección siguiente.
2. En una evaluación integral, recorrer los **39 ítems**, sin omitir backend, frontend, validaciones, permisos, datos históricos o integración. Para cada criterio, registrar estado (**cumple**, **parcial**, **no cumple** o **no verificado**), evidencia concreta, forma de comprobación y lo que falta. Si una tarea revisa solo un módulo, declarar ese alcance y no presentar el resultado como una evaluación integral.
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

## Informe del estado actual y pendientes — auditoría integral 12/10/2026

### Alcance y fuentes

Revisión del commit **9eb712a** (`dev`), con el árbol de trabajo limpio al comenzar. Este informe reemplaza el estado y los pendientes anteriores; las verificaciones del 10/10, 11/10 y del alta de pedidos del 12/10 se conservan abajo como evidencia histórica, no como una certificación vigente.

Se contrastaron los **39 criterios** de `CRITERIOS PS.xlsx`, hoja **Hoja 1**, rango **B5:H44**, y la consigna actualmente disponible: [Etapa1_Trabajo Integrador_2026.pdf](Etapa1_Trabajo%20Integrador_2026.pdf), **36 páginas**. El DOCX referido en revisiones anteriores ya no está presente en el workspace. Las páginas 7–21 definen administración y reglas generales; 21–34, la API; 35–36, los requisitos técnicos. Los 39 criterios y sus puntajes originales se conservan íntegros; no se asigna puntaje ni porcentaje de avance.

**La Etapa 1 sigue incompleta.** La separación entre administración HTML y API JSON está implementada, y hay una base funcional de usuarios, sectores, personal, CSV, autenticación, catálogos y configuración. Se incorporó el alta periódica de pedidos y la clasificación inicial Regular/Excepción. Faltan el resto del CRUD de pedidos, la gestión de cupos, autorizaciones, comidas autorizadas, entregas y resúmenes; además, el esquema PostgreSQL instalado todavía no permite persistir el nuevo circuito.

La Etapa 1 incluye **administración Flask/Jinja y API operativa**. Solo las pantallas Vue corresponden a Etapa 2. Por eso CRI-31 a CRI-39 son aplicables ahora. Los CRUD de catálogos de personal/menú son opcionales según las páginas 18–19; sus consultas API son obligatorias. Un enlace a un módulo opcional debe funcionar o retirarse.

### Comprobaciones realizadas y límites

- **Suite actual:** `poetry run pytest -q -p no:cacheprovider --tb=short`: **166 pruebas aprobadas**, **22 avisos** preexistentes de deprecación de `Result.tuples()` en consultas de sectores. Usa SQLite en memoria y una SQLite temporal para revocación entre instancias; no prueba concurrencia ni migración PostgreSQL.
- **Pruebas adicionales sin archivos de test nuevos:** cliente Flask y servicios en SQLite aislado para filtros combinados, los seis órdenes de usuarios y los cuatro de sectores, paginación, sesiones anteriores a cambios de rol, bajas con asociaciones, contraseña larga, IDs fuera de rango, edición de personal y conservación de snapshots.
- **PostgreSQL real:** inspección de tablas, columnas, índices, restricciones y conteos mediante transacciones `BEGIN READ ONLY`/`ROLLBACK`. También se ensambló un cliente Flask de lectura **sin ejecutar `create_app()` ni `ensure_created()`**, con `default_transaction_read_only=on` verificado. Nueve GET de autenticación, configuración, catálogos, sectores y personal respondieron **200 JSON** usando un usuario vigente de Comedor y un token de prueba del cliente aislado. No equivale a probar el despliegue ni login/logout escritos en esa base.
- **Inspección estática:** rutas, controllers, servicios, queries, validadores, modelos, seed, templates, CSS, documentación, AST y tags. `black --check --quiet admin/src` devuelve código 1 sin reformatear. Hay 76 archivos Python de aplicación, 38 funciones/clases sin docstring, 45 módulos sin docstring y 228 líneas de más de 79 caracteres; estos conteos son indicadores, no una auditoría PEP 8 exhaustiva.
- **No se ejecutó** POST/PUT/DELETE contra PostgreSQL, seed, reset, DDL, migración ni pruebas de concurrencia. No se modificó código, tests, templates, configuración ni README. Solo se actualiza este archivo.
- Las comprobaciones HTML usan respuestas del cliente Flask, no un navegador: validación JavaScript, interacción, accesibilidad y adaptación visual a las tres resoluciones siguen **sin verificación ejecutada**. El CSS contiene cortes de 768 y 1025 px, pero su existencia no certifica la presentación.

### Diferencias confirmadas entre PostgreSQL y ORM — bloqueo de integración

PostgreSQL **16.11** tiene **20 tablas y 91 columnas**; el metadata actual tiene **20 tablas y 93 columnas**. Tener las mismas tablas no significa que el esquema sea compatible.

| Elemento | ORM actual | PostgreSQL instalado | Consecuencia |
| --- | --- | --- | --- |
| `pedidos.programacion_id` | Columna nullable y FK a `programaciones_pedidos`. | No existe. | No se pueden guardar/consultar pedidos con el modelo actual como si la migración estuviera aplicada. |
| `solicitudes.estado` | Booleano NOT NULL: False = Regular, True = Excepción. | No existe. | La consulta que cuenta solicitudes previas y la persistencia de la clasificación son incompatibles con la base instalada. |
| `solicitudes.entrega_id` | Nullable; permite solicitar antes de entregar. | NOT NULL. | La persistencia de solicitudes pendientes con `entrega_id=None` sería rechazada. |
| Cupos | Modelo y seed idempotente existentes; falta CRUD. | Tabla vacía; faltan 28 pares sector activo/comida. | La creación requiere cupo positivo y actualmente rechaza su ausencia; sembrar cupos por sí solo no corrige las columnas anteriores. |
| Restricciones del circuito | Cupos/solicitudes/autorizaciones sin todas las restricciones necesarias. | Sin UNIQUE sector/comida en cupos, sin CHECK cantidad positiva y sin UNIQUE por solicitud en autorizaciones. | Hay que completar reglas e integridad, no solo alinear nombres de columnas. |

`ensure_created()` crea tablas faltantes, **no altera tablas existentes**. No hay una migración versionada encontrada en los archivos Python/SQL inspeccionados. Las incompatibilidades se confirmaron mediante metadata y consultas de solo lectura; **no se ejecutó una creación real de pedido en PostgreSQL** para provocar el fallo.

Datos actuales de solo lectura: 8 usuarios, 8 sectores, 6 personas, 3 pedidos, 1 solicitud, 0 cupos, 0 programaciones y 4 operaciones. Hay **3 Residentes con sector asignado** y **2 pedidos sin solicitudes**. Los catálogos contienen los dos tipos de personal, tres menús y cuatro comidas. Los estados son `Pendiente/Aprobado/Rechazado`, mientras el contrato operativo habla de confirmado/autorizado/rechazado. Los 26 registros de permisos y 4 operaciones existentes no prueban autorización por acción ni trazabilidad de operaciones reales.

### Evaluación de los 39 criterios

Los estados se refieren al criterio completo de la entrega. Una funcionalidad comprobada en SQLite puede seguir parcial por integración, pantallas o reglas faltantes. **Cumple** indica evidencia suficiente del texto concreto del criterio, sin certificar despliegue, concurrencia o aspectos externos no comprobados.

| ID | Estado | Evidencia concreta y forma de comprobación | Falta o límite de la comprobación |
| --- | --- | --- | --- |
| CRI-01 | parcial | Inspección AST/estilo de `admin/src`; Black en modo check falla; tabs de indentación en `core/pedidos/queries.py` y `validators.py`, más líneas largas y convenciones dispares. | Revisar PEP 8 de todo el código y unificar formato sin confundir Black con todos los requisitos de estilo. |
| CRI-02 | parcial | AST identifica 38 funciones/clases sin docstring y 45 módulos sin docstring; ejemplos: `create_app`, helpers/decoradores y modelos. Los nuevos servicios de pedidos sí documentan sus funciones principales. | Completar y revisar docstrings, incluida coherencia de documentación antigua de sectores. |
| CRI-03 | parcial | Templates de usuarios, sectores, login y ajustes tienen required, tipos, longitudes y JS para confirmación/sector; CSV requiere archivo. Inspección de atributos y render con Flask. | No hay formularios CRUD HTML de personal; nombres/apellidos no validan formato completo; JS y tres resoluciones no se probaron en navegador. |
| CRI-04 | parcial | Validadores separados en auth/users/sectores/personal/configuración/pedidos. Pruebas de login y filtros inválidos pasan. Sondas reproducen `ValueError` al crear usuario con contraseña de 73 bytes y `OverflowError` con `rol_id` enorme en filtro HTML; API acepta nombres/apellidos numéricos. | Validar formato, tipos, rango y longitud en todos los caminos; trasladar filtros de usuarios y confirmación HTML a validadores reutilizables; controlar excepciones y transacciones. |
| CRI-05 | cumple | Inspección y HTML renderizado muestran header/nav/main/footer, secciones, formularios con labels y tablas con `th scope`; templates privados extienden layout. | Comprobación de semántica estructural; no certifica accesibilidad ni diseño visual responsive. |
| CRI-06 | parcial | `core/pedidos/services.py` registra errores inesperados con logging; el controller de usuarios registra errores de baja y Flask maneja errores HTTP. Inspección de llamadas a logger. | Faltan eventos relevantes y cobertura consistente de errores; no hay prueba de configuración/persistencia de logs en despliegue. |
| CRI-07 | parcial | Base Jinja compartida, navegación activa, nombre/logo, nombre/apellido, perfil y logout presentes; GET privados renderizados y suite HTML pasa. | Personal solo muestra importación; `/menu-types` sigue enlazado y da 404; layout busca `current_user.role` cuando sesión guarda `rol`; interacción/responsive no probados. |
| CRI-08 | cumple | Layout/login usan `get_flashed_messages(with_categories=True)` con información, éxito, advertencia y error; suite de usuarios, sectores y ajustes verifica mensajes en HTML. | Mecanismo confirmado por Flask; no se verificó visualmente el cierre de mensajes por JavaScript. |
| CRI-09 | parcial | CRUD HTML `/users`, validadores, hashes, email/DNI únicos y asociación Jefe–sector; índices PostgreSQL y suite de usuarios comprobados. | Alta no cubre flush/asociación con su try de IntegrityError; contraseña >72 bytes falla; alta fuerza activo=True; baja no consulta todo el historial ni rechaza eliminados. |
| CRI-10 | cumple | `users/queries.py:listar_usuarios` combina email, nombre/apellido, DNI, activo, rol y sector. Sonda GET HTML aplicó los seis filtros y encontró solo el usuario esperado; suite existente también cubre filtros. | Funcionalidad con valores válidos; los errores de entrada del controller se registran en CRI-04. |
| CRI-11 | cumple | Listado HTML y servicio paginan con configuración; sonda separó páginas de dos usuarios y comprobó email, apellido/nombre y fecha, cada uno asc/desc. Enlaces conservan los filtros por `page_url`. | Comprobado mediante cliente Flask/SQLite; no se certifica comportamiento bajo cambios concurrentes entre páginas. |
| CRI-12 | cumple | Suite verifica bloquear/desbloquear y protección del Administrador en bloqueo y edición. Sondas de login HTML/API con usuario bloqueado obtuvieron 403; bcrypt valida credenciales antes de ingresar. | Una sesión HTML ya iniciada no se revalida: riesgo distinto registrado en CRI-14 y CRI-30. Operaciones sobre eliminados siguen pendientes en usuarios. |
| CRI-13 | no cumple | `Permiso` solo tiene id/descripcion, `Rol` no relaciona permisos; seed incluye códigos en descripcion, pero decoradores solo comparan nombre del rol. PostgreSQL tiene 26 permisos sin asociación rol–permiso. | Implementar y aplicar `modulo_accion` en cada operación; los controles por rol existentes no sustituyen este patrón. |
| CRI-14 | parcial | Login manual bcrypt, Flask-Session, cookies HttpOnly/SameSite, una hora, logout y Secure/secreto de entorno en producción. Suite y sondas de login/restricción prueban flujo normal. | Sonda: admin cambia su rol por el formulario y su sesión anterior sigue autorizada; bloqueo directo también deja sesión con acceso. Falta revalidar identidad vigente, revisar expiración efectiva y probar HTTPS/despliegue. |
| CRI-15 | parcial | CRUD HTML en `controllers/sectores.py`, campos y unicidad de nombre; índice `lower(nombre)` en PostgreSQL; suite valida edición/altas inválidas y render. | La baja incumple la regla de personal asociado (CRI-18); completar aceptación de todas las operaciones y conflictos reales antes de certificar el módulo completo. |
| CRI-16 | cumple | Servicios validan existencia, rol Jefe y exclusividad; tests asignan varios jefes y rechazan rol incorrecto/otro sector. UI deshabilita asociaciones inválidas. PK `jefes_sector.usuario_id` garantiza sector único en PostgreSQL. | No se ejecutó concurrencia real, pero la restricción estructural fue inspeccionada; no hay puntaje asignado. |
| CRI-17 | cumple | Query/validator/controller soportan nombre, activo y jefe; sonda HTML combinó los tres. Páginas verificadas y cuatro combinaciones nombre/fecha asc/desc dieron el orden esperado. | Cliente Flask y SQLite; revisión visual de filtros/paginación pendiente. |
| CRI-18 | parcial | Prohibición de desactivar con jefes activos y conservación de asociaciones probadas por suite. Sonda de retiro con solo personal devolvió 302 y dejó sector eliminado lógicamente, todavía activo. `tiene_asociaciones` solo contempla jefes/pedidos. | Incluir Personal, revisar cupos/programaciones y controlar conflictos del retiro; no retirar este pendiente porque los tests de jefes pasen. |
| CRI-19 | parcial | Servicios/API tienen DNI único, menú, estado, sector y reglas Fijo/Residente; FK e índice de DNI PostgreSQL inspeccionados. Alta/edición/baja e intercambio Fijo→Residente comprobados en SQLite. | Falta CRUD HTML del Administrador; semilla/base conservan tres Residentes con sector. Completar aceptación e integridad del módulo. |
| CRI-20 | cumple | Tablas independientes tipos_personal/tipos_menu, FK en Personal/Solicitud, seed y catálogos reales 2/3. Sonda comprobó menú asociado a ficha y snapshot histórico que no cambió al editarla. | Cumple la separación de catálogos; no significa que los datos Residentes/sector del seed sean válidos para CRI-19. |
| CRI-21 | parcial | API y queries filtran DNI, nombre/apellido, sector, tipo y estado; orden/paginación presentes. Sonda combinó filtros y verificó páginas; suite verifica alcance del Jefe. | No hay listado/búsqueda HTML de personal para Administrador; completar aceptación de todos los órdenes/estados y resolver lectura temporal declarada. |
| CRI-22 | cumple | Formato CSV de siete columnas documentado en pantalla; `importar_personal_csv` valida por fila y devuelve procesados/importados/rechazados con motivo. Suite cubre éxito/parcial/cabecera/Residente y render del informe. | Pruebas ejecutadas aisladas; no se importaron archivos a PostgreSQL ni se probó carga extrema en navegador. |
| CRI-23 | parcial | Baja con solicitudes/entregas solo desactiva y mantiene registros; suite y sonda conservan históricos. POST de pedidos rechaza inactivos en tests; ficha permanece consultable. | Integración del circuito en PostgreSQL bloqueada por esquema; no hay listado/detalle de pedidos históricos ni entregas operativo. |
| CRI-24 | parcial | Modelo Cupo y seed existen; prueba idempotente de cantidad 25 por sector activo/comida pasa. | Faltan CRUD, servicios, endpoints, fechas de creación/modificación y permisos de gestión; PostgreSQL tiene cero cupos. |
| CRI-25 | parcial | Seed excluye sectores inactivos/eliminados; alta de pedidos exige sector activo y cupos positivos existentes. FKs inspeccionadas. | No hay validador/servicio de alta y modificación de cupos, ni CHECK cantidad>0 ni unicidad sector/comida. |
| CRI-26 | no cumple | No hay Blueprint `/api/quotas` ni módulo de búsquedas de cupos. Inventario de rutas y archivos. | Implementar filtros sector/comida, orden por sector y paginación configurable, con permisos de cada rol. |
| CRI-27 | no verificado | Clasificación se almacena en Solicitud; sonda de cambio directo del Cupo en SQLite no alteró los booleanos existentes. | No existe la modificación de cupos de la aplicación ni el circuito autorizado/entregado: el cambio directo no permite certificar el requisito completo. |
| CRI-28 | parcial | Usuarios, sectores y personal leen `obtener_elementos_por_pagina()`; tests y sondas de cliente prueban tamaños 1/2 y navegación. Catálogos completos son la excepción explícita del contrato. | Aplicar/comprobar configuración en los listados operativos aún pendientes, sin certificar todos los listados futuros por estos tests. |
| CRI-29 | cumple | Settings persiste mantenimiento/mensaje; hook Bearer devuelve 503 con mensaje y mantiene auth/config disponibles. Suite de mantenimiento pasa para los tres roles y comprueba 401 antes de mantenimiento. | Admin queda disponible para restaurar el sitio. Verificación cliente Flask; sin frontend Vue ni despliegue. |
| CRI-30 | parcial | Settings usa admin_required y rechaza sesiones operativas nuevas. | Sonda real de formulario: admin se cambia a Comedor, conserva sesión previa y POST /settings guarda 13 con HTTP 302. Falta verificar rol vigente antes de modificar configuración. |
| CRI-31 | cumple | Suite de Bearer/login/me/logout, expiración, firma ajena, claims inválidos, usuario bloqueado/eliminado y revocación persistida entre dos instancias pasa; me incluye sector. Tabla tokens_revocados existe y GET me responde 200 en lectura PostgreSQL. | No se ejecutó logout/escritura ni login de despliegue en PostgreSQL; no confundir cliente aislado con servidor publicado. |
| CRI-32 | parcial | Todas las operaciones API registradas, incluido POST requests, rechazan falta de token/cookie sola con 401 JSON; controles por rol, 400/403/404/409/405/413 probados. | Sonda de IntegrityError al editar personal devuelve 400 aunque es conflicto (debería 409). Nuevo circuito incompatible con esquema instalado y familias aún ausentes; ampliar casos de conflicto y rollback. |
| CRI-33 | cumple | GET sectores activos/todos y detalle inactivo, catálogos y configuración con Bearer/roles probados en suite. GET de estas familias respondió 200 JSON en PostgreSQL READ ONLY con Comedor. | Las consultas de lectura no prueban el despliegue completo; catálogos administrativos opcionales no implementados. |
| CRI-34 | parcial | CRUD API con Jefe/Alimentación, alcance de sector+Resident(es), residentes exclusivos de Alimentación, DNI 409 y bajas históricas; suite más edición válida y conservación de menú en sonda. | `fecha` del personal de sector se valida pero no se aplica; conflictos pueden ser 400; falta completar integración histórica y aceptación de ediciones/bajas en PostgreSQL. |
| CRI-35 | parcial | POST requests crea programación/pedidos/solicitudes, periodicidades, sector autenticado, personal activo/Fijo/Residente, snapshot y duplicados; 12 pruebas focalizadas incluidas en la suite y sonda de alta 201. | GET/listado/detalle/PUT/DELETE inexistentes; no hay restricción por estado para editar/retirar porque esas operaciones faltan. Esquema y cupos actuales bloquean uso real; concurrencia sin verificar. |
| CRI-36 | parcial | Alta guarda False Regular/True Excepción por comida/fecha según cupo y consumo previo; tests prueban cupo 1 y altas sucesivas. | Falta recálculo al modificar pedido; solicitudes.estado no existe en PostgreSQL; verificar locks/transacciones concurrentes y cuota única. |
| CRI-37 | no cumple | Modelo y datos de autorización existen, pero no servicios ni endpoints registrados de autorización/rechazo/listado/detalle. | Implementar revisión nominada individual/masiva, cantidades separadas, operador/timestamp servidor y una autorización por solicitud. Modelo permite fecha/user NULL y duplicados. |
| CRI-38 | no cumple | Entrega tiene fecha/usuario y vínculos, pero no API de comidas autorizadas/entregas ni responsable efectivo del retiro. | Consultas, retiro individual/grupal, autorización previa, unicidad concurrente de entrega por comida y fecha/hora/usuario servidor; diseño de responsable y restricciones. |
| CRI-39 | no cumple | No hay `/api/summaries/*` ni `/api/deliveries/summary`. Inventario de rutas y módulos. | Implementar filtros, períodos, agrupamientos y totales pedidos/autorizados/entregados separados, con alcance del Jefe. |

### Estado comprobado por módulo y rutas

| Módulo | Funcionalidad existente | Trabajo que permanece |
| --- | --- | --- |
| Autenticación | HTML admin con sesión; API operativa Bearer, me con sector y revocación persistida. | Revalidar sesión HTML y permisos por acción; comprobar despliegue/expiración real. |
| Usuarios | Panel `/users`, altas/edición/listado/bloqueo/baja, validadores y filtros. No está en API. | Historial de baja, límites de contraseña/IDs, flush bajo try/rollback y coherencia de activo al crear. |
| Sectores | Gestión Jinja `/sectors`; API JSON GET lista/detalle/personal; jefes, filtros y paginación. | Retiro con personal y otras asociaciones, transacciones y revisión visual. |
| Personal | CRUD API, alcance de roles, filtros, detalle y CSV admin en `/staff`. | CRUD/listado HTML, fecha efectiva, datos del seed, conflictos y aceptación PostgreSQL. |
| Ajustes | Formulario, paginación y mantenimiento con mensaje; API de lectura. | Exclusividad según rol vigente de la sesión y aplicación a listados nuevos. |
| Catálogos | Tablas/seed, consultas JSON completas protegidas y FK. | Retirar/implementar enlace HTML opcional roto; no exigir CRUD opcional como condición de entrega. |
| Cupos | Modelo y seed idempotente probado en SQLite. | Aplicación CRUD/búsquedas/permisos, timestamps, restricciones y poblar tras migración; tabla real vacía. |
| Pedidos | Solo `POST /api/requests`, contrato de personas comunes a comidas y programación periódica. | Migración instalada, cupos, resto de CRUD, recálculo y concurrencia. |
| Autorizaciones/entregas/resúmenes | Modelos y una muestra del seed. | Servicios, endpoints y circuito completo: modelos/datos no sustituyen funcionalidad. |

API registrada: auth (login/logout/me), configuration GET, menu-types GET, personnel-types GET, sectors GET/lista/detalle/personal, personnel GET/POST/GET individual/PUT/DELETE y **requests POST**. Todas devuelven JSON y usan Bearer, salvo login y preflight CORS que no ejecuta negocio. El panel Jinja conserva sesiones. No volver a registrar HTML dentro de `/api`.

No están implementados `GET /api/requests`, `GET|PUT|DELETE /api/requests/{id}`, `/api/quotas`, `/api/authorizations`, `/api/authorized-meals`, `/api/deliveries` ni `/api/summaries/*`. Una respuesta 401 del guard global a una URL inexistente **no demuestra que su endpoint exista**; la revisión usó el registro de rutas y los archivos.

### Pendientes obligatorios, por prioridad

#### P0 — compatibilidad e integridad antes de usar el nuevo circuito en la base instalada

- [ ] **Migración aditiva del esquema (CRI-23, CRI-32, CRI-35, CRI-36):** agregar `pedidos.programacion_id` y su FK, `solicitudes.estado` con backfill explícito y volver nullable `solicitudes.entrega_id`. Comprobar datos previos, índices/cardinalidades y compatibilidad final contra metadata. No reemplazar esto por reset ni por `ensure_created()`.
- [ ] **Datos iniciales válidos (CRI-19, CRI-24, CRI-25, CRI-35):** después de migrar, corregir tres Residentes con sector y los pedidos históricos sin nominación, definir correspondencia de estados y poblar cupos válidos. Hoy faltan 28 pares sector activo/comida. El seed nuevo de cupos ya existe/probó idempotencia; no mantener su implementación como ausente ni ejecutarlo a ciegas sobre esquema viejo.
- [ ] **Integridad del circuito (CRI-24 a CRI-27, CRI-35 a CRI-38):** cantidad positiva y unicidad del cupo, unicidad/cardinalidad de solicitudes y autorizaciones, y entrega única por comida autorizada. Elegir restricciones compatibles con el modelo adoptado y probar concurrencia PostgreSQL. Los locks de cupo de la creación ya existen; falta verificar su comportamiento real.

#### P1 — seguridad y reglas de los módulos disponibles

- [ ] **Sesiones HTML vigentes (CRI-13, CRI-14, CRI-30):** recuperar en cada petición el usuario actual desde la base, rechazar bloqueado/eliminado y revisar su rol actual. Actualizar/invalidar sesión al cambiar rol o perfil. La sonda por formulario demuestra que una sesión vieja de admin modifica ajustes aun con rol Comedor.
- [ ] **Permisos por acción (CRI-13):** definir código estable y asociación rol–permiso; aplicarlos en controllers HTML y API. Los códigos del seed en `Permiso.descripcion` y los controles por nombre de rol actuales no completan este requisito.
- [ ] **Usuarios: entradas y transacciones (CRI-03, CRI-04, CRI-09):** límite bcrypt de 72 bytes también en alta/edición, rango de IDs/DNI en filtros, formato de nombres y conversión segura; validar filtros fuera del controller. Meter flush/asociación/commit del alta dentro del manejo de IntegrityError con rollback. Revisar estado inicial ofrecido por el formulario.
- [ ] **Baja y bloqueo de usuarios con historial (CRI-09, CRI-12):** comprobar pedidos, autorizaciones, entregas y operaciones; desactivar sin ocultar registros históricos. Sonda elimina lógicamente un operador con entrega y lo deja activo; otro bloqueo sobre el ya eliminado aún cambia su estado sin error.
- [ ] **Retiro de sectores (CRI-18):** sumar Personal a `queries.tiene_asociaciones`, revisar cupos/programaciones y conservar asociaciones/históricos; corregir docstring que niega el sector de Personal. Sonda confirmó baja lógica de sector activo con personal; no es solo un pendiente de tests.
- [ ] **Errores API (CRI-04, CRI-32, CRI-34):** devolver 409 para conflicto de edición de personal, conservar rollback y unificar errores. La sonda de commit fallido devuelve 400 JSON; el apellido original sí se conserva después del rollback. Mantener 401 antes de negocio y protección Bearer ya comprobadas.
- [ ] **Personal y consulta por fecha (CRI-19, CRI-21, CRI-34):** completar listado, detalle, alta, edición y baja HTML del Administrador; `/staff` hoy es solo importación. Definir el significado/documentación de `fecha` del endpoint por sector y aplicarlo o explicitar el alcance actual; no simular asignaciones históricas inexistentes.
- [ ] **Frontend privado (CRI-03, CRI-05, CRI-07, CRI-08):** conectar o retirar `/menu-types`, usar `current_user.rol`, completar formatos/validaciones de cliente y revisar navegación, mensajes y los tres tamaños en navegador. Los templates existentes y sus cortes CSS no certifican esa prueba visual.

#### P2 — completar las funcionalidades operativas de Etapa 1

- [ ] **Cupos (CRI-24 a CRI-27):** servicios/queries/validadores, CRUD API, timestamps, cantidad/sector válidos, unicidad, filtros, orden y paginación; Alimentación gestiona, Jefe consulta solo su sector, Comedor consulta según consigna. Verificar que modificar cupo no cambie snapshots previos.
- [ ] **Pedidos (CRI-35):** listado y detalle con totales y filtros, PUT/DELETE solo confirmado, sector del usuario, snapshot de menú y duplicados. Conservar el alta ya implementada. Documentar contrato `personas` común + `comidas`, periodicidad y límite de 366 fechas; revisar cómo representa solicitudes independientes por comida.
- [ ] **Regular/Excepción (CRI-27, CRI-36):** completar recálculo al editar un pedido confirmado. La clasificación inicial ya está implementada/persistida en el ORM; no mantenerla como trabajo inexistente. Verificar independencia de modificaciones de cupos, conservación en autorización/entrega y concurrencia.
- [ ] **Autorizaciones (CRI-37):** listar/detallar, autorizar o no autorizar solicitudes nominadas individual/masivamente y rechazar pedido; conservar pedido original y calcular autorizadas por separado. Fecha/hora/operador no nulos y una autorización por solicitud.
- [ ] **Comidas autorizadas y entregas (CRI-38):** consultas por fecha/DNI/nombre/sector/comida, detalle por persona, retiro individual/grupal y responsable efectivo, autorización previa y 409 por repetición incluso concurrente; timestamp/usuario del servidor.
- [ ] **Resúmenes (CRI-39):** pedidos/autorizaciones/entregas y `/api/deliveries/summary` con filtros/períodos/agrupamientos; cantidades separadas y Jefe limitado al sector propio.

#### P3 — cierre técnico y preparación de entrega

- [ ] **Trazabilidad y logging (CRI-06 y consigna):** registrar cambios reales con actor/timestamp en su transacción, más eventos y errores sin datos sensibles. Las cuatro Operacion del seed no prueban que los servicios registren sus operaciones.
- [ ] **Estilo y docstrings (CRI-01, CRI-02):** corregir hallazgos AST/Black y documentar funciones/modelos; revisar coherencia y nombres de relaciones capitalizados.
- [ ] **Capas e imports (CRI-01, CRI-02, CRI-04):** mover consultas todavía presentes en servicios/controllers a queries. Importar `core.auth.services` antes de `web` produjo ImportError por ciclo con `core.users.__init__`/`services`; revisar fachadas y dependencias para que core pueda usarse independientemente.
- [ ] **Contrato y esquema de referencia:** actualizar/identificar como obsoleto `schema_main.sql` (incluye FK incorrecta de tipo de personal, estado antiguo y omite columnas/tablas nuevas); actualizar referencias de consigna a PDF y ejemplos de pedidos/API. Elegir mapeo explícito Pendiente↔confirmado, Aprobado↔autorizado y Rechazado↔rechazado.
- [ ] **Tests y aceptación:** agregar regresiones de los hallazgos de esta auditoría, completar ediciones válidas/ inválidas e históricos y ejecutar migración/integridad/concurrencia en PostgreSQL. No interpretar 166 verdes como cobertura completa ni contar sondas ad hoc como tests permanentes.
- [ ] **Entrega:** `.env.example` sigue ausente; completar instrucciones PostgreSQL/configuración/arranque/seed/migración y poner `cd admin` antes de `poetry install`. README raíz solo dice Grupo 23 y el README admin no documenta el POST nuevo. Probar entorno de cátedra y versionar `v1.x.x`: tags actuales `v0.1.0`, `v0.2.0`; pyproject declara 0.1.0.
- [ ] **Verificación visual:** no ejecutada en navegador para JavaScript ni resoluciones <767, 768–1024 y >1025 px. Vue queda para Etapa 2; la API y el circuito backend no se excluyen por esa razón.

### Evidencia histórica de la revisión del 10/10 (no describe los fixes posteriores)

- Se contrastaron el DOCX de Etapa 1, la documentación y las implementaciones actuales de modelos, servicios, consultas, validadores, registro de rutas y templates. No se modificó código de aplicación ni se reinició la base durante esta auditoría.
- Suite ejecutada: **27 tests aprobados** en SQLite en memoria; tres avisos de deprecación de `Result.tuples()` en consultas de sectores. No implica cobertura completa ni valida concurrencia en PostgreSQL.
- Inspección de PostgreSQL de solo lectura: **17 tablas**, sin diferencias de nombres de tablas/columnas respecto del metadata de los modelos actuales. No se auditaron exhaustivamente índices, restricciones ni todos los datos históricos.
- Con el cliente de Flask se comprobó `/` sin sesión = 200, alta de usuario sin sesión = 401, login con `{}` = `AttributeError`, formulario de sector con Administrador = `BuildError`, listado HTML `/api/sectors/list` = 200 y enlaces administrativos indicados = 404.
- La lista debe actualizarse con cada tarea según la regla inicial. Retirar un pendiente solamente después de comprobar el comportamiento correspondiente.

### Verificación del 11/10/2026 — separación HTML/API y autenticación Bearer

Alcance: controllers registrados, identidad, permisos por rol, formato de
respuesta, rutas administrativas de sectores y consultas generales/personales.
Se leyó la consigna DOCX, especialmente la sección API y las reglas de roles.
No es una evaluación integral de los 39 criterios ni una calificación.

| Criterio | Estado | Evidencia y comprobación | Pendiente o límite |
| --- | --- | --- | --- |
| CRI-01, CRI-02 | parcial | Archivos Python modificados revisados con Black, límite de 79 columnas; funciones nuevas de seguridad, consultas y endpoints con docstrings. | No se auditó estilo ni documentación de todo el repositorio. |
| CRI-04 | parcial | Login y filtros de la API validan estructura/tipos en módulos de core; tests de entradas inválidas, IDs fuera de rango y cuerpos JSON. | Revisar el resto de validadores y transacciones, especialmente alta/baja administrativa de usuarios. |
| CRI-07, CRI-08 | parcial | Cliente Flask comprueba pantallas administrativas de login, usuarios, ajustes, sectores e importación. Sectores conserva templates y mensajes comunes, ahora fuera de `/api`. | Pantallas restantes de personal, enlaces opcionales, rol en layout y revisión visual responsive. |
| CRI-13 | parcial | Todas las operaciones registradas de API verifican el rol vigente del usuario del token; tests de Comedor, alcance de Jefe, cookies adulteradas y cambio de rol. Panel restringido a sesión Administrador. | Falta implementar permisos persistidos `modulo_accion` y revalidar sesiones HTML contra el usuario vigente. |
| CRI-14 | parcial | Se conserva Flask-Session para HTML. Inspección de configuración confirma Secure en producción, secreto aleatorio de desarrollo y secreto de entorno de al menos 32 bytes en producción; test de rechazo de clave débil. | No se ejecutó despliegue HTTPS; resta revalidación de sesiones HTML. |
| CRI-15 a CRI-18 | parcial | Pantallas de sectores separadas en `/sectors`; suite conserva asignación de jefes, rechazos y conservación de asociaciones. GET del formulario ya no falla por el nombre del Blueprint. | Personal asociado al retirar sectores y revisión integral del módulo, incluida interfaz responsive. |
| CRI-19 a CRI-23 | parcial | Se conservan servicios/validadores de personal, CSV HTML y pruebas de bajas con históricos. API diferencia permisos de lectura/gestión, residentes y sector del Jefe. | Completar CRUD HTML y comprobación integral de reglas/históricos en PostgreSQL. |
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
- **Estados de pedido**: confirmado (pendiente), autorizado, rechazado.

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
