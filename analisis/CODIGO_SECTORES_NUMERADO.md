# Codigo de Sectores con numeracion original

Anexo de la [guia de defensa](DEFENSA_ORAL_SECTORES.md), preparado el 18/10/2026. Son copias de lectura; no se modificaron las fuentes. Cada numero es la linea original. Los bloques marcados como archivos completos incluyen comentarios, docstrings y lineas vacias. Los bloques complementarios copian funciones relacionadas completas o rangos expresamente identificados.

## Indice de archivos completos
1. [Modelo Sector](#archivo-1) - `admin/src/core/models/sector.py`
2. [Tabla de jefes](#archivo-2) - `admin/src/core/models/jefe_sector.py`
3. [Base y mixins](#archivo-3) - `admin/src/core/database.py`
4. [Validadores de Sectores](#archivo-4) - `admin/src/core/sectores/validators.py`
5. [Consultas de Sectores](#archivo-5) - `admin/src/core/sectores/queries.py`
6. [Servicios de Sectores](#archivo-6) - `admin/src/core/sectores/services.py`
7. [Controlador HTML](#archivo-7) - `admin/src/web/controllers/sectores.py`
8. [API de Sectores](#archivo-8) - `admin/src/web/api/sectores.py`
9. [Formulario](#archivo-9) - `admin/src/web/templates/sectores/form.html`
10. [Listado](#archivo-10) - `admin/src/web/templates/sectores/index.html`
11. [Confirmacion de retiro](#archivo-11) - `admin/src/web/templates/sectores/delete.html`
12. [Decoradores HTML](#archivo-12) - `admin/src/web/decorators.py`
13. [Decoradores API](#archivo-13) - `admin/src/web/api_decorators.py`
14. [Hook global](#archivo-14) - `admin/src/web/hooks.py`
15. [Registro de controladores](#archivo-15) - `admin/src/web/controllers/__init__.py`
16. [Registro API](#archivo-16) - `admin/src/web/api/__init__.py`
17. [Registro de modelos](#archivo-17) - `admin/src/core/models/__init__.py`
18. [Constantes](#archivo-18) - `admin/src/core/constants.py`
19. [Modelo Personal](#archivo-19) - `admin/src/core/models/personal.py`
20. [Modelo Pedido](#archivo-20) - `admin/src/core/models/pedido.py`
21. [Modelo Cupo](#archivo-21) - `admin/src/core/models/cupo.py`
22. [Modelo ProgramacionPedido](#archivo-22) - `admin/src/core/models/programacion_pedido.py`

## Fuentes centrales y soporte completo

<a id="archivo-1"></a>

### 1. Modelo Sector

Fuente: [admin/src/core/models/sector.py](../admin/src/core/models/sector.py). Archivo completo: lineas 1-35.

```text
   1: """Modelo de sectores del hospital."""
   2: 
   3: from core.database import BaseModel, TimestampMixin, SoftDeleteMixin
   4: from core.models.jefe_sector import jefes_sector
   5: from sqlalchemy import Boolean, Index, String, func, text
   6: from sqlalchemy.orm import Mapped, mapped_column, relationship
   7: 
   8: class Sector(BaseModel, TimestampMixin, SoftDeleteMixin):
   9:     """Sector o servicio del hospital.
  10: 
  11:     Tiene nombre único entre los no eliminados, estado activo/inactivo y cero o
  12:     más Jefes de Servicio asociados.
  13:     """
  14: 
  15:     __tablename__ = 'sectores'
  16: 
  17:     id: Mapped[int] = mapped_column(primary_key=True)
  18:     nombre: Mapped[str] = mapped_column(String(50), nullable=False)
  19:     descripcion: Mapped[str] = mapped_column(String(255), nullable=False)
  20:     # True = Activo, False = Inactivo
  21:     activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
  22: 
  23:     # usuarios con rol Jefe de Servicio responsables del sector
  24:     jefes: Mapped[list["User"]] = relationship(secondary=jefes_sector)
  25: 
  26: 
  27: # exige unicidad del nombre, sin distinguir mayúsculas, para los registros que NO están borrados.
  28: # Se define fuera de la clase porque indexa una expresión (lower(nombre)) sobre la columna ya mapeada.
  29: Index(
  30:     'uq_sector_nombre_activo',
  31:     func.lower(Sector.nombre),
  32:     unique=True,
  33:     postgresql_where=text("fecha_eliminacion is NULL"),
  34:     sqlite_where=text("fecha_eliminacion is NULL")
  35: )
```

<a id="archivo-2"></a>

### 2. Tabla de jefes

Fuente: [admin/src/core/models/jefe_sector.py](../admin/src/core/models/jefe_sector.py). Archivo completo: lineas 1-14.

```text
   1: """Tabla de asociación entre Jefes de Servicio y sectores."""
   2: 
   3: from core.database import BaseModel
   4: from sqlalchemy import Column, ForeignKey, Table
   5: 
   6: # Asociación Jefe de Servicio ↔ sector (jefe_sector del modelo físico).
   7: # La PK en usuario_id garantiza en la BD que un jefe pertenezca a un único sector;
   8: # un sector puede tener varios jefes.
   9: jefes_sector = Table(
  10:     "jefes_sector",
  11:     BaseModel.metadata,
  12:     Column("usuario_id", ForeignKey("users.id"), primary_key=True),
  13:     Column("sector_id", ForeignKey("sectores.id"), nullable=False),
  14: )
```

<a id="archivo-3"></a>

### 3. Base y mixins

Fuente: [admin/src/core/database.py](../admin/src/core/database.py). Archivo completo: lineas 1-99.

```text
   1: """Extensión de base de datos, modelo base y mixins comunes de los modelos."""
   2: 
   3: from datetime import datetime
   4: from flask_sqlalchemy_lite import SQLAlchemy
   5: from sqlalchemy import DateTime, func
   6: from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
   7: 
   8: db = SQLAlchemy()
   9: 
  10: def init_app(app):
  11:     """Inicializa la extensión de base de datos sobre la aplicación Flask.
  12: 
  13:     Args:
  14:         app (Flask): Aplicación a configurar.
  15: 
  16:     Returns:
  17:         SQLAlchemy: La extensión `db` ya asociada a la aplicación.
  18:     """
  19:     db.init_app(app)
  20:     return db
  21: 
  22: class BaseModel(DeclarativeBase):
  23:     """Base model class for all models in the application."""
  24: 
  25:     __abstract__ = True
  26: 
  27: # sólo fecha de creación para entidades que no se modifican, como por ejemplo los logs
  28: class CreationTimestampMixin:
  29:     """Aporta campo de fecha de creación a los modelos que hereden de esta clase."""
  30: 
  31:     fecha_creacion: Mapped[datetime] = mapped_column(
  32:         DateTime(timezone=True),
  33:         default=func.now(),
  34:         nullable=False
  35:     )
  36: 
  37: # fecha de creación y modificación para entidades que se modifican, como por ejemplo los usuarios
  38: class TimestampMixin:
  39:     """Aporta campos de fecha de creación y modificación a los modelos que hereden de esta clase."""
  40: 
  41:     fecha_creacion: Mapped[datetime] = mapped_column(
  42:         DateTime(timezone=True),
  43:         default=func.now(),
  44:         nullable=False
  45:     )
  46:     fecha_modificacion: Mapped[datetime] = mapped_column(
  47:         DateTime(timezone=True),
  48:         default=func.now(),
  49:         onupdate=func.now(),
  50:         nullable=False
  51:     )
  52: 
  53: # aporta campo eliminado para entidades que se manejan con eliminación lógica
  54: class SoftDeleteMixin:
  55:     """Aporta campo y métodos de eliminación lógica a los modelos que hereden de esta clase."""
  56: 
  57:     fecha_eliminacion: Mapped[datetime] = mapped_column(
  58:         DateTime(timezone=True),
  59:         nullable=True,
  60:         default=None
  61:     )
  62: 
  63:     @property
  64:     def is_deleted(self) -> bool:
  65:         """
  66:         Indica si el registro ha sido eliminado lógicamente.
  67:         Returns:
  68:             bool: True si el registro ha sido eliminado lógicamente, False en caso contrario.
  69:         """
  70:         return self.fecha_eliminacion is not None
  71: 
  72:     def delete(self) -> None:
  73:         """
  74:         Marca el registro como eliminado lógicamente estableciendo la fecha de eliminación.
  75:         """
  76:         self.fecha_eliminacion = func.now()
  77: 
  78:     def restore(self) -> None:
  79:         """
  80:         Restaura un registro eliminado lógicamente estableciendo la fecha de eliminación a None.
  81:         """
  82:         self.fecha_eliminacion = None
  83: 
  84: def ensure_created():
  85:     """Crea las tablas registradas en el metadata si todavia no existen."""
  86: 
  87:     # Importar cada modelo para registrarlo en el metadata de SQLAlchemy.
  88:     import core.models  # noqa: F401
  89: 
  90:     BaseModel.metadata.create_all(db.engine)
  91: 
  92: def reset_db():
  93:     """Reset the database by dropping all tables and recreating them."""
  94:     
  95:     # Importar cada modelo para registrarlo en el metadata de SQLAlchemy.
  96:     import core.models
  97:     
  98:     BaseModel.metadata.drop_all(db.engine)
  99:     BaseModel.metadata.create_all(db.engine)
```

<a id="archivo-4"></a>

### 4. Validadores de Sectores

Fuente: [admin/src/core/sectores/validators.py](../admin/src/core/sectores/validators.py). Archivo completo: lineas 1-156.

```text
   1: """Validaciones de entrada del dominio de sectores."""
   2: 
   3: NOMBRE_MAX = 50
   4: DESCRIPCION_MAX = 255
   5: ESTADOS_VALIDOS = {"activo": True, "inactivo": False}
   6: 
   7: 
   8: def validar_sector(nombre, descripcion, activo):
   9:     """Valida los datos de entrada de un sector.
  10: 
  11:     Args:
  12:         nombre (str | None): Nombre del sector.
  13:         descripcion (str | None): Descripción del sector.
  14:         activo (str | None): "activo" o "inactivo".
  15: 
  16:     Returns:
  17:         tuple[dict, dict]: (datos, errores). `datos` contiene los valores
  18:         normalizados (strings sin espacios extremos y estado como bool);
  19:         `errores` mapea cada campo con su mensaje. Si `errores` está vacío,
  20:         los datos son válidos.
  21:     """
  22:     errores = {}
  23:     nombre = (nombre or "").strip()
  24:     descripcion = (descripcion or "").strip()
  25:     activo = (activo or "").strip().lower()
  26: 
  27:     if not nombre:
  28:         errores["nombre"] = "El nombre es obligatorio."
  29:     elif len(nombre) > NOMBRE_MAX:
  30:         errores["nombre"] = (
  31:             f"El nombre no puede superar los {NOMBRE_MAX} caracteres."
  32:         )
  33: 
  34:     if not descripcion:
  35:         errores["descripcion"] = "La descripción es obligatoria."
  36:     elif len(descripcion) > DESCRIPCION_MAX:
  37:         errores["descripcion"] = (
  38:             f"La descripción no puede superar los {DESCRIPCION_MAX} caracteres."
  39:         )
  40: 
  41:     if activo not in ESTADOS_VALIDOS:
  42:         errores["activo"] = "El estado debe ser Activo o Inactivo."
  43: 
  44:     datos = {
  45:         "nombre": nombre,
  46:         "descripcion": descripcion,
  47:         "activo": ESTADOS_VALIDOS.get(activo),
  48:     }
  49:     return datos, errores
  50: 
  51: 
  52: def validar_ids_jefes(ids):
  53:     """Valida el formato de los ids de usuarios elegidos como responsables.
  54: 
  55:     Args:
  56:         ids (list[str]): Ids tal como llegan del formulario.
  57: 
  58:     Returns:
  59:         tuple[list[int], dict]: (ids sin repetidos convertidos a int, errores).
  60:     """
  61:     try:
  62:         return sorted({int(i) for i in ids}), {}
  63:     except (TypeError, ValueError):
  64:         return [], {"jefes": "La selección de responsables no es válida."}
  65: 
  66: 
  67: ORDENES_LISTADO = ("nombre", "fecha_creacion")
  68: DIRECCIONES_LISTADO = ("asc", "desc")
  69: 
  70: 
  71: def _entero_positivo(valor):
  72:     """Convierte `valor` a un entero mayor a cero.
  73: 
  74:     Args:
  75:         valor (str | None): Valor recibido.
  76: 
  77:     Returns:
  78:         int | None: El entero, o None si no es un entero positivo.
  79:     """
  80:     try:
  81:         numero = int(str(valor).strip())
  82:     except (TypeError, ValueError):
  83:         return None
  84:     return numero if numero > 0 else None
  85: 
  86: 
  87: def validar_filtros_listado(args):
  88:     """Valida y normaliza los filtros, el orden y la página del listado de sectores.
  89: 
  90:     Los valores inválidos se reemplazan por el valor por defecto y se informan
  91:     en `errores`, para que el listado se muestre igual.
  92: 
  93:     Args:
  94:         args (Mapping[str, str]): Parámetros recibidos (nombre, activo,
  95:             jefe_id, orden, dir, page).
  96: 
  97:     Returns:
  98:         tuple[dict, dict]: (filtros, errores). `filtros` contiene nombre
  99:         (str), activo (bool | None, None = todos), jefe_id (int | None),
 100:         orden (str), direccion (str) y pagina (int).
 101:     """
 102:     errores = {}
 103: 
 104:     nombre = (args.get("nombre") or "").strip()
 105:     if len(nombre) > NOMBRE_MAX:
 106:         errores["nombre"] = (
 107:             f"El nombre no puede superar los {NOMBRE_MAX} caracteres."
 108:         )
 109:         nombre = ""
 110: 
 111:     activo_txt = (args.get("activo") or "").strip().lower()
 112:     activo = ESTADOS_VALIDOS.get(activo_txt)
 113:     if activo_txt and activo is None:
 114:         errores["activo"] = "El estado debe ser Activo o Inactivo."
 115: 
 116:     jefe_txt = (args.get("jefe_id") or "").strip()
 117:     jefe_id = _entero_positivo(jefe_txt) if jefe_txt else None
 118:     if jefe_txt and jefe_id is None:
 119:         errores["jefe_id"] = "El Jefe de Servicio seleccionado no es válido."
 120: 
 121:     orden = (args.get("orden") or "nombre").strip().lower()
 122:     if orden not in ORDENES_LISTADO:
 123:         errores["orden"] = "El criterio de orden no es válido."
 124:         orden = "nombre"
 125: 
 126:     direccion = (args.get("dir") or "asc").strip().lower()
 127:     if direccion not in DIRECCIONES_LISTADO:
 128:         errores["dir"] = "El sentido del orden no es válido."
 129:         direccion = "asc"
 130: 
 131:     pagina_txt = (args.get("page") or "").strip()
 132:     pagina = _entero_positivo(pagina_txt) if pagina_txt else 1
 133:     if pagina is None:
 134:         errores["page"] = "La página solicitada no es válida."
 135:         pagina = 1
 136: 
 137:     filtros = {
 138:         "nombre": nombre,
 139:         "activo": activo,
 140:         "jefe_id": jefe_id,
 141:         "orden": orden,
 142:         "direccion": direccion,
 143:         "pagina": pagina,
 144:     }
 145:     return filtros, errores
 146: 
 147: 
 148: def validar_filtros_api(args):
 149:     """Valida el listado JSON; incluye solo activos salvo estado=todos."""
 150:     parametros = dict(args)
 151:     estado = parametros.pop("estado", "activo")
 152:     filtros, errores = validar_filtros_listado(parametros)
 153:     if estado not in ("activo", "todos"):
 154:         errores["estado"] = "El estado debe ser activo o todos."
 155:     filtros["activo"] = True if estado == "activo" else None
 156:     return filtros, errores
```

<a id="archivo-5"></a>

### 5. Consultas de Sectores

Fuente: [admin/src/core/sectores/queries.py](../admin/src/core/sectores/queries.py). Archivo completo: lineas 1-197.

```text
   1: """Consultas de lectura del dominio de sectores."""
   2: 
   3: from sqlalchemy import func, select
   4: from sqlalchemy.orm import selectinload
   5: 
   6: from core.constants import ROL_JEFE_SERVICIO
   7: from core.database import db
   8: from core.models.jefe_sector import jefes_sector
   9: from core.models.pedido import Pedido
  10: from core.models.rol import Rol
  11: from core.models.sector import Sector
  12: from core.models.user import User
  13: 
  14: 
  15: def get_sector_by_id(sector_id):
  16:     """Busca un sector no eliminado por id.
  17: 
  18:     Args:
  19:         sector_id (int): Id del sector.
  20: 
  21:     Returns:
  22:         Sector | None: El sector encontrado o None si no existe.
  23:     """
  24:     stmt = select(Sector).where(
  25:         Sector.id == sector_id,
  26:         Sector.fecha_eliminacion.is_(None),
  27:     )
  28:     return db.session.scalars(stmt).first()
  29: 
  30: 
  31: def get_sector_by_nombre(nombre, excluir_id=None):
  32:     """Busca un sector no eliminado por nombre, sin distinguir mayúsculas.
  33: 
  34:     Args:
  35:         nombre (str): Nombre a buscar.
  36:         excluir_id (int | None): Id de un sector a ignorar (el que se edita).
  37: 
  38:     Returns:
  39:         Sector | None: El sector encontrado o None si no existe.
  40:     """
  41:     stmt = select(Sector).where(
  42:         func.lower(Sector.nombre) == nombre.lower(),
  43:         Sector.fecha_eliminacion.is_(None),
  44:     )
  45:     if excluir_id is not None:
  46:         stmt = stmt.where(Sector.id != excluir_id)
  47:     return db.session.scalars(stmt).first()
  48: 
  49: 
  50: def get_users_by_ids(ids):
  51:     """Obtiene los usuarios no eliminados cuyos ids están en la lista.
  52: 
  53:     Args:
  54:         ids (list[int]): Ids de usuarios.
  55: 
  56:     Returns:
  57:         list[User]: Los usuarios encontrados (puede haber menos que ids).
  58:     """
  59:     if not ids:
  60:         return []
  61:     stmt = (
  62:         select(User)
  63:         .options(selectinload(User.rol))
  64:         .where(User.id.in_(ids), User.fecha_eliminacion.is_(None))
  65:     )
  66:     return list(db.session.scalars(stmt))
  67: 
  68: 
  69: def get_jefes_en_otro_sector(ids, sector_id):
  70:     """Obtiene los usuarios de la lista que ya son responsables de otro sector.
  71: 
  72:     Args:
  73:         ids (list[int]): Ids de usuarios a verificar.
  74:         sector_id (int): Sector que se está editando (se ignora).
  75: 
  76:     Returns:
  77:         list[tuple[User, Sector]]: Pares (usuario, sector al que pertenece).
  78:     """
  79:     if not ids:
  80:         return []
  81:     stmt = (
  82:         select(User, Sector)
  83:         .join(jefes_sector, jefes_sector.c.usuario_id == User.id)
  84:         .join(Sector, Sector.id == jefes_sector.c.sector_id)
  85:         .where(User.id.in_(ids), Sector.id != sector_id)
  86:     )
  87:     return list(db.session.execute(stmt).tuples())
  88: 
  89: 
  90: def tiene_jefes_activos(sector_id):
  91:     """Indica si el sector tiene asociado algún usuario activo y no eliminado.
  92: 
  93:     Args:
  94:         sector_id (int): Id del sector.
  95: 
  96:     Returns:
  97:         bool: True si hay al menos un usuario activo vinculado.
  98:     """
  99:     stmt = (
 100:         select(jefes_sector.c.usuario_id)
 101:         .join(User, User.id == jefes_sector.c.usuario_id)
 102:         .where(
 103:             jefes_sector.c.sector_id == sector_id,
 104:             User.activo.is_(True),
 105:             User.fecha_eliminacion.is_(None),
 106:         )
 107:     )
 108:     return db.session.scalar(select(stmt.exists()))
 109: 
 110: 
 111: def tiene_asociaciones(sector_id):
 112:     """Indica si el sector tiene usuarios o pedidos asociados (activos o históricos).
 113: 
 114:     El personal todavía no tiene sector en el modelo (falta `personal_sector`);
 115:     cuando exista, debe sumarse a esta verificación.
 116: 
 117:     Args:
 118:         sector_id (int): Id del sector.
 119: 
 120:     Returns:
 121:         bool: True si existe al menos una asociación.
 122:     """
 123:     usuarios = select(jefes_sector.c.usuario_id).where(jefes_sector.c.sector_id == sector_id)
 124:     pedidos = select(Pedido.id).where(Pedido.sector_id == sector_id)
 125:     return db.session.scalar(select(usuarios.exists() | pedidos.exists()))
 126: 
 127: 
 128: def listar_jefes_servicio():
 129:     """Lista los usuarios con rol Jefe de Servicio y el sector que tienen asignado.
 130: 
 131:     Returns:
 132:         list[tuple[User, Sector | None]]: Pares (jefe, sector actual o None),
 133:         ordenados por apellido y nombre.
 134:     """
 135:     stmt = (
 136:         select(User, Sector)
 137:         .join(User.rol)
 138:         .outerjoin(jefes_sector, jefes_sector.c.usuario_id == User.id)
 139:         .outerjoin(Sector, Sector.id == jefes_sector.c.sector_id)
 140:         .where(Rol.nombre == ROL_JEFE_SERVICIO, User.fecha_eliminacion.is_(None))
 141:         .order_by(User.apellido, User.nombre)
 142:     )
 143:     return list(db.session.execute(stmt).tuples())
 144: 
 145: 
 146: def listar_sectores(nombre="", activo=None, jefe_id=None, orden="nombre",
 147:                     direccion="asc", pagina=1, por_pagina=25):
 148:     """Lista los sectores no eliminados con filtros combinables, orden y paginación.
 149: 
 150:     Incluye los sectores inactivos (salvo que se filtre por estado). El filtro
 151:     por jefe usa EXISTS para que un sector con varios jefes no se repita.
 152: 
 153:     Args:
 154:         nombre (str): Filtro parcial sobre el nombre, sin distinguir mayúsculas.
 155:         activo (bool | None): True = activos, False = inactivos, None = todos.
 156:         jefe_id (int | None): Id del Jefe de Servicio asociado.
 157:         orden (str): "nombre" o "fecha_creacion".
 158:         direccion (str): "asc" o "desc".
 159:         pagina (int): Número de página (base 1).
 160:         por_pagina (int): Registros por página.
 161: 
 162:     Returns:
 163:         tuple[list[Sector], int]: (sectores de la página con sus jefes cargados,
 164:         total de sectores que cumplen los filtros).
 165:     """
 166:     condiciones = [Sector.fecha_eliminacion.is_(None)]
 167:     if nombre:
 168:         condiciones.append(Sector.nombre.icontains(nombre, autoescape=True))
 169:     if activo is not None:
 170:         condiciones.append(Sector.activo.is_(activo))
 171:     if jefe_id is not None:
 172:         condiciones.append(
 173:             select(jefes_sector.c.usuario_id)
 174:             .where(
 175:                 jefes_sector.c.sector_id == Sector.id,
 176:                 jefes_sector.c.usuario_id == jefe_id,
 177:             )
 178:             .exists()
 179:         )
 180: 
 181:     total = db.session.scalar(select(func.count(Sector.id)).where(*condiciones))
 182: 
 183:     columna = func.lower(Sector.nombre) if orden == "nombre" else Sector.fecha_creacion
 184:     if direccion == "desc":
 185:         orden_sql = (columna.desc(), Sector.id.desc())
 186:     else:
 187:         orden_sql = (columna.asc(), Sector.id.asc())
 188: 
 189:     stmt = (
 190:         select(Sector)
 191:         .options(selectinload(Sector.jefes))
 192:         .where(*condiciones)
 193:         .order_by(*orden_sql)
 194:         .offset((pagina - 1) * por_pagina)
 195:         .limit(por_pagina)
 196:     )
 197:     return list(db.session.scalars(stmt)), total
```

<a id="archivo-6"></a>

### 6. Servicios de Sectores

Fuente: [admin/src/core/sectores/services.py](../admin/src/core/sectores/services.py). Archivo completo: lineas 1-312.

```text
   1: """Servicios del dominio de sectores: altas, ediciones, jefes y retiro."""
   2: 
   3: from sqlalchemy import func
   4: from sqlalchemy.exc import IntegrityError
   5: 
   6: from core.constants import ROL_JEFE_SERVICIO
   7: from core.configuracion.services import obtener_elementos_por_pagina
   8: from core.database import db
   9: from core.models.sector import Sector
  10: from core.sectores import queries
  11: from core.sectores.validators import validar_ids_jefes, validar_sector
  12: 
  13: MSG_NOMBRE_DUPLICADO = "Ya existe un sector con ese nombre."
  14: MSG_JEFE_INEXISTENTE = "Alguno de los responsables seleccionados no existe."
  15: MSG_DESACTIVAR_CON_JEFES = (
  16:     "No se puede desactivar un sector con usuarios activos asociados."
  17: )
  18: MSG_JEFES_EN_SECTOR_INACTIVO = (
  19:     "No se pueden asociar usuarios activos a un sector inactivo."
  20: )
  21: MSG_ASIGNAR_EN_SECTOR_INACTIVO = (
  22:     "No se pueden asignar Jefes de Servicio a un sector inactivo."
  23: )
  24: MSG_CONFLICTO = (
  25:     "Otro usuario modificó los datos al mismo tiempo. Intentá de nuevo."
  26: )
  27: MSG_RETIRO_CON_USUARIOS_ACTIVOS = "No se puede desactivar el sector porque existen usuarios activos vinculados."
  28: MSG_YA_INACTIVO = "El sector ya está inactivo y tiene información asociada, por lo que no puede eliminarse."
  29: MSG_SECTOR_INEXISTENTE = "El sector no existe."
  30: MSG_SECTOR_INACTIVO = (
  31:     "El sector está inactivo y no puede utilizarse para nuevas operaciones."
  32: )
  33: 
  34: # Acciones posibles al retirar de uso un sector.
  35: RETIRO_ELIMINAR = "eliminar"
  36: RETIRO_DESACTIVAR = "desactivar"
  37: 
  38: 
  39: def crear_sector(nombre, descripcion, activo):
  40:     """Crea un sector validando los datos y la unicidad del nombre.
  41: 
  42:     Args:
  43:         nombre (str): Nombre del sector.
  44:         descripcion (str): Descripción del sector.
  45:         activo (str): "activo" o "inactivo".
  46: 
  47:     Returns:
  48:         tuple[Sector | None, dict]: (sector, errores). Si la creación fue
  49:         exitosa, `errores` está vacío; si no, `sector` es None y `errores`
  50:         mapea cada campo con su mensaje.
  51:     """
  52:     datos, errores = validar_sector(nombre, descripcion, activo)
  53:     if "nombre" not in errores and queries.get_sector_by_nombre(
  54:         datos["nombre"]
  55:     ):
  56:         errores["nombre"] = MSG_NOMBRE_DUPLICADO
  57:     if errores:
  58:         return None, errores
  59: 
  60:     sector = Sector(**datos)
  61:     db.session.add(sector)
  62:     try:
  63:         db.session.commit()
  64:     except IntegrityError:
  65:         # Otro request creó el mismo nombre entre la verificación y el commit.
  66:         db.session.rollback()
  67:         return None, {"nombre": MSG_NOMBRE_DUPLICADO}
  68: 
  69:     return sector, {}
  70: 
  71: 
  72: def modificar_sector(sector, nombre, descripcion, activo, jefes_ids):
  73:     """Modifica los datos y los responsables de un sector existente.
  74: 
  75:     Solo actualiza la fila del sector y sus asociaciones con Jefes de Servicio:
  76:     los pedidos, autorizaciones y entregas referencian al sector por id, así
  77:     que se conservan sin cambios.
  78: 
  79:     Las reglas sobre usuarios activos se evalúan sobre el estado resultante:
  80:     se puede desactivar un sector si en el mismo envío se quitan sus jefes
  81:     activos, pero no puede quedar inactivo con un jefe activo asociado.
  82:     Tampoco se le pueden asignar jefes nuevos (activos o no) a un sector que
  83:     queda inactivo; los que ya estaban asociados se conservan.
  84: 
  85:     Args:
  86:         sector (Sector): Sector que se modifica.
  87:         nombre (str): Nombre del sector.
  88:         descripcion (str): Descripción del sector.
  89:         activo (str): "activo" o "inactivo".
  90:         jefes_ids (list[str]): Ids de los usuarios responsables del sector.
  91: 
  92:     Returns:
  93:         tuple[Sector | None, dict]: (sector, errores), igual que `crear_sector`.
  94:     """
  95:     sector_id = sector.id
  96:     datos, errores = validar_sector(nombre, descripcion, activo)
  97:     ids, errores_jefes = validar_ids_jefes(jefes_ids)
  98:     errores |= errores_jefes
  99: 
 100:     if "nombre" not in errores and queries.get_sector_by_nombre(
 101:         datos["nombre"], excluir_id=sector_id
 102:     ):
 103:         errores["nombre"] = MSG_NOMBRE_DUPLICADO
 104: 
 105:     if "jefes" not in errores:
 106:         jefes, error_jefes = _validar_jefes(ids, sector_id)
 107:         if error_jefes:
 108:             errores["jefes"] = error_jefes
 109:         elif datos["activo"] is False and any(jefe.activo for jefe in jefes):
 110:             if sector.activo:
 111:                 errores["activo"] = MSG_DESACTIVAR_CON_JEFES
 112:             else:
 113:                 errores["jefes"] = MSG_JEFES_EN_SECTOR_INACTIVO
 114:         elif datos["activo"] is False and _hay_jefes_nuevos(jefes, sector):
 115:             errores["jefes"] = MSG_ASIGNAR_EN_SECTOR_INACTIVO
 116: 
 117:     if errores:
 118:         return None, errores
 119: 
 120:     # Sin autoflush: cargar `sector.jefes` no debe enviar el UPDATE antes del commit,
 121:     # así un IntegrityError solo puede surgir dentro del try.
 122:     with db.session.no_autoflush:
 123:         sector.nombre = datos["nombre"]
 124:         sector.descripcion = datos["descripcion"]
 125:         sector.activo = datos["activo"]
 126:         sector.jefes = jefes
 127:         # Se fija explícitamente porque `onupdate` no se dispara si solo cambian los jefes.
 128:         sector.fecha_modificacion = func.now()
 129:     try:
 130:         db.session.commit()
 131:     except IntegrityError:
 132:         # Otro request tomó el nombre o alguno de los jefes antes del commit.
 133:         db.session.rollback()
 134:         if queries.get_sector_by_nombre(datos["nombre"], excluir_id=sector_id):
 135:             return None, {"nombre": MSG_NOMBRE_DUPLICADO}
 136:         return None, {"general": MSG_CONFLICTO}
 137: 
 138:     return sector, {}
 139: 
 140: 
 141: def _hay_jefes_nuevos(jefes, sector):
 142:     """Indica si en `jefes` hay usuarios que todavía no son responsables del sector.
 143: 
 144:     Los jefes ya asociados a un sector inactivo se conservan; solo se
 145:     consideran nuevos los que se estarían agregando en esta modificación.
 146: 
 147:     Args:
 148:         jefes (list[User]): Jefes elegidos para el sector.
 149:         sector (Sector): Sector que se modifica, con sus jefes actuales.
 150: 
 151:     Returns:
 152:         bool: True si al menos uno de los jefes elegidos es una asignación nueva.
 153:     """
 154:     actuales = {jefe.id for jefe in sector.jefes}
 155:     return any(jefe.id not in actuales for jefe in jefes)
 156: 
 157: 
 158: def _validar_jefes(ids, sector_id):
 159:     """Verifica que los usuarios existan, sean Jefes de Servicio y estén libres.
 160: 
 161:     Args:
 162:         ids (list[int]): Ids de los usuarios elegidos.
 163:         sector_id (int): Sector al que se asignan.
 164: 
 165:     Returns:
 166:         tuple[list[User], str | None]: (usuarios, mensaje de error o None).
 167:     """
 168:     usuarios = queries.get_users_by_ids(ids)
 169:     if len(usuarios) != len(ids):
 170:         return [], MSG_JEFE_INEXISTENTE
 171: 
 172:     mensajes = [
 173:         f"{u.nombre} {u.apellido} no tiene rol {ROL_JEFE_SERVICIO}."
 174:         for u in usuarios
 175:         if u.rol.nombre != ROL_JEFE_SERVICIO
 176:     ]
 177:     mensajes += [
 178:         f"{u.nombre} {u.apellido} ya es responsable del sector {s.nombre}."
 179:         for u, s in queries.get_jefes_en_otro_sector(ids, sector_id)
 180:     ]
 181:     return usuarios, " ".join(mensajes) or None
 182: 
 183: 
 184: def evaluar_retiro(sector):
 185:     """Determina qué pasaría al retirar de uso un sector, sin modificar nada.
 186: 
 187:     - Con usuarios activos vinculados: no se puede retirar.
 188:     - Sin usuarios, pedidos ni (a futuro) personal asociado: se elimina (baja lógica).
 189:     - Con información asociada: se desactiva para conservar el historial.
 190: 
 191:     Args:
 192:         sector (Sector): Sector a retirar.
 193: 
 194:     Returns:
 195:         tuple[str | None, str | None]: (acción, error). La acción es
 196:         RETIRO_ELIMINAR o RETIRO_DESACTIVAR; si no se puede retirar, la acción
 197:         es None y `error` explica el motivo.
 198:     """
 199:     if queries.tiene_jefes_activos(sector.id):
 200:         return None, MSG_RETIRO_CON_USUARIOS_ACTIVOS
 201:     if not queries.tiene_asociaciones(sector.id):
 202:         return RETIRO_ELIMINAR, None
 203:     if not sector.activo:
 204:         return None, MSG_YA_INACTIVO
 205:     return RETIRO_DESACTIVAR, None
 206: 
 207: 
 208: def retirar_sector(sector):
 209:     """Elimina (baja lógica) o desactiva un sector según sus asociaciones.
 210: 
 211:     La baja lógica completa `fecha_eliminacion`; la desactivación pone el
 212:     estado en Inactivo. En ningún caso se borran ni modifican los registros
 213:     históricos asociados al sector.
 214: 
 215:     Args:
 216:         sector (Sector): Sector a retirar.
 217: 
 218:     Returns:
 219:         tuple[str | None, str | None]: (acción realizada, error), igual que
 220:         `evaluar_retiro`.
 221:     """
 222:     accion, error = evaluar_retiro(sector)
 223:     if error:
 224:         return None, error
 225: 
 226:     if accion == RETIRO_ELIMINAR:
 227:         sector.delete()
 228:     else:
 229:         sector.activo = False
 230:         sector.fecha_modificacion = func.now()
 231:     db.session.commit()
 232:     return accion, None
 233: 
 234: 
 235: def obtener_sector_utilizable(sector_id):
 236:     """Obtiene un sector apto para nuevas asignaciones de personal, usuarios, pedidos o cupos.
 237: 
 238:     Los módulos que asocien algo nuevo a un sector deben usar esta función
 239:     en lugar de buscar el sector directamente: un sector inactivo o
 240:     eliminado no puede usarse para nuevas operaciones.
 241: 
 242:     Args:
 243:         sector_id (int): Id del sector.
 244: 
 245:     Returns:
 246:         tuple[Sector | None, str | None]: (sector, error). Si no existe o
 247:         está inactivo, `sector` es None y `error` explica el motivo.
 248:     """
 249:     sector = queries.get_sector_by_id(sector_id)
 250:     if sector is None:
 251:         return None, MSG_SECTOR_INEXISTENTE
 252:     if not sector.activo:
 253:         return None, MSG_SECTOR_INACTIVO
 254:     return sector, None
 255: 
 256: 
 257: def obtener_listado_sectores(filtros):
 258:     """Obtiene una página del listado de sectores con su información de paginación.
 259: 
 260:     Respeta el tamaño de página configurado. Si la página pedida supera
 261:     la última, devuelve la última.
 262: 
 263:     Args:
 264:         filtros (dict): Filtros normalizados por `validar_filtros_listado`
 265:             (nombre, activo, jefe_id, orden, direccion, pagina).
 266: 
 267:     Returns:
 268:         dict: sectores (list[Sector]), total (int), pagina (int),
 269:         total_paginas (int) y por_pagina (int).
 270:     """
 271:     por_pagina = obtener_elementos_por_pagina()
 272:     pagina = filtros["pagina"]
 273:     criterios = {
 274:         "nombre": filtros["nombre"],
 275:         "activo": filtros["activo"],
 276:         "jefe_id": filtros["jefe_id"],
 277:         "orden": filtros["orden"],
 278:         "direccion": filtros["direccion"],
 279:         "por_pagina": por_pagina,
 280:     }
 281: 
 282:     sectores, total = queries.listar_sectores(pagina=pagina, **criterios)
 283:     total_paginas = max(1, -(-total // por_pagina))
 284:     if pagina > total_paginas:
 285:         pagina = total_paginas
 286:         sectores, total = queries.listar_sectores(pagina=pagina, **criterios)
 287: 
 288:     return {
 289:         "sectores": sectores,
 290:         "total": total,
 291:         "pagina": pagina,
 292:         "total_paginas": total_paginas,
 293:         "por_pagina": por_pagina,
 294:     }
 295: 
 296: 
 297: def obtener_sector(sector_id):
 298:     """Obtiene un sector vigente, incluyendo los desactivados para históricos."""
 299:     return queries.get_sector_by_id(sector_id)
 300: 
 301: 
 302: def serializar_sector(sector):
 303:     """Devuelve los datos públicos de un sector, sin usuarios ni credenciales."""
 304:     return {
 305:         "id": sector.id,
 306:         "nombre": sector.nombre,
 307:         "descripcion": sector.descripcion,
 308:         "activo": sector.activo,
 309:         "estado": "activo" if sector.activo else "inactivo",
 310:         "fecha_creacion": sector.fecha_creacion.isoformat(),
 311:         "fecha_modificacion": sector.fecha_modificacion.isoformat(),
 312:     }
```

<a id="archivo-7"></a>

### 7. Controlador HTML

Fuente: [admin/src/web/controllers/sectores.py](../admin/src/web/controllers/sectores.py). Archivo completo: lineas 1-208.

```text
   1: """Pantallas administrativas de sectores, con respuestas HTML."""
   2: 
   3: from flask import (
   4:     Blueprint,
   5:     abort,
   6:     flash,
   7:     redirect,
   8:     render_template,
   9:     request,
  10:     url_for,
  11: )
  12: 
  13: from core.sectores import queries, services
  14: from core.sectores.validators import validar_filtros_listado
  15: from web.decorators import admin_required
  16: 
  17: bp = Blueprint("sectores", __name__, url_prefix="/sectors")
  18: 
  19: 
  20: def _form_data():
  21:     """Extrae del request los campos del formulario de sector.
  22: 
  23:     Returns:
  24:         dict: nombre, descripcion, activo y jefes (lista de ids como string).
  25:     """
  26:     return {
  27:         "nombre": request.form.get("nombre", ""),
  28:         "descripcion": request.form.get("descripcion", ""),
  29:         "activo": request.form.get("activo", ""),
  30:         "jefes": request.form.getlist("jefes"),
  31:     }
  32: 
  33: 
  34: def _get_sector_or_404(sector_id):
  35:     """Obtiene el sector o corta la petición con 404 si no existe."""
  36:     sector = queries.get_sector_by_id(sector_id)
  37:     if sector is None:
  38:         abort(404)
  39:     return sector
  40: 
  41: 
  42: def _render_form(form, errores, sector=None, status=200):
  43:     """Renderiza el formulario de alta (sin `sector`) o de edición.
  44: 
  45:     Args:
  46:         form (dict): Valores a mostrar en los campos.
  47:         errores (dict): Mensajes de error por campo.
  48:         sector (Sector | None): Sector en edición.
  49:         status (int): Código HTTP de la respuesta.
  50:     """
  51:     jefes_disponibles = queries.listar_jefes_servicio() if sector else []
  52:     return (
  53:         render_template(
  54:             "sectores/form.html",
  55:             form=form,
  56:             errores=errores,
  57:             sector=sector,
  58:             jefes_disponibles=jefes_disponibles,
  59:         ),
  60:         status,
  61:     )
  62: 
  63: 
  64: @bp.get("/new")
  65: @admin_required
  66: def new():
  67:     """Muestra el formulario de alta de sector."""
  68:     return _render_form({"activo": "activo"}, {})
  69: 
  70: 
  71: @bp.post("/new")
  72: @admin_required
  73: def create():
  74:     """Procesa el alta de un sector.
  75: 
  76:     Si los datos son válidos crea el sector y redirige con un mensaje de éxito;
  77:     si no, vuelve a mostrar el formulario con los errores y lo ingresado.
  78:     """
  79:     form = _form_data()
  80:     sector, errores = services.crear_sector(
  81:         form["nombre"], form["descripcion"], form["activo"]
  82:     )
  83: 
  84:     if errores:
  85:         flash(
  86:             "No se pudo crear el sector. Revisá los datos ingresados.", "error"
  87:         )
  88:         return _render_form(form, errores, status=400)
  89: 
  90:     flash(f'El sector "{sector.nombre}" se creó correctamente.', "success")
  91:     return redirect(url_for(".new"))
  92: 
  93: 
  94: @bp.get("/<int:sector_id>/edit")
  95: @admin_required
  96: def edit(sector_id):
  97:     """Muestra el formulario de edición con los datos actuales del sector."""
  98:     sector = _get_sector_or_404(sector_id)
  99:     form = {
 100:         "nombre": sector.nombre,
 101:         "descripcion": sector.descripcion,
 102:         "activo": "activo" if sector.activo else "inactivo",
 103:         "jefes": [str(jefe.id) for jefe in sector.jefes],
 104:     }
 105:     return _render_form(form, {}, sector)
 106: 
 107: 
 108: @bp.post("/<int:sector_id>/edit")
 109: @admin_required
 110: def update(sector_id):
 111:     """Procesa la modificación de un sector.
 112: 
 113:     Si los datos son válidos guarda los cambios y redirige a la edición con un
 114:     mensaje de éxito; si no, vuelve a mostrar el formulario con los errores.
 115:     """
 116:     sector = _get_sector_or_404(sector_id)
 117:     form = _form_data()
 118:     actualizado, errores = services.modificar_sector(
 119:         sector,
 120:         form["nombre"],
 121:         form["descripcion"],
 122:         form["activo"],
 123:         form["jefes"],
 124:     )
 125: 
 126:     if errores:
 127:         flash(
 128:             "No se pudo modificar el sector. Revisá los datos ingresados.",
 129:             "error",
 130:         )
 131:         return _render_form(form, errores, sector, status=400)
 132: 
 133:     flash(
 134:         f'El sector "{actualizado.nombre}" se modificó correctamente.',
 135:         "success",
 136:     )
 137:     return redirect(url_for(".edit", sector_id=sector_id))
 138: 
 139: 
 140: @bp.get("/<int:sector_id>/delete")
 141: @admin_required
 142: def confirm_delete(sector_id):
 143:     """Muestra la confirmación para retirar un sector, indicando si se eliminará o desactivará."""
 144:     sector = _get_sector_or_404(sector_id)
 145:     accion, error = services.evaluar_retiro(sector)
 146:     return render_template(
 147:         "sectores/delete.html", sector=sector, accion=accion, error=error
 148:     )
 149: 
 150: 
 151: @bp.post("/<int:sector_id>/delete")
 152: @admin_required
 153: def delete(sector_id):
 154:     """Elimina (baja lógica) o desactiva el sector según sus asociaciones.
 155: 
 156:     Si no se puede retirar, vuelve a mostrar la confirmación con el motivo.
 157:     """
 158:     sector = _get_sector_or_404(sector_id)
 159:     nombre = sector.nombre
 160:     accion, error = services.retirar_sector(sector)
 161: 
 162:     if error:
 163:         return (
 164:             render_template(
 165:                 "sectores/delete.html", sector=sector, accion=None, error=error
 166:             ),
 167:             409,
 168:         )
 169: 
 170:     if accion == services.RETIRO_ELIMINAR:
 171:         flash(f'El sector "{nombre}" se eliminó correctamente.', "success")
 172:         return redirect(url_for("home"))
 173: 
 174:     flash(
 175:         f'El sector "{nombre}" tiene información asociada: se desactivó y se conserva su historial.',
 176:         "success",
 177:     )
 178:     return redirect(url_for(".edit", sector_id=sector_id))
 179: 
 180: 
 181: @bp.get("/list")
 182: @bp.get("")
 183: @admin_required
 184: def index():
 185:     """Muestra el listado paginado de sectores con filtros combinables y orden.
 186: 
 187:     Los filtros llegan por query string (nombre, activo, jefe_id, orden, dir,
 188:     page). Los valores inválidos se ignoran y se informan en el formulario.
 189:     """
 190:     filtros, errores = validar_filtros_listado(request.args)
 191:     resultado = services.obtener_listado_sectores(filtros)
 192: 
 193:     form = {
 194:         "nombre": filtros["nombre"],
 195:         "activo": {True: "activo", False: "inactivo"}.get(
 196:             filtros["activo"], ""
 197:         ),
 198:         "jefe_id": filtros["jefe_id"],
 199:         "orden": filtros["orden"],
 200:         "dir": filtros["direccion"],
 201:     }
 202:     return render_template(
 203:         "sectores/index.html",
 204:         form=form,
 205:         errores=errores,
 206:         jefes_disponibles=queries.listar_jefes_servicio(),
 207:         **resultado,
 208:     )
```

<a id="archivo-8"></a>

### 8. API de Sectores

Fuente: [admin/src/web/api/sectores.py](../admin/src/web/api/sectores.py). Archivo completo: lineas 1-86.

```text
   1: """Consultas JSON de sectores; la gestión HTML está en controllers.sectores."""
   2: 
   3: from flask import Blueprint, g, jsonify, request
   4: 
   5: from core.auth.services import serializar_usuario_api
   6: from core.constants import (
   7:     ROL_JEFE_SERVICIO,
   8:     ROL_SECTOR_COMEDOR,
   9:     ROL_SERVICIO_ALIMENTACION,
  10: )
  11: from core.personal import services as personal_services
  12: from core.personal.validators import (
  13:     validar_filtros_personal,
  14:     validar_id_recurso,
  15: )
  16: from core.sectores import services
  17: from core.sectores.validators import validar_filtros_api
  18: from web.api_decorators import ROLES_OPERATIVOS, roles_required
  19: 
  20: bp = Blueprint("sectores", __name__, url_prefix="/sectors")
  21: 
  22: 
  23: @bp.get("")
  24: @roles_required(ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR)
  25: def index():
  26:     """Lista sectores activos por defecto con paginación configurada."""
  27:     filtros, errores = validar_filtros_api(request.args)
  28:     if errores:
  29:         return (
  30:             jsonify({"error": "Filtros inválidos.", "errores": errores}),
  31:             400,
  32:         )
  33:     resultado = services.obtener_listado_sectores(filtros)
  34:     resultado["sectores"] = [
  35:         services.serializar_sector(s) for s in resultado["sectores"]
  36:     ]
  37:     return jsonify(resultado), 200
  38: 
  39: 
  40: @bp.get("/<int:sector_id>")
  41: @roles_required(ROL_SERVICIO_ALIMENTACION, ROL_SECTOR_COMEDOR)
  42: def show(sector_id):
  43:     """Consulta un sector incluso si está inactivo, conservando su trazabilidad."""
  44:     if not validar_id_recurso(sector_id):
  45:         return (
  46:             jsonify({"error": "El identificador de sector no es válido."}),
  47:             400,
  48:         )
  49:     sector = services.obtener_sector(sector_id)
  50:     if sector is None:
  51:         return jsonify({"error": "El sector no existe."}), 404
  52:     return jsonify(services.serializar_sector(sector)), 200
  53: 
  54: 
  55: @bp.get("/<int:sector_id>/personnel")
  56: @roles_required(*ROLES_OPERATIVOS)
  57: def personnel(sector_id):
  58:     """Consulta personal activo del sector; el Jefe solo accede al propio."""
  59:     if not validar_id_recurso(sector_id):
  60:         return (
  61:             jsonify({"error": "El identificador de sector no es válido."}),
  62:             400,
  63:         )
  64:     usuario = g.current_user
  65:     if (
  66:         usuario.rol.nombre == ROL_JEFE_SERVICIO
  67:         and serializar_usuario_api(usuario)["sector_id"] != sector_id
  68:     ):
  69:         return (
  70:             jsonify({"error": "Solo podés consultar tu propio sector."}),
  71:             403,
  72:         )
  73:     if services.obtener_sector(sector_id) is None:
  74:         return jsonify({"error": "El sector no existe."}), 404
  75:     filtros, errores = validar_filtros_personal(request.args)
  76:     if errores:
  77:         return (
  78:             jsonify({"error": "Filtros inválidos.", "errores": errores}),
  79:             400,
  80:         )
  81:     filtros.update(sector_id=sector_id, activo=True)
  82:     pagina = filtros.pop("pagina")
  83:     resultado = personal_services.obtener_personal_sector(
  84:         filtros, pagina=pagina
  85:     )
  86:     return jsonify(resultado), 200
```

<a id="archivo-9"></a>

### 9. Formulario

Fuente: [admin/src/web/templates/sectores/form.html](../admin/src/web/templates/sectores/form.html). Archivo completo: lineas 1-90.

```text
   1: {#-
   2:     Formulario de sector compartido por el alta y la edición.
   3:     Si `sector` está definido es una edición y se muestran los responsables.
   4: -#}
   5: {% extends "layout.html" %}
   6: {% set active_page = "sectors" %}
   7: {% set titulo = "Editar sector" if sector else "Nuevo sector o servicio" %}
   8: {% block title %}{{ titulo }} | Ludovica{% endblock %}
   9: 
  10: {% macro field_error(name) -%}
  11:     {% if errores[name] %}<p class="form__error" id="{{ name }}-error">{{ errores[name] }}</p>{% endif %}
  12: {%- endmacro %}
  13: 
  14: {% block content %}
  15:     <h1>{{ titulo }}</h1>
  16:     <section class="card">
  17:         <form class="form" method="post"
  18:               action="{{ url_for('.update', sector_id=sector.id) if sector else url_for('.create') }}">
  19:             {{ field_error("general") }}
  20: 
  21:             <div class="form__field">
  22:                 <label for="nombre">Nombre <span aria-hidden="true">*</span></label>
  23:                 <input id="nombre" name="nombre" type="text" required maxlength="50"
  24:                        value="{{ form.nombre or '' }}"
  25:                        {% if errores.nombre %}aria-invalid="true" aria-describedby="nombre-error"{% endif %}>
  26:                 {{ field_error("nombre") }}
  27:             </div>
  28: 
  29:             <div class="form__field">
  30:                 <label for="descripcion">Descripción <span aria-hidden="true">*</span></label>
  31:                 <textarea id="descripcion" name="descripcion" rows="3" required maxlength="255"
  32:                           {% if errores.descripcion %}aria-invalid="true" aria-describedby="descripcion-error"{% endif %}>{{ form.descripcion or '' }}</textarea>
  33:                 {{ field_error("descripcion") }}
  34:             </div>
  35: 
  36:             <fieldset class="form__field" {% if errores.activo %}aria-describedby="activo-error"{% endif %}>
  37:                 <legend>Estado <span aria-hidden="true">*</span></legend>
  38:                 <label class="form__option">
  39:                     <input type="radio" name="activo" value="activo" required
  40:                            {% if errores.activo %}aria-invalid="true"{% endif %}
  41:                            {% if form.activo == "activo" %}checked{% endif %}> Activo
  42:                 </label>
  43:                 <label class="form__option">
  44:                     <input type="radio" name="activo" value="inactivo"
  45:                            {% if errores.activo %}aria-invalid="true"{% endif %}
  46:                            {% if form.activo == "inactivo" %}checked{% endif %}> Inactivo
  47:                 </label>
  48:                 {{ field_error("activo") }}
  49:             </fieldset>
  50: 
  51:             {% if sector %}
  52:             <fieldset class="form__field" {% if errores.jefes %}aria-describedby="jefes-error"{% endif %}>
  53:                 <legend>Jefes de Servicio responsables</legend>
  54:                 {% if not sector.activo %}
  55:                 <p class="form__hint">El sector está inactivo: no se pueden asignar nuevos Jefes de Servicio. Activalo y guardá los cambios para poder hacerlo.</p>
  56:                 {% endif %}
  57:                 {% if jefes_disponibles %}
  58:                 {% set ids_asociados = sector.jefes | map(attribute="id") | list %}
  59:                 <div class="form__checklist">
  60:                     {% for jefe, sector_actual in jefes_disponibles %}
  61:                     {% set en_otro_sector = sector_actual and sector_actual.id != sector.id %}
  62:                     {% set marcado = jefe.id | string in form.jefes %}
  63:                     {#- Los checkbox deshabilitados no se envían: nunca deshabilitar uno marcado o ya asociado. -#}
  64:                     {% set deshabilitado = not marcado and (en_otro_sector or (not sector.activo and jefe.id not in ids_asociados)) %}
  65:                     <label class="form__option">
  66:                         <input type="checkbox" name="jefes" value="{{ jefe.id }}"
  67:                                {% if errores.jefes %}aria-invalid="true"{% endif %}
  68:                                {% if marcado %}checked{% endif %}
  69:                                {% if deshabilitado %}disabled{% endif %}>
  70:                         {{ jefe.apellido }}, {{ jefe.nombre }}
  71:                         {% if en_otro_sector %}<span class="form__hint">(responsable de {{ sector_actual.nombre }})</span>{% endif %}
  72:                     </label>
  73:                     {% endfor %}
  74:                 </div>
  75:                 {% else %}
  76:                 <p class="form__hint">No hay usuarios con rol Jefe de Servicio.</p>
  77:                 {% endif %}
  78:                 {{ field_error("jefes") }}
  79:             </fieldset>
  80:             {% endif %}
  81: 
  82:             <div class="form__actions">
  83:                 {% if sector %}
  84:                 <a class="btn btn--danger" href="{{ url_for('.confirm_delete', sector_id=sector.id) }}">Eliminar o desactivar</a>
  85:                 {% endif %}
  86:                 <button class="btn" type="submit">{{ "Guardar cambios" if sector else "Crear sector" }}</button>
  87:             </div>
  88:         </form>
  89:     </section>
  90: {% endblock %}
```

<a id="archivo-10"></a>

### 10. Listado

Fuente: [admin/src/web/templates/sectores/index.html](../admin/src/web/templates/sectores/index.html). Archivo completo: lineas 1-164.

```text
   1: {#-
   2:     Listado paginado de sectores con filtros combinables (nombre, estado y
   3:     Jefe de Servicio) y orden por nombre o fecha de creación.
   4: -#}
   5: {% extends "layout.html" %}
   6: {% set active_page = "sectors" %}
   7: {% block title %}Sectores y servicios | Ludovica{% endblock %}
   8: 
   9: {% macro field_error(name) -%}
  10:     {% if errores[name] %}<p class="form__error" id="{{ name }}-error">{{ errores[name] }}</p>{% endif %}
  11: {%- endmacro %}
  12: 
  13: {% macro page_url(numero) -%}
  14:     {{ url_for('.index',
  15:                nombre=form.nombre or None,
  16:                activo=form.activo or None,
  17:                jefe_id=form.jefe_id,
  18:                orden=form.orden,
  19:                dir=form.dir,
  20:                page=numero) }}
  21: {%- endmacro %}
  22: 
  23: {% block content %}
  24:     <div class="page-header">
  25:         <h1>Sectores y servicios</h1>
  26:         <a class="btn" href="{{ url_for('.new') }}">Nuevo sector</a>
  27:     </div>
  28: 
  29:     <section class="card listado__filtros" aria-labelledby="filtros-titulo">
  30:         <h2 id="filtros-titulo">Buscar sectores</h2>
  31:         <form class="filtros" method="get" action="{{ url_for('.index') }}">
  32:             <div class="form__field">
  33:                 <label for="nombre">Nombre</label>
  34:                 <input id="nombre" name="nombre" type="text" maxlength="50"
  35:                        value="{{ form.nombre }}"
  36:                        {% if errores.nombre %}aria-invalid="true" aria-describedby="nombre-error"{% endif %}>
  37:                 {{ field_error("nombre") }}
  38:             </div>
  39: 
  40:             <div class="form__field">
  41:                 <label for="activo">Estado</label>
  42:                 <select id="activo" name="activo"
  43:                         {% if errores.activo %}aria-invalid="true" aria-describedby="activo-error"{% endif %}>
  44:                     <option value="" {% if not form.activo %}selected{% endif %}>Todos</option>
  45:                     <option value="activo" {% if form.activo == "activo" %}selected{% endif %}>Activo</option>
  46:                     <option value="inactivo" {% if form.activo == "inactivo" %}selected{% endif %}>Inactivo</option>
  47:                 </select>
  48:                 {{ field_error("activo") }}
  49:             </div>
  50: 
  51:             <div class="form__field">
  52:                 <label for="jefe_id">Jefe de Servicio</label>
  53:                 <select id="jefe_id" name="jefe_id"
  54:                         {% if errores.jefe_id %}aria-invalid="true" aria-describedby="jefe_id-error"{% endif %}>
  55:                     <option value="" {% if not form.jefe_id %}selected{% endif %}>Todos</option>
  56:                     {% for jefe, _sector in jefes_disponibles %}
  57:                     <option value="{{ jefe.id }}" {% if form.jefe_id == jefe.id %}selected{% endif %}>
  58:                         {{ jefe.apellido }}, {{ jefe.nombre }} ({{ jefe.email }})
  59:                     </option>
  60:                     {% endfor %}
  61:                 </select>
  62:                 {{ field_error("jefe_id") }}
  63:             </div>
  64: 
  65:             <div class="form__field">
  66:                 <label for="orden">Ordenar por</label>
  67:                 <select id="orden" name="orden"
  68:                         {% if errores.orden %}aria-invalid="true" aria-describedby="orden-error"{% endif %}>
  69:                     <option value="nombre" {% if form.orden == "nombre" %}selected{% endif %}>Nombre</option>
  70:                     <option value="fecha_creacion" {% if form.orden == "fecha_creacion" %}selected{% endif %}>Fecha de creación</option>
  71:                 </select>
  72:                 {{ field_error("orden") }}
  73:             </div>
  74: 
  75:             <div class="form__field">
  76:                 <label for="dir">Sentido</label>
  77:                 <select id="dir" name="dir"
  78:                         {% if errores.dir %}aria-invalid="true" aria-describedby="dir-error"{% endif %}>
  79:                     <option value="asc" {% if form.dir == "asc" %}selected{% endif %}>Ascendente</option>
  80:                     <option value="desc" {% if form.dir == "desc" %}selected{% endif %}>Descendente</option>
  81:                 </select>
  82:                 {{ field_error("dir") }}
  83:             </div>
  84: 
  85:             {{ field_error("page") }}
  86: 
  87:             <div class="filtros__acciones">
  88:                 <a class="btn btn--secondary" href="{{ url_for('.index') }}">Limpiar</a>
  89:                 <button class="btn" type="submit">Buscar</button>
  90:             </div>
  91:         </form>
  92:     </section>
  93: 
  94:     <section class="card" aria-labelledby="resultados-titulo">
  95:         <h2 id="resultados-titulo">
  96:             {{ total }} sector{{ "" if total == 1 else "es" }} encontrado{{ "" if total == 1 else "s" }}
  97:         </h2>
  98: 
  99:         {% if sectores %}
 100:         <div class="tabla-contenedor" tabindex="0" role="region" aria-label="Tabla de sectores">
 101:             <table class="tabla">
 102:                 <thead>
 103:                     <tr>
 104:                         <th scope="col">Nombre</th>
 105:                         <th scope="col">Estado</th>
 106:                         <th scope="col">Jefes de Servicio</th>
 107:                         <th scope="col">Fecha de creación</th>
 108:                         <th scope="col"><span class="visually-hidden">Acciones</span></th>
 109:                     </tr>
 110:                 </thead>
 111:                 <tbody>
 112:                     {% for sector in sectores %}
 113:                     {% set jefes = sector.jefes | selectattr("fecha_eliminacion", "none") | list %}
 114:                     <tr>
 115:                         <td>
 116:                             <strong>{{ sector.nombre }}</strong>
 117:                             <p class="form__hint">{{ sector.descripcion }}</p>
 118:                         </td>
 119:                         <td>
 120:                             {% if sector.activo %}
 121:                             <span class="badge badge--activo">Activo</span>
 122:                             {% else %}
 123:                             <span class="badge badge--inactivo">Inactivo</span>
 124:                             {% endif %}
 125:                         </td>
 126:                         <td>
 127:                             {% if jefes %}
 128:                             <ul class="tabla__lista">
 129:                                 {% for jefe in jefes %}
 130:                                 <li>{{ jefe.apellido }}, {{ jefe.nombre }} <span class="form__hint">({{ jefe.email }})</span></li>
 131:                                 {% endfor %}
 132:                             </ul>
 133:                             {% else %}
 134:                             <span class="form__hint">Sin jefes asignados</span>
 135:                             {% endif %}
 136:                         </td>
 137:                         <td>{{ sector.fecha_creacion.strftime("%d/%m/%Y") }}</td>
 138:                         <td class="tabla__acciones">
 139:                             <a class="btn btn--secondary btn--sm"
 140:                                href="{{ url_for('.edit', sector_id=sector.id) }}">Editar<span class="visually-hidden"> {{ sector.nombre }}</span></a>
 141:                         </td>
 142:                     </tr>
 143:                     {% endfor %}
 144:                 </tbody>
 145:             </table>
 146:         </div>
 147: 
 148:         {% if total_paginas > 1 %}
 149:         <nav class="paginacion" aria-label="Paginación de sectores">
 150:             {% if pagina > 1 %}
 151:             <a class="btn btn--secondary" href="{{ page_url(pagina - 1) }}">Anterior</a>
 152:             {% endif %}
 153:             <span class="paginacion__estado">Página {{ pagina }} de {{ total_paginas }}</span>
 154:             {% if pagina < total_paginas %}
 155:             <a class="btn btn--secondary" href="{{ page_url(pagina + 1) }}">Siguiente</a>
 156:             {% endif %}
 157:         </nav>
 158:         {% endif %}
 159: 
 160:         {% else %}
 161:         <p class="form__hint">No se encontraron sectores con los criterios seleccionados.</p>
 162:         {% endif %}
 163:     </section>
 164: {% endblock %}
```

<a id="archivo-11"></a>

### 11. Confirmacion de retiro

Fuente: [admin/src/web/templates/sectores/delete.html](../admin/src/web/templates/sectores/delete.html). Archivo completo: lineas 1-38.

```text
   1: {#-
   2:     Confirmación para retirar de uso un sector.
   3:     `accion` es "eliminar" o "desactivar"; si es None, `error` explica por qué no se puede.
   4: -#}
   5: {% extends "layout.html" %}
   6: {% set active_page = "sectors" %}
   7: {% block title %}Retirar sector | Ludovica{% endblock %}
   8: 
   9: {% block content %}
  10:     <h1>Retirar sector "{{ sector.nombre }}"</h1>
  11:     <section class="card">
  12:         {% if error %}
  13:         <div class="alert alert--error" role="alert">
  14:             <div class="alert__body">
  15:                 <p class="alert__title">No se puede retirar el sector</p>
  16:                 <p class="alert__message">{{ error }}</p>
  17:             </div>
  18:         </div>
  19:         <div class="form__actions">
  20:             <a class="btn" href="{{ url_for('.edit', sector_id=sector.id) }}">Volver al sector</a>
  21:         </div>
  22:         {% else %}
  23:         <form class="form" method="post" action="{{ url_for('.delete', sector_id=sector.id) }}">
  24:             {% if accion == "eliminar" %}
  25:             <p>El sector no tiene usuarios ni pedidos asociados. Se va a <strong>eliminar</strong> y dejará de aparecer en el sistema.</p>
  26:             {% else %}
  27:             <p>El sector tiene información asociada, así que no puede eliminarse. Se va a <strong>desactivar</strong>: no podrá usarse para nuevas asignaciones ni pedidos, y se conserva todo su historial.</p>
  28:             {% endif %}
  29:             <div class="form__actions">
  30:                 <a class="btn btn--secondary" href="{{ url_for('.edit', sector_id=sector.id) }}">Cancelar</a>
  31:                 <button class="btn btn--danger" type="submit">
  32:                     {{ "Eliminar sector" if accion == "eliminar" else "Desactivar sector" }}
  33:                 </button>
  34:             </div>
  35:         </form>
  36:         {% endif %}
  37:     </section>
  38: {% endblock %}
```

<a id="archivo-12"></a>

### 12. Decoradores HTML

Fuente: [admin/src/web/decorators.py](../admin/src/web/decorators.py). Archivo completo: lineas 1-47.

```text
   1: """Decoradores de acceso para las vistas HTML de la administración."""
   2: 
   3: from functools import wraps
   4: 
   5: from flask import abort, redirect, session, url_for
   6: 
   7: from core.constants import ROL_ADMINISTRADOR
   8: 
   9: 
  10: def admin_required(view):
  11:     """Restringe una vista a usuarios autenticados con rol Administrador.
  12: 
  13:     Lee el usuario guardado en `session["user"]` (lo carga el login).
  14:     Responde 401 si no hay sesión y 403 si el rol no es Administrador.
  15: 
  16:     Args:
  17:         view (Callable): Función de vista a proteger.
  18: 
  19:     Returns:
  20:         Callable: La vista envuelta con la verificación.
  21:     """
  22: 
  23:     @wraps(view)
  24:     def wrapper(*args, **kwargs):
  25:         """Responde 401 sin sesión y 403 si el usuario no es Administrador."""
  26:         user = session.get("user")
  27:         if not user:
  28:             abort(401)
  29:         if user.get("rol") != ROL_ADMINISTRADOR:
  30:             abort(403)
  31:         return view(*args, **kwargs)
  32: 
  33:     return wrapper
  34: 
  35: 
  36: def login_required(view):
  37:     """Exige una sesión HTML; los endpoints JSON usan api_decorators."""
  38: 
  39:     @wraps(view)
  40:     def wrapper(*args, **kwargs):
  41:         """Redirige al login si no hay una sesión iniciada."""
  42:         user = session.get("user")
  43:         if not user:
  44:             return redirect(url_for("auth.login"))
  45:         return view(*args, **kwargs)
  46: 
  47:     return wrapper
```

<a id="archivo-13"></a>

### 13. Decoradores API

Fuente: [admin/src/web/api_decorators.py](../admin/src/web/api_decorators.py). Archivo completo: lineas 1-83.

```text
   1: """Autenticación Bearer y permisos de la API operativa, sin sesiones HTML."""
   2: 
   3: from functools import wraps
   4: 
   5: from flask import current_app, g, jsonify, request
   6: 
   7: from core.auth.services import verificar_token_api
   8: from core.constants import (
   9:     ROL_JEFE_SERVICIO,
  10:     ROL_SECTOR_COMEDOR,
  11:     ROL_SERVICIO_ALIMENTACION,
  12: )
  13: 
  14: ROLES_OPERATIVOS = (
  15:     ROL_JEFE_SERVICIO,
  16:     ROL_SERVICIO_ALIMENTACION,
  17:     ROL_SECTOR_COMEDOR,
  18: )
  19: 
  20: 
  21: def autenticar_peticion_api():
  22:     """Valida el token una vez por petición y carga el usuario vigente en g."""
  23:     if getattr(g, "current_user", None) is not None:
  24:         return None
  25:     partes = request.headers.get("Authorization", "").split()
  26:     if len(partes) != 2 or partes[0].lower() != "bearer":
  27:         return (
  28:             jsonify(
  29:                 {
  30:                     "error": "No autenticado.",
  31:                     "description": "Se requiere un token Bearer.",
  32:                 }
  33:             ),
  34:             401,
  35:         )
  36:     usuario = verificar_token_api(partes[1], current_app.config["SECRET_KEY"])
  37:     if usuario is None:
  38:         return jsonify({"error": "Token inválido o expirado."}), 401
  39:     if usuario.rol.nombre not in ROLES_OPERATIVOS:
  40:         return (
  41:             jsonify({"error": "El rol no tiene acceso a la API operativa."}),
  42:             403,
  43:         )
  44:     g.current_user = usuario
  45:     g.api_token = partes[1]
  46:     return None
  47: 
  48: 
  49: def token_required(view):
  50:     """Exige Bearer; una cookie de sesión nunca sustituye al token."""
  51: 
  52:     @wraps(view)
  53:     def wrapped(*args, **kwargs):
  54:         """Ejecuta la vista solo si la petición trae un token Bearer válido."""
  55:         error = autenticar_peticion_api()
  56:         if error is not None:
  57:             return error
  58:         return view(*args, **kwargs)
  59: 
  60:     return wrapped
  61: 
  62: 
  63: def roles_required(*roles):
  64:     """Verifica autenticación y rol vigente antes de ejecutar el endpoint."""
  65: 
  66:     def decorate(view):
  67:         """Envuelve la vista con la verificación de token y de rol."""
  68:         @wraps(view)
  69:         @token_required
  70:         def wrapped(*args, **kwargs):
  71:             """Responde 403 si el rol del usuario autenticado no está
  72:             permitido.
  73:             """
  74:             if g.current_user.rol.nombre not in roles:
  75:                 return (
  76:                     jsonify({"error": "No autorizado para esta operación."}),
  77:                     403,
  78:                 )
  79:             return view(*args, **kwargs)
  80: 
  81:         return wrapped
  82: 
  83:     return decorate
```

<a id="archivo-14"></a>

### 14. Hook global

Fuente: [admin/src/web/hooks.py](../admin/src/web/hooks.py). Archivo completo: lineas 1-47.

```text
   1: """Hooks globales de ciclo de vida de la aplicación web."""
   2: 
   3: from flask import abort, g, redirect, request, session, url_for
   4: 
   5: from core.constants import ROL_ADMINISTRADOR
   6: from web.api_decorators import autenticar_peticion_api
   7: 
   8: 
   9: def register_hooks(app):
  10:     """Registra hooks."""
  11: 
  12:     @app.before_request
  13:     def check_web_authentication():
  14:         """Protege toda la API con Bearer y todo el panel con sesión de admin."""
  15:         # La identidad pertenece a esta petición, incluso con app_context externo.
  16:         g.pop("current_user", None)
  17:         g.pop("api_token", None)
  18:         es_api = request.path == "/api" or request.path.startswith("/api/")
  19:         if es_api:
  20:             # El preflight CORS negocia el acceso y no ejecuta una operación.
  21:             if (
  22:                 request.method == "OPTIONS"
  23:                 and request.headers.get("Origin")
  24:                 and request.headers.get("Access-Control-Request-Method")
  25:             ):
  26:                 return None
  27:             if (
  28:                 request.endpoint == "api.api_auth.login"
  29:                 and request.method == "POST"
  30:             ):
  31:                 return None
  32:             return autenticar_peticion_api()
  33:         # 1. Ignorar archivos estáticos
  34:         if request.endpoint == "static" or request.path.startswith("/static"):
  35:             return None
  36: 
  37:         # 2. Ignorar endpoints de autenticación pública (login)
  38:         if request.path.startswith("/auth/login"):
  39:             return None
  40: 
  41:         # 4. En el panel de administración web: si no hay sesión, al login
  42:         if not session.get("user"):
  43:             return redirect(url_for("auth.login"))
  44:         if session["user"].get("rol") != ROL_ADMINISTRADOR:
  45:             abort(403)
  46: 
  47:         return None
```

<a id="archivo-15"></a>

### 15. Registro de controladores

Fuente: [admin/src/web/controllers/__init__.py](../admin/src/web/controllers/__init__.py). Archivo completo: lineas 1-18.

```text
   1: """Registro centralizado de Blueprints de la aplicacion."""
   2: 
   3: from web.controllers.auth import bp as auth_web_bp
   4: from web.controllers.configuracion import bp as configuracion_bp
   5: from web.controllers.personal_admin import bp as personal_admin_bp
   6: from web.controllers.users import bp as users_web_bp
   7: from web.controllers.sectores import bp as sectores_web_bp
   8: from web.controllers.tipos_menu import bp as tipos_menu_web_bp
   9: 
  10: 
  11: def register_blueprints(app):
  12:     """Registra los blueprints HTML de la aplicacion."""
  13:     app.register_blueprint(auth_web_bp)
  14:     app.register_blueprint(users_web_bp)
  15:     app.register_blueprint(personal_admin_bp)
  16:     app.register_blueprint(configuracion_bp)
  17:     app.register_blueprint(sectores_web_bp)
  18:     app.register_blueprint(tipos_menu_web_bp)
```

<a id="archivo-16"></a>

### 16. Registro API

Fuente: [admin/src/web/api/__init__.py](../admin/src/web/api/__init__.py). Archivo completo: lineas 1-34.

```text
   1: """Registro de Blueprints de la API JSON."""
   2: 
   3: from flask import Blueprint
   4: from web.api.auth import bp as auth_api_bp
   5: from web.api.configuracion import bp as configuracion_api_bp
   6: from web.api.sectores import bp as sectores_api_bp
   7: from web.api.personal import personal_bp as personal_api_bp
   8: from web.api.catalogos import bp as catalogos_api_bp
   9: from web.api.pedidos import pedidos_bp
  10: from web.api.authorizations import authorization_bp
  11: from web.api.cupos import bp as cupos_api_bp
  12: from web.api.resumenes import resumenes_bp
  13: from web.api.comidas_autorizadas import bp as comidas_autorizadas_api_bp
  14: from web.api.entregas import bp as entregas_api_bp
  15: 
  16: # Blueprint padre de la API JSON (lo consume Vue.js en Etapa 2).
  17: # El url_prefix "/api" se hereda por todos los blueprints hijos.
  18: api_bp = Blueprint("api", __name__, url_prefix="/api")
  19: api_bp.register_blueprint(auth_api_bp)
  20: api_bp.register_blueprint(configuracion_api_bp)
  21: api_bp.register_blueprint(sectores_api_bp)
  22: api_bp.register_blueprint(personal_api_bp)
  23: api_bp.register_blueprint(catalogos_api_bp)
  24: api_bp.register_blueprint(pedidos_bp)
  25: api_bp.register_blueprint(authorization_bp)
  26: api_bp.register_blueprint(cupos_api_bp)
  27: api_bp.register_blueprint(resumenes_bp)
  28: api_bp.register_blueprint(comidas_autorizadas_api_bp)
  29: api_bp.register_blueprint(entregas_api_bp)
  30: 
  31: 
  32: def register_api_blueprints(app):
  33:     """Registra el blueprint de la API en la aplicación."""
  34:     app.register_blueprint(api_bp)
```

<a id="archivo-17"></a>

### 17. Registro de modelos

Fuente: [admin/src/core/models/__init__.py](../admin/src/core/models/__init__.py). Archivo completo: lineas 1-25.

```text
   1: """Registro de todos los modelos.
   2: 
   3: Importarlos acá asegura que `reset-db` y `create_all` creen todas las tablas.
   4: """
   5: 
   6: from core.models.autorizacion import Autorizacion
   7: from core.models.entrega import Entrega
   8: from core.models.estado import Estado
   9: from core.models.jefe_sector import jefes_sector
  10: from core.models.operacion import Operacion
  11: from core.models.pedido import Pedido
  12: from core.models.programacion_pedido import ProgramacionPedido
  13: from core.models.permiso import Permiso
  14: from core.models.personal import Personal
  15: from core.models.rol import Rol
  16: from core.models.sector import Sector
  17: from core.models.solicitud import Solicitud
  18: from core.models.tipo_comida import TipoComida
  19: from core.models.tipo_menu import TipoMenu
  20: from core.models.tipo_operacion import TipoOperacion
  21: from core.models.tipo_personal import TipoPersonal
  22: from core.models.user import User
  23: from core.models.configuracion import Configuracion
  24: from core.models.token_revocado import TokenRevocado
  25: from core.models.cupo import Cupo
```

<a id="archivo-18"></a>

### 18. Constantes

Fuente: [admin/src/core/constants.py](../admin/src/core/constants.py). Archivo completo: lineas 1-24.

```text
   1: """Constantes globales del dominio."""
   2: 
   3: # Nombres de los roles tal como se guardan en la tabla `roles`.
   4: ROL_ADMINISTRADOR = "Administrador"
   5: ROL_JEFE_SERVICIO = "Jefe de Servicio"
   6: ROL_SERVICIO_ALIMENTACION = "Servicio de Alimentación"
   7: ROL_SECTOR_COMEDOR = "Sector Comedor"
   8: 
   9: ROLES_VALIDOS = {
  10:     ROL_ADMINISTRADOR,
  11:     ROL_JEFE_SERVICIO,
  12:     ROL_SERVICIO_ALIMENTACION,
  13:     ROL_SECTOR_COMEDOR,
  14: }
  15: 
  16: # Paginacion: valor por defecto si todavia no existe la fila de configuracion.
  17: PAGE_SIZE_DEFAULT = 10
  18: 
  19: # Modo mantenimiento: valores por defecto si todavia no existe la fila de configuracion.
  20: MAINTENANCE_MODE_DEFAULT = False
  21: MAINTENANCE_MESSAGE_DEFAULT = ""
  22: 
  23: # Nombre del tipo de personal Residente tal como se guarda en la tabla `tipos_personal`.
  24: TIPO_PERSONAL_RESIDENTE = "Residente"
```

<a id="archivo-19"></a>

### 19. Modelo Personal

Fuente: [admin/src/core/models/personal.py](../admin/src/core/models/personal.py). Archivo completo: lineas 1-43.

```text
   1: """Modelo del personal del hospital."""
   2: 
   3: from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
   4: from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, text
   5: from sqlalchemy.orm import Mapped, mapped_column, relationship
   6: 
   7: 
   8: class Personal(BaseModel, TimestampMixin, SoftDeleteMixin):
   9:     """Persona que puede recibir comidas.
  10: 
  11:     Tiene DNI único entre los registros no eliminados, tipo de personal, menú
  12:     predeterminado y, si es Personal Fijo, un único sector (los Residentes no
  13:     tienen sector).
  14:     """
  15:     __tablename__ = 'personal'
  16: 
  17:     id: Mapped[int]= mapped_column(primary_key=True)
  18:     dni: Mapped[int] = mapped_column(Integer, nullable=False)
  19:     nombre: Mapped[str]= mapped_column(String(50), nullable=False)
  20:     apellido: Mapped[str]= mapped_column(String(50), nullable=False)
  21:     # True = Activo, False = Inactivo
  22:     estado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
  23: 
  24:     tipo_personal_id:Mapped[int]= mapped_column(ForeignKey('tipos_personal.id'), nullable=False)
  25:     tipo_personal:Mapped["TipoPersonal"]=  relationship()
  26: 
  27:     tipo_menu_id:Mapped[int]= mapped_column(ForeignKey('tipos_menu.id'), nullable=False)
  28:     tipo_menu:Mapped["TipoMenu"]= relationship()
  29: 
  30:     # El Personal Fijo tiene un único sector; el Residente no tiene sector.
  31:     sector_id:Mapped[int | None]= mapped_column(ForeignKey('sectores.id'), nullable=True)
  32:     sector:Mapped["Sector | None"]= relationship()
  33: 
  34:     # exige unicidad del DNI para los registros que NO están borrados:
  35:     __table_args__ = (
  36:         Index(
  37:             'uq_personal_dni_activo',
  38:             'dni',
  39:             unique=True,
  40:             postgresql_where=text("fecha_eliminacion is NULL"),
  41:             sqlite_where=text("fecha_eliminacion is NULL")
  42:         ),
  43:     )
```

<a id="archivo-20"></a>

### 20. Modelo Pedido

Fuente: [admin/src/core/models/pedido.py](../admin/src/core/models/pedido.py). Archivo completo: lineas 1-36.

```text
   1: """Modelo de pedidos de comidas."""
   2: 
   3: from core.database import BaseModel, SoftDeleteMixin, TimestampMixin
   4: from sqlalchemy import ForeignKey, Integer, DateTime
   5: from sqlalchemy.orm import Mapped, mapped_column, relationship
   6: 
   7: class Pedido(BaseModel, SoftDeleteMixin, TimestampMixin):
   8:     """Pedido de un sector para una fecha y un tipo de comida.
   9: 
  10:     Está formado por solicitudes nominadas (una por persona) y puede pertenecer
  11:     a una programación periódica. Se elimina de forma lógica.
  12:     """
  13:     __tablename__ = 'pedidos'
  14: 
  15:     id: Mapped[int] = mapped_column(primary_key=True)
  16: 
  17:     fecha_pedido: Mapped[DateTime] = mapped_column(DateTime)
  18: 
  19:     programacion_id: Mapped[int | None] = mapped_column(
  20:         ForeignKey("programaciones_pedidos.id"), nullable=True
  21:     )
  22:     programacion: Mapped["ProgramacionPedido | None"] = relationship(
  23:         back_populates="pedidos"
  24:     )
  25: 
  26:     sector_id: Mapped[int] = mapped_column(Integer, ForeignKey('sectores.id'), nullable=False)
  27:     Sector: Mapped["Sector"] = relationship()
  28: 
  29:     usuario_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
  30:     Usuario: Mapped["User"] = relationship()
  31: 
  32:     tipo_comida_id: Mapped[int] = mapped_column(Integer, ForeignKey('tipos_comida.id'), nullable=False)
  33:     tipo_comida: Mapped["TipoComida"] = relationship()
  34: 
  35:     estado_id: Mapped[int] = mapped_column(Integer, ForeignKey('estados.id'), nullable=False)
  36:     Estado: Mapped["Estado"] = relationship()
```

<a id="archivo-21"></a>

### 21. Modelo Cupo

Fuente: [admin/src/core/models/cupo.py](../admin/src/core/models/cupo.py). Archivo completo: lineas 1-30.

```text
   1: """Modelo de cupos por sector y tipo de comida."""
   2: 
   3: from core.database import BaseModel
   4: from sqlalchemy import ForeignKey, Integer, UniqueConstraint
   5: from sqlalchemy.orm import Mapped, mapped_column, relationship
   6: 
   7: class Cupo(BaseModel):
   8:     """Cantidad máxima de comensales de un sector para un tipo de comida.
   9: 
  10:     Las solicitudes que entran dentro del cupo son Regulares y las que lo
  11:     exceden, Excepción. No puede haber dos cupos para el mismo par
  12:     sector/comida.
  13:     """
  14:     __tablename__ = 'cupos'
  15: 
  16:     __table_args__ = (
  17:         UniqueConstraint(
  18:             'sector_id', 'tipo_comida_id', name='uq_cupo_sector_comida'
  19:         ),
  20:     )
  21: 
  22:     id: Mapped[int] = mapped_column(Integer, primary_key=True)
  23: 
  24:     cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
  25: 
  26:     sector_id: Mapped[int] = mapped_column(Integer, ForeignKey('sectores.id'), nullable=False)
  27:     Sector: Mapped["Sector"] = relationship()
  28: 
  29:     tipo_comida_id: Mapped[int] = mapped_column(Integer, ForeignKey('tipos_comida.id'), nullable=False)
  30:     tipo_comida: Mapped["TipoComida"] = relationship()
```

<a id="archivo-22"></a>

### 22. Modelo ProgramacionPedido

Fuente: [admin/src/core/models/programacion_pedido.py](../admin/src/core/models/programacion_pedido.py). Archivo completo: lineas 1-38.

```text
   1: """Modelo de programaciones periódicas de pedidos."""
   2: 
   3: from datetime import date
   4: 
   5: from core.database import BaseModel, CreationTimestampMixin
   6: from sqlalchemy import CheckConstraint, Date, ForeignKey, String
   7: from sqlalchemy.orm import Mapped, mapped_column, relationship
   8: 
   9: 
  10: class ProgramacionPedido(BaseModel, CreationTimestampMixin):
  11:     """Representa una programación que agrupa pedidos por fecha y comida."""
  12: 
  13:     __tablename__ = "programaciones_pedidos"
  14:     __table_args__ = (
  15:         CheckConstraint(
  16:             "periodicidad IN ('diaria', 'semanal', 'mensual')",
  17:             name="ck_programaciones_pedidos_periodicidad",
  18:         ),
  19:         CheckConstraint(
  20:             "fecha_inicio <= fecha_fin",
  21:             name="ck_programaciones_pedidos_rango_fechas",
  22:         ),
  23:     )
  24: 
  25:     id: Mapped[int] = mapped_column(primary_key=True)
  26:     periodicidad: Mapped[str] = mapped_column(String(10), nullable=False)
  27:     fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
  28:     fecha_fin: Mapped[date] = mapped_column(Date, nullable=False)
  29: 
  30:     sector_id: Mapped[int] = mapped_column(
  31:         ForeignKey("sectores.id"), nullable=False
  32:     )
  33:     sector: Mapped["Sector"] = relationship()
  34: 
  35:     usuario_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
  36:     usuario: Mapped["User"] = relationship()
  37: 
  38:     pedidos: Mapped[list["Pedido"]] = relationship(back_populates="programacion")
```

## Bloques complementarios de integracion

Las funciones siguientes se incluyen completas con sus lineas originales; no se incluyen otras operaciones de esos modulos que no forman parte de esta explicacion de Sectores.

### `find_sector_id_by_user_id` en `admin/src/core/users/queries.py`

Funcion completa: lineas 53-56.

```text
  53: def find_sector_id_by_user_id(user_id: int) -> int | None:
  54:     """Obtiene el sector asociado a un usuario Jefe de Servicio."""
  55:     stmt = select(jefes_sector.c.sector_id).where(jefes_sector.c.usuario_id == user_id)
  56:     return db.session.scalar(stmt)
```

### `listar_sectores_activos` en `admin/src/core/users/queries.py`

Funcion completa: lineas 165-172.

```text
 165: def listar_sectores_activos() -> list[Sector]:
 166:     """Retorna los sectores activos y no eliminados, ordenados por nombre."""
 167:     stmt = (
 168:         select(Sector)
 169:         .where(Sector.activo.is_(True), Sector.fecha_eliminacion.is_(None))
 170:         .order_by(Sector.nombre)
 171:     )
 172:     return list(db.session.scalars(stmt))
```

### `crear_usuario` en `admin/src/core/users/services.py`

Funcion completa: lineas 108-175.

```text
 108: def crear_usuario(datos: dict) -> tuple[User | None, dict]:
 109:     """Crea un nuevo usuario validando campos, unicidad de correo y DNI, y rol.
 110: 
 111:     Si el rol es Jefe de Servicio, registra la asociación en `jefes_sector`.
 112:     Returns:
 113:         tuple: (usuario_creado, {}) en caso de éxito o (None, errores) ante fallo.
 114:     """
 115:     datos_normalizados, errores = validar_alta_usuario(
 116:         dni=datos.get("dni"),
 117:         email=datos.get("email"),
 118:         nombre=datos.get("nombre"),
 119:         apellido=datos.get("apellido"),
 120:         rol=datos.get("rol"),
 121:         sector_id=datos.get("sector_id"),
 122:         password=datos.get("password", ""),
 123:         confirm_password=datos.get("confirm_password", ""),
 124:     )
 125:     if errores:
 126:         return None, errores
 127: 
 128:     rol = find_rol_by_nombre(datos_normalizados["rol"])
 129:     if rol is None:
 130:         return None, {"rol": "El rol seleccionado no existe."}
 131:     if rol.nombre not in ROLES_VALIDOS:
 132:         return None, {"rol": "El rol seleccionado no está habilitado para usuarios."}
 133: 
 134:     if find_user_by_email(datos_normalizados["email"]):
 135:         return None, {"email": "Ya existe un usuario con ese correo electrónico."}
 136:     if find_user_by_dni(datos_normalizados["dni"], excluding_id=0):
 137:         return None, {"dni": "Ya existe un usuario con ese DNI."}
 138: 
 139:     sector_id = None
 140:     if rol.nombre == ROL_JEFE_SERVICIO:
 141:         sector_id = datos_normalizados["sector_id"]
 142:         if sector_id is None:
 143:             return None, {"sector_id": "El Jefe de Servicio debe estar asociado a un sector activo."}
 144:         _, error_sector = obtener_sector_utilizable(sector_id)
 145:         if error_sector:
 146:             return None, {"sector_id": error_sector}
 147: 
 148:     nuevo_usuario = User(
 149:         dni=datos_normalizados["dni"],
 150:         email=datos_normalizados["email"],
 151:         password_hash=hash_password(datos_normalizados["password"]),
 152:         nombre=datos_normalizados["nombre"],
 153:         apellido=datos_normalizados["apellido"],
 154:         activo=True,
 155:         rol_id=rol.id,
 156:     )
 157:     db.session.add(nuevo_usuario)
 158:     db.session.flush()
 159: 
 160:     if sector_id is not None:
 161:         db.session.execute(
 162:             insert(jefes_sector).values(usuario_id=nuevo_usuario.id, sector_id=sector_id)
 163:         )
 164: 
 165:     try:
 166:         db.session.commit()
 167:     except IntegrityError:
 168:         db.session.rollback()
 169:         if find_user_by_email(datos_normalizados["email"]):
 170:             return None, {"email": "Ya existe un usuario con ese correo electrónico."}
 171:         if find_user_by_dni(datos_normalizados["dni"], excluding_id=0):
 172:             return None, {"dni": "Ya existe un usuario con ese DNI."}
 173:         return None, {"general": "Error al guardar el usuario en la base de datos."}
 174: 
 175:     return nuevo_usuario, {}
```

### `modificar_user` en `admin/src/core/users/services.py`

Funcion completa: lineas 32-106.

```text
  32: def modificar_user(user_id: int, datos: dict) -> tuple[User | None, dict]:
  33:     """Modifica los datos de un usuario y su asociación de sector si aplica.
  34: 
  35:     La contraseña vacía conserva el hash existente. Los cambios del usuario y
  36:     de la asociación Jefe–sector se guardan en una única transacción.
  37:     """
  38:     usuario = find_user_by_id(user_id)
  39:     if usuario is None or usuario.fecha_eliminacion is not None:
  40:         return None, {"general": "El usuario no existe."}
  41: 
  42:     datos_normalizados, errores = validar_modificacion_usuario(
  43:         dni=datos.get("dni"),
  44:         email=datos.get("email"),
  45:         nombre=datos.get("nombre"),
  46:         apellido=datos.get("apellido"),
  47:         activo=datos.get("activo"),
  48:         rol=datos.get("rol"),
  49:         sector_id=datos.get("sector_id"),
  50:         password=datos.get("password", ""),
  51:     )
  52:     if errores:
  53:         return None, errores
  54: 
  55:     rol = find_rol_by_nombre(datos_normalizados["rol"])
  56:     if rol is None:
  57:         return None, {"rol": "El rol seleccionado no existe."}
  58:     if rol.nombre not in ROLES_VALIDOS:
  59:         return None, {"rol": "El rol seleccionado no está habilitado para usuarios."}
  60: 
  61:     # Un administrador no puede ser bloqueado ni desactivado (CRI-12)
  62:     if (usuario.rol.nombre == ROL_ADMINISTRADOR or rol.nombre == ROL_ADMINISTRADOR) and datos_normalizados["activo"] is False:
  63:         return None, {"activo": "Los administradores no pueden ser bloqueados ni desactivados."}
  64: 
  65:     if find_user_by_email_excluding(datos_normalizados["email"], user_id):
  66:         return None, {"email": "Ya existe un usuario con ese correo electrónico."}
  67:     if find_user_by_dni(datos_normalizados["dni"], user_id):
  68:         return None, {"dni": "Ya existe un usuario con ese DNI."}
  69: 
  70:     sector_id = None
  71:     if rol.nombre == ROL_JEFE_SERVICIO:
  72:         sector_id = datos_normalizados["sector_id"]
  73:         if sector_id is None and usuario.rol.nombre == ROL_JEFE_SERVICIO:
  74:             sector_id = find_sector_id_by_user_id(usuario.id)
  75:         if sector_id is None:
  76:             return None, {"sector_id": "El Jefe de Servicio debe estar asociado a un sector activo."}
  77:         _, error_sector = obtener_sector_utilizable(sector_id)
  78:         if error_sector:
  79:             return None, {"sector_id": error_sector}
  80: 
  81:     usuario.dni = datos_normalizados["dni"]
  82:     usuario.email = datos_normalizados["email"]
  83:     usuario.nombre = datos_normalizados["nombre"]
  84:     usuario.apellido = datos_normalizados["apellido"]
  85:     usuario.activo = datos_normalizados["activo"]
  86:     usuario.rol_id = rol.id
  87:     usuario.fecha_modificacion = func.now()
  88:     if datos_normalizados["password"]:
  89:         usuario.password_hash = hash_password(datos_normalizados["password"])
  90: 
  91:     try:
  92:         db.session.execute(delete(jefes_sector).where(jefes_sector.c.usuario_id == usuario.id))
  93:         if sector_id is not None:
  94:             db.session.execute(
  95:                 insert(jefes_sector).values(usuario_id=usuario.id, sector_id=sector_id)
  96:             )
  97:         db.session.commit()
  98:     except IntegrityError:
  99:         db.session.rollback()
 100:         if find_user_by_email_excluding(datos_normalizados["email"], user_id):
 101:             return None, {"email": "el correo electrónico ya está en uso por otro usuario."}
 102:         if find_user_by_dni(datos_normalizados["dni"], user_id):
 103:             return None, {"dni": "el DNI ya está en uso por otro usuario."}
 104:         return None, {"general": "No se pudo guardar el cambio porque los datos cambiaron simultáneamente."}
 105: 
 106:     return usuario, {}
```

### `verificar_token_api` en `admin/src/core/auth/services.py`

Funcion completa: lineas 140-196.

```text
 140: def verificar_token_api(token: str, secret_key: str) -> User | None:
 141:     """Valida la firma y expiración del JWT.
 142: 
 143:     Args:
 144:         token (str): Token Bearer proporcionado por el cliente.
 145:         secret_key (str): Clave secreta con la que fue firmado el token.
 146: 
 147:     Returns:
 148:         User | None: Entidad User si el token es válido y el usuario sigue activo;
 149:         None si expiró, fue adulterado o el usuario está inactivo/eliminado.
 150:     """
 151:     try:
 152:         payload = jwt.decode(
 153:             token,
 154:             secret_key,
 155:             algorithms=["HS256"],
 156:             options={"require": ["exp", "iat", "sub", "jti"]},
 157:         )
 158:         if not isinstance(payload["exp"], int) or isinstance(
 159:             payload["exp"], bool
 160:         ):
 161:             return None
 162:         # La expiración también debe ser representable para registrar el logout.
 163:         datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
 164: 
 165:         jti = payload.get("jti")
 166:         if (
 167:             not isinstance(jti, str)
 168:             or len(jti) != 36
 169:             or token_esta_revocado(jti)
 170:         ):
 171:             return None
 172: 
 173:         user_id = payload.get("sub")
 174:         if (
 175:             not isinstance(user_id, str)
 176:             or not user_id.isascii()
 177:             or not user_id.isdigit()
 178:         ):
 179:             return None
 180:         user_id = int(user_id)
 181:         if not 0 < user_id <= 2_147_483_647:
 182:             return None
 183:         user = find_user_by_id(user_id)
 184:         if not user or not user.activo or user.fecha_eliminacion is not None:
 185:             return None
 186: 
 187:         return user
 188: 
 189:     except (
 190:         jwt.InvalidTokenError,
 191:         ValueError,
 192:         TypeError,
 193:         OverflowError,
 194:         OSError,
 195:     ):
 196:         return None
```

### `serializar_usuario_api` en `admin/src/core/auth/services.py`

Funcion completa: lineas 233-251.

```text
 233: def serializar_usuario_api(usuario):
 234:     """Expone la identidad vigente y el sector del Jefe, sin datos sensibles."""
 235:     sector_id = (
 236:         find_sector_id_by_user_id(usuario.id)
 237:         if usuario.rol.nombre == ROL_JEFE_SERVICIO
 238:         else None
 239:     )
 240:     sector = get_sector_by_id(sector_id) if sector_id is not None else None
 241:     return {
 242:         "id": usuario.id,
 243:         "email": usuario.email,
 244:         "nombre": usuario.nombre,
 245:         "apellido": usuario.apellido,
 246:         "rol": usuario.rol.nombre,
 247:         "sector_id": sector.id if sector else None,
 248:         "sector": (
 249:             {"id": sector.id, "nombre": sector.nombre} if sector else None
 250:         ),
 251:     }
```

### `obtener_listado_personal` en `admin/src/core/personal/services.py`

Funcion completa: lineas 175-257.

```text
 175: def obtener_listado_personal(
 176:     filtros: dict, usuario_actual: dict, pagina: int = 1
 177: ) -> dict:
 178:     """Obtiene el listado de personal filtrado y paginado.
 179: 
 180:     Aplica la regla de negocio para Jefe de Servicio (forzando su sector + residentes).
 181: 
 182:     Args:
 183:         filtros (dict): Filtros de búsqueda (dni, nombre, sector_id, tipo_personal_id, activo, orden, direccion).
 184:         usuario_actual (dict): Identidad validada por la capa de entrada.
 185:         pagina (int): Número de página (1-indexed).
 186: 
 187:     Returns:
 188:         dict: Diccionario con `personnel` (lista serializada) y `paginacion`.
 189:     """
 190:     por_pagina = obtener_elementos_por_pagina()
 191:     pagina = max(1, pagina)
 192: 
 193:     # Determinar si el usuario autenticado es Jefe de Servicio para forzar su sector
 194:     es_jefe_servicio = False
 195:     sector_id_jefe = None
 196:     if usuario_actual and usuario_actual.get("rol") == ROL_JEFE_SERVICIO:
 197:         es_jefe_servicio = True
 198:         usuario_id = usuario_actual.get("id")
 199:         stmt_jefe = select(jefes_sector.c.sector_id).where(
 200:             jefes_sector.c.usuario_id == usuario_id
 201:         )
 202:         sector_id_jefe = db.session.scalar(stmt_jefe)
 203: 
 204:     personas, total = listar_personal(
 205:         dni=filtros.get("dni"),
 206:         nombre=filtros.get("nombre"),
 207:         sector_id=filtros.get("sector_id"),
 208:         tipo_personal_id=filtros.get("tipo_personal_id"),
 209:         activo=filtros.get("activo", True),  # por defecto activos
 210:         es_jefe_servicio=es_jefe_servicio,
 211:         sector_id_jefe=sector_id_jefe,
 212:         orden=filtros.get("orden", "apellido_nombre"),
 213:         direccion=filtros.get("direccion", "asc"),
 214:         pagina=pagina,
 215:         por_pagina=por_pagina,
 216:     )
 217: 
 218:     total_paginas = (total + por_pagina - 1) // por_pagina if total > 0 else 1
 219: 
 220:     personnel_data = []
 221:     for p in personas:
 222:         personnel_data.append(
 223:             {
 224:                 "id": p.id,
 225:                 "dni": p.dni,
 226:                 "nombre": p.nombre,
 227:                 "apellido": p.apellido,
 228:                 "estado": "activo" if p.estado else "inactivo",
 229:                 "activo": p.estado,
 230:                 "tipo_personal": {
 231:                     "id": p.tipo_personal.id,
 232:                     "nombre": p.tipo_personal.nombre,
 233:                 },
 234:                 "tipo_menu": {
 235:                     "id": p.tipo_menu.id,
 236:                     "nombre": p.tipo_menu.nombre,
 237:                 },
 238:                 "sector": (
 239:                     {"id": p.sector.id, "nombre": p.sector.nombre}
 240:                     if p.sector
 241:                     else None
 242:                 ),
 243:                 "fecha_creacion": (
 244:                     p.fecha_creacion.isoformat() if p.fecha_creacion else None
 245:                 ),
 246:             }
 247:         )
 248: 
 249:     return {
 250:         "personnel": personnel_data,
 251:         "paginacion": {
 252:             "total": total,
 253:             "pagina": pagina,
 254:             "por_pagina": por_pagina,
 255:             "total_paginas": total_paginas,
 256:         },
 257:     }
```

### `obtener_personal_sector` en `admin/src/core/personal/services.py`

Funcion completa: lineas 511-515.

```text
 511: def obtener_personal_sector(filtros, pagina=1):
 512:     """Lista solo personal del sector ya autorizado, sin incluir residentes."""
 513:     return obtener_listado_personal(
 514:         filtros, usuario_actual=None, pagina=pagina
 515:     )
```

### `obtener_sector_activo_de_jefe` en `admin/src/core/pedidos/queries.py`

Funcion completa: lineas 207-218.

```text
 207: def obtener_sector_activo_de_jefe(usuario_id):
 208: 	"""Obtiene el sector activo asociado al Jefe de Servicio."""
 209: 	consulta = (
 210: 		select(Sector)
 211: 		.join(jefes_sector, Sector.id == jefes_sector.c.sector_id)
 212: 		.where(
 213: 			jefes_sector.c.usuario_id == usuario_id,
 214: 			Sector.activo.is_(True),
 215: 			Sector.fecha_eliminacion.is_(None),
 216: 		)
 217: 	)
 218: 	return db.session.scalar(consulta)
```

### `_obtener_sector` en `admin/src/core/pedidos/services.py`

Funcion completa: lineas 355-360.

```text
 355: def _obtener_sector(usuario_id):
 356:     """Resuelve el sector activo asociado al Jefe autenticado."""
 357:     sector = queries.obtener_sector_activo_de_jefe(usuario_id)
 358:     if sector is None:
 359:         _rechazar("El Jefe de Servicio no tiene un sector activo asociado.", 403)
 360:     return sector
```

### `obtener_elementos_por_pagina` en `admin/src/core/configuracion/services.py`

Funcion completa: lineas 40-49.

```text
  40: def obtener_elementos_por_pagina() -> int:
  41:     """Devuelve el valor de paginacion que deben usar los listados.
  42: 
  43:     Returns:
  44:         int: Cantidad de elementos por pagina configurada.
  45:     """
  46:     configuracion = queries.get_configuracion()
  47:     if configuracion is None:
  48:         return PAGE_SIZE_DEFAULT
  49:     return configuracion.elementos_por_pagina
```

### `crear_cupo` en `admin/src/core/cupos/services.py`

Funcion completa: lineas 16-45.

```text
  16: def crear_cupo(datos):
  17:     """Crea un cupo para un sector activo y un tipo de comida existente."""
  18:     datos, errores = validar_cupo(datos)
  19:     if errores:
  20:         return None, errores, 400
  21: 
  22:     sector, error_sector = obtener_sector_utilizable(datos["sector_id"])
  23:     if error_sector:
  24:         return None, {"sector": error_sector}, 400
  25: 
  26:     comida = queries.obtener_tipo_comida(datos["tipo_comida_id"])
  27:     if comida is None:
  28:         return None, {"comida": "El tipo de comida no existe."}, 400
  29: 
  30:     if queries.obtener_cupo(datos["sector_id"], datos["tipo_comida_id"]):
  31:         return None, {"general": "Ya existe un cupo para ese sector y comida."}, 409
  32: 
  33:     cupo = Cupo(
  34:         sector_id=sector.id,
  35:         tipo_comida_id=comida.id,
  36:         cantidad=datos["cantidad"],
  37:     )
  38:     db.session.add(cupo)
  39:     try:
  40:         db.session.commit()
  41:     except IntegrityError:
  42:         db.session.rollback()
  43:         return None, {"general": "Ya existe un cupo para ese sector y comida."}, 409
  44: 
  45:     return cupo, {}, 201
```

### `modificar_cupo` en `admin/src/core/cupos/services.py`

Funcion completa: lineas 48-95.

```text
  48: def modificar_cupo(cupo_id, datos):
  49:     """Modifica un cupo sin recalcular solicitudes ya registradas."""
  50:     datos, errores = validar_cupo(datos)
  51:     if errores:
  52:         return None, errores, 400
  53: 
  54:     cupo = queries.obtener_cupo_por_id(cupo_id)
  55:     if cupo is None:
  56:         return None, {"general": "El cupo no existe."}, 404
  57: 
  58:     if datos["sector_id"] == cupo.sector_id:
  59:         sector = queries.obtener_sector(datos["sector_id"])
  60:         if sector is None or sector.fecha_eliminacion is not None:
  61:             return None, {"sector": "El sector no existe."}, 400
  62:     else:
  63:         sector, error_sector = obtener_sector_utilizable(datos["sector_id"])
  64:         if error_sector:
  65:             return None, {"sector": error_sector}, 400
  66: 
  67:     comida = queries.obtener_tipo_comida(datos["tipo_comida_id"])
  68:     if comida is None:
  69:         return None, {"comida": "El tipo de comida no existe."}, 400
  70: 
  71:     existente = queries.obtener_cupo(datos["sector_id"], datos["tipo_comida_id"])
  72:     if existente is not None and existente.id != cupo.id:
  73:         return None, {"general": "Ya existe un cupo para ese sector y comida."}, 409
  74: 
  75:     comprometidas = queries.max_cantidad_autorizada_o_entregada(
  76:         datos["sector_id"], datos["tipo_comida_id"], date.today()
  77:     )
  78:     if datos["cantidad"] < comprometidas:
  79:         return None, {
  80:             "cantidad": (
  81:                 "La cantidad no puede ser menor que las comidas ya autorizadas "
  82:                 "o entregadas para ese sector y comida."
  83:             )
  84:         }, 400
  85: 
  86:     cupo.sector_id = sector.id
  87:     cupo.tipo_comida_id = comida.id
  88:     cupo.cantidad = datos["cantidad"]
  89:     try:
  90:         db.session.commit()
  91:     except IntegrityError:
  92:         db.session.rollback()
  93:         return None, {"general": "Ya existe un cupo para ese sector y comida."}, 409
  94: 
  95:     return cupo, {}, 200
```

### `create_app` en `admin/src/web/__init__.py`

Funcion completa: lineas 30-132.

```text
  30: def create_app(env=None, static_folder="../../static"):
  31:     """Crea y configura la aplicación Flask.
  32: 
  33:     Registra sesiones del lado del servidor, CORS de la API, base de datos,
  34:     manejadores de errores, Blueprints HTML y API, hooks, modo mantenimiento y
  35:     los comandos de CLI.
  36: 
  37:     Args:
  38:         env (str | None): Entorno de configuración; por defecto, FLASK_ENV o
  39:             "development".
  40:         static_folder (str): Carpeta de archivos estáticos.
  41: 
  42:     Returns:
  43:         Flask: La aplicación configurada.
  44: 
  45:     Raises:
  46:         ValueError: Si en producción SECRET_KEY tiene menos de 32 bytes.
  47:     """
  48: 
  49:     if env is None:
  50:         env = os.environ.get("FLASK_ENV", "development")
  51: 
  52:     app = Flask(__name__, static_folder=static_folder)
  53: 
  54:     app.config.from_object(config[env])
  55: 
  56:     if env == "production":
  57:         secret = app.config.get("SECRET_KEY")
  58:         if not isinstance(secret, str) or len(secret.encode("utf-8")) < 32:
  59:             raise ValueError(
  60:                 "En producción SECRET_KEY debe tener al menos 32 bytes."
  61:             )
  62: 
  63:     # session de flask_session.
  64:     # reemplaza el motor de sesiones interno de flask por este para guardar los datos en el servidor
  65:     Session(app)
  66: 
  67:     CORS(
  68:         app,
  69:         resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
  70:         supports_credentials=app.config["CORS_SUPPORTS_CREDENTIALS"],
  71:     )
  72: 
  73:     @app.context_processor
  74:     def inject_layout_context():
  75:         """Expone al layout base los datos comunes a todas las vistas.
  76: 
  77:         Returns:
  78:             dict: `current_user`, el usuario autenticado guardado en la sesión
  79:             (o None si no hay sesión), y `current_year` para el pie de página.
  80:         """
  81:         return {
  82:             "current_user": session.get("user"),
  83:             "current_year": datetime.now().year,
  84:         }
  85: 
  86:     db.init_app(app)
  87: 
  88:     # crear tablas BD
  89:     try:
  90:         with app.app_context():
  91:             db.ensure_created()
  92:     except OperationalError as error:
  93:         raise _error_conexion_bd() from error
  94: 
  95:     register_error_handlers(app)
  96: 
  97:     register_blueprints(app)
  98:     register_api_blueprints(app)
  99: 
 100:     register_hooks(app)
 101:     register_mantenimiento(app)
 102: 
 103:     @app.route("/")
 104:     def home():
 105:         """Muestra la página de inicio de la administración."""
 106:         return render_template("home.html")
 107: 
 108:     @app.cli.command("reset-db")
 109:     def reset_db():
 110:         """Comando `reset-db`: borra y vuelve a crear todas las tablas."""
 111:         try:
 112:             db.reset_db()
 113:         except OperationalError as error:
 114:             raise _error_conexion_bd() from error
 115:         print("Database reiniciada.")
 116: 
 117:     @app.cli.command("seed-db")
 118:     def seed_db():
 119:         """Comando `seed-db`: carga los datos iniciales sin duplicar los
 120:         existentes.
 121:         """
 122:         from core.seed import seed_database
 123: 
 124:         print("Iniciando carga del seed...", flush=True)
 125:         try:
 126:             created = seed_database()
 127:         except OperationalError as error:
 128:             raise _error_conexion_bd() from error
 129:         print(f"Seed completado: {created} registros nuevos.")
 130:         print("Usuario demo: demo@example.com / demo1234")
 131: 
 132:     return app
```

## Fragmentos de configuracion y presentacion compartida

Estos rangos complementan la explicacion del contexto; se indican expresamente los limites del fragmento.

### `admin/src/web/config.py`, lineas 11-41

```text
  11: class Config:
  12:     """Configuración común: secreto, CORS y sesiones del lado del servidor."""
  13:     # En desarrollo, una clave aleatoria evita un secreto público de respaldo.
  14:     # Para conservar sesiones/tokens entre reinicios, definir SECRET_KEY estable.
  15:     SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(48)
  16:     CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(
  17:         ","
  18:     )
  19:     CORS_SUPPORTS_CREDENTIALS = (
  20:         os.getenv("CORS_SUPPORTS_CREDENTIALS", "false").lower() == "true"
  21:     )
  22:     TESTING = False
  23:     DEBUG = False
  24: 
  25:     SESSION_TYPE = "cachelib"
  26: 
  27:     # cada sesión es un archivo en flask_session/ con un máximo de 500
  28:     SESSION_CACHELIB = FileSystemCache(
  29:         cache_dir="flask_session", threshold=500
  30:     )
  31:     # para que la cookie no muera al cerrar el navegador
  32:     SESSION_PERMANENT = True
  33: 
  34:     # duración de la sesión
  35:     PERMANENT_SESSION_LIFETIME = timedelta(hours=1)
  36: 
  37:     # para que js no pueda leer la cookie (protección ante XSS)
  38:     SESSION_COOKIE_HTTPONLY = True
  39: 
  40:     # no se envía la cookie desde formularios de otros sitios (anti CSRF)
  41:     SESSION_COOKIE_SAMESITE = "Lax"
```

### `admin/src/web/config.py`, lineas 77-88

```text
  77: class TestingConfig(Config):
  78:     """Configuración de pruebas: SQLite en memoria y secreto fijo."""
  79:     SECRET_KEY = "clave-exclusiva-para-pruebas-de-ludovica-2026"
  80:     TESTING = True
  81:     SQLALCHEMY_ENGINES = {"default": "sqlite+pysqlite:///:memory:"}
  82: 
  83: 
  84: config = {
  85:     "development": DevelopmentConfig,
  86:     "production": ProductionConfig,
  87:     "testing": TestingConfig,
  88: }
```

### `admin/src/core/configuracion/validators.py`, lineas 1-7

```text
   1: """Validaciones del dominio de configuracion general."""
   2: 
   3: PAGINACION_MIN = 1
   4: PAGINACION_MAX = 25
   5: MENSAJE_MANTENIMIENTO_MAX = 255
   6: 
   7: 
```

### `admin/src/core/seed.py`, lineas 28-37

```text
  28:     instance = session.scalar(select(model).filter_by(**lookup))
  29:     if instance is not None:
  30:         return instance, False
  31:     instance = model(**lookup, **values)
  32:     session.add(instance)
  33:     session.flush()
  34:     return instance, True
  35: 
  36: 
  37: def seed_database() -> int:
```

### `admin/src/core/seed.py`, lineas 93-111

```text
  93:         sectores = {
  94:             nombre: ensure(
  95:                 Sector, {"nombre": nombre}, descripcion=descripcion,
  96:                 activo=nombre != "Sector en Refacción",
  97:             )
  98:             for nombre, descripcion in (
  99:                 ("Quirófano", "Área quirúrgica central."),
 100:                 ("Médicos Internos", "Internación clínica."),
 101:                 ("Pediatría", "Atención pediátrica general."),
 102:                 ("Neurocirugía", "Neurocirugía infantil."),
 103:                 ("Laboratorio de Guardia", "Análisis de emergencias."),
 104:                 ("Intendencia", "Maestranza e intendencia."),
 105:                 ("Alimentación", "Alimentación y dietética."),
 106:                 ("Hemoterapia", "Medicina transfusional."),
 107:                 ("Rayos", "Diagnóstico por imágenes."),
 108:                 ("Esterilización", "Preparación de materiales."),
 109:                 ("Mantenimiento", "Mantenimiento hospitalario."),
 110:                 ("Sector en Refacción", "Inactivo, sin asociaciones iniciales."),
 111:             )
```

### `admin/src/web/templates/layout.html`, lineas 53-64

```text
  53:     {"id": "general", "label": "General", "items": [
  54:         {"id": "home", "label": "Inicio", "path": "/", "icon": "home"},
  55:     ]},
  56:     {"id": "management", "label": "Gestión", "items": [
  57:         {"id": "users", "label": "Usuarios", "path": "/users", "icon": "users"},
  58:         {"id": "sectors", "label": "Sectores y servicios", "path": "/sectors", "icon": "building"},
  59:         {"id": "staff", "label": "Personal", "path": "/staff", "icon": "id-card"},
  60:         {"id": "menu_types", "label": "Tipos de menú", "path": "/menu-types", "icon": "utensils"},
  61:     ]},
  62:     {"id": "system", "label": "Sistema", "items": [
  63:         {"id": "settings", "label": "Parámetros generales", "path": "/settings", "icon": "sliders"},
  64:     ]},
```

### `admin/src/web/templates/layout.html`, lineas 191-213

```text
 191:                 {% with messages = get_flashed_messages(with_categories=true) %}
 192:                 {% if messages %}
 193:                 <section class="flashes" aria-label="Mensajes del sistema">
 194:                     {% for category, message in messages %}
 195:                         {% set category = "error" if category == "danger" else category %}
 196:                         {% set alert = alert_types.get(category, alert_types["info"]) %}
 197:                         {% set category = category if category in alert_types else "info" %}
 198:                     <div class="alert alert--{{ category }}" role="{{ alert.role }}">
 199:                         {{ icon(alert.icon, "icon alert__icon") }}
 200:                         <div class="alert__body">
 201:                             <p class="alert__title">{{ alert.title }}</p>
 202:                             <p class="alert__message">{{ message }}</p>
 203:                         </div>
 204:                         <button class="alert__close" type="button" aria-label="Cerrar mensaje" data-alert-dismiss hidden>
 205:                             {{ icon("close") }}
 206:                         </button>
 207:                     </div>
 208:                     {% endfor %}
 209:                 </section>
 210:                 {% endif %}
 211:                 {% endwith %}
 212: 
 213:                 {% block content %}{% endblock %}
```

### `admin/tests/conftest.py`, lineas 1-20

```text
   1: """Fixtures comunes de tests."""
   2: 
   3: import pytest
   4: 
   5: from core.database import BaseModel, db
   6: from web import create_app
   7: 
   8: 
   9: @pytest.fixture
  10: def app():
  11:     """Crea una aplicacion Flask con base SQLite en memoria."""
  12:     app = create_app("testing")
  13:     with app.app_context():
  14:         import core.models  # noqa: F401
  15: 
  16:         BaseModel.metadata.create_all(db.engine)
  17:         yield app
  18:         db.session.rollback()
  19:         db.session.close()
  20:         BaseModel.metadata.drop_all(db.engine)
```

## Identificacion de las fuentes

Huellas SHA-256 de los archivos del nucleo; permiten identificar la version leida aunque el codigo cambie despues.

| Archivo | SHA-256 |
| --- | --- |
| `admin/src/core/models/sector.py` | `ef80d02c5162fffb03863e2ccccd72f76e49750ba327c4eaa8654623acf0cab9` |
| `admin/src/core/models/jefe_sector.py` | `48ebc1ea34e239cc47fe8b4ec83394dc6cda7541b0d9230be3d328df5f97f5a0` |
| `admin/src/core/database.py` | `4d31ae28dbb8847cbbbfd0972384a1628feb2d674f8a682758e5b2a1cfaa9b6d` |
| `admin/src/core/sectores/validators.py` | `e7938ce214736f9ad47ad9c8636fd62216bf825dee533f7897cae2450c39a84f` |
| `admin/src/core/sectores/queries.py` | `be5760933b66ede1a0f8840cd25f381c49d79e93c47ec6afb9e713eaec2f52aa` |
| `admin/src/core/sectores/services.py` | `5f1acf9b04ecdbc791a0491762b6e0bc259ad4502693bf084298065b81e478d6` |
| `admin/src/web/controllers/sectores.py` | `eb49a5aec948395e4b9545fe0639fd47c619c3caa8e33b490f48712397736f90` |
| `admin/src/web/api/sectores.py` | `ada656571813c682d06c77d10e0061c65af69db45a5ff2f3097682628108d9d8` |
| `admin/src/web/templates/sectores/form.html` | `e5e1f9443155a7a4ddb7b9552c90768fe4e4bf7e620b459b907009ce8a72bb39` |
| `admin/src/web/templates/sectores/index.html` | `da57da070942e37b22bff0489bc4c1994b889dbb16777124a91164058a5fab3d` |
| `admin/src/web/templates/sectores/delete.html` | `4e8f7ff4c7a9346d2e27dc08d24d3674037834b99e33efc70fb7df5288918f85` |

No se ejecutaron los comandos destructivos que aparecen documentados dentro de las fuentes. Las copias de este anexo no son archivos de la aplicacion y no alteran su comportamiento.
