# Sistema para la gestión del servicio de alimentación

**Grupo 23**

## Requisitos

- Python 3.14.4
- Poetry

## Levantar el proyecto

1. Instalar las dependencias:

```bash
poetry install
```

2. Pararse en la carpeta `admin`.

3. Iniciar el servidor en modo desarrollo:

```bash
poetry run flask --app 'web:create_app' run --debug
```

## Cargar datos de prueba

Con la base de datos de desarrollo configurada, ejecutar:

```bash
poetry run flask --app 'web:create_app' seed-db
```

El comando crea las tablas faltantes y agrega datos de demostración sin borrar
los registros existentes. Se puede volver a ejecutar sin duplicar esos datos.
El usuario de demostración es `demo@example.com` y su contraseña es `demo1234`.

El seed integral incluye los cuatro roles, personal fijo y residentes, cupos,
pedidos diarios/semanales/mensuales, autorizaciones parciales, rechazos,
entregas individuales/grupales e históricos. Las fechas se calculan al ejecutar.
Las credenciales son públicas y están destinadas al entorno de evaluación.

| Rol | Email | Contraseña |
| --- | --- | --- |
| Administrador (panel HTML) | admin@hospital.gob.ar | admin1234 |
| Servicio de Alimentación (portal) | alimentacion@hospital.gob.ar | demo1234 |
| Jefe de Servicio | jefe.quirofano@hospital.gob.ar | demo1234 |
| Sector Comedor | comedor@hospital.gob.ar | demo1234 |

Los pedidos se agrupan por sector y fecha, con las comidas en cada solicitud.
Incluyen días actuales, futuros e históricos, condiciones Regular/Excepción,
rechazos con motivo y responsables de retiro. Repetir `seed-db` conserva los
pedidos existentes y sus autorizaciones y entregas, incluso las bajas lógicas.

Si solo se dispone de pgAdmin, ejecutar completo [schema_main.sql](../schema_main.sql)
en Query Tool sobre una **base vacía**. Incluye las 20 tablas del esquema actual,
datos ficticios y secuencias, dentro de una transacción; no es una migración ni
debe ejecutarse sobre una base con tablas. Es una copia de demostración del
17/11/2026 con fechas fijas. Para obtener fechas relativas al día de carga,
usar `seed-db` desde Python sobre el esquema actual.

## Acceso HTML y API operativa

Las [ampliaciones de Reportes](docs/api-reportes.md) documentan los filtros
combinables de fecha, sector, comida, menú, estado y condición, y la exportación
CSV de los mismos agregados usados por las tablas y gráficos del portal.
Incluyen los indicadores por condición, las diferencias y totales agrupados
por día, semana, mes, sector, comida o menú, con residentes sin condición separados.

El Administrador inicia sesión mediante el formulario `/auth/login`. El panel
usa sesiones de servidor y devuelve páginas Jinja: `/users`, `/sectors`, `/staff`
y `/settings`. Personal se lista y administra en `/staff`; la importación CSV se
realiza con `GET /staff/import` y `POST /staff/import`.

Los roles Jefe de Servicio, Servicio de Alimentación y Sector Comedor ingresan
por `POST /api/auth/login`, enviando un objeto JSON con `email` y `password`.
La respuesta contiene `token` y `user`; este último incluye `sector_id` y
`sector` cuando corresponde. En las siguientes operaciones enviar:

```http
Authorization: Bearer <token>
```

Una cookie de sesión del panel no autentica la API. Todos los endpoints de datos
registrados bajo `/api` exigen Bearer y responden JSON, incluidos los errores;
el login es público. El preflight CORS `OPTIONS` permite negociar las cabeceras
sin ejecutar una operación de negocio. Los tokens vencen a las dos horas;
`POST /api/auth/logout` los revoca en la tabla `tokens_revocados`, compartida por
las instancias del backend. Flask crea la tabla faltante al iniciar, conservando
las tablas y los datos existentes; no hace falta reiniciar ni cargar el seed.

| Ruta | Roles operativos autorizados |
| --- | --- |
| `GET /api/auth/me`, `POST /api/auth/logout` | Los tres roles |
| `GET /api/configuration`, `/api/menu-types`, `/api/personnel-types` | Los tres roles |
| `GET /api/sectors`, `/api/sectors/{id}` | Alimentación y Comedor |
| `GET /api/sectors/{id}/personnel` | Los tres; Jefe solo su sector |
| `GET /api/personnel`, `/api/personnel/{id}` | Los tres; Jefe solo su sector y residentes |
| `POST /api/personnel`, `PUT` y `DELETE /api/personnel/{id}` | Jefe y Alimentación |

El Jefe crea Personal Fijo en su sector determinado por el backend y no puede
crear ni modificar Residentes. Alimentación puede gestionar ambos tipos.
Las consultas de sectores admiten `estado=activo` (por defecto) o `estado=todos`;
el detalle permite consultar sectores inactivos. Los listados paginados respetan
la configuración del sistema. En mantenimiento, las operaciones se bloquean
con 503 y el mensaje configurado; autenticación y consulta de configuración
siguen disponibles. Un token ausente o inválido recibe 401 antes del mantenimiento.

Las antiguas pantallas `/api/sectors/list`, `/api/sectors/new` y
`/api/sectors/{id}/edit|delete` se trasladaron a `/sectors/...`; el listado
principal es `/sectors`. Usuarios pertenece al panel HTML y `/api/users` no está
registrado. La importación administrativa `/api/personnel/import` se retiró;
se conserva en `/staff/import`.

Configurar una `SECRET_KEY` privada y estable mediante el entorno o `.env`.
En producción debe tener al menos 32 bytes y se habilitan cookies Secure.
En desarrollo, si falta, se genera una clave aleatoria; cambiarla invalida
sesiones y tokens anteriores. No guardar una clave real en Git.

Para ejecutar las pruebas, desde `admin`:

```bash
poetry install --with test
poetry run pytest -q -p no:cacheprovider
```

Las pruebas usan SQLite aislado, incluida una base temporal para comprobar
revocaciones entre instancias. No certifican integridad o concurrencia en
PostgreSQL ni el circuito de comidas todavía pendiente.

## Modelo de la base de datos

### Modelo conceptual

![Ceonceptual](modelo%20conceptual%20v3.jpg "Modelo Conceptual")

### Modelo lógico

![Modelo Lógico](modelo%20lógico%20v3.jpg "Modelo Lógico")

### Modelo físico

![Modelo Físico](modelo%20físico%20v3.jpg "Modelo Físico")
