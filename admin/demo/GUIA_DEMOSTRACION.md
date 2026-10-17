# Datos y recorrido para la evaluación

## Carga

Desde `admin`, con la base de destino correctamente configurada:

```bash
poetry run flask --app 'web:create_app' seed-db
```

Para una instancia que se ejecuta explícitamente con configuración de producción,
la invocación equivalente es:

```bash
poetry run flask --app 'web:create_app("production")' seed-db
```

El proceso debe recibir las variables que lee `ProductionConfig`: actualmente
`.ENV_SECRET_KEY` y `DATABASE_URL`, del entorno del despliegue.
Guardar un secreto en Vault no ejecuta el seed. Si no tienen acceso a la consola
del servidor de la cátedra, pueden usar la alternativa SQL de pgAdmin descrita
más abajo o solicitar su ejecución por el mecanismo de despliegue habilitado.

No hace falta ejecutar `reset-db`. El seed agrega datos en una transacción y,
ante un error de carga, revierte esas altas. Crea tablas faltantes, pero **no
migra tablas existentes**: el esquema debe estar actualizado previamente.

Al repetirlo el mismo día no duplica escenarios ni restaura contraseñas, cupos,
configuración, bloqueos o bajas. Si ya existe un pedido de un sector/comida/día,
conserva todo ese circuito, aunque se haya editado, autorizado o eliminado.
Otro día agrega los escenarios relativos a la nueva fecha que todavía falten.
Si se modificaron roles, sectores o fichas, omite escenarios que resultarían
incompatibles con esos datos. No repara inconsistencias de versiones anteriores
del seed ni utiliza el reinicio de base como solución.

Las cantidades siguientes corresponden a una **base inicialmente vacía**, justo
después de la primera carga. En una base con datos previos pueden variar.
Todos los nombres, DNIs y cuentas representan datos ficticios de demostración.

## Carga directa desde pgAdmin

El archivo completo para copiar y pegar es
[`seed_integral_pgadmin.sql`](seed_integral_pgadmin.sql). No requiere Python,
Poetry, acceso SSH ni extensiones como `pgcrypto`. Los hashes bcrypt de las
contraseñas de evaluación ya están incluidos.

1. Abrir el archivo local y copiar **todo** su contenido.
2. En pgAdmin seleccionar la base de la cátedra (`grupo23` en la captura del
   usuario) y abrir Query Tool en una pestaña nueva.
3. Pegar el contenido completo y ejecutar el script completo con el botón ▶.
4. Revisar Messages: debe aparecer `Seed completo: ... pedidos nuevos; ... omitidos`.
5. Revisar las dos consultas finales: la primera identifica base, fecha, zona
   horaria y cantidades; la última muestra pedidas/autorizadas/entregadas de hoy.
   En una base nueva devuelve **40 / 30 / 6**, con diferencias **10 / 24**.

Las tablas y columnas actuales del ORM deben existir en el esquema `public`.
Este archivo carga datos: no reemplaza el script del esquema ni las migraciones.
No contiene `TRUNCATE` ni bajas de registros. Los IDs primarios los asignan las
secuencias del esquema, salvo `configuracion.id = 1`, que es un registro único
del sistema. Los demás vínculos se resuelven por nombres, email o DNI.

Toda la carga está entre `BEGIN` y `COMMIT`. Si falla, ejecutar `ROLLBACK;` antes
de corregir la causa y reintentar: no continuar pegando instrucciones sueltas.
Si un DNI o email ya pertenece a otro registro incompatible, se conserva y el
conflicto puede detener la carga; el script no fuerza una reasignación.

Mientras carga, bloquea brevemente escrituras sobre las tablas involucradas para
evitar carreras entre las comprobaciones y las altas; las consultas siguen
disponibles. Si no consigue los bloqueos en cinco segundos, falla sin carga parcial.
Los bloqueos de esta transacción se liberan al confirmar o revertir.

Al repetirlo conserva los circuitos ya existentes, sus decisiones y entregas.
Si un rol, sector o ficha fue cambiado, omite los ejemplos incompatibles e informa
el total de pedidos omitidos. Por eso las cifras exactas solo corresponden a la
base nueva. Usa `CURRENT_DATE` de PostgreSQL; la primera consulta final permite
comprobar qué día utilizó antes de filtrar los resúmenes de la aplicación.

La carga manual por pgAdmin no requiere otro push ni otra fusión a `main`:
se ejecuta directamente sobre la base seleccionada. No inicia mantenimiento ni
modifica claves de configuración del despliegue.

## Cuentas

Contraseña `demo1234`, salvo la excepción indicada. El Administrador entra por
el formulario `/auth/login`; los otros roles por `POST /api/auth/login`.

| Correo | Rol / alcance | Uso |
| --- | --- | --- |
| `demo@example.com` | Administrador | Panel HTML de administración. |
| `admin@hospital.gob.ar` | Administrador | Segundo administrador; contraseña `admin1234`. |
| `jefe.quirofano@hospital.gob.ar` | Jefe de Quirófano | Pedidos, modificación, personal y resúmenes propios. |
| `jefe.quirofano.turno@hospital.gob.ar` | Jefe de Quirófano | Dos jefes asociados al mismo sector. |
| `jefe.internos@hospital.gob.ar` | Jefe de Médicos Internos | Comparar aislamiento entre sectores. |
| `jefe.pediatria@hospital.gob.ar` | Jefe de Pediatría | Pedido rechazado e historial mensual. |
| `jefe.laboratorio@hospital.gob.ar` | Jefe de Laboratorio de Guardia | Crear pedidos desde un sector sin pedidos iniciales. |
| `jefe.bloqueado@hospital.gob.ar` | Jefe bloqueado | Login rechazado con 403. |
| `alimentacion@hospital.gob.ar` | Servicio de Alimentación | Cupos, autorizaciones y resúmenes globales. |
| `alimentacion.turno@hospital.gob.ar` | Servicio de Alimentación | Segunda cuenta para probar bloqueo o cambios de usuario. |
| `comedor@hospital.gob.ar` | Sector Comedor | Consultar autorizadas y registrar retiros. |
| `comedor.turno@hospital.gob.ar` | Sector Comedor | Segunda cuenta para distinguir operadores. |

Ejemplo de login operativo:

```http
POST /api/auth/login
Content-Type: application/json

{"email":"alimentacion@hospital.gob.ar","password":"demo1234"}
```

Usar el `token` devuelto como `Authorization: Bearer <token>`. Obtener IDs reales
de los listados y detalles: no asumir que los IDs de otra base coinciden.
Las cuentas de demostración tienen contraseñas conocidas: reservarlas para la
evaluación y bloquearlas o cambiar sus contraseñas al terminar.

## Datos administrativos

Hay 12 usuarios, 12 sectores (11 activos y uno inactivo), 59 personas, cuatro
comidas y tres menús. Cada sector activo tiene cuatro cupos de 25: 44 cupos.
La configuración inicial muestra 10 elementos por página y mantenimiento apagado.
Esto deja usuarios, sectores, personal, cupos y pedidos de Quirófano con más de
una página. El sector inactivo es **Sector en Refacción**, sin asociaciones.

| DNI | Persona | Caso |
| --- | --- | --- |
| `30000001` | Mariana López | Fija de Quirófano, menú General. |
| `30000002` | Andrés Ríos | Residente sin sector, menú Vegetariano. |
| `30000003` | Facundo Quiroga | Fijo de Médicos Internos, menú Celíaco. |
| `30000004` | Sofía Albarracín | Residente sin sector, menú General. |
| `30000005` | Joaquín Morales | Fijo de Pediatría, menú General. |
| `30000006` | Clara Vidal | Residente sin sector, menú Vegetariano. |
| `30000100`–`30000129` | Equipo de Quirófano | 30 personas fijas con los tres menús. |
| `30000900` | Inés Histórica | Inactiva con pedido autorizado antiguo; ficha Celíaco, solicitud histórica General. |
| `30000901` | Bruno Sin pedidos | Residente inactivo sin historial. |
| `30000902` | Eva Disponible | Residente activa sin pedidos iniciales: alta en un pedido o baja sin historial. |

Otros sectores activos tienen dos personas fijas cada uno. Los residentes se
guardan con `sector_id = NULL`; el sector no se utiliza para simular residencia.

## Pedidos y cantidades de hoy

“Hoy” es la fecha del servidor al ejecutar el seed. Las cantidades cuentan
comidas nominadas, no registros de retiro: un retiro grupal entrega varias comidas.

| Sector / comida | Estado | Pedidas | Autorizadas | Entregadas | Caso |
| --- | --- | ---: | ---: | ---: | --- |
| Quirófano / Desayuno | Autorizado | 2 | 2 | 2 | Dos retiros individuales ya registrados. |
| Quirófano / Almuerzo | Autorizado | 28 | 26 | 4 | 25 regulares + 3 excepciones; 2 denegadas; retiro propio y grupal. |
| Quirófano / Merienda | Confirmado | 3 | 0 | 0 | Editar personas, autorizar parcialmente o rechazar. |
| Quirófano / Cena | Autorizado | 2 | 2 | 0 | Autorizado sin entregar. |
| Médicos Internos / Almuerzo | Confirmado | 3 | 0 | 0 | Otro sector: el Jefe de Quirófano debe recibir 403. |
| Pediatría / Cena | Rechazado | 2 | 0 | 0 | Decisiones negativas para ambas personas. |
| **Total** | | **40** | **30** | **6** | |

En el almuerzo de Quirófano participan los DNIs `30000100`–`30000127`.
Están autorizados `30000100`–`30000125`; `30000126` y `30000127` fueron denegados.
Ya retiraron `30000100`–`30000103`. El DNI `30000129`, sin almuerzo propio,
figura como responsable del retiro grupal para tres personas.

También hay un almuerzo confirmado de Quirófano para mañana; tres cenas
semanales de ese sector (hoy +2, +9 y +16 días); tres almuerzos diarios históricos
(hoy −8, −7 y −6 días), cada uno con una autorización y una denegación; tres
desayunos mensuales de Pediatría (día 1 de los tres meses anteriores), totalmente
autorizados y entregados; y una cena de Pediatría de hace 40 días para Inés.
Son 17 pedidos con 64 solicitudes en total, sin pedidos vacíos.

## Recorrido sugerido y rúbrica

Los datos permiten ejecutar las comprobaciones. **Su existencia no demuestra
por sí sola el cumplimiento de un criterio**: observar respuestas, validaciones
y persistencia después de cada acción. Las acciones cambian los totales; comprobar
los resúmenes iniciales antes de registrar nuevas autorizaciones o entregas.

| Criterios | Demostración |
| --- | --- |
| CRI-09 a CRI-12 | En `/users`, combinar filtros por nombre, DNI, activo, rol y sector; cambiar página; comprobar el Jefe bloqueado; intentar duplicar email/DNI y bloquear un Administrador. |
| CRI-15 a CRI-18 | En `/sectors`, consultar activos/inactivos, los jefes de Quirófano, filtros y orden; intentar asignar un Jefe ya asociado; probar retiro de un sector con asociaciones. |
| CRI-19 a CRI-21, CRI-23 | En `/staff` y `/api/personnel`, filtrar por sector/tipo/menú/estado; comparar un Fijo y un Residente; comprobar bajas con historial y que Inés no puede incorporarse a un pedido nuevo. |
| CRI-22 | Importar el CSV de ejemplo desde `/staff/import` y mostrar el informe de filas aceptadas/rechazadas. |
| CRI-24 a CRI-27, CRI-36 | Consultar cupos y las tres excepciones del almuerzo; probar cupo no positivo; editar un cupo y verificar que las solicitudes históricas conservan su clasificación. |
| CRI-28 a CRI-30 | Cambiar elementos por página en `/settings`, comprobar listados, activar mantenimiento y observar 503 en la API con token válido; desactivarlo al terminar. |
| CRI-31, CRI-32 | Login/me/logout por API, 401 sin token o tras logout, 403 por rol o sector ajeno, 400 con cuerpo inválido y 404 con ID inexistente. |
| CRI-33, CRI-34 | Consultar catálogos/sectores y comparar el personal visible para cada Jefe; probar que el Jefe no puede crear Residentes. |
| CRI-35, CRI-36 | Editar la merienda confirmada con una lista completa de personas; comprobar recálculo; intentar editar un pedido autorizado (409); usar Laboratorio para crear programaciones nuevas sin colisionar con las iniciales. |
| CRI-37 | Como Alimentación, ver el almuerzo con pedidas/autorizadas separadas; autorizar la merienda con decisiones por solicitud o rechazarla; comprobar conservación del pedido original. |
| CRI-38 | Como Comedor, consultar autorizadas por fecha/persona/sector/comida, entregar una pendiente y repetir (409); probar denegada; mostrar fecha/hora/operador y responsable del retiro grupal. |
| CRI-39 | Consultar los tres resúmenes y `/api/deliveries/summary`, combinar filtros y agrupar por día/semana/mes/sector/comida/menú; comprobar alcance propio del Jefe. |

Para los tres resúmenes usar `fecha_desde=AAAA-MM-DD&fecha_hasta=AAAA-MM-DD`,
ambas con la fecha de carga. Resultados iniciales:

```json
/api/summaries/requests
{"pedidas": 40}

/api/summaries/authorizations
{"pedidas": 40, "autorizadas": 30, "diferencia": 10}

/api/summaries/deliveries
{"autorizadas": 30, "entregadas": 6, "diferencia": 24}
```

El resumen de pedidos del Jefe de Quirófano devuelve 35 comidas para ese día.
Para históricos ampliar el rango y usar `agrupamiento=mes`, por ejemplo.

Ejemplo de reemplazo del pedido confirmado, usando IDs obtenidos del personal:

```http
PUT /api/requests/<id-merienda-quirofano>
Content-Type: application/json
Authorization: Bearer <token-jefe>

{"personas": [<id-mariana>, <id-eva>]}
```

Después, como Alimentación, consultar el detalle y enviar todas sus decisiones:

```json
{
  "solicitudes": [
    {"solicitud_id": <id-solicitud-mariana>, "autorizada": true},
    {"solicitud_id": <id-solicitud-eva>, "autorizada": false}
  ]
}
```

El destino es `PUT /api/authorizations/<id-pedido>`. Para entregar un almuerzo
todavía pendiente, usar el DNI `30000104` como beneficiario y `30000129` como
responsable. Obtener su `personal_id`, el menú autorizado y el `pedido_id` real:

```http
POST /api/deliveries
Content-Type: application/json
Authorization: Bearer <token-comedor>

{
  "pedido_id": <id-almuerzo-quirofano>,
  "tipo_comida_id": <id-almuerzo>,
  "responsable_id": <id-persona-dni-30000129>,
  "personas": [
    {"personal_id": <id-persona-dni-30000104>, "tipo_menu_id": <id-menu-autorizado>}
  ]
}
```

No enviar fecha, hora ni usuario: los registra el servidor. Las entregas operativas
corresponden a hoy; los datos históricos son para consultar y comparar.

## CSV de demostración

[`personal_evaluacion.csv`](personal_evaluacion.csv) contiene cinco filas: dos
altas válidas, un DNI duplicado, un DNI inválido y una persona fija sin sector.
En una base nueva recién cargada se esperan **5 procesadas, 2 importadas y
3 rechazadas**, con sus motivos. Repetir la importación produce más duplicados.

El archivo utiliza los IDs iniciales: tipo Personal Fijo `1`, Residente `2`,
menú General `1`, Vegetariano `2` y sector Quirófano `1`. **En una base con datos
previos, revisar y adaptar esos IDs antes de importar**, consultando los catálogos
y sectores reales. La cabecera obligatoria es:

```csv
dni,nombre,apellido,estado,tipo_personal_id,tipo_menu_id,sector_id
```

## Límites de esta carga

El seed no implementa funcionalidades faltantes, no certifica los 39 criterios
ni simula una auditoría exitosa: precarga tipos de operación, sin inventar eventos
de uso en `operaciones`. El modelo de permisos por acción y la cobertura de logs
deben evaluarse en la implementación. Validaciones, conflictos concurrentes,
integración del despliegue y el estado real de la base de la cátedra requieren
sus comprobaciones correspondientes.
