"""Registro de todos los modelos.

Importarlos acá asegura que `reset-db` y `create_all` creen todas las tablas.
"""

from core.models.autorizacion import Autorizacion
from core.models.entrega import Entrega
from core.models.estado import Estado
from core.models.jefe_sector import jefes_sector
from core.models.operacion import Operacion
from core.models.pedido import Pedido
from core.models.programacion_pedido import ProgramacionPedido
from core.models.permiso import Permiso
from core.models.personal import Personal
from core.models.rol import Rol
from core.models.sector import Sector
from core.models.solicitud import Solicitud
from core.models.tipo_comida import TipoComida
from core.models.tipo_menu import TipoMenu
from core.models.tipo_operacion import TipoOperacion
from core.models.tipo_personal import TipoPersonal
from core.models.user import User
from core.models.configuracion import Configuracion
from core.models.token_revocado import TokenRevocado
from core.models.cupo import Cupo
