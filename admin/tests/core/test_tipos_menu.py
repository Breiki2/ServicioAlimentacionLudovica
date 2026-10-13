"""Pruebas unitarias para validadores y servicios de tipos de menú."""

import pytest

from core.database import db
from core.models.personal import Personal
from core.models.sector import Sector
from core.models.solicitud import Solicitud
from core.models.pedido import Pedido
from core.models.estado import Estado
from core.models.tipo_comida import TipoComida
from core.models.tipo_menu import TipoMenu
from core.models.tipo_personal import TipoPersonal
from core.models.user import User
from core.models.rol import Rol
from core.constants import ROL_ADMINISTRADOR
from core.tipos_menu.validators import (
    validar_filtros_listado,
    validar_tipo_menu,
)
from core.tipos_menu import services


def test_validar_tipo_menu_datos_validos():
    """Valida correctamente datos limpios y estado predeterminado."""
    datos, errores = validar_tipo_menu("  Vegetariano  ", "activo")
    assert not errores
    assert datos["nombre"] == "Vegetariano"
    assert datos["activo"] is True


def test_validar_tipo_menu_inactivo():
    """Valida correctamente el estado inactivo."""
    datos, errores = validar_tipo_menu("Celíaco", "inactivo")
    assert not errores
    assert datos["nombre"] == "Celíaco"
    assert datos["activo"] is False


def test_validar_tipo_menu_nombre_vacio():
    """Rechaza nombres vacíos o que solo contienen espacios."""
    datos, errores = validar_tipo_menu("   ", "activo")
    assert "nombre" in errores
    assert errores["nombre"] == "El nombre es obligatorio."


def test_validar_tipo_menu_nombre_demasiado_largo():
    """Rechaza nombres que superan los 50 caracteres."""
    datos, errores = validar_tipo_menu("A" * 51, "activo")
    assert "nombre" in errores
    assert "no puede superar los 50 caracteres" in errores["nombre"]


def test_validar_tipo_menu_estado_invalido():
    """Rechaza estados que no sean activo o inactivo."""
    datos, errores = validar_tipo_menu("General", "desconocido")
    assert "activo" in errores
    assert errores["activo"] == "El estado debe ser Activo o Inactivo."


def test_validar_filtros_listado():
    """Normaliza filtros de búsqueda y tolera valores incorrectos."""
    filtros, errores = validar_filtros_listado(
        {
            "nombre": "  vege  ",
            "activo": "inactivo",
            "orden": "id",
            "dir": "desc",
            "page": "3",
        }
    )
    assert not errores
    assert filtros["nombre"] == "vege"
    assert filtros["activo"] is False
    assert filtros["orden"] == "id"
    assert filtros["direccion"] == "desc"
    assert filtros["pagina"] == 3

    # Parámetros inválidos reciben fallback y registran advertencia
    filtros_inv, errores_inv = validar_filtros_listado(
        {
            "nombre": "x" * 60,
            "activo": "cualquiera",
            "orden": "no_existe",
            "dir": "invalido",
            "page": "-5",
        }
    )
    assert filtros_inv["nombre"] == ""
    assert filtros_inv["activo"] is None
    assert filtros_inv["orden"] == "nombre"
    assert filtros_inv["direccion"] == "asc"
    assert filtros_inv["pagina"] == 1
    assert "orden" in errores_inv
    assert "page" in errores_inv


def test_crear_y_modificar_tipo_menu(app):
    """Crea y modifica un tipo de menú validando unicidad."""
    with app.app_context():
        tipo, errores = services.crear_tipo_menu("Bajo en Sodio", "activo")
        assert not errores
        assert tipo is not None
        assert tipo.nombre == "Bajo en Sodio"
        assert tipo.activo is True

        # Intento de duplicado activo
        duplicado, err_dup = services.crear_tipo_menu("bajo en sodio", "activo")
        assert duplicado is None
        assert "Ya existe un tipo de menú con ese nombre" in err_dup["nombre"]

        # Modificación válida
        actualizado, err_mod = services.modificar_tipo_menu(
            tipo, "Hiposódico", "inactivo"
        )
        assert not err_mod
        assert actualizado.nombre == "Hiposódico"
        assert actualizado.activo is False


def test_crear_tipo_menu_duplicado_inactivo_informa_estado(app):
    """Indica claramente si el nombre duplicado ya existe en estado inactivo."""
    with app.app_context():
        tipo, _ = services.crear_tipo_menu("Menú Especial", "inactivo")
        assert tipo is not None

        # Reintento con el mismo nombre
        _, err = services.crear_tipo_menu("menú especial", "activo")
        assert "se encuentra inactivo" in err["nombre"]


def test_retiro_sin_asociaciones_elimina_fila(app):
    """Un tipo de menú sin asociaciones históricas se elimina físicamente."""
    with app.app_context():
        tipo, _ = services.crear_tipo_menu("Sin Usar", "activo")
        tipo_id = tipo.id

        accion, error = services.retirar_tipo_menu(tipo)
        assert accion == services.RETIRO_ELIMINAR
        assert error is None
        assert db.session.get(TipoMenu, tipo_id) is None


def test_retiro_con_personal_asociado_desactiva(app):
    """Un tipo de menú asociado a personal se desactiva y conserva su fila."""
    with app.app_context():
        tipo, _ = services.crear_tipo_menu("Diabético", "activo")
        tipo_personal = TipoPersonal(nombre="Personal Fijo")
        db.session.add(tipo_personal)
        db.session.commit()

        persona = Personal(
            dni=45000001,
            nombre="Juan",
            apellido="Gómez",
            estado=True,
            tipo_personal=tipo_personal,
            tipo_menu=tipo,
        )
        db.session.add(persona)
        db.session.commit()

        # Evaluación previa
        accion_eval, error_eval, detalles = services.evaluar_retiro(tipo)
        assert accion_eval == services.RETIRO_DESACTIVAR
        assert error_eval is None
        assert detalles["personal"] == 1

        # Retiro efectivo
        accion, error = services.retirar_tipo_menu(tipo)
        assert accion == services.RETIRO_DESACTIVAR
        assert error is None
        assert tipo.activo is False
        assert db.session.get(TipoMenu, tipo.id) is not None

        # Intento de retiro cuando ya está inactivo con datos
        accion_rep, error_rep = services.retirar_tipo_menu(tipo)
        assert accion_rep is None
        assert "ya está inactivo" in error_rep

