"""Pruebas de la asignación de Jefes de Servicio a sectores."""

from core.constants import ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO
from core.database import db
from core.models import Rol, Sector, User
from core.sectores import queries, services


def _crear_usuarios(*especificaciones):
    """Persiste usuarios a partir de tuplas (email, rol, activo).

    Returns:
        list[User]: Los usuarios creados, en el mismo orden.
    """
    roles = {}
    usuarios = []
    for numero, (email, nombre_rol, activo) in enumerate(especificaciones):
        rol = roles.setdefault(nombre_rol, Rol(nombre=nombre_rol))
        usuarios.append(User(
            dni=40000000 + numero, email=email, nombre="Nombre", apellido="Apellido",
            password_hash="hash-de-prueba", rol=rol, activo=activo,
        ))
    db.session.add_all(usuarios)
    db.session.commit()
    return usuarios


def _crear_sector(nombre, activo=True, jefes=()):
    """Persiste un sector con los jefes indicados ya asociados."""
    sector = Sector(nombre=nombre, descripcion=nombre, activo=activo, jefes=list(jefes))
    db.session.add(sector)
    db.session.commit()
    return sector


def _asignar(sector, jefes, activo="activo", descripcion=None):
    """Invoca la modificación del sector con los ids de `jefes`."""
    return services.modificar_sector(
        sector, sector.nombre, descripcion or sector.descripcion, activo,
        [str(jefe.id) for jefe in jefes],
    )


def test_asigna_un_jefe_sin_sector_a_sector_activo(app):
    """Escenario 1: el jefe queda asociado al sector."""
    with app.app_context():
        (jefe,) = _crear_usuarios(("jefe@example.com", ROL_JEFE_SERVICIO, True))
        sector = _crear_sector("Pediatría")

        actualizado, errores = _asignar(sector, [jefe])

        assert errores == {}
        assert actualizado.jefes == [jefe]
        assert dict(queries.listar_jefes_servicio())[jefe].id == sector.id


def test_asigna_varios_jefes_al_mismo_sector(app):
    """Escenario 2: todos los jefes quedan asociados al mismo sector."""
    with app.app_context():
        jefes = _crear_usuarios(
            ("uno@example.com", ROL_JEFE_SERVICIO, True),
            ("dos@example.com", ROL_JEFE_SERVICIO, True),
            ("tres@example.com", ROL_JEFE_SERVICIO, True),
        )
        sector = _crear_sector("Pediatría")

        actualizado, errores = _asignar(sector, jefes)

        assert errores == {}
        assert {jefe.id for jefe in actualizado.jefes} == {jefe.id for jefe in jefes}


def test_rechaza_jefe_asociado_a_otro_sector(app):
    """Escenario 3: un jefe no puede quedar en un segundo sector."""
    with app.app_context():
        (jefe,) = _crear_usuarios(("jefe@example.com", ROL_JEFE_SERVICIO, True))
        _crear_sector("Cardiología", jefes=[jefe])
        sector = _crear_sector("Pediatría")

        actualizado, errores = _asignar(sector, [jefe])

        assert actualizado is None
        assert "Cardiología" in errores["jefes"]
        assert sector.jefes == []


def test_rechaza_usuario_sin_rol_jefe(app):
    """Solo se pueden asignar usuarios con rol Jefe de Servicio."""
    with app.app_context():
        (admin,) = _crear_usuarios(("admin@example.com", ROL_ADMINISTRADOR, True))
        sector = _crear_sector("Pediatría")

        actualizado, errores = _asignar(sector, [admin])

        assert actualizado is None
        assert ROL_JEFE_SERVICIO in errores["jefes"]
        assert sector.jefes == []


def test_rechaza_jefe_activo_en_sector_inactivo(app):
    """Escenario 4: no se asigna un jefe activo a un sector inactivo."""
    with app.app_context():
        (jefe,) = _crear_usuarios(("jefe@example.com", ROL_JEFE_SERVICIO, True))
        sector = _crear_sector("Traumatología", activo=False)

        actualizado, errores = _asignar(sector, [jefe], activo="inactivo")

        assert actualizado is None
        assert "jefes" in errores
        assert sector.jefes == []


def test_rechaza_jefe_bloqueado_en_sector_inactivo(app):
    """Escenario 4: tampoco se asigna un jefe bloqueado a un sector inactivo."""
    with app.app_context():
        (jefe,) = _crear_usuarios(("jefe@example.com", ROL_JEFE_SERVICIO, False))
        sector = _crear_sector("Traumatología", activo=False)

        actualizado, errores = _asignar(sector, [jefe], activo="inactivo")

        assert actualizado is None
        assert errores["jefes"] == services.MSG_ASIGNAR_EN_SECTOR_INACTIVO
        assert sector.jefes == []


def test_rechaza_jefe_nuevo_al_desactivar_sector(app):
    """No se puede desactivar un sector y agregarle un jefe nuevo en el mismo envío."""
    with app.app_context():
        (jefe,) = _crear_usuarios(("jefe@example.com", ROL_JEFE_SERVICIO, False))
        sector = _crear_sector("Pediatría")

        actualizado, errores = _asignar(sector, [jefe], activo="inactivo")

        assert actualizado is None
        assert errores["jefes"] == services.MSG_ASIGNAR_EN_SECTOR_INACTIVO
        assert sector.activo is True


def test_sector_inactivo_conserva_jefes_ya_asociados(app):
    """Editar un sector inactivo no exige quitarle los jefes que ya tenía."""
    with app.app_context():
        (jefe,) = _crear_usuarios(("jefe@example.com", ROL_JEFE_SERVICIO, False))
        sector = _crear_sector("Traumatología", activo=False, jefes=[jefe])

        actualizado, errores = _asignar(
            sector, [jefe], activo="inactivo", descripcion="Nueva descripción"
        )

        assert errores == {}
        assert actualizado.descripcion == "Nueva descripción"
        assert actualizado.jefes == [jefe]


def test_reactivar_y_asignar_en_el_mismo_envio(app):
    """Si el sector queda activo, se le pueden asignar jefes nuevos."""
    with app.app_context():
        (jefe,) = _crear_usuarios(("jefe@example.com", ROL_JEFE_SERVICIO, True))
        sector = _crear_sector("Traumatología", activo=False)

        actualizado, errores = _asignar(sector, [jefe], activo="activo")

        assert errores == {}
        assert actualizado.activo is True
        assert actualizado.jefes == [jefe]
