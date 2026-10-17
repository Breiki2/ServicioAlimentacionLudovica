"""Tests para el controlador web de gestión de usuarios."""

import pytest
from core.constants import ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO, ROL_SERVICIO_ALIMENTACION
from core.database import db
from core.models import Rol, Sector, User
from core.models.jefe_sector import jefes_sector
from core.auth.services import hash_password


@pytest.fixture
def datos(app):
    """Crea roles, sectores y usuarios para las pruebas."""
    with app.app_context():
        rol_admin = Rol(nombre=ROL_ADMINISTRADOR)
        rol_jefe = Rol(nombre=ROL_JEFE_SERVICIO)
        rol_alim = Rol(nombre=ROL_SERVICIO_ALIMENTACION)
        db.session.add_all([rol_admin, rol_jefe, rol_alim])
        db.session.commit()

        sector_a = Sector(nombre="Guardia", descripcion="Sector de guardia", activo=True)
        sector_b = Sector(nombre="Internación", descripcion="Sector internación", activo=True)
        db.session.add_all([sector_a, sector_b])
        db.session.commit()

        admin = User(
            dni=10000001,
            email="admin@test.com",
            nombre="Admin",
            apellido="Principal",
            password_hash=hash_password("admin123"),
            rol=rol_admin,
            activo=True,
        )
        jefe = User(
            dni=20000002,
            email="jefe@test.com",
            nombre="Carlos",
            apellido="Pérez",
            password_hash=hash_password("jefe1234"),
            rol=rol_jefe,
            activo=True,
        )
        operador = User(
            dni=30000003,
            email="operador@test.com",
            nombre="Lucía",
            apellido="Gómez",
            password_hash=hash_password("opera123"),
            rol=rol_alim,
            activo=False,
        )
        db.session.add_all([admin, jefe, operador])
        db.session.commit()

        # Asociar jefe a sector_a
        db.session.execute(
            jefes_sector.insert().values(usuario_id=jefe.id, sector_id=sector_a.id)
        )
        db.session.commit()

        return {
            "rol_admin": rol_admin.id,
            "rol_jefe": rol_jefe.id,
            "rol_alim": rol_alim.id,
            "sector_a": sector_a.id,
            "sector_b": sector_b.id,
            "admin_id": admin.id,
            "jefe_id": jefe.id,
            "operador_id": operador.id,
        }


def _login_admin(client, admin_id=1):
    """Simula una sesión HTML de Administrador."""
    with client.session_transaction() as session:
        session["user"] = {
            "id": admin_id,
            "email": "admin@test.com",
            "nombre": "Admin",
            "apellido": "Principal",
            "rol": ROL_ADMINISTRADOR,
        }


def _login_jefe(client, jefe_id=2):
    """Simula una sesión HTML de Jefe de Servicio."""
    with client.session_transaction() as session:
        session["user"] = {
            "id": jefe_id,
            "email": "jefe@test.com",
            "nombre": "Carlos",
            "apellido": "Pérez",
            "rol": ROL_JEFE_SERVICIO,
        }


def test_users_requiere_autenticacion(app):
    """Acceso a /users sin sesión redirige a /auth/login."""
    client = app.test_client()
    resp = client.get("/users")
    assert resp.status_code == 302
    assert "/auth/login" in resp.headers["Location"]


def test_users_requiere_rol_administrador(app, datos):
    """Acceso a /users con rol distinto de Administrador responde 403."""
    client = app.test_client()
    _login_jefe(client, datos["jefe_id"])
    resp = client.get("/users")
    assert resp.status_code == 403


def test_users_index_renderiza_listado(app, datos):
    """El administrador puede ver el listado de usuarios y los elementos principales."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])
    resp = client.get("/users")
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    assert "Usuarios" in html
    assert "admin@test.com" in html
    assert "jefe@test.com" in html
    assert "operador@test.com" in html
    assert "Guardia" in html
    assert "Nuevo usuario" in html


def test_users_index_filtros_y_orden(app, datos):
    """Los filtros combinables y el ordenamiento funcionan correctamente."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])

    # Filtrar por rol Jefe
    resp = client.get(f"/users?rol_id={datos['rol_jefe']}")
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    assert "jefe@test.com" in html
    assert "operador@test.com" not in html

    # Filtrar por estado activo
    resp_activos = client.get("/users?activo=activo")
    html_activos = resp_activos.data.decode("utf-8")
    assert "jefe@test.com" in html_activos
    assert "operador@test.com" not in html_activos

    # Filtrar por estado inactivo
    resp_inactivos = client.get("/users?activo=inactivo")
    html_inactivos = resp_inactivos.data.decode("utf-8")
    assert "operador@test.com" in html_inactivos
    assert "jefe@test.com" not in html_inactivos

    # Ordenar por apellido y nombre descendente
    resp_orden = client.get("/users?orden=apellido_nombre&dir=desc")
    assert resp_orden.status_code == 200


def test_users_new_renderiza_formulario(app, datos):
    """GET /users/new renderiza el formulario con roles y sectores."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])
    resp = client.get("/users/new")
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    assert 'name="dni"' in html
    assert 'name="email"' in html
    assert 'name="rol"' in html
    assert 'name="sector_id"' in html
    assert 'name="password"' in html
    assert 'name="confirm_password"' in html


def test_users_create_exitoso(app, datos):
    """Creación exitosa de un usuario normal."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])
    form = {
        "dni": "44556677",
        "email": "nuevo@test.com",
        "nombre": "Nuevo",
        "apellido": "Usuario",
        "rol": ROL_SERVICIO_ALIMENTACION,
        "password": "password123",
        "confirm_password": "password123",
    }
    resp = client.post("/users/new", data=form, follow_redirects=True)
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    assert "fue creado exitosamente" in html
    assert "nuevo@test.com" in html

    with app.app_context():
        user = db.session.query(User).filter_by(email="nuevo@test.com").first()
        assert user is not None
        assert user.nombre == "Nuevo"
        assert user.dni == 44556677


def test_users_create_jefe_servicio_con_sector(app, datos):
    """Creación de Jefe de Servicio asocia el sector correctamente."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])
    form = {
        "dni": "55667788",
        "email": "nuevo_jefe@test.com",
        "nombre": "Martín",
        "apellido": "López",
        "rol": ROL_JEFE_SERVICIO,
        "sector_id": str(datos["sector_b"]),
        "password": "password123",
        "confirm_password": "password123",
    }
    resp = client.post("/users/new", data=form, follow_redirects=True)
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    assert "nuevo_jefe@test.com" in html

    with app.app_context():
        user = db.session.query(User).filter_by(email="nuevo_jefe@test.com").first()
        assert user is not None
        sec_id = db.session.query(jefes_sector.c.sector_id).filter_by(usuario_id=user.id).scalar()
        assert sec_id == datos["sector_b"]


def test_users_create_validaciones(app, datos):
    """Validaciones de errores en alta de usuario."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])

    # Campos faltantes
    resp = client.post("/users/new", data={}, follow_redirects=True)
    assert resp.status_code == 400
    assert "No se pudo crear el usuario" in resp.data.decode("utf-8")

    # Contraseñas no coinciden
    resp_pass = client.post("/users/new", data={
        "dni": "66778899",
        "email": "mismatch@test.com",
        "nombre": "A",
        "apellido": "B",
        "rol": ROL_SERVICIO_ALIMENTACION,
        "password": "password123",
        "confirm_password": "password456",
    }, follow_redirects=True)
    assert resp_pass.status_code == 400
    assert "Las contraseñas no coinciden" in resp_pass.data.decode("utf-8")

    # Email duplicado
    resp_dup = client.post("/users/new", data={
        "dni": "77889900",
        "email": "admin@test.com",
        "nombre": "A",
        "apellido": "B",
        "rol": ROL_SERVICIO_ALIMENTACION,
        "password": "password123",
        "confirm_password": "password123",
    }, follow_redirects=True)
    assert resp_dup.status_code == 400
    assert "Ya existe un usuario con ese correo electrónico" in resp_dup.data.decode("utf-8")


def test_users_edit_y_update(app, datos):
    """Edición y actualización de un usuario existente."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])

    # GET formulario de edición
    resp_get = client.get(f"/users/{datos['jefe_id']}/edit")
    assert resp_get.status_code == 200
    assert "jefe@test.com" in resp_get.data.decode("utf-8")

    # POST actualización de datos conservando contraseña
    form = {
        "dni": "20000002",
        "email": "jefe_editado@test.com",
        "nombre": "Carlos Modificado",
        "apellido": "Pérez",
        "rol": ROL_JEFE_SERVICIO,
        "sector_id": str(datos["sector_b"]),
        "activo": "1",
        "password": "",
        "confirm_password": "",
    }
    resp_post = client.post(f"/users/{datos['jefe_id']}/edit", data=form, follow_redirects=True)
    assert resp_post.status_code == 200
    assert "fue modificado exitosamente" in resp_post.data.decode("utf-8")

    with app.app_context():
        u = db.session.get(User, datos["jefe_id"])
        assert u.email == "jefe_editado@test.com"
        assert u.nombre == "Carlos Modificado"
        sec_id = db.session.query(jefes_sector.c.sector_id).filter_by(usuario_id=u.id).scalar()
        assert sec_id == datos["sector_b"]


def test_users_no_permite_desactivar_administrador(app, datos):
    """La edición no permite desactivar a un Administrador (CRI-12)."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])

    form = {
        "dni": "10000001",
        "email": "admin@test.com",
        "nombre": "Admin",
        "apellido": "Principal",
        "rol": ROL_ADMINISTRADOR,
        # sin activo (desmarcado)
    }
    resp = client.post(f"/users/{datos['admin_id']}/edit", data=form, follow_redirects=True)
    assert "Los administradores no pueden ser bloqueados ni desactivados" in resp.data.decode("utf-8")

    with app.app_context():
        admin = db.session.get(User, datos["admin_id"])
        assert admin.activo is True


def test_users_toggle_block(app, datos):
    """Bloquea y desbloquea a un usuario no administrador."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])

    # Bloquear al jefe
    resp = client.post(f"/users/{datos['jefe_id']}/toggle-block", follow_redirects=True)
    assert resp.status_code == 200
    assert "ha sido bloqueado exitosamente" in resp.data.decode("utf-8")

    with app.app_context():
        u = db.session.get(User, datos["jefe_id"])
        assert u.activo is False

    # Desbloquear
    resp_desbloqueo = client.post(f"/users/{datos['jefe_id']}/toggle-block", follow_redirects=True)
    assert resp_desbloqueo.status_code == 200
    assert "ha sido desbloqueado exitosamente" in resp_desbloqueo.data.decode("utf-8")

    with app.app_context():
        u = db.session.get(User, datos["jefe_id"])
        assert u.activo is True


def test_users_toggle_block_administrador_rechazado(app, datos):
    """No permite bloquear a un usuario Administrador (CRI-12)."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])

    resp = client.post(f"/users/{datos['admin_id']}/toggle-block", follow_redirects=True)
    assert resp.status_code == 200
    assert "no puede ser bloqueado" in resp.data.decode("utf-8")

    with app.app_context():
        admin = db.session.get(User, datos["admin_id"])
        assert admin.activo is True


def test_users_soft_delete(app, datos):
    """Baja lógica de un usuario normal."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])

    resp = client.post(f"/users/{datos['operador_id']}/delete", follow_redirects=True)
    assert resp.status_code == 200
    assert "ha sido eliminado exitosamente" in resp.data.decode("utf-8")

    with app.app_context():
        op = db.session.get(User, datos["operador_id"])
        assert op.fecha_eliminacion is not None


def test_users_delete_administrador_rechazado(app, datos):
    """No permite eliminar a un Administrador."""
    client = app.test_client()
    _login_admin(client, datos["admin_id"])

    resp = client.post(f"/users/{datos['admin_id']}/delete", follow_redirects=True)
    assert resp.status_code == 200
    assert "no puede ser eliminado" in resp.data.decode("utf-8")

    with app.app_context():
        admin = db.session.get(User, datos["admin_id"])
        assert admin.fecha_eliminacion is None
