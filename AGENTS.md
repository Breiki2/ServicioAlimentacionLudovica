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

## Informe del estado actual y pendientes — revisión 10/10/2026

### Evaluación general

Este informe debe contrastarse con la rúbrica `CRI-01` a `CRI-39` incorporada arriba. La revisión anterior no asignó puntajes por criterio; las comprobaciones y limitaciones registradas siguen siendo la evidencia disponible, sin dar por evaluados ítems que todavía no se verificaron.

**El backend completo de la Etapa 1 todavía no está casi terminado.** Hay una base funcional de autenticación, usuarios, sectores, personal y ajustes, pero faltan los servicios y endpoints del circuito principal de comidas. Tener los modelos de pedidos, solicitudes, autorizaciones y entregas no equivale a tener esas funcionalidades implementadas.

La Etapa 1 incluye tanto la administración privada en Flask/Jinja como la API para los roles operativos. Las pantallas Vue pertenecen a la Etapa 2; los endpoints que consumirán esas pantallas ya son parte de la primera entrega. No se asigna un porcentaje de avance porque los módulos pendientes tienen tamaños y complejidades diferentes.

### Implementado y comprobado; no mantener como pendiente

| Área | Estado comprobado |
| --- | --- |
| Persistencia | PostgreSQL accesible; 17 tablas. Los nombres de tablas y columnas coinciden con el metadata actual de SQLAlchemy después del reinicio y seed realizados en la tarea anterior. Esto no verifica por sí solo todas las restricciones ni las reglas del enunciado. |
| Autenticación básica | Login manual, hash con bcrypt, rechazo de usuarios bloqueados al iniciar sesión, logout y consulta del usuario mediante sesión. Flask-Session guarda sesiones en el servidor; cookies HttpOnly/SameSite y expiración de una hora configuradas. |
| Usuarios | El alta exige Administrador en el backend. Listado con filtros, orden y paginación configurable; edición con validaciones separadas, contraseña vacía que conserva la actual y actualización de la asociación Jefe–sector. `User.activo` está incorporado en código y base. El bloqueo específico impide bloquear administradores, aunque falta proteger la edición general. |
| Sectores | `Sector.activo` consistente en modelo, consultas, servicios, validaciones, vistas y seed. Servicios de alta, edición, listado y retiro; validación de nombre, jefes, asociación exclusiva y rechazo de desactivación con jefes activos. Falta completar su integración web y la comprobación de personal asociado. |
| Personal | DNI, estado, menú y sector presentes; índice único parcial de DNI. Servicios de alta y edición con validaciones, duplicados y reglas Fijo/Residente. Listado filtrado, ordenado y paginado; el Jefe consulta su sector y residentes. |
| Baja de personal | Permisos de Administrador, Alimentación y Jefe de su propio sector; el Jefe no puede retirar residentes. Con solicitudes o entregas se desactiva y conserva el historial; sin historial se hace baja lógica. Manejo de inexistentes, conflictos y rollback. Corrección cubierta por tests. |
| Ajustes | Persistencia de elementos por página, mantenimiento y mensaje; formulario administrativo protegido y `GET /api/configuration`. Validación de paginación entre 1 y 25. Falta aplicar algunos parámetros al funcionamiento del sistema. |
| Catálogos | Existen tablas y datos iniciales de roles, tipos de comida, tipos de menú y tipos de personal. El CRUD administrativo de tipos de menú y tipos de personal es opcional según el DOCX; las consultas de esos catálogos por API sí faltan. |

### Pendientes obligatorios, por prioridad

#### P1 — cerrar reglas e integración de los módulos existentes

- [ ] **Autenticación y permisos:** implementar tokens Bearer para la API operativa, con validación, expiración y cierre de sesión. Los endpoints actuales usan `session["user"]`; no procesan tokens. Completar `GET /api/auth/me` con el sector asociado. Mantener las sesiones de servidor para la administración privada.
- [ ] **Acceso a la administración:** proteger también `/`, que actualmente devuelve 200 sin sesión. Completar el formulario y las rutas HTML de login/logout y verificar Administrador en todas las secciones privadas. Configurar cookies Secure en producción y una clave secreta de entorno sin el valor fijo de respaldo.
- [ ] **Permisos por acción:** agregar `Permiso.codigo`, la asociación rol–permiso y su verificación en cada acción restringida. Actualmente hay controles por nombre de rol, pero no una implementación de los permisos `modulo_accion`. Revalidar el usuario vigente para que una sesión o token anterior no permita seguir operando después de bloquearlo, eliminarlo o cambiar su rol.
- [ ] **Entradas y errores:** validar los cuerpos JSON y tipos de campos en un módulo separado, especialmente en login y alta de usuarios. `POST /api/auth/login` con `{}` lanza `AttributeError` antes de validar credenciales. Devolver 400 para entradas inválidas y 409 para duplicados/conflictos, sin excepciones inesperadas ni éxito HTTP ante una operación fallida. En rutas protegidas, comprobar autenticación antes de las reglas de negocio.
- [ ] **Alta de usuarios:** agregar validación completa, normalización de email, existencia/validez del rol, DNI duplicado, estado inicial y sector obligatorio para Jefe. El servicio actual solo comprueba email y crea la fila con el hash; no recibe ni asigna sector. Controlar `IntegrityError` con rollback en la transacción de alta.
- [ ] **Edición y baja de usuarios:** impedir que la edición general deje inactivo a un Administrador; actualmente `modificar_user` acepta `activo=False`. Consultar todo el historial del usuario antes de retirarlo y desactivarlo si tiene pedidos, autorizaciones, entregas u operaciones. La baja actual solo contempla pedidos pendientes de un Jefe y luego hace baja lógica. Rechazar operaciones sobre usuarios ya eliminados y corregir los estados HTTP/resultados de los errores de baja.
- [ ] **Rutas de sectores:** separar el controlador HTML de la API JSON y corregir los nombres de endpoints en `url_for`. Hoy las vistas HTML están registradas dentro de `/api`, como `/api/sectors/list` y `/api/sectors/new`; no reemplazan las consultas JSON requeridas. El formulario de alta falla con `BuildError` porque busca `sectores.create` y el endpoint registrado es `api.sectores.create`.
- [ ] **Retiro de sectores:** incluir `Personal.sector_id` en `core/sectores/queries.py:tiene_asociaciones`. Hoy solo consulta jefes y pedidos y puede dar de baja lógica un sector con personal asociado. La docstring que afirma que Personal no tiene sector también está desactualizada.
- [ ] **API de personal:** permitir altas a Servicio de Alimentación y Jefe, con las restricciones del enunciado; actualmente POST solo admite Administrador. Para el Jefe, forzar su sector desde el usuario autenticado y prohibir residentes. Agregar consulta individual y personal de un sector, con controles de rol y pertenencia. Validar filtros inválidos con 400, en lugar de aceptar silenciosamente algunos valores.
- [ ] **Importación CSV:** el formato documentado, la carga desde la administración, el endpoint `/api/personnel/import`, la pantalla Jinja `/staff/import`, la validación por fila y el informe de procesados/importados/rechazados ya están implementados y cubiertos por pruebas.
- [ ] **Ajustes aplicados:** hacer que los listados de sectores y personal lean `obtener_elementos_por_pagina()`; actualmente usan `PAGE_SIZE_DEFAULT`, aunque el listado de usuarios ya usa el valor configurado. Aplicar el modo mantenimiento y su mensaje donde corresponda; actualmente se almacenan y exponen, pero no hay control de acceso por mantenimiento.

#### P2 — implementar el circuito de comidas y su API de Etapa 1

- [ ] **Cupos (CRI-24 a CRI-27):** crear modelo registrado, consultas, validaciones y servicios. Cantidad positiva, un cupo vigente por sector/comida, sector utilizable, permisos de Alimentación y consultas de los otros roles según consigna. Implementar alta, consulta, modificación y retiro según el diseño elegido, más búsquedas por sector y tipo de comida, paginación y orden por sector.
- [ ] **Regular/Excepción (CRI-27, CRI-36):** clasificar automáticamente y persistir la condición de cada solicitud al incorporarla, según cupo por sector/comida; cada persona consume una unidad independientemente del menú. Recalcular la clasificación al modificar un pedido confirmado. Distinguir esa edición del pedido de una modificación posterior del cupo, que no debe alterar retroactivamente pedidos ya registrados, autorizados o entregados.
- [ ] **Modelo de solicitudes:** permitir solicitudes todavía no entregadas. `Solicitud.entrega_id` es obligatorio hoy, lo que impide representar correctamente una solicitud pendiente de entrega. Conservar el menú copiado de la ficha; agregar restricciones para evitar inclusiones duplicadas y garantizar la cardinalidad del circuito.
- [ ] **Pedidos (CRI-35):** implementar creación nominada con periodicidad diaria/semanal/mensual, listado, detalle, modificación y retiro. Tomar el sector del Jefe autenticado, validar fecha/comida, personal activo y sector del Personal Fijo, permitir residentes y modificar o retirar únicamente pedidos confirmados. Mantener detalles y cantidades pedidas independientes de la revisión posterior.
- [ ] **Autorizaciones:** implementar consultas, autorización/rechazo individual y masivo y rechazo de pedido. Registrar fecha, hora y operador en servidor, preservar lo pedido y discriminar cantidades autorizadas. Proteger la relación de una autorización por solicitud; `Autorizacion.solicitud_id` actualmente no es único y fecha/operador permiten NULL.
- [ ] **Entregas:** implementar consulta de comidas autorizadas y registro de retiro individual o grupal, incluido el responsable que retira por otras personas. Exigir autorización previa, impedir entregas repetidas aun con operaciones concurrentes y registrar fecha/hora/operador en servidor. No modificar autorizaciones ni pedidos históricos.
- [ ] **Resúmenes:** implementar filtros y agrupamientos de pedidos, autorizaciones y entregas por fecha/período, sector, comida y menú. Separar siempre cantidades pedidas, autorizadas y entregadas, con el alcance de cada rol.
- [ ] **API pendiente:** implementar las familias de rutas indicadas a continuación con JSON, paginación y controles de acceso. Los modelos o los datos del seed no sustituyen estos endpoints.

| Familia | Faltante actual |
| --- | --- |
| Sectores | `GET /api/sectors`, `GET /api/sectors/{id}`, `GET /api/sectors/{id}/personnel`. |
| Catálogos | `GET /api/menu-types`, `GET /api/personnel-types`. |
| Personal | `GET /api/personnel/{id}` y completar permisos de POST; GET de listado, PUT y DELETE ya existen. |
| Pedidos | `/api/requests`: listado, alta, detalle, modificación y retiro. |
| Autorizaciones | `/api/authorizations`: listado, detalle, revisión y rechazo. |
| Cupos | `/api/quotas`: consultas y gestión, con visibilidad por rol. |
| Comidas autorizadas | `/api/authorized-meals` y consulta por persona. |
| Entregas | `/api/deliveries`: listado, registro, detalle y resumen. |
| Resúmenes | `/api/summaries/requests`, `/authorizations`, `/deliveries`. |

#### P3 — trazabilidad, coherencia y cierre técnico

- [ ] **Historial y logging:** registrar las operaciones reales con usuario y timestamp en servidor dentro de la transacción correspondiente. Existen `Operacion` y `TipoOperacion`, pero los servicios no registran sus cambios allí. Ya hay logging de algunos errores; falta cubrir eventos relevantes y errores de forma consistente, sin datos sensibles.
- [ ] **Seed y estados:** el seed de sectores ya utiliza el atributo actual `activo`. Continúa pendiente corregir residentes creados con sector y datos de pedidos sin solicitudes. Unificar los estados del circuito con el contrato confirmado/autorizado/rechazado; el seed usa Pendiente/Aprobado/Rechazado y algunas consultas dependen de esos nombres. Asegurar ejemplos válidos para los flujos terminados.
- [ ] **Modelo de referencia:** actualizar o identificar como obsoleto `schema_main.sql`; no coincide con el ORM actual y contiene una FK incorrecta de tipo de personal. Documentar las asociaciones equivalentes elegidas y corregir los nombres de relaciones `Pedido.Sector`, `Usuario` y `Estado` para mantener las convenciones.
- [ ] **Capas y documentación del código:** completar docstrings y revisar PEP 8. Mover consultas que aún están en servicios/controladores a `queries.py` y separar los endpoints JSON de los controladores de presentación. Compartir las reglas de negocio entre HTML y API.
- [ ] **Verificación de los requisitos:** ampliar pruebas a altas/ediciones/bajas de usuarios, permisos y tokens, CSV, personal asociado al retirar sectores y circuito completo. Incluir pruebas de integridad y concurrencia en PostgreSQL para restricciones y entregas duplicadas. La suite actual verifica solo una parte del alcance.
- [ ] **Preparación de entrega:** agregar `.env.example` sin secretos, completar instalación/configuración/ejecución/tests en README y validar ejecución con el entorno de la cátedra. Preparar el versionado `v1.x.x` solicitado; los tags actuales son `v0.1.0` y `v0.2.0`.

### Administración HTML y alcance del frontend

- [ ] Completar las pantallas Jinja de login, usuarios y personal, incluida la importación CSV. Ajustes y vistas de sectores ya tienen templates, pero sectores necesita las correcciones de rutas indicadas arriba.
- [ ] Conectar navegación y acciones reales: `/users`, `/sectors`, `/staff`, `/menu-types`, `/profile` y `/logout` actualmente responden 404. El logout disponible es POST JSON en `/api/auth/logout`. Usar `url_for` y mostrar el rol mediante `current_user.rol`; el layout aún busca `current_user.role`.
- [ ] Verificar validación en cliente, feedback y adaptación a los tres tamaños de pantalla en las vistas finales.

Las interfaces Vue de Jefe, Alimentación y Comedor quedan para Etapa 2. No confundir su ausencia con la falta de su API en Etapa 1. El CRUD de tipos de menú/personal es opcional: la falta de sus pantallas no bloquea por sí sola la entrega; si se ofrecen enlaces, deben funcionar o retirarse de la navegación.

### Evidencia y límites de esta revisión

- Se contrastaron el DOCX de Etapa 1, la documentación y las implementaciones actuales de modelos, servicios, consultas, validadores, registro de rutas y templates. No se modificó código de aplicación ni se reinició la base durante esta auditoría.
- Suite ejecutada: **27 tests aprobados** en SQLite en memoria; tres avisos de deprecación de `Result.tuples()` en consultas de sectores. No implica cobertura completa ni valida concurrencia en PostgreSQL.
- Inspección de PostgreSQL de solo lectura: **17 tablas**, sin diferencias de nombres de tablas/columnas respecto del metadata de los modelos actuales. No se auditaron exhaustivamente índices, restricciones ni todos los datos históricos.
- Con el cliente de Flask se comprobó `/` sin sesión = 200, alta de usuario sin sesión = 401, login con `{}` = `AttributeError`, formulario de sector con Administrador = `BuildError`, listado HTML `/api/sectors/list` = 200 y enlaces administrativos indicados = 404.
- La lista debe actualizarse con cada tarea según la regla inicial. Retirar un pendiente solamente después de comprobar el comportamiento correspondiente.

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
│       │   ├── auth.py               # /login, /logout
│       │   ├── users.py              # /usuarios/...
│       │   ├── sectores.py            # /sectores/...
│       │   ├── personal.py            # /personal/...
│       │   ├── tipos_personal.py
│       │   └── tipos_menu.py
│       │
│       ├── api/                      # 🔌 API JSON
│       │   ├── __init__.py           # Registro de Blueprints de la API
│       │   ├── users.py
│       │   ├── sectores.py
│       │   ├── personal.py
│       │   ├── tipos_personal.py
│       │   ├── tipos_menu.py
│       │   └── ...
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

### `src/web/controller`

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
