"""Pruebas del campo activo de sectores y usuarios responsables."""

import pytest

from core.constants import ROL_JEFE_SERVICIO
from core.database import db
from core.models import Rol, User
from core.sectores import queries, services
from core.sectores.validators import validar_filtros_listado


def _crear_jefe(activo=True):
    """Persiste un Jefe de Servicio con el campo activo del modelo User."""
    jefe = User(
        dni=40000000, email="jefe@example.com", nombre="Ana",
        apellido="Pérez", password_hash="hash-de-prueba",
        rol=Rol(nombre=ROL_JEFE_SERVICIO), activo=activo,
    )
    db.session.add(jefe)
    db.session.commit()
    return jefe


def test_filtro_activo_distingue_sectores(app):
    """Alta, filtro y consultas usan el mismo campo activo."""
    with app.app_context():
        activo, errores = services.crear_sector("Guardia", "Guardia", "activo")
        assert errores == {}
        inactivo, errores = services.crear_sector(
            "Laboratorio", "Laboratorio", "inactivo"
        )
        assert errores == {}
        assert activo.activo is True
        assert inactivo.activo is False
        filtros, errores = validar_filtros_listado({"activo": "inactivo"})
        assert errores == {}
        resultado = services.obtener_listado_sectores(filtros)
        assert [sector.id for sector in resultado["sectores"]] == [inactivo.id]
        assert services.obtener_sector_utilizable(inactivo.id)[0] is None


def test_sector_con_jefe_activo_no_se_desactiva_ni_retira(app):
    """El control de Jefes activos no utiliza el antiguo atributo estado."""
    with app.app_context():
        sector, _ = services.crear_sector("Guardia", "Guardia", "activo")
        jefe = _crear_jefe()
        _, errores = services.modificar_sector(
            sector, sector.nombre, sector.descripcion, "activo", [jefe.id]
        )
        assert errores == {}
        assert queries.tiene_jefes_activos(sector.id)
        _, errores = services.modificar_sector(
            sector, sector.nombre, sector.descripcion, "inactivo", [jefe.id]
        )
        assert "activo" in errores
        assert sector.activo is True
        accion, error = services.retirar_sector(sector)
        assert accion is None
        assert error is not None
        assert sector.activo is True


def test_sector_con_jefe_inactivo_se_desactiva_conservando_asociacion(app):
    """Retirar un sector con asociaciones conserva sus registros históricos."""
    with app.app_context():
        sector, _ = services.crear_sector("Guardia", "Guardia", "activo")
        jefe = _crear_jefe(activo=False)
        _, errores = services.modificar_sector(
            sector, sector.nombre, sector.descripcion, "activo", [jefe.id]
        )
        assert errores == {}
        accion, error = services.retirar_sector(sector)
        assert error is None
        assert accion == services.RETIRO_DESACTIVAR
        assert sector.activo is False
        assert not sector.is_deleted
        assert sector.jefes == [jefe]


@pytest.mark.parametrize("valor", ["", "incorrecto"])
def test_alta_sector_informa_error_en_activo(app, valor):
    """Los errores conservan la clave que usa el formulario actualizado."""
    with app.app_context():
        sector, errores = services.crear_sector("Guardia", "Guardia", valor)
        assert sector is None
        assert "activo" in errores


def test_seed_funciona_con_sector_activo(app):
    """La carga inicial es compatible con el nombre actualizado del campo."""
    from core.seed import seed_database

    with app.app_context():
        assert seed_database() > 0
        sector = queries.get_sector_by_nombre("Sector en Refacción")
        assert sector.activo is False
