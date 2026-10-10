# AGENTS.md — Proyecto Ludovica (Grupo 23)

Referencia general del proyecto. Las historias de usuario puntuales se pasan en cada tarea; este archivo describe el contexto, la arquitectura, el modelo de datos y las reglas transversales.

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
- **Pendiente de agregar** según el enunciado: Flask-Session (sesiones del lado del servidor, obligatorio), hash seguro de contraseñas (bcrypt/Argon2, o `werkzeug.security`), logging en el backend.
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
- `current_user` en templates sale de `session["user"]` y espera `first_name`, `last_name`, `email`, `role`.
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

**¡Importante!**: Siempre revisar el modelo físico revisando directamente la estrucutra de cada entidad en src/core/models

### Diferencias entre el modelo físico y el código actual (hay que corregirlas)

- `Personal`: faltan `dni` (único) y `estado`.
- `Permiso`: falta `codigo` (patrón `modulo_accion`).
- `Pedido`: las relaciones tienen nombres en mayúscula (`Sector`, `Usuario`, `Estado`), inconsistente con el resto.
- No existen todavía: `Cupo`, ni las tablas intermedias `rol_permiso`, `personal_sector` y `solicitud_entrega`. (`jefe_sector` ya existe como tabla `jefes_sector` en `core/models/jefe_sector.py`, expuesta como `Sector.jefes`.)
- Falta la condición **Regular/Excepción** por solicitud (la exige el enunciado; el modelo físico no la tiene).
- Ojo: si **un** modelo tiene una `relationship()` mal configurada, fallan **todas** las consultas del ORM, porque `core.models` importa todos los modelos juntos.

### Patrón de módulo de dominio (ejemplo: `core/sectores/`)

- `validators.py` → `validar_x(...)` devuelve `(datos_normalizados, errores: dict[campo, mensaje])`.
- `queries.py` → solo lecturas con `db.session` + `select()`, sin `commit()`.
- `services.py` → orquesta: valida, chequea reglas (unicidad, jefes válidos), modifica y hace `commit()` (o `rollback()` ante `IntegrityError`). Devuelve `(entidad | None, errores)`. La clave `"general"` en `errores` es para errores que no son de un campo.
- `web/controllers/<modulo>.py` → Blueprint registrado en `web/controllers/__init__.py` (`register_blueprints`) y protegido con `@admin_required` (`web/decorators.py`: 401 sin sesión, 403 si `session["user"]["role"] != "Administrador"`). Re-renderiza el form con 400 y los errores por campo, o hace `flash` + redirect si salió bien (POST/Redirect/GET). Si la entidad no existe, 404.
- `web/templates/<modulo>/form.html` → un único formulario para alta y edición.
- Nombres de roles: constantes en `core/constants.py` (`ROL_ADMINISTRADOR`, `ROL_JEFE_SERVICIO`, …), que deben coincidir con `roles.nombre` y con lo que el login guarde en `session["user"]["role"]`.
- `fecha_modificacion` usa `onupdate`, que solo se dispara si cambia alguna columna de la fila. Si solo cambian relaciones (por ejemplo, los jefes), hay que asignarla a mano con `func.now()`.
- **Asociar algo nuevo a un sector** (personal, usuario Jefe, pedido, cupo): obtener el sector con `core.sectores.services.obtener_sector_utilizable(sector_id)`, que rechaza sectores inexistentes, eliminados o inactivos. No usar `get_sector_by_id` para esto.
- **Retiro de sectores**: `retirar_sector` hace baja lógica (`fecha_eliminacion`) si el sector no tiene asociaciones y, si las tiene, lo desactiva. Cuando exista `personal_sector`, hay que sumarla a `queries.tiene_asociaciones`.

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
