"""Pruebas de importación masiva de personal."""

import io

import pytest

from core.database import db
from core.models.personal import Personal
from core.models.sector import Sector
from core.models.tipo_menu import TipoMenu
from core.models.tipo_personal import TipoPersonal
from core.personal.services import ImportacionCsvError, importar_personal_csv


def _crear_catalogos():
    """Crea los catálogos mínimos para probar la importación."""
    tipo_fijo = TipoPersonal(nombre="Personal Fijo")
    tipo_residente = TipoPersonal(nombre="Residente")
    menu_general = TipoMenu(nombre="General")
    sector = Sector(nombre="Laboratorio", descripcion="Sector de prueba", estado=True)
    db.session.add_all([tipo_fijo, tipo_residente, menu_general, sector])
    db.session.commit()
    return tipo_fijo, tipo_residente, menu_general, sector


def _archivo_csv(filas):
    """Construye un archivo CSV en memoria con la cabecera definida."""
    contenido = (
        "dni,nombre,apellido,estado,tipo_personal_id,tipo_menu_id,sector_id\n"
        + "\n".join(filas)
        + "\n"
    )
    return io.BytesIO(contenido.encode("utf-8"))


def test_importacion_completa_exitosa(app):
    """Importa todas las filas válidas e informa las cantidades correctas."""
    with app.app_context():
        tipo_fijo, tipo_residente, menu, sector = _crear_catalogos()

        informe = importar_personal_csv(
            _archivo_csv(
                [
                    f"30123456,Ana,Gomez,activo,{tipo_fijo.id},{menu.id},{sector.id}",
                    f"28999888,Juan,Perez,activo,{tipo_residente.id},{menu.id},",
                ]
            )
        )

        assert informe["procesados"] == 2
        assert informe["importados"] == 2
        assert informe["rechazados"] == 0
        assert db.session.query(Personal).count() == 2


def test_importacion_parcial_reporta_cada_rechazo(app):
    """Una fila inválida no impide importar las filas válidas restantes."""
    with app.app_context():
        tipo_fijo, _tipo_residente, menu, sector = _crear_catalogos()

        informe = importar_personal_csv(
            _archivo_csv(
                [
                    f"30123456,Ana,Gomez,activo,{tipo_fijo.id},{menu.id},{sector.id}",
                    f"30123456,Otra,Persona,activo,{tipo_fijo.id},{menu.id},{sector.id}",
                    f"28999888,Menu,Invalido,activo,{tipo_fijo.id},999,{sector.id}",
                    f"27777666,Sector,Faltante,activo,{tipo_fijo.id},{menu.id},",
                ]
            )
        )

        assert informe["procesados"] == 4
        assert informe["importados"] == 1
        assert informe["rechazados"] == 3
        assert len(informe["rechazos"]) == 3
        assert any("DNI" in motivo for motivo in informe["rechazos"][0]["motivos"])
        assert db.session.query(Personal).count() == 1


def test_importacion_descarta_sector_de_residente(app):
    """Un Residente se importa y persiste sin sector aunque el CSV lo informe."""
    with app.app_context():
        _tipo_fijo, tipo_residente, menu, sector = _crear_catalogos()

        informe = importar_personal_csv(
            _archivo_csv(
                [
                    f"30123456,Ana,Gomez,activo,{tipo_residente.id},{menu.id},{sector.id}",
                ]
            )
        )

        assert informe["importados"] == 1
        assert informe["rechazados"] == 0
        personal = db.session.query(Personal).one()
        assert personal.tipo_personal_id == tipo_residente.id
        assert personal.sector_id is None


def test_importacion_rechaza_cabecera_invalida(app):
    """Un archivo con formato estructural incorrecto se rechaza completo."""
    with app.app_context():
        archivo = io.BytesIO(b"dni,nombre\n30123456,Ana\n")

        with pytest.raises(ImportacionCsvError):
            importar_personal_csv(archivo)
