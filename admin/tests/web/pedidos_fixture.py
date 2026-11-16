"""Fixture minima compartida por las pruebas del contrato de pedidos."""

from core.constants import ROL_JEFE_SERVICIO
from core.database import db
from core.models import Cupo, Estado, Personal, Sector, TipoComida, TipoMenu, TipoPersonal
from core.models.jefe_sector import jefes_sector


def preparar_pedido(app, usuarios_api, cantidad_cupo=1):
    """Crea un sector, catalogos, jefe, personal y cupo para una prueba."""
    sector = Sector(nombre="Pediatria", descripcion="Sector propio", activo=True)
    comida = TipoComida(nombre="Desayuno")
    menu = TipoMenu(nombre="General")
    fijo = TipoPersonal(nombre="Personal Fijo")
    residente = TipoPersonal(nombre="Residente")
    estado = Estado(nombre="Confirmado")
    db.session.add_all([sector, comida, menu, fijo, residente, estado])
    db.session.flush()
    db.session.execute(jefes_sector.insert().values(
        usuario_id=usuarios_api[ROL_JEFE_SERVICIO], sector_id=sector.id
    ))
    personas = [
        Personal(dni=30000101, nombre="Ana", apellido="Fija", estado=True, tipo_personal=fijo, tipo_menu=menu, sector=sector),
        Personal(dni=30000102, nombre="Luis", apellido="Residente", estado=True, tipo_personal=residente, tipo_menu=menu, sector=None),
    ]
    db.session.add_all([*personas, Cupo(cantidad=cantidad_cupo, sector_id=sector.id, tipo_comida_id=comida.id)])
    db.session.commit()
    return {"sector_id": sector.id, "comida_id": comida.id, "personas": [persona.id for persona in personas]}
