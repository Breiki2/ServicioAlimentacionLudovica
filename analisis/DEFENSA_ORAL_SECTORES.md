# Defensa oral del módulo Sectores — Proyecto Ludovica

Guía de estudio preparada el **18 de octubre de 2026** sobre el código presente en este repositorio. No se modificó código de la aplicación, tests, configuración, migraciones ni datos de desarrollo. Esta es una revisión del módulo Sectores y sus integraciones relevantes; no es una evaluación integral de los 39 criterios del proyecto.

**Idea central para la defensa:** un sector representa una unidad organizativa del hospital. El módulo administra sus datos y responsables, controla cuándo puede utilizarse y procura conservar las referencias históricas del circuito de comidas. Las decisiones importantes están en servicios y consultas compartidos; las pantallas traducen esas decisiones a HTML y la API las expone como JSON.

**Advertencia que debés conocer antes de estudiar:** `tiene_asociaciones()` todavía no considera `Personal.sector_id`. Se reprodujo en SQLite que un sector asociado únicamente a personal recibe baja lógica cuando debería desactivarse. No se borran físicamente la persona ni el sector, pero el sector desaparece de las consultas habituales. La guía explica este pendiente sin presentarlo como resuelto.

## Cómo usar esta guía

1. Para preparar una exposición: leé los apartados 1, 2, 6, 11, 12 y 14.
2. Para defender código en pantalla: estudiá los apartados 3 a 10 con el [anexo de código numerado](CODIGO_SECTORES_NUMERADO.md).
3. Para practicar preguntas: usá el apartado 13 sin mirar primero las respuestas.

Los números `L52`, por ejemplo, son líneas reales del archivo indicado, no del documento. En las tablas se explican todas las instrucciones del núcleo del módulo. Se agrupan solamente continuaciones de una misma expresión, argumentos y construcciones de presentación. Los paréntesis y llaves cierran expresiones; las líneas vacías separan bloques; los comentarios y docstrings documentan, no ejecutan la operación descrita. El anexo conserva también esas líneas para poder seguir el archivo completo sin omisiones.

| Parte | Qué contiene |
| --- | --- |
| 1–2 | Dominio, vocabulario, arquitectura y recorridos completos. |
| 3 | Modelos, tabla de jefes, fechas e índice único parcial. |
| 4 | Cada función de `validators.py`. |
| 5 | Cada función de `queries.py`. |
| 6 | Cada función de `services.py`. |
| 7 | Cada función del controlador HTML. |
| 8–9 | Plantillas y cada endpoint de la API de sectores. |
| 10 | Seguridad, registro, configuración y vínculos con otros módulos. |
| 11–12 | Consigna, rúbrica, observaciones y evidencia de pruebas. |
| 13–14 | Preguntas de defensa, guion oral y repaso. |

## 1. El dominio y las distinciones que no conviene confundir

### 1.1 Sector, usuario y personal

Un **sector** es, por ejemplo, Guardia, Quirófano o Pediatría. Un **usuario** tiene una cuenta y utiliza el sistema. El **personal** representa personas para quienes se piden comidas; no necesita tener una cuenta. Una misma persona real podría aparecer como usuario y como personal, pero son entidades con finalidades diferentes.

La pertenencia de un Jefe de Servicio se almacena en `jefes_sector`. La pertenencia del personal se almacena en `Personal.sector_id`. No hay que buscar una tabla `personal_sector` que el código actual no necesita: una FK nullable ya expresa que cada persona tiene como máximo un sector.

| Concepto | Definición | Ejemplo del código / consecuencia |
| --- | --- | --- |
| Entidad | Objeto con identidad persistente. | `Sector.id` identifica al sector aunque cambie su nombre. |
| Atributo | Dato de una entidad. | `sector.descripcion = "Atención de emergencias"`. |
| Relación | Vínculo entre entidades. | `sector.jefes` contiene objetos `User`. |
| Clave primaria, PK | Identificador único de una fila. | `Sector.id`; en la asociación, `usuario_id`. |
| Clave foránea, FK | Referencia válida a otra tabla. | `Personal.sector_id` referencia `sectores.id`. |
| Estado operativo | Indica si admite nuevas operaciones. | `sector.activo` es un booleano. |
| Baja lógica | Marca una fila como eliminada sin ejecutar un borrado físico. | `sector.delete()` completa `fecha_eliminacion`. |
| Desactivación | Conserva el sector visible, pero lo retira del uso operativo nuevo. | `sector.activo = False`. |

### 1.2 Activo, inactivo y eliminado son situaciones distintas

| Situación | `activo` | `fecha_eliminacion` | Consulta habitual por ID | Nueva asignación |
| --- | --- | --- | --- | --- |
| Activo vigente | `True` | `None` | Lo encuentra. | Puede utilizarse si se cumplen las demás reglas. |
| Inactivo vigente | `False` | `None` | Lo encuentra, también en el detalle JSON. | `obtener_sector_utilizable()` lo rechaza. |
| Eliminado lógicamente | Puede conservar su valor anterior. | Fecha no nula | `get_sector_by_id()` lo excluye. | Se rechaza como inexistente. |

**Detalle importante:** `delete()` no pone `activo=False`. Son dos columnas independientes. Los consumidores correctos comprueban ambas condiciones, directamente o mediante la función compartida. Tampoco hay un filtro global automático de soft delete: cada consulta debe excluir explícitamente los eliminados cuando corresponda.

### 1.3 Reglas de responsables

Un sector puede estar temporalmente sin jefes: el alta no recibe responsables y `[]` es una selección válida. Puede tener varios jefes después de editarlo. Cada jefe puede pertenecer a **como máximo un sector** por la PK de la tabla asociativa. La obligatoriedad de que un usuario Jefe tenga un sector se valida en Usuarios, pero la tabla por sí sola no obliga a que todos los usuarios tengan una fila de asociación.

Esto permite una defensa precisa: «La base garantiza como máximo uno; la regla de asignación obligatoria para las cuentas de Jefe requiere validación de aplicación». No afirmar que la FK comprueba el rol: verifica existencia, no que `Rol.nombre` sea Jefe de Servicio.

## 2. Arquitectura y recorrido de una petición

### 2.1 Responsabilidad de cada capa

| Capa | Archivo principal | Qué decide | Qué no debería resolver |
| --- | --- | --- | --- |
| Modelo | `core/models/sector.py` | Columnas, relación de jefes e integridad declarativa. | Requests, redirects o HTML. |
| Validador | `core/sectores/validators.py` | Formato, longitudes, normalización y parámetros permitidos. | Guardar datos o consultar permisos HTTP. |
| Consulta | `core/sectores/queries.py` | Cómo leer, filtrar, ordenar y contar. | Hacer `commit()`. |
| Servicio | `core/sectores/services.py` | Reglas de negocio y unidad de escritura. | Renderizar una pantalla. |
| Controlador | `web/controllers/sectores.py` | Leer formulario, llamar al dominio y producir respuesta HTML. | Reimplementar unicidad o cardinalidad. |
| Vista | `web/templates/sectores/` | Mostrar datos, errores, filtros y acciones. | Autorizar por sí sola o acceder a la BD. |
| API | `web/api/sectores.py` | Entrada HTTP, roles y salida JSON. | Duplicar reglas del dominio. |

La organización está inspirada en MVC, con el dominio dividido además en validadores, consultas y servicios. No significa que cada archivo coincida exactamente con una única letra del patrón clásico. `core.database` integra la extensión de Flask con SQLAlchemy, por lo que las pruebas de los servicios siguen necesitando un contexto de aplicación, aunque no necesitan una petición HTTP.

```text
Navegador → hook de sesión → controlador HTML → servicio → validador / queries → ORM → BD
                                      ↓ resultado
                            template o flash + redirect

Cliente API → hook Bearer → permiso del endpoint → servicio / consulta → diccionario → JSON
```

### 2.2 Alta completa

`GET /sectors/new` muestra el formulario. `POST /sectors/new` pasa por la protección administrativa, `_form_data()` extrae strings, `crear_sector()` normaliza y valida, consulta duplicados, construye `Sector(**datos)`, lo agrega a la sesión y confirma la transacción. Si funciona, el controlador guarda un mensaje flash y redirige al formulario de alta. Si hay errores, vuelve a renderizar los valores enviados con estado HTTP 400.

No se asignan jefes durante el alta: el servicio tiene tres argumentos y el template muestra el checklist únicamente al editar. Mandar un campo `jefes` manualmente al alta no lo convierte en una asignación: `create()` no se lo pasa al servicio.

### 2.3 Modificación completa

`GET /sectors/7/edit` busca un sector no eliminado y precarga los datos. `POST` obtiene nuevamente el sector, extrae los campos y llama a `modificar_sector()`. Este valida texto, IDs, existencia, rol, asociación a otro sector y reglas del estado **resultante**. Recién después modifica atributos y reemplaza la colección de jefes. Un único `commit()` persiste fila y asociación.

### 2.4 Retiro completo

`GET /sectors/7/delete` muestra qué ocurriría según `evaluar_retiro()`. No modifica la entidad. El `POST` llama a `retirar_sector()`, que vuelve a evaluar las reglas: la confirmación previa no constituye una autorización permanente. Si corresponde, marca baja lógica o desactiva. Si no, devuelve un motivo y el controlador responde 409.

**Esto reduce el uso de decisiones antiguas entre GET y POST, pero no elimina una carrera concurrente dentro del POST.** La consulta y la escritura no tienen aquí un bloqueo explícito que garantice que nadie asocie un jefe entre ambos pasos.

## 3. Modelo, tabla de asociación y mixins

Fuentes: [sector.py](../admin/src/core/models/sector.py), [jefe_sector.py](../admin/src/core/models/jefe_sector.py), [database.py](../admin/src/core/database.py).

### 3.1 `Sector`: lectura de todas sus declaraciones

| Líneas | Código / declaración | Explicación para la defensa |
| --- | --- | --- |
| 1 | Docstring del módulo | Describe qué contiene el archivo. |
| 3 | Importa `BaseModel`, `TimestampMixin`, `SoftDeleteMixin` | Reutiliza mapeo ORM, fechas y eliminación lógica. |
| 4 | Importa `jefes_sector` | Usa la misma tabla de asociación que otros módulos. |
| 5 | `Boolean, Index, String, func, text` | Tipos de columnas, índice, funciones SQL y expresión SQL fija. |
| 6 | `Mapped, mapped_column, relationship` | Anotaciones del ORM, declaración de columnas y relación. |
| 8 | `class Sector(BaseModel, TimestampMixin, SoftDeleteMixin)` | La entidad hereda comportamiento común sin copiar columnas. |
| 9–13 | Docstring de clase | Explica unicidad entre no eliminados y pluralidad de jefes. |
| 15 | `__tablename__ = 'sectores'` | Nombre físico de la tabla. |
| 17 | `id: Mapped[int] = mapped_column(primary_key=True)` | PK entera; la BD genera la identidad al insertar con su mecanismo del dialecto. |
| 18 | `nombre`, `String(50)`, `nullable=False` | Nombre obligatorio, hasta 50 caracteres en el esquema. No incluye por sí solo la regla de unicidad. |
| 19 | `descripcion`, `String(255)`, `nullable=False` | Descripción obligatoria. `NOT NULL` no prohíbe una cadena vacía: eso lo controla el validador. |
| 20–21 | `activo`, `Boolean`, `default=True` | Estado operativo. El default de SQLAlchemy se usa si no se suministra otro valor; el servicio puede crear inactivos. |
| 23–24 | `relationship(secondary=jefes_sector)` | Acceder a `sector.jefes` devuelve usuarios; SQLAlchemy administra la tabla intermedia al cambiar la colección. |
| 27–28 | Comentarios del índice | Justifican la expresión y su ubicación fuera de la clase. |
| 29–35 | Declaración completa de `Index` | Declara un índice funcional, único y parcial, compatible aquí con PostgreSQL y SQLite. |
| 30 | `'uq_sector_nombre_activo'` | Nombre del índice. «Activo» en ese nombre significa no eliminado; no filtra por el booleano `activo`. |
| 31 | `func.lower(Sector.nombre)` | La BD compara la versión en minúsculas. Guardia y GUARDIA entran en conflicto. |
| 32 | `unique=True` | La restricción también se aplica si dos requests superan la consulta previa. |
| 33–34 | `fecha_eliminacion is NULL` | Solo participan sectores no eliminados; un inactivo vigente sigue reservando su nombre. |

`Mapped[str]` describe el atributo ORM y ayuda a herramientas y lectores; no transforma cualquier entrada en texto ni valida automáticamente la longitud del formulario. `relationship` no es otra columna de `sectores`, y no hay un campo `jefes_ids` guardado como lista.

### 3.2 Qué hace exactamente el índice

Ejemplo conceptual equivalente para PostgreSQL — explicativo, no ejecutado en desarrollo:

```sql
CREATE UNIQUE INDEX uq_sector_nombre_activo
ON sectores (lower(nombre))
WHERE fecha_eliminacion IS NULL;
```

| Caso | Resultado |
| --- | --- |
| Existe Guardia activo; crear GUARDIA | Rechazo. |
| Existe Guardia inactivo sin baja lógica; crear guardia | Rechazo. |
| Guardia fue eliminado lógicamente; crear guardia | Se permite una entidad nueva con otro ID. |
| Editar Guardia y conservar su nombre | Se permite: la consulta excluye al propio ID. |
| Crear con espacios externos | Se recortan antes de guardar mediante `.strip()`. |

No elimina acentos ni normaliza espacios internos. No prometer que «Hemoterapia» y una versión acentuada diferente sean equivalentes. Tampoco confundir `String(50)` con una validación uniforme entre motores: SQLite no aplica ese límite de la misma manera que PostgreSQL; por eso la validación de aplicación sigue siendo necesaria.

**Observación de esquema:** `schema_main.sql` está desactualizado en este alcance: no contiene `sectores.activo`, permite descripción nullable y define el índice sobre `nombre`, sin `lower()`. El modelo actual es la fuente para explicar el ORM. `create_all()` crea tablas faltantes, pero no migra automáticamente una tabla existente ni reemplaza su índice. No se inspeccionó el esquema real de PostgreSQL en esta tarea.

### 3.3 `jefes_sector`: cada línea relevante

| Líneas | Construcción | Significado |
| --- | --- | --- |
| 1 | Docstring | Tabla de asociación entre jefes y sectores. |
| 3–4 | Imports | Obtiene el metadata común y los constructores de tablas, columnas y FK. |
| 6–8 | Comentarios | Explican la cardinalidad que impone la PK. |
| 9–10 | Asignación de la tabla `jefes_sector` | Define una tabla de SQLAlchemy Core, sin clase de entidad propia. |
| 11 | `BaseModel.metadata` | La registra junto a las tablas declarativas. |
| 12 | `usuario_id`, FK a `users.id`, PK | El mismo usuario no puede aparecer dos veces, incluso si cambia `sector_id`. |
| 13 | `sector_id`, FK y `nullable=False` | Toda asociación tiene un sector existente; varios usuarios pueden repetir ese sector. |
| 14 | Cierre de `Table` | Finaliza la declaración. |

```text
usuario_id (PK) | sector_id (FK)
       12       |       3
       18       |       3
```

El sector 3 tiene dos jefes. Intentar agregar `(12, 5)` falla por repetir `usuario_id=12`. Si la PK fuera compuesta por ambas columnas, esas dos pertenencias distintas serían posibles: **la elección de la PK implementa una regla del dominio**.

No es una relación muchos a muchos irrestricta aunque use `secondary`. No hay cascada de borrado físico declarada aquí. La tabla tampoco guarda cuándo comenzó o terminó una jefatura: conserva la asociación actual, no un historial temporal de asignaciones.

### 3.4 `BaseModel`, `TimestampMixin` y `SoftDeleteMixin`

| Archivo/líneas | Instrucción | Explicación |
| --- | --- | --- |
| `database.py` 3–6 | Imports | Fecha de Python, extensión de BD, tipos/funciones SQL y base declarativa. |
| 8 | `db = SQLAlchemy()` | Crea la extensión compartida. `db.session` es la unidad de trabajo ORM usada por el módulo. |
| 10–20 | `init_app(app)` | Vincula extensión y app mediante `db.init_app(app)` y devuelve `db`. |
| 22–25 | `BaseModel(DeclarativeBase)` y `__abstract__ = True` | Base para mapear clases, sin una tabla propia para la base. |
| 28–35 | `CreationTimestampMixin` | Aporta solo `fecha_creacion`; no es el mixin que usa Sector. |
| 38–45 | `TimestampMixin.fecha_creacion` | Columna temporal no nula con `default=func.now()`. |
| 46–51 | `fecha_modificacion` | Tiene default inicial y `onupdate=func.now()` para actualizaciones de la fila. |
| 54–61 | `SoftDeleteMixin.fecha_eliminacion` | Columna nullable; `None` significa sin baja lógica. |
| 63–70 | `@property is_deleted` | Permite leer `sector.is_deleted`; devuelve si la fecha no es `None`. No consulta ni confirma nada por sí misma. |
| 72–76 | `delete()` | Asigna `func.now()` a `fecha_eliminacion`. La persistencia ocurre cuando se hace flush/commit. |
| 78–82 | `restore()` | Asigna `None` a la fecha. No tiene ruta de restauración en Sectores. No confirma la transacción. |
| 84–90 | `ensure_created()` | Importa modelos para registrar metadata y crea tablas faltantes. No es una migración. |
| 92–99 | `reset_db()` | Elimina y recrea tablas; es una herramienta destructiva, no participa en altas, modificaciones o bajas de sectores. No se ejecutó en esta revisión. |

`func.now()` representa una función SQL ejecutada en la BD. No es lo mismo que llamar a `datetime.now()` en Python. `DateTime(timezone=True)` expresa el tipo temporal deseado, pero no obliga a que la sesión de PostgreSQL use una zona horaria determinada. No afirmar que estas columnas garantizan por sí solas hora argentina o UTC.

El método `restore()` puede entrar en conflicto con el índice si otro sector vigente reutilizó el nombre. Que exista el método heredado no significa que exista un flujo de restauración seguro y completo en la aplicación.

## 4. `validators.py`: normalizar antes de decidir

Fuente: [validators.py](../admin/src/core/sectores/validators.py). Contrato habitual: devolver datos utilizables y errores separados. Un diccionario vacío es falso en un `if`; por eso los servicios pueden escribir `if errores:`.

### 4.1 Constantes e imports

L3 fija `NOMBRE_MAX=50`; L4, `DESCRIPCION_MAX=255`; L5 relaciona las palabras recibidas con booleanos: `{"activo": True, "inactivo": False}`. L67–68 establecen las listas permitidas de orden y dirección. No requiere acceso a la BD ni objetos de Flask.

### 4.2 `validar_sector(nombre, descripcion, activo)` — L8–49

| Líneas | Qué hace cada instrucción |
| --- | --- |
| 8–21 | Define tres entradas y documenta el retorno `(datos, errores)`. Espera strings o `None`; no es un validador universal de JSON. |
| 22 | Crea un diccionario de errores nuevo para esta llamada. |
| 23 | Si falta el nombre lo reemplaza por `""`; luego recorta espacios externos. |
| 24 | Hace lo mismo con la descripción. |
| 25 | Recorta y pasa el estado a minúsculas. `ACTIVO` llega a ser `activo`. |
| 27–28 | Rechaza nombre vacío, incluyendo uno compuesto solo por espacios. |
| 29–32 | Si el nombre no estaba vacío, rechaza más de 50 caracteres. El `elif` evita mensajes redundantes para ese campo. |
| 34–35 | Rechaza descripción vacía. |
| 36–39 | Rechaza descripción de más de 255 caracteres. |
| 41–42 | Rechaza estados que no estén en el diccionario permitido. |
| 44–47 | Arma los datos normalizados; `.get(activo)` devuelve el booleano o `None` si era inválido. |
| 48–49 | Cierra el diccionario y devuelve ambos resultados, incluso si había errores. El servicio no debe persistir cuando los haya. |

```python
datos, errores = validar_sector("  Guardia  ", " Atención urgente ", "ACTIVO")
assert datos == {"nombre": "Guardia", "descripcion": "Atención urgente", "activo": True}
assert errores == {}
```

La unicidad no se comprueba aquí porque requiere leer la BD. El validador revisa formato y contenido; el servicio combina esos resultados con consultas e integridad.

### 4.3 `validar_ids_jefes(ids)` — L52–64

| Líneas | Instrucción y motivo |
| --- | --- |
| 52–60 | Recibe los valores repetidos del formulario y documenta el resultado. |
| 61 | Abre un bloque que controla errores de conversión. |
| 62 | `int(i)` convierte cada valor; la comprensión de conjunto elimina duplicados; `sorted()` genera una lista ordenada; devuelve esa lista y `{}`. |
| 63–64 | Ante `TypeError` o `ValueError` devuelve lista vacía y un error del campo `jefes`. No acepta parcialmente la lista. |

```python
assert validar_ids_jefes(["8", "3", "8"]) == ([3, 8], {})
assert validar_ids_jefes([]) == ([], {})
```

Convertir no demuestra que un usuario exista. Esa comprobación y el rol pertenecen a `_validar_jefes()`. Tampoco se verifica positividad ni rango máximo aquí: un ID negativo se convierte y luego normalmente falla por inexistencia. Entradas programáticas booleanas o flotantes no tienen el mismo contrato que los strings del formulario; no presentar esta función como validación estricta de tipos JSON.

### 4.4 `_entero_positivo(valor)` — L71–84

| Líneas | Explicación |
| --- | --- |
| 71–79 | Helper interno; retorna entero positivo o `None`. El guion bajo es una convención, no una prohibición de acceso. |
| 80–81 | Convierte a string, recorta y aplica `int()`. |
| 82–83 | Si no puede convertir, devuelve `None`. |
| 84 | Devuelve el número solo si es mayor que cero. |

`" 2 "` produce `2`; `"0"`, `"-3"`, `"1.5"` y una palabra producen `None`.

### 4.5 `validar_filtros_listado(args)` — L87–145

Este listado HTML es tolerante: informa errores y usa valores por defecto para poder mostrar resultados. El controlador no responde 400 por filtros inválidos.

| Líneas | Lectura detallada |
| --- | --- |
| 87–101 | Define el contrato del mapping de parámetros y las claves de salida. |
| 102 | Inicializa errores. |
| 104 | Obtiene y recorta el filtro parcial `nombre`. |
| 105–109 | Si supera 50 caracteres, informa error y elimina ese filtro, asignando `""`. |
| 111 | Obtiene el estado textual, recorta y pasa a minúsculas. |
| 112 | Busca el booleano correspondiente; si falta el filtro, queda `None`, que significa todos. |
| 113–114 | Si se escribió un estado no vacío inválido, informa error. Es importante usar `is None`: `False` es un estado válido. |
| 116 | Lee y recorta el identificador del jefe. |
| 117 | Si hay texto, usa `_entero_positivo`; si no, deja `None`. |
| 118–119 | Identificador no vacío no convertible/positivo: error de `jefe_id`. |
| 121 | Lee el orden con default `nombre` y lo normaliza. |
| 122–124 | Solo permite `nombre` o `fecha_creacion`; si falla, informa y restaura `nombre`. |
| 126 | Lee `dir`, con default `asc`, y normaliza. |
| 127–129 | Solo permite `asc` o `desc`; si falla, informa y restaura `asc`. |
| 131 | Lee el número de página textual. |
| 132 | Página ausente equivale a 1; si está presente la convierte con el helper. |
| 133–135 | Página inválida: error en `page` y fallback a 1. |
| 137–144 | Construye seis filtros: nombre, activo, jefe, orden, dirección y página. |
| 145 | Devuelve filtros y errores. La clave de entrada `dir` pasa a llamarse `direccion`; `page`, `pagina`. |

No comprueba que el `jefe_id` corresponda a un jefe real: valida formato del filtro, no una asignación. Un ID positivo inexistente normalmente da una búsqueda sin resultados.

### 4.6 `validar_filtros_api(args)` — L148–156

| Líneas | Explicación |
| --- | --- |
| 148–149 | Adapta la validación para el contrato JSON. |
| 150 | Copia los parámetros a un dict para no mutar `request.args`. |
| 151 | Extrae y quita `estado`; si no vino, usa `activo`. |
| 152 | Reutiliza la validación de filtros del listado. |
| 153–154 | Exige exactamente `activo` o `todos` para `estado`. No aplica aquí `.strip().lower()` a ese valor. |
| 155 | Fuerza `activo=True` si se pidió `activo`; para `todos`, `None`. |
| 156 | Devuelve filtros y errores; la API detiene el pedido con 400 si hay errores. |

| Síntesis | HTML | API |
| --- | --- | --- |
| Estado por defecto | Todos los no eliminados. | Solo activos no eliminados. |
| Parámetro principal de estado | `activo=activo` o `activo=inactivo`. | `estado=activo` o `estado=todos`. |
| Filtro inválido | Mensaje y resultado con fallback, HTTP 200. | JSON de errores, HTTP 400. |

La API hereda además nombre, jefe, orden y paginación. Si se envía `activo` junto con `estado`, este último determina el filtro final, aunque un `activo` inválido puede dejar un error de la validación compartida. Conviene usar el contrato documentado.

## 5. `queries.py`: cómo lee SQLAlchemy

Fuente: [queries.py](../admin/src/core/sectores/queries.py). No contiene `commit()`. Sus lecturas usan la sesión existente y pueden participar en una transacción; «solo lectura» no significa que SQLAlchemy nunca pueda hacer autoflush de cambios pendientes antes de consultar.

### 5.1 Imports — L3–12

`select` construye consultas; `func` representa funciones SQL; `selectinload` precarga relaciones. La constante del rol evita escribir su nombre repetidamente. Se importan la sesión, la tabla intermedia y los modelos que intervienen en joins y condiciones. No se importa `Personal`: eso coincide con la omisión encontrada en la comprobación de asociaciones.

### 5.2 `get_sector_by_id(sector_id)` — L15–28

| Líneas | Explicación |
| --- | --- |
| 15–23 | Busca por identificador y documenta `Sector` o `None`. |
| 24 | Empieza `select(Sector)`: selecciona entidades ORM. |
| 25 | Exige igualdad con el ID solicitado. |
| 26 | Exige `fecha_eliminacion IS NULL`. No exige activo. |
| 27–28 | Finaliza y ejecuta con `scalars()`, que entrega entidades; `.first()` toma la primera o `None`. |

La PK asegura que hay como máximo una coincidencia. Se usa para mostrar/editar inactivos y para históricos, no para autorizar una nueva asignación.

### 5.3 `get_sector_by_nombre(nombre, excluir_id=None)` — L31–47

| Líneas | Explicación |
| --- | --- |
| 31–40 | Parámetro opcional para ignorar al sector editado. |
| 41 | Construye selección de sectores. |
| 42 | Compara `lower(nombre)` en SQL con `.lower()` del string en Python. |
| 43–44 | Excluye baja lógica. Incluye inactivos. |
| 45–46 | Si se suministró exclusión, agrega `Sector.id != excluir_id`. |
| 47 | Ejecuta y devuelve una entidad o `None`. |

Sin la exclusión, guardar el mismo nombre en una edición se rechazaría a sí mismo. La normalización con `.strip()` es responsabilidad del validador antes de llamar a esta consulta.

### 5.4 `get_users_by_ids(ids)` — L50–66

| Líneas | Explicación |
| --- | --- |
| 50–58 | Recibe IDs normalizados; puede devolver menos usuarios si alguno no existe. |
| 59–60 | Lista vacía: retorna sin consultar. |
| 61–62 | Selecciona usuarios. |
| 63 | `selectinload(User.rol)` precarga roles para que el servicio no haga una consulta por usuario al revisarlos. |
| 64 | Filtra IDs con `IN` y usuarios no eliminados. No descarta bloqueados. |
| 65–66 | Ejecuta y materializa una lista de `User`. |

### 5.5 `get_jefes_en_otro_sector(ids, sector_id)` — L69–87

| Líneas | Explicación |
| --- | --- |
| 69–78 | Retorna pares usuario/sector que explicarían una asignación inválida. |
| 79–80 | Sin IDs no necesita consultar. |
| 81–82 | Selecciona dos entidades, `User` y `Sector`. |
| 83 | Une usuario con tabla intermedia por `usuario_id`. `.c` permite acceder a las columnas de una `Table`. |
| 84 | Une la asociación con el sector por su FK. |
| 85 | Solo revisa los IDs elegidos y excluye el sector actual. |
| 86–87 | Ejecuta y retorna filas convertibles en pares. |

No filtra sectores inactivos ni eliminados: una asociación existente en otro sector sigue ocupando al usuario. La PK tampoco permitiría asociarlo otra vez. `Result.tuples()` emite actualmente una advertencia de deprecación; las pruebas pasan, pero es un detalle de mantenimiento.

### 5.6 `tiene_jefes_activos(sector_id)` — L90–108

| Líneas | Explicación |
| --- | --- |
| 90–98 | Responde si existe algún usuario vinculado activo y no eliminado. |
| 99–100 | Construye una selección de IDs de la asociación. |
| 101 | Hace join con `User` para leer su estado. |
| 102–103 | Restringe al sector solicitado. |
| 104 | Exige `User.activo IS TRUE`. |
| 105–107 | Excluye usuarios eliminados y cierra la consulta. |
| 108 | La convierte en `EXISTS` y obtiene el booleano con `scalar()`. No necesita traer una lista completa. |

La comprobación no vuelve a filtrar el rol: toma a los usuarios vinculados por esa tabla. Esto conserva la protección ante una asociación incoherente, siempre que el usuario esté activo.

### 5.7 `tiene_asociaciones(sector_id)` — L111–125

| Líneas | Explicación |
| --- | --- |
| 111–122 | Documenta asociaciones e históricos, pero contiene una afirmación desactualizada: Personal sí tiene sector en el modelo actual. |
| 123 | Construye la subconsulta de cualquier fila de `jefes_sector` para el sector. |
| 124 | Construye la subconsulta de cualquier pedido del sector. |
| 125 | Consulta si existe al menos una de ambas: `usuarios.exists() \| pedidos.exists()` es un OR SQL. |

No filtra usuarios bloqueados ni pedidos eliminados porque incluso esos vínculos deben contar para conservar información histórica. **Falta personal** y tampoco considera directamente cupos ni programaciones sin pedidos. No afirmar que la consulta inspecciona todas las FK del sector.

### 5.8 `listar_jefes_servicio()` — L128–143

| Líneas | Explicación |
| --- | --- |
| 128–134 | Entrega pares `(User, Sector o None)` para filtros y checklist. |
| 135–136 | Selecciona usuario y posible sector. |
| 137 | Join al rol usando la relación `User.rol`. |
| 138 | `outerjoin` a la asociación conserva usuarios sin sector. |
| 139 | Segundo `outerjoin` obtiene el sector si existe. |
| 140 | Exige rol Jefe y usuario no eliminado; incluye usuarios bloqueados. |
| 141 | Ordena por apellido y nombre. |
| 142–143 | Ejecuta y devuelve pares. |

Con un inner join a la asociación desaparecerían los jefes libres y no podrían seleccionarse desde esta lista. La interfaz muestra a los ocupados para explicar por qué no están disponibles.

### 5.9 `listar_sectores` — L146–197

| Líneas | Explicación |
| --- | --- |
| 146–165 | Define filtros y defaults, incluyendo `por_pagina=25` si se llamara directamente; el servicio lo reemplaza por el valor configurado. |
| 166 | Inicia condiciones con exclusión de baja lógica, obligatoria para este listado. |
| 167–168 | Si hay nombre, agrega búsqueda parcial sin mayúsculas con `icontains` y escape de comodines. |
| 169–170 | Si el filtro no es `None`, aplica `IS TRUE` o `IS FALSE`. `if activo:` rompería la búsqueda de inactivos. |
| 171–178 | Si se eligió jefe, agrega una subconsulta correlacionada `EXISTS` que relaciona sector exterior e ID del jefe. |
| 181 | Cuenta sectores con las mismas condiciones; `*condiciones` desempaqueta la lista como argumentos. |
| 183 | Selecciona columna de orden: nombre en minúsculas o fecha. La entrada ya fue validada contra una lista permitida. |
| 184–185 | Dirección descendente: columna e ID descendentes. |
| 186–187 | Dirección ascendente: columna e ID ascendentes. El ID desempata. |
| 189–190 | Construye selección de entidades para la página. |
| 191 | Precarga jefes mediante `selectinload(Sector.jefes)`. |
| 192 | Aplica las mismas condiciones del conteo. |
| 193 | Aplica los dos criterios del orden con `*orden_sql`. |
| 194 | Salta `(pagina - 1) * por_pagina` filas. |
| 195 | Limita la cantidad de entidades de esa página. |
| 196–197 | Ejecuta, materializa lista y retorna `(sectores, total)`. |

| Concepto | Definición aplicada | Ejemplo |
| --- | --- | --- |
| `select` | Construye una expresión; no la ejecuta todavía. | `select(Sector)`. |
| `scalar` | Devuelve el primer valor escalar de la consulta. | Un conteo o un booleano de `EXISTS`. |
| `scalars` | Produce los valores de la primera columna/entidad por fila. | Lista de objetos Sector. |
| `execute` | Permite resultados de varias entidades por fila. | `(User, Sector)`. |
| `EXISTS` | Pregunta si hay alguna coincidencia sin multiplicar filas exteriores. | Filtrar por jefe. |
| `selectinload` | Precarga relaciones en una consulta adicional por lote. | Evita una consulta de jefes por cada sector mostrado. |
| Orden determinista | Desempata con un valor único. | Dos fechas iguales se ordenan después por ID. |
| `autoescape=True` | Trata `%` y `_` ingresados como texto literal para esta búsqueda. | Buscar `%` no equivale a pedir cualquier nombre. |

Dos matices para destacar: la parametrización ORM es la protección contra inyección; `autoescape` resuelve el significado de comodines de `LIKE`, que es otro problema. Además, el desempate por ID estabiliza el orden con los datos presentes, pero no convierte OFFSET en una fotografía inmutable si se agregan o borran sectores entre páginas.

## 6. `services.py`: decisiones de negocio y escritura

Fuente: [services.py](../admin/src/core/sectores/services.py). Esta es la parte que más conviene dominar para la defensa. Cada operación devuelve un resultado junto con errores; no usa `request`, `flash`, `redirect` ni `render_template`.

### 6.1 Imports, mensajes y contratos — L3–36

L3 importa `func` para fechas SQL; L4, `IntegrityError`; L6, el nombre canónico del rol; L7, el tamaño de página configurable; L8, la sesión; L9, el modelo; L10, las consultas; L11, las validaciones.

L13 define el mensaje de nombre duplicado; L14, responsable inexistente; L15–17, desactivar con usuarios activos; L18–20, usuarios activos en un sector ya inactivo; L21–23, nuevas asignaciones a un sector que quedará inactivo; L24–26, conflicto de integridad no identificado como nombre duplicado. L27 describe el bloqueo del retiro por usuarios activos; L28, el retiro imposible de un inactivo con asociaciones; L29–32, inexistencia e inactividad para nuevas operaciones. L35–36 definen las dos acciones de retiro: `"eliminar"` y `"desactivar"`.

No son mensajes intercambiables: el campo y la situación importan. `errores["nombre"]` se muestra junto al nombre; `errores["general"]` no corresponde a un campo particular.

| Operación | Éxito | Error |
| --- | --- | --- |
| Crear/modificar | `(sector, {})` | `(None, {campo: mensaje})` |
| Validar uso de sector | `(sector, None)` | `(None, mensaje)` |
| Evaluar/ejecutar retiro | `(accion, None)` | `(None, mensaje)` |
| Obtener listado | Diccionario con entidades y paginación. | Asume filtros normalizados y configuración válida. |

### 6.2 `crear_sector(nombre, descripcion, activo)` — L39–69

| Líneas | Instrucción y explicación |
| --- | --- |
| 39–51 | Firma y docstring: alta con datos, unicidad y retorno explícito. |
| 52 | Ejecuta el validador y recibe datos normalizados y errores. |
| 53–55 | Solo consulta duplicados si el campo nombre no tiene un error previo. El `and` usa cortocircuito. |
| 56 | Si existe coincidencia, agrega error de nombre duplicado. |
| 57–58 | Ante cualquier error, retorna antes de construir o modificar una entidad. |
| 60 | `Sector(**datos)` desempaqueta el dict como argumentos con nombre. No inserta todavía por sí solo. |
| 61 | `add()` registra la entidad nueva en la sesión. |
| 62–63 | Intenta confirmar; `commit()` primero realiza el flush necesario para enviar cambios. |
| 64–66 | Si la BD rechaza una restricción de integridad, revierte la transacción y deja la sesión utilizable. |
| 67 | Traduce ese error a nombre duplicado. Es un mapeo amplio: no inspecciona qué restricción exacta falló. |
| 69 | Devuelve la entidad persistida y ningún error. |

```python
sector, errores = services.crear_sector("Guardia", "Atención de urgencias", "activo")
if errores:
    print(errores)
else:
    print(sector.id, sector.nombre)
```

El ejemplo presupone contexto de aplicación y base configurada; no es una instrucción para ejecutarlo sobre la base de desarrollo antes de la defensa.

**Por qué hay dos controles de unicidad:** la consulta previa permite dar un mensaje claro. El índice único es el que arbitra si dos transacciones consultan a la vez y ambas creen que el nombre está libre. Una puede confirmar; la otra recibe `IntegrityError`. La consulta previa sola tiene una ventana entre «comprobar» e «insertar».

### 6.3 `modificar_sector` — L72–138

| Líneas | Lectura de cada instrucción |
| --- | --- |
| 72–94 | Contrato y reglas: modifica datos y responsables, conservando referencias de pedidos. Valida el estado resultante. |
| 95 | Guarda el ID en una variable local antes de la operación y de un posible rollback. |
| 96 | Valida los atributos del sector. |
| 97 | Valida/convierten los IDs del formulario y elimina repetidos. |
| 98 | `errores \|= errores_jefes` une diccionarios de errores sobre el primero. No es un OR booleano ni un OR SQL. |
| 100–102 | Busca nombre duplicado excluyendo el sector actual, solo si nombre era válido. |
| 103 | Agrega el error de duplicación. |
| 105 | Solo verifica responsables contra la BD si sus IDs tenían formato convertible. |
| 106 | `_validar_jefes()` obtiene los usuarios y revisa existencia, rol y pertenencia. |
| 107–108 | Si devuelve mensaje, lo registra bajo `jefes`. |
| 109 | Si el estado final es inactivo y algún jefe de la selección final está activo, impide la combinación. |
| 110–111 | Si el sector antes estaba activo, el error corresponde a la desactivación y se asocia al campo `activo`. |
| 112–113 | Si ya estaba inactivo, señala la asociación inválida en `jefes`. |
| 114–115 | Si no había jefes activos, igualmente rechaza asignar cualquier jefe nuevo a un sector que quedará inactivo, aunque esté bloqueado. |
| 117–118 | Si apareció cualquier error, sale sin aplicar las asignaciones de L123–128. |
| 120–122 | Entra en `db.session.no_autoflush` para que una lectura de relaciones no fuerce un envío prematuro de las modificaciones que siguen. |
| 123 | Asigna nombre normalizado. |
| 124 | Asigna descripción normalizada. |
| 125 | Asigna el booleano de estado normalizado. |
| 126 | Reemplaza toda la colección de responsables por la selección validada. El ORM sincroniza la tabla asociativa. |
| 127–128 | Actualiza explícitamente fecha de modificación, incluso si solo cambió la asociación. |
| 129–130 | Hace un único `commit()` para los atributos y la relación. |
| 131–133 | Si hay conflicto de integridad, hace rollback. |
| 134–135 | Después del rollback vuelve a consultar el nombre: si ahora está ocupado, devuelve error de duplicación. |
| 136 | Si no detectó esa duplicación, informa conflicto general. No identifica exactamente el origen de todos los conflictos. |
| 138 | Devuelve sector actualizado y errores vacíos. |

**Estado resultante:** si el sector tiene una jefa activa y en el mismo envío se la quita de `jefes_ids`, la validación permite desactivarlo. No evalúa solamente los responsables anteriores. Es una decisión coherente si la operación completa deja de tener usuarios activos vinculados.

| Estado final | Selección de jefes | Resultado de negocio |
| --- | --- | --- |
| Activo | Jefes válidos, libres o ya del propio sector | Permitido, estén activos o bloqueados. |
| Inactivo | Conserva algún jefe activo | Rechazado. |
| Inactivo | Incorpora jefe nuevo bloqueado | Rechazado. |
| Inactivo | Conserva exclusivamente jefes previos bloqueados | Permitido. |
| Inactivo | Lista vacía | Permitido. |
| Activo, venía inactivo | Incorpora jefe nuevo válido | El servicio lo permite en el mismo envío. |

No se exige un mínimo de un jefe. Al reemplazar la colección, enviar una lista vacía elimina las asociaciones existentes. Esto hace importante entender qué controles HTML se envían y cuáles no.

### 6.4 Autoflush, flush, commit y rollback

| Término | Definición precisa | Aplicación aquí |
| --- | --- | --- |
| Sesión ORM | Sigue entidades y cambios pendientes de una unidad de trabajo. | `db.session`. |
| Flush | Sincroniza cambios pendientes con SQL dentro de la transacción. | Puede producir un `IntegrityError` antes del commit si una lectura dispara autoflush. |
| Autoflush | Flush automático previo a determinadas operaciones ORM. | Cargar `sector.jefes` puede requerir leer la BD. |
| `no_autoflush` | Suspende ese envío automático durante el bloque. | Mantiene el envío de esta modificación dentro del posterior `try` de commit. |
| Commit | Confirma la transacción, con flush previo. | Persiste cambios de sector y jefes como unidad. |
| Rollback | Revierte la transacción y restablece la sesión tras el fallo. | Impide conservar cambios parciales de una edición fallida. |

`no_autoflush` **no** es un candado, no evita que otro usuario escriba y no impide que `commit()` haga flush. El servicio captura `IntegrityError`, no cualquier problema posible: una desconexión u otra excepción necesita manejo adicional a otro nivel.

### 6.5 `_hay_jefes_nuevos(jefes, sector)` — L141–155

| Líneas | Explicación |
| --- | --- |
| 141–153 | Helper que distingue selección existente de incorporación nueva. |
| 154 | Arma un conjunto de IDs de responsables actuales: `{jefe.id for jefe in sector.jefes}`. |
| 155 | `any(jefe.id not in actuales for jefe in jefes)` responde True apenas encuentra un seleccionado que no pertenecía al conjunto actual; con lista vacía devuelve False. |

El conjunto hace claras y eficientes las comprobaciones de pertenencia. No compara objetos por posición ni exige que el orden de los checkboxes coincida con el orden de la relación.

### 6.6 `_validar_jefes(ids, sector_id)` — L158–181

| Líneas | Explicación |
| --- | --- |
| 158–167 | Define validación de reglas dependientes de datos persistidos. |
| 168 | Obtiene usuarios no eliminados de la lista. |
| 169–170 | Si hay menos usuarios que IDs, alguno no existe o está eliminado: devuelve error sin seguir. La lista de IDs ya fue deduplicada. |
| 172–176 | Construye mensajes para cada usuario cuyo rol actual no sea Jefe de Servicio. |
| 177–180 | Agrega mensajes con nombre del usuario y del otro sector al que pertenece. |
| 181 | Retorna usuarios y los mensajes concatenados; si no hay mensajes, `"" or None` produce `None`. |

La primera fase asegura que comparar longitudes tenga significado. Si se permitieran duplicados en `ids`, dos entradas idénticas podrían parecer un usuario inexistente. Las consultas precargan el rol para esta revisión.

### 6.7 `evaluar_retiro(sector)` — L184–205

| Líneas | Explicación |
| --- | --- |
| 184–198 | Función de evaluación: no asigna columnas ni hace commit. La referencia «a futuro personal» de la docstring está desactualizada. |
| 199–200 | Primero comprueba usuarios activos vinculados. Si hay alguno, devuelve acción `None` y motivo. |
| 201–202 | Si la consulta de asociaciones no encuentra nada, devuelve `eliminar`. Esto incluye un sector ya inactivo sin asociaciones. |
| 203–204 | Si tiene asociaciones y ya está inactivo, no permite eliminarlo ni repetir una desactivación; devuelve motivo. |
| 205 | Si tiene asociaciones, está activo y no hay usuarios activos, devuelve `desactivar`. |

| Usuarios activos | Asociaciones detectadas | Estado actual | Resultado |
| --- | --- | --- | --- |
| Sí | Cualquiera | Cualquiera | Bloqueo. |
| No | No | Activo o inactivo | Baja lógica. |
| No | Sí | Activo | Desactivación. |
| No | Sí | Inactivo | Bloqueo: ya inactivo con información. |

«Asociaciones detectadas» significa actualmente **jefes o pedidos**. No equivale a «todas las asociaciones reales». Este es el punto exacto del incumplimiento de CRI-18 por personal.

### 6.8 `retirar_sector(sector)` — L208–232

| Líneas | Explicación |
| --- | --- |
| 208–221 | Define el retiro y documenta que conserva las filas históricas. |
| 222 | Reevalúa la decisión contra el estado consultado al procesar la operación. |
| 223–224 | Si se bloqueó, devuelve el error sin modificar el sector. |
| 226–227 | Para acción eliminar, llama al método heredado `delete()`: marca fecha, no ejecuta `db.session.delete()`. |
| 228–229 | Para la otra acción válida, pone `activo=False`. |
| 230 | Fija fecha de modificación explícitamente. |
| 231 | Confirma la transacción. A diferencia de crear/modificar, no tiene `try/except` ni rollback local. |
| 232 | Devuelve acción realizada y error `None`. |

En la rama de baja lógica, cambiar `fecha_eliminacion` actualiza la fila, por lo que puede dispararse el `onupdate` de `fecha_modificacion`. No borra ni renombra pedidos, autorizaciones ni entregas. Pero conservar filas no garantiza que todas las vistas históricas puedan acceder bien al sector si se lo ocultó incorrectamente por baja lógica.

### 6.9 `obtener_sector_utilizable(sector_id)` — L235–254

| Líneas | Explicación |
| --- | --- |
| 235–248 | Define la puerta de entrada para nuevas asignaciones de otros módulos. |
| 249 | Busca sector no eliminado con la query compartida. |
| 250–251 | Inexistente o eliminado: devuelve error de inexistencia. |
| 252–253 | Inactivo: devuelve error específico de sector no utilizable. |
| 254 | Vigente y activo: devuelve sector y `None`. |

```python
sector, error = obtener_sector_utilizable(sector_id)
if error:
    return None, {"sector_id": error}
```

Es un fragmento real del patrón de integración, expresado sin depender de HTTP. Los módulos Personal, Usuarios y Cupos lo reutilizan para nuevas asociaciones. Pedidos obtiene el sector activo del jefe mediante su propia consulta, que aplica las mismas condiciones esenciales y además resuelve la identidad. No decir que absolutamente todos los módulos llaman literalmente a este helper.

### 6.10 `obtener_listado_sectores(filtros)` — L257–294

| Líneas | Explicación |
| --- | --- |
| 257–270 | Contrato del resultado y ajuste de páginas fuera de rango. |
| 271 | Lee el tamaño real desde configuración. Si no hay fila de ajustes, el default general es 10. |
| 272 | Obtiene la página normalizada. |
| 273–280 | Construye argumentos de consulta con nombre, estado, jefe, orden, dirección y tamaño. |
| 282 | Consulta entidades y total para esa página. |
| 283 | Calcula techo de `total / por_pagina` usando enteros y asegura al menos una página. |
| 284–286 | Si se pidió más que la última página, usa la última y vuelve a consultar. |
| 288–294 | Devuelve entidades, total, página efectiva, total de páginas y tamaño. |

```python
total = 23
por_pagina = 10
total_paginas = max(1, -(-total // por_pagina))
assert total_paginas == 3
assert (3 - 1) * por_pagina == 20
```

El doble negativo permite división entera con redondeo hacia arriba: `-23 // 10` da `-3`, y negarlo produce `3`. El tamaño no lo decide un parámetro arbitrario del cliente. La configuración administrativa valida el rango 1–25; el servicio asume ese valor válido. Una escritura externa de cero en la BD no queda saneada por esta función.

### 6.11 `obtener_sector(sector_id)` — L297–299

L297 define la función; L298 documenta que incluye desactivados; L299 delega a `queries.get_sector_by_id()`. Es una fachada mínima utilizada por la API. «Vigente» aquí significa no eliminado, no necesariamente activo.

### 6.12 `serializar_sector(sector)` — L302–312

| Líneas | Explicación |
| --- | --- |
| 302–303 | Define una proyección explícita para salida pública de la API. |
| 304 | Empieza el dict serializable. |
| 305 | Expone ID. |
| 306 | Expone nombre. |
| 307 | Expone descripción. |
| 308 | Expone booleano `activo`. |
| 309 | Agrega representación textual `estado`, derivada del booleano. No es una segunda columna. |
| 310 | Convierte fecha de creación a ISO con `.isoformat()`. |
| 311 | Hace lo mismo con fecha de modificación. |
| 312 | Finaliza el dict. |

No devuelve `sector.__dict__`: elige datos y excluye credenciales y responsables. Tener una relación ORM no obliga a exponerla por JSON. Las fechas se esperan no nulas en entidades persistidas; esta función no está pensada para serializar cualquier instancia transitoria sin fechas.

## 7. Controlador HTML: cada función y su respuesta

Fuente: [web/controllers/sectores.py](../admin/src/web/controllers/sectores.py).

### 7.1 Imports, Blueprint y decoradores — L3–17

`Blueprint` agrupa rutas; `abort` interrumpe con error HTTP; `flash` guarda feedback; `redirect` devuelve redirección; `render_template` produce HTML; `request` expone la petición; `url_for` construye URLs por endpoint. L13–15 importan el dominio, el validador del listado y el control administrativo. L17 crea `Blueprint("sectores", __name__, url_prefix="/sectors")`.

En una función decorada, Python aplica primero el decorador más cercano: `admin_required` construye la vista protegida y el decorador `bp.get`/`bp.post` registra esa vista. `functools.wraps` conserva su nombre y metadatos para no perder la identidad de la función original.

| Ruta | Función | Efecto |
| --- | --- | --- |
| `GET /sectors`, `GET /sectors/list` | `index` | Buscar y mostrar listado. |
| `GET /sectors/new` | `new` | Mostrar alta. |
| `POST /sectors/new` | `create` | Crear. |
| `GET /sectors/<id>/edit` | `edit` | Mostrar ficha editable. |
| `POST /sectors/<id>/edit` | `update` | Modificar datos y jefes. |
| `GET /sectors/<id>/delete` | `confirm_delete` | Mostrar decisión de retiro. |
| `POST /sectors/<id>/delete` | `delete` | Ejecutar retiro. |

`<int:sector_id>` convierte el segmento compatible a un entero antes de llamar a la función; no comprueba la existencia en la BD. No hay una vista HTML `show` independiente: la lectura individual administrativa se realiza en la edición.

### 7.2 `_form_data()` — L20–31

L20–25 definen y documentan el helper. L26 abre un dict; L27 obtiene `nombre` con default vacío; L28 hace lo mismo con `descripcion`; L29 con `activo`; L30 usa `getlist("jefes")`; L31 cierra y devuelve el dict.

`request.form` puede contener varias entradas bajo la misma clave. `getlist` conserva todos los checkboxes seleccionados. Si ninguno viene, devuelve `[]`. `get("jefes")` perdería el resto de la selección.

### 7.3 `_get_sector_or_404(sector_id)` — L34–39

L34–35 definen el propósito; L36 llama a la query que excluye eliminados; L37 comprueba `is None`; L38 aborta con 404; L39 devuelve la entidad si existe. El `abort()` es apropiado aquí porque esta es capa HTTP. No se traslada esa decisión al validador de dominio.

### 7.4 `_render_form(form, errores, sector=None, status=200)` — L42–61

L42–50 describen el formulario compartido. L51 consulta jefes solamente si existe sector: en alta usa lista vacía. L52 abre el retorno `(HTML, status)`; L53–59 renderizan `sectores/form.html` pasando valores, errores, sector y responsables disponibles; L60 agrega el estado HTTP; L61 termina la tupla.

No vuelve a leer los datos enviados desde la BD: el argumento `form` permite conservar lo que escribió el usuario tras un error.

### 7.5 `new()` — L64–68

L64 registra GET `/new`; L65 exige administrador; L66 define la vista; L67 documenta; L68 renderiza un formulario con estado inicialmente activo y sin errores. Solo muestra, no crea una fila.

### 7.6 `create()` — L71–91

| Líneas | Explicación |
| --- | --- |
| 71–78 | Registra POST, protege y documenta el flujo. |
| 79 | Extrae formulario. |
| 80–82 | Invoca el servicio con nombre, descripción y estado, sin jefes. |
| 84 | Si hay errores, el servicio no creó la entidad. |
| 85–87 | Guarda un flash de error global. |
| 88 | Renderiza el mismo formulario con valores y errores por campo; responde 400. |
| 90 | Flash de éxito con el nombre persistido. |
| 91 | Redirige a `.new`, es decir, el endpoint del mismo Blueprint. Flask usa 302 por defecto. |

La redirección concreta vuelve al alta, no al listado. El patrón POST/Redirect/GET evita que un refresh normal de la página final reenvíe el POST; no evita por sí solo dobles clics o dos solicitudes simultáneas. La unicidad sigue siendo necesaria.

### 7.7 `edit(sector_id)` — L94–105

L94–97 registran y documentan el GET protegido. L98 busca o aborta. L99 inicia los valores del formulario; L100 copia nombre; L101 descripción; L102 convierte booleano a la palabra que esperan los radios; L103 convierte IDs de jefes a strings para compararlos con los valores HTML; L104 cierra el dict; L105 renderiza sin errores y con la entidad.

### 7.8 `update(sector_id)` — L108–137

| Líneas | Explicación |
| --- | --- |
| 108–115 | POST protegido y contrato de la respuesta. |
| 116 | Busca sector no eliminado. |
| 117 | Extrae valores del formulario. |
| 118–124 | Llama al servicio con entidad y cuatro componentes de datos, incluyendo la lista completa de jefes. |
| 126–130 | Si hay errores, registra feedback global. |
| 131 | Re-renderiza con HTTP 400, valores enviados y la entidad original. |
| 133–136 | En éxito, flash con el nombre actualizado. |
| 137 | Redirige al GET de edición del mismo sector. |

El controlador no hace `commit()`: la operación ya fue confirmada o revertida por el servicio. Nombre duplicado en este formulario responde 400; no prometer que todo duplicado del sistema responde 409. El contrato de la API y el del HTML deben leerse por separado.

### 7.9 `confirm_delete(sector_id)` — L140–148

L140–143 registran GET, exigen administrador y describen la confirmación. L144 obtiene sector; L145 evalúa acción y error sin escribir; L146–148 renderizan `sectores/delete.html`. Incluso si la pantalla muestra un bloqueo, este GET normalmente devuelve 200 porque la página de explicación se mostró correctamente.

### 7.10 `delete(sector_id)` — L151–178

| Líneas | Explicación |
| --- | --- |
| 151–157 | Registra POST de retiro, exige administrador y documenta errores. |
| 158 | Busca la entidad o responde 404. |
| 159 | Conserva el nombre para construir el mensaje. |
| 160 | Ejecuta el retiro mediante servicio. |
| 162–168 | Ante error de negocio, vuelve a la confirmación con `accion=None`, motivo y HTTP 409. |
| 170–171 | Si fue baja lógica, registra el mensaje de eliminación. |
| 172 | Redirige a `home`, no a la edición de una entidad que ya no será encontrada. |
| 174–177 | Para desactivación, informa que conserva su historial. |
| 178 | Redirige a edición, porque el sector inactivo sigue siendo consultable. |

La acción real no se toma de un campo oculto enviado por el cliente. El backend vuelve a decidirla con las reglas. Esto impide que cambiar el texto de un formulario fuerce la rama de eliminación.

### 7.11 `index()` — L181–208

| Líneas | Explicación |
| --- | --- |
| 181–184 | Dos rutas GET apuntan a la misma vista protegida. |
| 185–189 | Documenta filtros y tolerancia a inválidos. |
| 190 | Valida `request.args`, es decir, la query string. |
| 191 | Obtiene página y total con el servicio compartido. |
| 193–194 | Prepara el formulario con nombre normalizado. |
| 195–197 | Mapea `True` a `activo`, `False` a `inactivo` y `None` a vacío. |
| 198 | Conserva el jefe seleccionado. |
| 199 | Conserva el orden. |
| 200–201 | Vuelve a usar la clave HTML `dir` para la dirección. |
| 202–206 | Renderiza listado con formulario, errores y catálogo de jefes. |
| 207 | `**resultado` entrega sectores, totales y paginación como variables del template. |
| 208 | Cierra el render. Al no especificar otro estado, responde 200. |

| Definición HTTP | Ejemplo de este módulo |
| --- | --- |
| 200: consulta o pantalla mostrada | GET listado, formulario o confirmación. |
| 302: redirección | Tras guardar o retirar correctamente. |
| 400: datos inválidos | POST de alta o edición que debe corregirse. |
| 403: usuario sin permiso | Cuenta no administrativa en las pantallas. |
| 404: recurso ausente | Sector inexistente o eliminado lógicamente. |
| 409: conflicto con estado actual | Intentar retirar con usuarios activos vinculados. |

Sin sesión, el hook global redirige al login con 302 antes de que se ejecute el decorador local. Aunque `admin_required` contiene `abort(401)`, **la respuesta observable de ese recorrido completo es la redirección**, comprobada por pruebas.

## 8. Plantillas: lo que ve y lo que envía el navegador

Fuentes: [form.html](../admin/src/web/templates/sectores/form.html), [index.html](../admin/src/web/templates/sectores/index.html), [delete.html](../admin/src/web/templates/sectores/delete.html).

### 8.1 Formulario compartido: `form.html`, L1–90

| Líneas | Explicación de la construcción |
| --- | --- |
| 1–4 | Comentario Jinja sobre el uso compartido del formulario; no se muestra al usuario. |
| 5 | Extiende `layout.html` para reutilizar navegación, cuenta, estilos y mensajes. |
| 6 | Marca `sectors` como sección activa. |
| 7 | Calcula título según exista sector. |
| 8 | Sobrescribe el bloque de título del documento. |
| 10–12 | Macro `field_error(name)`: si hay error del campo, emite un párrafo con ID reutilizable por ARIA. |
| 14–16 | Abre contenido, encabezado principal y sección de formulario. |
| 17–18 | Formulario POST cuya acción apunta a `.update` en edición o `.create` en alta. |
| 19 | Muestra errores generales sin campo específico. |
| 21–27 | Label e input de nombre con `required`, `maxlength=50`, valor conservado y marcado accesible de error. |
| 29–34 | Descripción en textarea, obligatoria, máximo 255 y feedback accesible. |
| 36–49 | Fieldset/legend agrupan radios de estado. Comparten `name="activo"`; los valores son las palabras que espera el validador. Se conserva `checked` según `form`. |
| 51–53 | El bloque de responsables existe únicamente si hay un sector en edición. |
| 54–56 | Si la entidad persistida está inactiva, informa que primero debe activarse desde la interfaz. |
| 57–58 | Si existen jefes, construye lista de IDs actualmente asociados con `map(attribute="id")` y `list`. |
| 59–60 | Contenedor y recorrido de pares jefe/sector actual. |
| 61 | Determina si el jefe está ocupado en otro sector. |
| 62 | Determina si el valor del jefe figura como string en el formulario enviado. |
| 63 | Comentario que documenta un detalle HTML crucial: disabled no se envía. |
| 64 | Deshabilita solo opciones no marcadas que están ocupadas o son nuevas para un sector actualmente inactivo. |
| 65–69 | Checkbox con nombre repetido `jefes`, ID de usuario como valor, estado de error, checked y disabled calculados. |
| 70–71 | Muestra apellido/nombre y, si corresponde, el otro sector. |
| 72–74 | Cierra etiqueta, ciclo y lista. |
| 75–77 | Si no hay jefes disponibles en el catálogo, muestra una explicación. |
| 78–80 | Muestra errores de selección y cierra el bloque condicional. |
| 82–85 | En edición ofrece enlace a confirmación de retiro. Es un GET de consulta, no una baja inmediata. |
| 86 | Botón submit con texto correspondiente a alta o modificación. |
| 87–90 | Cierra acciones, formulario, sección y bloque heredado. |

```html
<input type="checkbox" name="jefes" value="12" checked>
<input type="checkbox" name="jefes" value="18" checked>
```

Ese formulario envía dos valores `jefes`. El backend obtiene `["12", "18"]` con `getlist()`. Si un checkbox estuviera `disabled`, no enviaría su valor aunque fuera visible; deshabilitar uno asociado puede hacer que al guardar se pierda su asociación. El template evita esa pérdida para los marcados y los ya asociados.

**Diferencia UI/servicio:** el servicio permite reactivar y asignar en un solo envío, pero el formulario renderizado de un sector inactivo mantiene deshabilitadas las asignaciones nuevas. Desde esa interfaz lo habitual son dos pasos: activar y guardar; luego asignar. No hay JavaScript en este template que cambie esa habilitación al tocar el radio.

**Validación accesible:** `label for` conecta nombre del campo y control; `fieldset`/`legend` agrupan opciones; `aria-invalid` señala invalidez; `aria-describedby` conecta el mensaje específico. `required` no detecta todas las cadenas compuestas por espacios, mientras que `.strip()` y el validador del servidor sí las rechazan.

### 8.2 Listado: `index.html`, L1–164

| Líneas | Explicación |
| --- | --- |
| 1–7 | Comentario, herencia de layout, sección activa y título. |
| 9–11 | Macro de error por campo. |
| 13–21 | Macro `page_url(numero)`: construye URL conservando nombre, estado, jefe, orden y dirección; cambia solo la página. `None` permite omitir parámetros vacíos al construir la URL. |
| 23–27 | Encabezado y enlace a nuevo sector. |
| 29–31 | Sección de búsqueda con nombre accesible y formulario GET. Los filtros quedan en la URL. |
| 32–38 | Input de nombre con longitud máxima y error accesible. |
| 40–49 | Select de estado: todos, activo, inactivo, conservando la opción seleccionada. |
| 51–63 | Select de jefe; recorre pares, usa su ID, compara selección y muestra apellido, nombre y email. |
| 65–73 | Select de columna: nombre o fecha de creación. |
| 75–83 | Select de sentido: ascendente o descendente. |
| 85 | Muestra error de número de página aunque no haya un input editable de página. |
| 87–91 | Enlace limpiar sin filtros y botón buscar. El form no conserva una página anterior: una búsqueda nueva empieza normalmente en 1. |
| 94–97 | Encabezado de resultados, con total y pluralización. |
| 99–108 | Si hay sectores, crea tabla en una región enfocable; encabezados con `scope="col"` y nombre accesible de acciones. |
| 109–112 | Abre cuerpo de tabla y recorre sectores de la página. |
| 113 | Filtra jefes con `fecha_eliminacion=None` para su presentación. No elimina relaciones en la BD ni oculta automáticamente a bloqueados. |
| 114–118 | Muestra nombre y descripción. |
| 119–125 | Badge activo/inactivo a partir del booleano. |
| 126–136 | Lista jefes con nombre y email; si está vacía muestra «Sin jefes asignados». |
| 137 | Formatea fecha de creación como día/mes/año mediante `strftime`. Esto es presentación, no el valor guardado. |
| 138–145 | Enlace de edición con nombre de sector para lectores de pantalla y cierre del ciclo/tabla. |
| 146–149 | Si hay más de una página, muestra navegación con nombre accesible. |
| 150–152 | Anterior solo si no está en la primera. |
| 153 | Informa página efectiva y total. |
| 154–158 | Siguiente solo si no está en la última, y cierre de navegación. |
| 160–164 | Estado vacío y cierre del contenido. |

El contenedor real usa `tabindex="0"` y `role="region"`; esto ayuda a alcanzar por teclado una tabla con desbordamiento. La clase CSS no prueba por sí sola que toda la interfaz sea responsive: eso requeriría revisión visual en los anchos exigidos.

### 8.3 Confirmación: `delete.html`, L1–38

| Líneas | Explicación |
| --- | --- |
| 1–7 | Documentación, herencia, sección activa y título. |
| 9–11 | Encabezado con nombre del sector y sección. |
| 12–18 | Si existe error, muestra alerta y motivo. |
| 19–21 | Ofrece volver a edición. |
| 22–23 | Sin error, muestra formulario POST al endpoint que ejecuta el retiro. |
| 24–25 | Si la acción es eliminar, explica que dejará de aparecer. El texto menciona usuarios y pedidos, no personal. |
| 26–28 | Para desactivar explica restricción de nuevas operaciones y conservación de historial. |
| 29–34 | Cancelar navega sin escribir; confirmar envía POST con etiqueta correspondiente. |
| 35–38 | Cierra formulario, condicional, sección y bloque. |

El texto visible «eliminar» representa una **baja lógica**, no un `DELETE` SQL. Para la defensa conviene decir ambas cosas: qué entiende el usuario y cuál es la implementación técnica.

### 8.4 Cuadro de síntesis de presentación

| Necesidad | Mecanismo | Por qué importa |
| --- | --- | --- |
| No duplicar alta/edición | Un template con `if sector`. | Mantiene campos y errores consistentes. |
| Conservar datos tras error | `form` separado de la entidad ORM. | El usuario no tiene que volver a escribir. |
| Navegación consistente | `{% extends "layout.html" %}`. | Responde a CRI-07. |
| Feedback común | `flash` y lectura común en layout. | Responde a CRI-08. |
| Selección múltiple | Varios checkboxes con igual `name`. | Compatible con `getlist()`. |
| Accesibilidad | Labels, legend, ARIA y títulos de tabla. | Los errores y controles pueden comprenderse sin depender solo del color. |
| Seguridad | Validar siempre otra vez en backend. | Deshabilitar un checkbox no impide falsificar una petición. |

Jinja autoescapa por defecto estas plantillas HTML cuando se muestran valores con `{{ sector.nombre }}`. No se usa `|safe` en las plantillas de sectores revisadas. Escapar HTML reduce inyección de contenido, pero es una protección distinta de permisos, CSRF y restricciones de BD.

## 9. API de Sectores: consultas y alcance por rol

Fuente: [web/api/sectores.py](../admin/src/web/api/sectores.py). El Blueprint hijo tiene `/sectors`; el padre agrega `/api`. Su endpoint de listado es `api.sectores.index`, mientras que el HTML usa `sectores.index`. Los nombres locales coinciden, pero el espacio de nombres del padre evita el conflicto.

### 9.1 Imports y Blueprint — L3–20

L3 importa objetos HTTP y `g`, cuyo dato pertenece a la petición. L5 importa serialización de identidad para resolver sector vigente del Jefe. L6–10 importan roles; L11 el servicio de personal; L12–15 sus validadores; L16–17 servicios y filtros de sectores; L18 decoradores y roles operativos. L20 crea el Blueprint. La API de este archivo **no ofrece POST, PUT ni DELETE de sectores**: el CRUD administrativo es HTML.

### 9.2 `index()` — L23–37

| Líneas | Explicación |
| --- | --- |
| 23–26 | GET vacío bajo el prefijo; permite Alimentación y Comedor. |
| 27 | Valida parámetros API, activos por defecto. |
| 28–32 | Si hay errores, devuelve JSON general y errores por campo, HTTP 400. |
| 33 | Obtiene listado con el mismo servicio que HTML. |
| 34–36 | Reemplaza objetos ORM por diccionarios de `serializar_sector`. |
| 37 | Devuelve `jsonify(resultado)` con HTTP 200. |

Ejemplo de estructura ilustrativa; las fechas e IDs dependen de la BD:

```json
{
  "sectores": [{"id": 3, "nombre": "Guardia", "descripcion": "Urgencias", "activo": true, "estado": "activo", "fecha_creacion": "2026-10-18T10:00:00", "fecha_modificacion": "2026-10-18T10:00:00"}],
  "total": 1,
  "pagina": 1,
  "total_paginas": 1,
  "por_pagina": 10
}
```

### 9.3 `show(sector_id)` — L40–52

L40–43 registran GET de detalle y mismos roles. L44 llama a `validar_id_recurso`: no confía solo en la conversión `<int>`. L45–48 responden 400 si el ID no es válido para el contrato de recurso. L49 busca el sector no eliminado, incluso inactivo; L50–51 responden 404 si no existe; L52 serializa y responde 200.

La validación de recurso evita consultar IDs fuera del rango aceptado por la BD; la suite incluye el caso `2147483648` para esta ruta. Un segmento que ni siquiera coincide con el conversor de ruta se resuelve antes como error de routing, sujeto al hook de autenticación de la API.

### 9.4 `personnel(sector_id)` — L55–86

| Líneas | Explicación |
| --- | --- |
| 55–58 | GET de personal; permite cualquiera de los tres roles operativos. `*ROLES_OPERATIVOS` desempaqueta la tupla. |
| 59–63 | Valida el ID antes de consultar. Respuesta 400 si no es válido. |
| 64 | Obtiene usuario vigente de `g.current_user`, cargado por Bearer. |
| 65–68 | Si es Jefe, compara el sector de su identidad actual con el ID de la URL. |
| 69–72 | Sector ajeno: 403, antes de consultar si el sector existe. |
| 73–74 | Para alcance permitido, comprueba sector no eliminado. Si no existe: 404. No exige aquí que esté activo. |
| 75 | Valida filtros de personal, incluida sintaxis de fecha si vino. |
| 76–80 | Ante filtro inválido, responde 400 con detalle JSON. |
| 81 | Fuerza `sector_id` de la URL y `activo=True`. Un query parameter no puede ampliar ese alcance. |
| 82 | Extrae `pagina` con `pop` para pasarla como argumento separado. |
| 83–85 | Invoca `obtener_personal_sector`, que lista el personal de ese sector, sin sumar residentes de otros lugares. |
| 86 | Devuelve resultado JSON con HTTP 200. |

No confundir con `GET /api/personnel`: ese listado general, cuando lo usa el Jefe, puede incluir residentes además de personal propio. El endpoint por sector lista pertenencia del sector y fuerza solo activos.

**Límite temporal:** `fecha` se valida sintácticamente, pero no llega a una consulta de historial de asignaciones. La pertenencia utilizada es la ficha actual (`Personal.sector_id`). No afirmar que consultar una fecha anterior reconstruye automáticamente quién pertenecía al sector ese día.

### 9.5 Matriz de acceso efectiva

| Operación | Administrador HTML | Jefe con Bearer | Alimentación con Bearer | Comedor con Bearer |
| --- | --- | --- | --- | --- |
| CRUD `/sectors` | Sí, con sesión. | No habilita HTML. | No habilita HTML. | No habilita HTML. |
| GET `/api/sectors` | La cookie no autentica API; rol Administrador no es operativo. | 403. | Sí. | Sí. |
| GET `/api/sectors/<id>` | Igual restricción operativa. | 403. | Sí, también inactivos. | Sí, también inactivos. |
| GET `/api/sectors/<id>/personnel` | Igual restricción operativa. | Solo su sector. | Cualquier sector existente. | Cualquier sector existente. |

Sin Bearer válido, la API responde 401 antes de permisos, filtros y reglas del endpoint. En mantenimiento, después de autenticar, estas rutas operativas pueden responder 503 con el mensaje configurado.

## 10. Integraciones que también pueden preguntarte

### 10.1 Registro de modelos y rutas

`core/models/__init__.py` importa `Sector` y `jefes_sector` para incorporarlos al metadata. `ensure_created()` importa ese módulo y usa `create_all()`. Las FK y relaciones pueden depender de modelos definidos en archivos distintos: el registro central permite resolverlos.

`web/controllers/__init__.py` importa `sectores_web_bp` y lo registra en L17 de `register_blueprints(app)`. `web/api/__init__.py` registra el hijo en L21 y el Blueprint padre `/api` en `register_api_blueprints(app)`. `create_app()` configura la aplicación, inicializa la BD, registra manejadores de errores, ambos grupos de rutas y hooks. No se necesita iniciar PostgreSQL de desarrollo para probar el módulo con configuración testing.

### 10.2 Decorador HTML: `admin_required(view)`

En `web/decorators.py`, L10 define el decorador; L11–21 documentan el contrato; L23 `@wraps(view)` conserva metadatos; L24 define un wrapper que acepta argumentos de cualquier vista; L26 lee `session.get("user")`; L27–28 abortan 401 si no hay usuario; L29–30 abortan 403 si no es Administrador; L31 ejecuta la vista original con sus argumentos; L33 devuelve el wrapper.

`login_required` en el mismo archivo no es el decorador local de Sectores: solo comprueba sesión y redirige al login si falta. No reemplaza la comprobación de Administrador.

### 10.3 Hook global: el orden de las protecciones

`web/hooks.py:register_hooks(app)` registra `check_web_authentication()` mediante `@app.before_request`. En cada petición limpia de `g` la identidad anterior; distingue paths API; permite preflight CORS y login POST sin autenticar; para el resto de API llama a `autenticar_peticion_api()`. Para HTML exceptúa estáticos y login; si falta sesión redirige; si el rol guardado no es Administrador aborta 403.

Esto explica por qué el decorador no es la única barrera y por qué no se debe deducir la respuesta final leyendo una función aislada.

**Pendiente de seguridad real:** HTML confía en el rol guardado en `session["user"]` y no reconsulta aquí al usuario vigente en cada petición. Un cambio de rol o una eliminación en BD no queda automáticamente reflejado por este hook. La API sí vuelve a validar el usuario del token. Esta diferencia ya figura entre los pendientes de CRI-13/14 y no se corrigió en esta tarea.

### 10.4 Decoradores de API

| Función / líneas de `web/api_decorators.py` | Recorrido |
| --- | --- |
| `autenticar_peticion_api`, 21–46 | Si `g.current_user` ya existe, evita repetir trabajo; separa cabecera; exige exactamente esquema y token; valida token; devuelve 401 si falla, 403 para rol no operativo; guarda usuario y token en `g`; retorna `None` si puede continuar. |
| `token_required`, 49–60 | Construye wrapper con `wraps`; llama a autenticación; si hay respuesta de error la devuelve; si no ejecuta vista. |
| `roles_required`, 63–83 | Recibe roles permitidos; devuelve un decorador; combina `wraps` y `token_required`; comprueba rol vigente de `g.current_user`; devuelve 403 si no está permitido; si lo está, ejecuta vista. |

`verificar_token_api()` comprueba firma HS256, expiración y claims requeridos; revisa revocación y vuelve a obtener al usuario por ID. Rechaza bloqueados y eliminados. Los permisos usan su rol actual en BD, no un rol que el cliente pueda elegir con un query parameter. `g` no es una sesión persistente entre usuarios.

### 10.5 Usuarios: otra entrada que cambia jefaturas

El responsable no se asocia solo desde Sectores. En `core/users/services.py`, `crear_usuario()` valida el sector si el rol es Jefe y luego inserta en `jefes_sector`. `modificar_user()` resuelve el sector, valida que sea utilizable, borra la asociación anterior y agrega la correspondiente dentro de su transacción. Si el rol deja de ser Jefe, no conserva una jefatura operativa.

`core/users/queries.py:find_sector_id_by_user_id()` construye `select(jefes_sector.c.sector_id)`, filtra `usuario_id` y devuelve el escalar. No debe pedirle al cliente que declare su sector auténtico. `listar_sectores_activos()` selecciona sectores `activo=True`, no eliminados y ordenados por nombre; alimenta selectores de Usuarios y Personal.

**Relación con el pendiente general:** el alta de usuarios tiene `flush()` y asociación antes del `try` que captura el commit. No atribuirle automáticamente el mismo alcance de manejo de errores que tiene `modificar_sector()` con `no_autoflush`.

### 10.6 Personal, pedidos, cupos y resúmenes

| Integración | Qué hace con el sector | Qué decir con precisión |
| --- | --- | --- |
| `Personal.sector_id` | FK nullable hacia sectores. | Fijo necesita uno; Residente queda sin sector según servicios. Esta FK es justamente la omitida en el retiro. |
| Alta/edición de personal | Usa `obtener_sector_utilizable()` al validar sector del Fijo. | Inactividad impide nuevas asociaciones. No elimina la ficha histórica. |
| `obtener_personal_sector()` | Delega al listado con `usuario_actual=None` porque el endpoint ya autorizó el sector y forzó filtros. | Por esa vía no activa la regla adicional de residentes del listado general del Jefe. |
| `Pedido.sector_id` | Guarda sector propio del pedido. | Cambiar hoy la ficha de una persona no cambia ese ID histórico del pedido. |
| `obtener_sector_activo_de_jefe()` | Join con jefes; exige usuario indicado, sector activo y no eliminado. | El sector del pedido surge del usuario autenticado, no de la selección libre del cliente. |
| `_obtener_sector()` de Pedidos | Llama a esa query; si no encuentra, rechaza con 403. | Un Jefe sin sector activo no puede crear pedidos por esa vía. |
| `ProgramacionPedido.sector_id` | Agrupa pedidos periódicos del sector. | También es una FK al sector; el retiro no la consulta directamente. |
| `Cupo.sector_id` | Sector del cupo por tipo de comida. | La restricción única es sector/comida, no sector/menú. |
| Alta de cupos | Usa sector utilizable. | No se crea cupo para inactivo. El alta de sector no crea cupos automáticamente. |
| Edición de cupos | Si conserva sector actual, admite editar un cupo ligado a inactivo; si cambia sector exige uno utilizable. | Conservar una referencia anterior y crear una nueva asociación tienen reglas distintas. |
| Consultas y resúmenes históricos | Pueden resolver sectores inactivos relacionados con pedidos. | La preservación se basa en referencias por ID; no hay una copia histórica del nombre del sector en este modelo. |

Renombrar un sector no cambia los IDs ni cantidades de pedidos previos, pero una vista que resuelva `Sector.nombre` mostrará el nombre actual. **Preservar una relación histórica no equivale a versionar todos los atributos visibles de la entidad.**

### 10.7 Configuración, layout y seed

`obtener_elementos_por_pagina()` de Configuración lee la fila de ajustes; si no existe, devuelve `PAGE_SIZE_DEFAULT=10`. Su validador admite 1–25. El `25` declarado en la firma de la query no es necesariamente el tamaño efectivo de la pantalla.

El layout central recibe `current_user` desde `session["user"]` mediante un context processor. Define navegación con `sectors`, marca sección activa y recorre `get_flashed_messages(with_categories=true)` para mensajes comunes. Los mensajes de validación por campo siguen siendo variables del formulario; son complementarios de los flashes.

El seed usa `_get_or_create()`/`ensure()` para crear escenarios faltantes, sectores como Quirófano, Pediatría y uno inactivo de refacción. Agrega jefes, personal y cupos para demostración. No aplica el flujo HTTP de alta: es otra vía de carga controlada. Ejecutarlo puede escribir múltiples módulos, por eso **no se ejecutó contra desarrollo**. La prueba existente del seed se ejecutó solo en SQLite testing.

### 10.8 Permisos, logs y CSRF: qué no conviene exagerar

El control por rol está implementado; los permisos `sector_index`, `sector_new`, `sector_update`, `sector_destroy`, `sector_show` todavía no se verifican como permisos asociados a roles. El seed tiene descripciones con esos nombres, pero eso no reemplaza el modelo y la comprobación por acción que pide la consigna.

No se observan llamadas de logging ni escritura de `Operacion` en los servicios de Sectores. Tener fechas automáticas no registra quién cambió algo ni el valor anterior. Puede haber logging en otros módulos, pero no demuestra trazabilidad completa del CRUD de sectores.

En los formularios revisados no hay token CSRF ni se encontró validación explícita de ese token en el recorrido. La cookie usa `SameSite=Lax`, una defensa complementaria, pero no hay que presentar ese comentario de configuración como una implementación integral de CSRF. Tampoco `HttpOnly` impide toda acción de un XSS: impide leer la cookie desde JavaScript.

## 11. Qué exige la cátedra y cómo contrastarlo con este módulo

Fuentes locales: [consigna de Etapa 1](../Etapa1_Trabajo%20Integrador_2026.pdf), páginas 6–7, 10, 12–15, 21–24 y 35–36; y rúbrica de 39 criterios transcrita en [AGENTS.md](../AGENTS.md), cuyo origen es `CRITERIOS PS.xlsx`. Se utiliza la transcripción local como referencia de criterios; no se recalcularon puntajes de la planilla ni se asigna una nota al proyecto.

La administración Flask/Jinja y la API pertenecen a la Etapa 1. La futura pantalla Vue no es motivo para omitir ahora los endpoints de consulta.

La consigna técnica pide Python/Flask, Jinja, HTML5/CSS3/JavaScript, PostgreSQL, SQLAlchemy, separación MVC, validaciones separadas, docstrings, logs y control de dependencias. Para explicar Sectores conviene conectar cada herramienta con su función concreta; no hace falta inventar JavaScript donde los controles HTML nativos ya resuelven el formulario. La adaptación visual debe contemplar móvil, tablet y escritorio; no se verificó visualmente en esta tarea.

También se exige que todos los integrantes puedan explicar el funcionamiento integral y el propósito de las librerías usadas, y que el sistema funcione en el servidor de la cátedra. El PDF especifica Python 3.14.4 y PostgreSQL 16 para ese entorno. Que una prueba pase con SQLite local no demuestra esa compatibilidad de despliegue: precisamente por eso se separan las comprobaciones realizadas de las pendientes.

### 11.1 Estado de los criterios relevantes

«Parcial» en la tabla puede significar una condición incumplida o una verificación incompleta; se distingue expresamente en cada fila. Ningún resultado de este módulo certifica todo el proyecto.

| Criterio | Estado dentro de esta revisión | Evidencia y forma de comprobación | Qué falta o limita la afirmación |
| --- | --- | --- | --- |
| CRI-15: CRUD y nombre único | Parcial en verificación integral; operaciones implementadas. | Lectura de modelo, servicios y HTML; pruebas de alta/edición indirectas; comprobaciones adicionales de normalización, duplicado sin mayúsculas, exclusión propia y reutilización tras baja lógica en SQLite. | Retiro tiene el defecto de personal; no se verificó el esquema real ni todo el circuito en PostgreSQL/navegador. |
| CRI-16: asociación de jefes | Parcial en verificación integral; reglas implementadas y casos principales probados. | Nueve pruebas de dominio de asignación y ocho web, más controles de estado; PK `usuario_id`; código comprueba existencia, rol y sector ajeno. | Sin prueba concurrente en PostgreSQL de asignación de un jefe desde dos sectores. La BD no valida por sí sola que el usuario tenga rol Jefe. |
| CRI-17: filtros, orden y paginación | Parcial en verificación integral; características implementadas. | Inspección de tres filtros, dos órdenes, dos sentidos y URL de paginación; prueba de filtro inactivo y tamaño configurado; comprobaciones adicionales de comodín literal, filtro inválido y página excesiva en SQLite. | No se ejecutó una matriz exhaustiva de todas las combinaciones y empates ni revisión visual del listado. |
| CRI-18: retiro y conservación | Parcial por incumplimiento confirmado. | Se prueban bloqueo por jefe activo y desactivación con jefe bloqueado; diagnóstico adicional reproduce baja lógica indebida con solo personal. | Incluir personal en la decisión; revisar manejo de fallo de commit y concurrencia del retiro. No afirmar cumplimiento completo. |
| CRI-03: validación cliente | Parcial en verificación. | Inspección de required, límites de campos y mensajes ARIA; tests de HTML de responsables. | No hubo sesión interactiva de navegador ni auditoría de todas las entradas de la app. |
| CRI-04: validación separada | Cumple por inspección en las entradas HTML del núcleo de sectores; criterio general no certificado. | `validators.py` devuelve datos/errores; se ejecutan casos de estado y filtros y se leen todas sus funciones. | El contrato de strings no equivale a validación estricta de objetos JSON arbitrarios; quedan límites de IDs y errores de persistencia por comprobar. |
| CRI-05: HTML semántico | Parcial en verificación. | Labels, fieldsets, legends, encabezados, nav y tabla con scopes inspeccionados. | Sin auditoría HTML/accesibilidad completa ni pruebas con lector de pantalla. |
| CRI-06: logs | No cumple en las operaciones de sectores inspeccionadas. | No hay llamadas de registro de eventos ni errores en su controlador/servicios. | Registrar eventos y fallos relevantes. No se califica el logging global del proyecto. |
| CRI-07 y CRI-08: layout y mensajes | Cumple por inspección en las tres vistas de sectores; alcance global no verificado. | Todas extienden layout, marcan sección y usan área común de flashes; el formulario añade errores por campo. | Sin revisión visual integral del layout, perfil o comportamiento responsive. |
| CRI-13: permisos por acción | Parcial por implementación pendiente. | Roles comprobados con decoradores y tests; descripciones de permisos en seed. | Asociación rol–permiso y verificación `modulo_accion`, más identidad vigente de sesiones HTML. |
| CRI-14: autenticación administrativa | Parcial para el recorrido de sectores. | Sesión de servidor, cookie, expiración y gate administrativo inspeccionados; acceso sin sesión/no admin probado. | Revalidación de usuario vigente en HTML y revisión de seguridad integral. No se reaudita todo el login. |
| CRI-28: paginación configurable | Cumple en el alcance de consultas de sectores probado. | Servicio lee Ajustes; test API verifica tamaño configurado. | Esto no certifica todos los listados del sistema; no se verificó manipulación externa de Ajustes. |
| CRI-31 y CRI-32: Bearer, roles y JSON | Cumple en los recorridos de sectores cubiertos por la suite SQLite. | Suite de seguridad: cookie no autentica API, token inválido 401, rol no permitido 403, inactivo consultable, errores JSON e ID fuera de rango. | No extrapolar a todo endpoint del proyecto ni a PostgreSQL o despliegue. |
| CRI-33: datos generales | Cumple para sectores en pruebas SQLite. | API activos por defecto, `estado=todos`, detalle de inactivo y 404. | El criterio también abarca catálogos/configuración; aquí se explica la parte Sectores. |
| CRI-34: alcance de personal por sector | Parcial en la integración relevante. | Test prueba 403 por sector ajeno y personal propio; endpoint fuerza sector/activo. | Parámetro fecha no reconstruye asignaciones temporales. CRUD integral de Personal fuera de esta revisión. |
| CRI-25 y CRI-35: sector activo en nuevas operaciones | Parcial por alcance de revisión. | Llamadores de Cupos y consulta del sector del Jefe en Pedidos inspeccionados. | No se volvió a ejecutar la suite completa de esos módulos ni el circuito concurrente de comidas. |
| CRI-01 y CRI-02: estilo/docstrings | Parcial en verificación. | Docstrings presentes en funciones del núcleo; explicación de nombres y organización. | No se ejecutó linter ni revisión general PEP 8; hay comentarios desactualizados que deben reconocerse. |

Los demás criterios quedan fuera de esta revisión de Sectores porque evalúan CRUD, importación, autorizaciones, entregas y resúmenes de otros módulos. Se inspeccionaron solo los vínculos necesarios para comprender el sector. No se recorrieron los 39 como auditoría integral.

### 11.2 Observaciones ordenadas para estudiar

| Hallazgo | Estado de evidencia | Consecuencia / respuesta defendible |
| --- | --- | --- |
| Personal omitido en retiro | Confirmado por lectura y reproducción aislada. | Puede ocultarse indebidamente un sector con personal asociado. No hay borrado físico de esas filas. |
| Commit del retiro sin captura local | Confirmado por lectura. | No tiene la respuesta de negocio con rollback que sí tienen alta/edición. No se simuló un fallo de conexión. |
| Carrera entre evaluar y retirar | Riesgo identificado por ausencia de bloqueo en este flujo, no reproducido con concurrencia. | Reevaluar en POST ayuda, pero no garantiza atomicidad de todas las reglas intertabla frente a otro escritor. |
| PK protege jefe único y nombre tiene índice | Confirmado en declaraciones y validaciones; pruebas sobre SQLite. | Buena defensa en profundidad de restricciones estructurales. No afirmar que toda regla de negocio es una restricción de BD. |
| Sesión HTML usa rol guardado | Confirmado por lectura de hook/decorador. | No promete invalidación inmediata por cambios de rol/baja en BD. |
| Permisos por acción ausentes | Confirmado en recorrido inspeccionado y pendiente de AGENTS. | Roles y permisos granulares no son sinónimos. |
| CSRF sin token explícito | Inspección del recorrido y búsqueda de referencias. | SameSite es complementario; no se afirma protección integral. |
| Fechas sin operador ni versiones | Confirmado por modelo/servicios. | Ayudan a seguimiento, pero no son auditoría completa. |
| Baja lógica libera nombre | Confirmado mediante índice y comprobación adicional. | Se puede crear otra entidad con mismo nombre; los IDs permiten distinguirlas. |
| Restauración sin flujo web | Confirmado en rutas. | Método del mixin no equivale a funcionalidad administrativa disponible. |
| Consulta temporal de personal no implementada | Confirmado por lectura del validador y consulta. | Fecha aceptada no implica historial de pertenencias. |
| UI pide dos pasos para reactivar/asignar | Confirmado por template y test del servicio. | El servicio admite un envío; la pantalla renderizada limita los checkboxes según estado anterior. |
| Cupos/programaciones no se consultan en retiro | Confirmado por query. | Persisten referencias físicas, pero debe revisarse si el ocultamiento respeta todos sus consumidores. No se lo presentó como fallo ya reproducido del circuito completo. |
| ID de filtros sin tope de rango de BD | Confirmado por validador. | No se probaron enteros extremos de `jefe_id` o página en PostgreSQL. No confundir con detalle API, que sí valida su ID de recurso. |
| `schema_main.sql` diferente al ORM | Confirmado por lectura. | No usar ese archivo como prueba del esquema actual de producción ni asumir que create_all lo actualiza. |
| `.tuples()` deprecado | Confirmado por 22 avisos en pruebas. | No es una falla funcional en esta ejecución; es una dependencia de API que convendrá actualizar. |

La respuesta oral adecuada ante un pendiente es concreta: «La regla que buscamos es esta; hoy se comprueba en tal función; esta condición todavía falta; su consecuencia es esta». No hace falta ocultarlo ni afirmar que se corrigió.

### 11.3 Decisiones que sí podés destacar

1. **Validación en capas:** HTML para feedback inmediato; validador separado para entradas; servicio para reglas con datos; BD para integridad. Cada capa resuelve una amenaza distinta.
2. **Unicidad consistente con soft delete:** Python y el índice coinciden en comparar sin mayúsculas y excluir eliminados. Inactivo conserva su nombre.
3. **Cardinalidad expresada en BD:** PK de `usuario_id`, no solo un checkbox deshabilitado.
4. **Modificación como unidad:** datos y responsables se guardan juntos; el rollback evita media edición ante conflicto de integridad.
5. **Estado resultante:** permite quitar jefes y desactivar en la misma operación válida.
6. **Fecha de modificación consciente de relaciones:** actualizar la tabla intermedia no debe pasar inadvertido en la ficha del sector.
7. **Listado eficiente y consistente:** filtros compartidos entre conteo y página, EXISTS para no duplicar, precarga de jefes y desempate por ID.
8. **Separación de consulta y uso operativo:** un inactivo puede consultarse sin quedar disponible para una nueva asignación.
9. **Interfaz que conserva selección y errores:** entiende que disabled no viaja en el formulario.
10. **JSON con proyección explícita:** expone datos elegidos y no serializa credenciales o relaciones indiscriminadamente.

No memorices únicamente el nombre técnico: acompañá cada decisión con la consecuencia. «Usamos `selectinload` para evitar una consulta de jefes por cada fila del listado» muestra más comprensión que mencionar «eager loading» sin explicarlo.

## 12. Verificaciones ejecutadas y alcance real de la evidencia

### 12.1 Suite existente ejecutada

Desde `admin/` se ejecutó:

```powershell
poetry run pytest tests/core/test_sectores_jefes.py tests/core/test_sectores_activo.py tests/web/test_sectores_jefes_web.py tests/web/test_api_seguridad.py -q -p no:cacheprovider --tb=short
```

Resultado: **83 pruebas aprobadas y 22 advertencias**, en 13,57 segundos. Los avisos corresponden a la deprecación de `Result.tuples()` en las líneas 87 y 143 de las queries. No se confundieron avisos con errores ni se extrapoló este resultado a toda la aplicación.

`tests/conftest.py` crea la app con `create_app("testing")`; la configuración usa `sqlite+pysqlite:///:memory:`. La fixture crea tablas de prueba y hace rollback/cierre/drop al finalizar. Ese `drop_all()` afecta el motor SQLite de testing, no PostgreSQL de desarrollo.

| Archivo | Casos y qué demuestran |
| --- | --- |
| `test_sectores_jefes.py`, 9 tests | Asignar uno y varios; impedir otro sector y rol incorrecto; impedir nuevos activos o bloqueados en inactivo; impedir asignar al desactivar; conservar bloqueado previo; reactivar/asignar juntos desde servicio. |
| `test_sectores_activo.py`, 6 casos | Separar activos/inactivos en búsqueda; impedir desactivar/retirar con jefe activo; desactivar conservando jefe bloqueado; dos valores inválidos de estado; compatibilidad del seed con campo `activo`. |
| `test_sectores_jefes_web.py`, 8 tests | Sin sesión 302; no admin 403; admin asigna varios; otro sector 400; checkbox ocupado disabled; inactivo impide nuevas opciones; checkbox asociado sigue enviable; POST forjado rechazado con 400. |
| `test_api_seguridad.py`, 60 casos | Autenticación Bearer y roles, JSON, catálogo activo/todos, detalle inactivo, alcance propio, paginación, IDs inválidos, mantenimiento y otros recorridos transversales. Solo algunos casos son específicos de sectores. |

Los helpers de tests `_crear_usuarios`, `_crear_sector` y `_asignar` preparan persistencia y llamadas al servicio; no forman parte del recorrido productivo. La fixture web construye jefes libres, ocupados y bloqueados y sectores activos/inactivos. `_sesion` introduce una sesión controlada para probar autorización, no prueba las credenciales del login. `_checkbox` inspecciona el HTML con una expresión regular; no maneja un navegador real. `_datos_form` arma el cuerpo del POST.

### 12.2 Comprobaciones adicionales sin editar tests

Se ejecutó una sesión efímera de Python con `create_app("testing")`, asserts y datos ficticios en SQLite en memoria. Se comprobó:

- Recorte de espacios y conversión del estado en alta.
- Nombre duplicado aun variando mayúsculas y pidiendo un sector inactivo.
- Edición del propio sector con el mismo nombre en otra capitalización.
- Rechazo de nombre solo con espacios.
- Errores de página, orden y dirección inválidos.
- Búsqueda de `%` como carácter literal.
- Corrección de página solicitada mayor que la última.
- Activos por defecto y `estado=todos` en validación API.
- Sector con únicamente personal: `tiene_asociaciones()` retorna False y `evaluar_retiro()` indica eliminar.
- Al retirarlo, el sector sigue físicamente presente con fecha de eliminación y la persona conserva su FK; la query habitual ya no lo encuentra.
- Reutilización del nombre de ese sector eliminado para un nuevo ID.

Esas comprobaciones reproducen el comportamiento actual; **no se agregaron nuevos tests al repositorio ni se corrigió el defecto**. La sesión efímera no se conserva como suite de regresión.

### 12.3 Lo que no se verificó

No se abrió una sesión interactiva de navegador; no se probó lector de pantalla ni responsive; no se consultó o modificó PostgreSQL de desarrollo; no se inspeccionaron sus índices reales; no se hicieron pruebas concurrentes; no se simuló desconexión en retiro; no se ejecutó la suite completa ni un linter. No se modificó AGENTS.md porque esta entrega documenta el análisis solicitado y no implementa una corrección del proyecto.

## 13. Preguntas de defensa con respuestas razonadas

### 1. ¿Qué aporta separar controller, service y queries?

El controlador entiende HTTP; el servicio organiza las reglas y escrituras; las queries centralizan lectura. Se puede probar `modificar_sector()` sin un POST, y HTML/API pueden reutilizar el dominio. La separación reduce duplicación, aunque algunas consultas simples se llaman directamente desde el controlador.

### 2. ¿Por qué validar en servidor si HTML ya tiene required y maxlength?

Porque el navegador no es una frontera confiable: se puede construir un POST manual o alterar el documento. HTML mejora la experiencia; el servidor decide si acepta. Además, HTML puede considerar válido un texto solo con espacios que el servidor rechaza después de normalizar.

### 3. ¿Por qué la descripción tiene nullable=False si también se valida?

Porque una validación puede ser omitida por otro llamador o una carga de datos. La restricción impide NULL en BD. No reemplaza el rechazo de texto vacío ni de espacios: son condiciones distintas.

### 4. ¿Un índice único alcanza para dar buen feedback?

Garantiza la restricción estructural, pero la consulta previa permite un mensaje por campo antes de intentar guardar. La captura de IntegrityError cubre que la situación cambie entre consulta y commit.

### 5. ¿Por qué lower en la query y en el índice?

Para que ambos consideren duplicado el mismo conjunto de nombres, sin distinguir mayúsculas. Si uno comparara distinto, la validación y la BD podrían discrepar. No elimina acentos ni espacios internos.

### 6. ¿Un inactivo libera su nombre?

No. El índice filtra por fecha de eliminación nula, no por activo. Solo la baja lógica excluye la fila del índice parcial.

### 7. ¿Cómo evitás que editar Guardia se considere duplicado de Guardia?

Pasando `excluir_id=sector.id` a la consulta de nombre, que agrega `Sector.id != excluir_id`.

### 8. ¿Cómo sabe SQLAlchemy de qué rol son los jefes?

La entidad User tiene relación `rol`. La query precarga esa relación y el servicio compara `u.rol.nombre` con la constante. La tabla intermedia no impone el rol por sí sola.

### 9. ¿La relación secondary implica muchos a muchos?

Es el mecanismo ORM para usar una tabla intermedia. La cardinalidad efectiva la restringe la PK de usuario_id: cada usuario aparece como máximo una vez; sector_id puede repetirse.

### 10. ¿Por qué no poner PK compuesta usuario_id/sector_id?

Esa PK impediría repetir exactamente el mismo par, pero dejaría que un usuario esté en dos sectores diferentes. La PK elegida implementa la regla más restrictiva del dominio.

### 11. ¿Qué pasa si el cliente repite el mismo jefe?

El validador convierte a enteros y usa un conjunto; elimina duplicados antes de consultar. Esto evita tanto asociaciones repetidas como comparar mal cantidades en la validación de existencia.

### 12. ¿Por qué usar getlist?

Porque cada checkbox seleccionado envía una entrada con el mismo nombre. `getlist` obtiene todas; `get` obtendría un único valor.

### 13. ¿Qué hace sector.jefes = jefes?

Expresa la colección final completa. El ORM agrega asociaciones faltantes y quita las que dejaron de seleccionarse cuando sincroniza. No borra las cuentas User. No conserva por sí mismo un historial de cambios de responsables.

### 14. ¿Por qué no_autoflush?

Al modificar atributos y acceder a una relación que requiere consulta, el ORM podría enviar cambios automáticamente antes del try de commit. El bloque posterga ese autoflush para que el IntegrityError previsto se maneje en la zona controlada. No bloquea otras transacciones.

### 15. ¿Por qué asignar fecha_modificacion si hay onupdate?

Si solo cambia la tabla jefes_sector, no necesariamente se emite UPDATE de la fila sectores. La asignación explícita deja constancia de que la ficha cambió por sus responsables.

### 16. ¿Por qué un solo commit?

Cambiar datos y responsables es una sola operación de negocio. Si se confirmara primero la fila y luego fallara la asociación, quedaría una modificación parcial. Un rollback de esa transacción debe revertir ambos componentes.

### 17. ¿Se puede desactivar y quitar los jefes activos a la vez?

Sí, el servicio evalúa la selección final. Si después de quitar esos responsables no queda ninguno activo y no se incorpora uno nuevo a un sector inactivo, la operación puede ser válida.

### 18. ¿Por qué no usar directamente get_sector_by_id para crear una asociación?

Porque devuelve también inactivos. Para nuevas asociaciones se usa obtener_sector_utilizable, que agrega la regla de actividad. Poder consultar una entidad histórica no implica poder usarla operativamente.

### 19. ¿Cuál es la diferencia entre eliminar y desactivar?

La baja lógica llena fecha_eliminacion y el sector deja de aparecer en las consultas habituales. La desactivación pone activo=False y mantiene la entidad consultable para históricos. Ninguna de esas ramas ejecuta un borrado físico de la fila.

### 20. ¿Hoy se comprueban todas las asociaciones al retirar?

No. Se comprueban jefes y pedidos; Personal.sector_id quedó fuera. Se reprodujo que un sector con solo personal recibe baja lógica. Es un pendiente de CRI-18 y la docstring de esa query también está desactualizada.

### 21. ¿Por qué evaluar otra vez en el POST si ya se mostró la confirmación?

Porque entre mostrar la pantalla y confirmar puede cambiar el estado de la BD. La reevaluación evita confiar en una decisión antigua. Aun así, el flujo actual necesita revisar concurrencia entre esa segunda consulta y el commit.

### 22. ¿Por qué EXISTS para filtrar por jefe?

Solo interesa si existe la relación; no necesitamos multiplicar filas del listado. Mantiene el conteo y la paginación centrados en sectores. El mismo concepto permite comprobar si hay usuarios activos sin traer todas sus entidades.

### 23. ¿Qué problema resuelve selectinload?

Evita pedir los responsables de cada fila por separado al renderizar la página. Trae relaciones en un lote adicional. No significa que siempre toda la operación haga exactamente dos consultas: hay conteo, página y otras consultas de la pantalla.

### 24. ¿Por qué if activo is not None en lugar de if activo?

Porque False significa buscar inactivos y no debe descartarse por ser falso. None significa no filtrar estado. El código conserva las tres posibilidades.

### 25. ¿Cómo funciona el paginado?

La query cuenta con las mismas condiciones, aplica orden y luego OFFSET/LIMIT. El servicio toma tamaño configurado, calcula total de páginas y recorta una página demasiado alta a la última. El ID desempata filas con igual valor de orden.

### 26. ¿Los datos de la búsqueda se guardan en una sesión?

No es necesario para este recorrido: el GET usa query string y el template conserva filtros en los enlaces de navegación. Esto permite compartir o repetir la búsqueda por URL.

### 27. ¿Por qué la API niega al Jefe el catálogo de sectores?

La consigna dispone que opera con su propio sector, ya disponible en auth/me. Alimentación y Comedor necesitan consultar sectores generales. El control está en servidor y ocurre antes de los filtros o del detalle.

### 28. ¿Con la cookie de Administrador puedo usar /api/sectors?

No. El hook API exige Bearer y roles operativos; la cookie HTML no sustituye el token. Ser Administrador en HTML no concede automáticamente la API operativa.

### 29. ¿Qué dato evita que el Jefe vea personal de otro sector?

La identidad verificada del token y la asociación consultada en BD. El endpoint compara el ID de la URL con el sector vigente del usuario y fuerza el filtro, sin confiar en lo que declare el cliente.

### 30. ¿La fecha de la consulta de personal muestra el pasado real?

No en el código actual. La fecha se valida, pero la query usa el sector actual de la ficha. Para reconstruir asignaciones históricas sería necesario un modelo y una consulta temporal adecuados.

### 31. ¿Renombrar un sector altera pedidos históricos?

No cambia sus FKs ni sus solicitudes. Pero una vista que resuelve el nombre actual por esa FK mostrará la nueva denominación: no existe una copia versionada del nombre en este modelo.

### 32. ¿Tener docstrings y tests significa cumplir toda la rúbrica?

No. Una docstring puede estar desactualizada y una prueba tiene alcance concreto. Se contrasta cada regla con implementación y evidencia. El retiro con solo personal es un ejemplo de caso que no cubría la suite seleccionada y cuyo fallo se reprodujo aparte.

### 33. ¿Qué diferenciarías entre advertencia, pendiente y defecto probado?

La deprecación de tuples es una advertencia con tests aprobados. La concurrencia del retiro es un riesgo pendiente de prueba. La omisión de personal es un defecto comprobado por lectura y ejecución. No se deben comunicar con el mismo grado de certeza.

### 34. ¿Qué mejorarías primero si te lo preguntan?

Completaría el retiro con personal, cubriendo el caso con una prueba pequeña, y revisaría transacción/concurrencia de esa operación. Después cerraría permisos por acción y revalidación de sesión HTML según la consigna. En esta tarea solo se investigó y documentó: no se implementaron esos cambios.

## 14. Guion oral y repaso antes de presentar

### 14.1 Exposición de aproximadamente cinco minutos

**Inicio:** «El módulo Sectores representa los servicios del hospital y sus responsables. No se limita a guardar nombre y descripción: determina cuándo un sector puede participar en nuevas asignaciones y cómo se preservan sus referencias históricas».

**Modelo:** «Sector tiene identidad propia, nombre, descripción y un booleano activo. Hereda fechas y baja lógica. Distingo inactivo de eliminado: un inactivo se puede consultar, pero no usar para nuevas operaciones. El nombre es único sin distinguir mayúsculas entre los no eliminados, protegido por un índice funcional y parcial».

**Relación de jefes:** «La colección de jefes usa una tabla intermedia. Su PK es usuario_id, que impide que un jefe pertenezca a dos sectores. El servicio valida además que el usuario exista, no esté eliminado, tenga rol Jefe y no esté ocupado en otro sector. La FK sola no puede demostrar el rol».

**Alta y edición:** «El controlador extrae el formulario; el validador normaliza strings y devuelve errores por campo; el servicio consulta reglas y confirma la operación. En edición se evalúa el estado final: se pueden quitar responsables activos y desactivar juntos. La colección se reemplaza dentro de una única unidad de trabajo. Uso no_autoflush para mantener el envío controlado por el manejo de integridad y actualizo la fecha explícitamente si cambiaron los responsables».

**Listado:** «Se buscan sectores por nombre, estado y jefe, combinando condiciones. El filtro de jefe usa EXISTS, así no multiplica filas. Se precargan responsables para evitar consultas por cada sector; el orden desempata por ID y la paginación respeta Ajustes. HTML y JSON comparten el servicio del listado, con defaults de estado diferentes».

**Retiro:** «La confirmación GET solo explica la acción; el POST reevalúa. Si hay usuarios activos se bloquea. Con asociaciones se desactiva; sin ellas se marca baja lógica. Hoy esa consulta de asociaciones contempla jefes y pedidos, pero falta Personal.sector_id: es un pendiente comprobado que puede ocultar incorrectamente un sector con personal. No se borran físicamente esas filas».

**Seguridad e integración:** «La administración requiere sesión de Administrador. La API exige Bearer y roles operativos; el Jefe solo consulta personal del sector que surge de su identidad. Un sector inactivo puede verse para trazabilidad, mientras que nuevas asociaciones pasan por una validación de sector utilizable. El permiso por acción sigue pendiente, así que distingo ese requisito del control por rol que ya existe».

**Evidencia:** «En esta revisión pasaron 83 pruebas de sectores y seguridad en SQLite; además se comprobó aisladamente el caso de personal omitido. Eso permite defender esos recorridos con evidencia, pero no certifica concurrencia ni el esquema real de PostgreSQL».

### 14.2 Ejemplo único para recorrerlo sin perder el hilo

| Paso | Acción con Guardia | Qué explicar |
| --- | --- | --- |
| 1 | Alta de `" Guardia "`, descripción y Activo. | Normaliza texto y convierte estado; valida y confirma. |
| 2 | Intento crear `"GUARDIA"`. | Query previa e índice impiden duplicación. |
| 3 | Asigno dos Jefes libres. | getlist, deduplicación, rol, tabla y PK de usuario. |
| 4 | Intento asignar uno de ellos a Quirófano. | Servicio rechaza otro sector; la BD también protege cardinalidad. |
| 5 | Busco Guardia por nombre, estado y uno de sus jefes. | AND de filtros y EXISTS; paginado. |
| 6 | Cambio solo los responsables. | Cambia tabla intermedia; fecha de modificación explícita. |
| 7 | Intento retirarlo con jefe activo. | Evaluación devuelve motivo; POST responde 409. |
| 8 | Deja de tener jefes activos pero conserva pedido. | Retiro desactiva, no elimina. Sigue consultable. |
| 9 | Consulto su detalle API con Alimentación. | Inactivo disponible para históricos. |
| 10 | Intento asociar personal nuevo. | obtener_sector_utilizable rechaza inactivo. |

Para la baja lógica usá otro ejemplo: un sector de prueba sin jefes, personal ni pedidos. No cambies datos reales durante la defensa sin saber qué referencias tiene el sector.

### 14.3 Machete conceptual de una página

| Palabra clave | Frase que debés poder explicar | Código para reconocer |
| --- | --- | --- |
| Normalización | Recorta espacios y convierte representación del estado. | `(nombre or "").strip()` |
| Errores por campo | El dominio devuelve datos y errores separados. | `return datos, errores` |
| Autoduplicado | En edición ignora la fila que se está editando. | `Sector.id != excluir_id` |
| Unicidad real | El índice resuelve la carrera de nombres. | `unique=True` en el índice parcial de `sector.py`. |
| Cardinalidad | Un usuario puede tener como máximo una asociación. | `Column("usuario_id", ForeignKey("users.id"), primary_key=True)` |
| Colección final | Guardar reemplaza responsables, no suma ciegamente. | `sector.jefes = jefes` |
| Estado final | Valida lo que va a quedar después del envío. | `any(jefe.activo for jefe in jefes)` |
| Autoflush | Una lectura ORM puede enviar cambios pendientes. | `with db.session.no_autoflush:` |
| Atomicidad de escritura | Guarda o revierte sector y asociaciones juntos. | `db.session.commit()` / `rollback()` |
| Fecha por relación | onupdate de la fila no basta si cambia otra tabla. | `sector.fecha_modificacion = func.now()` |
| Inactivo consultable | Consulta no equivale a nueva asignación. | `get_sector_by_id()` frente a `obtener_sector_utilizable()` |
| Baja lógica | Marca una fecha y filtra de lecturas ordinarias. | `sector.delete()` |
| Asociaciones | El código actual revisa jefes y pedidos, falta personal. | `usuarios.exists() \| pedidos.exists()` |
| Filtro booleano | False es una condición válida, None es todos. | `if activo is not None:` |
| Evitar duplicación | Consulta existencia de relación, no multiplica sectores. | `.exists()` |
| Precarga | Evita consultas por cada fila de listado. | `selectinload(Sector.jefes)` |
| Paginado | Salta filas y toma una cantidad acotada. | `.offset((pagina - 1) * por_pagina).limit(por_pagina)` |
| HTTP independiente | El dominio no renderiza respuestas. | Servicio retorna resultado; controller llama a `render_template`. |
| PRG | El POST exitoso termina en un GET. | `redirect(url_for(".edit", sector_id=sector_id))` |
| Seguridad en servidor | Modificar el HTML no amplía permiso. | `@admin_required` y `@roles_required(ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR)`. |

Las declaraciones completas están en el anexo numerado y en los apartados correspondientes.

### 14.4 Plan de estudio breve

Si tenés una hora: dedicá 10 minutos al modelo y los tres estados; 20 a modificar y retirar; 10 a queries/listado; 10 a controlador/templates y API; 10 a responder las preguntas de cardinalidad, unicidad, transacciones, personal omitido y permisos sin leer.

Si te muestran una función inesperada, seguí siempre la misma secuencia: **qué recibe → qué valida o consulta → qué estado modifica → cuándo confirma → qué devuelve → quién usa ese retorno**. Ese recorrido demuestra comprensión del código aunque no recuerdes de memoria el número de línea.

## Referencias y límites de esta entrega

El [anexo de código numerado](CODIGO_SECTORES_NUMERADO.md) conserva completas las fuentes centrales y los archivos de soporte seleccionados; incluye bloques complementarios de integraciones con el rango original. Los ejemplos pequeños de esta guía son de estudio; no se ejecutaron escrituras sobre desarrollo.

Las conclusiones se basan en inspección local, la consigna PDF y las comprobaciones SQLite descritas. No se usaron fuentes de internet para atribuirle comportamientos que debían comprobarse directamente en este repositorio.

No se corrigió código ni se verificaron PostgreSQL, concurrencia o interfaz en navegador. El riesgo principal conocido es la baja lógica indebida de sectores asociados únicamente a personal; los otros límites están diferenciados en el apartado 11.
