"""Pruebas funcionales del controlador web de tipos de menú."""

import pytest
from core.constants import (
    ROL_ADMINISTRADOR,
    ROL_JEFE_SERVICIO,
    ROL_SECTOR_COMEDOR,
    ROL_SERVICIO_ALIMENTACION,
)
from core.database import db
from core.models.personal import Personal
from core.models.tipo_menu import TipoMenu
from core.models.tipo_personal import TipoPersonal


@pytest.fixture
def client(app):
    """Cliente de pruebas HTTP de la aplicación Flask."""
    return app.test_client()


def _login(client, rol=ROL_ADMINISTRADOR, user_id=1):
    """Configura la sesión simulando inicio de sesión."""
    with client.session_transaction() as session:
        session["user"] = {
            "id": user_id,
            "email": "usuario@test.com",
            "nombre": "Nombre",
            "apellido": "Apellido",
            "rol": rol,
        }


@pytest.mark.parametrize(
    "metodo,ruta",
    [
        ("GET", "/menu-types"),
        ("GET", "/menu-types/new"),
        ("POST", "/menu-types/new"),
        ("GET", "/menu-types/1/edit"),
        ("POST", "/menu-types/1/edit"),
        ("GET", "/menu-types/1/delete"),
        ("POST", "/menu-types/1/delete"),
    ],
)
def test_acceso_no_autenticado_redirige_a_login(client, metodo, ruta):
    """Peticiones sin sesión en el panel privado redirigen al login."""
    respuesta = client.open(ruta, method=metodo)
    assert respuesta.status_code == 302
    assert "/auth/login" in respuesta.headers["Location"]


@pytest.mark.parametrize(
    "rol",
    [ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION],
)
def test_roles_no_administradores_responden_403(client, rol):
    """Solo el rol Administrador tiene acceso a la gestión de tipos de menú."""
    _login(client, rol=rol)
    respuesta = client.get("/menu-types")
    assert respuesta.status_code == 403


def test_listado_tipos_menu_y_filtros(app, client):
    """El listado muestra datos y responde a filtros de búsqueda y estado."""
    _login(client, rol=ROL_ADMINISTRADOR)
    with app.app_context():
        t1 = TipoMenu(nombre="General Activo", activo=True)
        t2 = TipoMenu(nombre="Especial Inactivo", activo=False)
        db.session.add_all([t1, t2])
        db.session.commit()

    # Listado general
    resp = client.get("/menu-types")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "General Activo" in html
    assert "Especial Inactivo" in html

    # Filtro por estado activo
    resp_act = client.get("/menu-types?activo=activo")
    assert resp_act.status_code == 200
    html_act = resp_act.get_data(as_text=True)
    assert "General Activo" in html_act
    assert "Especial Inactivo" not in html_act

    # Filtro por estado inactivo
    resp_inact = client.get("/menu-types?activo=inactivo")
    assert resp_inact.status_code == 200
    html_inact = resp_inact.get_data(as_text=True)
    assert "General Activo" not in html_inact
    assert "Especial Inactivo" in html_inact

    # Búsqueda por nombre
    resp_busq = client.get("/menu-types?nombre=Especial")
    assert resp_busq.status_code == 200
    html_busq = resp_busq.get_data(as_text=True)
    assert "Especial Inactivo" in html_busq
    assert "General Activo" not in html_busq


def test_alta_tipo_menu_flujo(app, client):
    """Muestra formulario, valida errores y crea registro con redirección."""
    _login(client, rol=ROL_ADMINISTRADOR)

    # Formulario GET
    resp_form = client.get("/menu-types/new")
    assert resp_form.status_code == 200
    assert "Nuevo tipo de menú" in resp_form.get_data(as_text=True)

    # POST inválido (nombre vacío)
    resp_inv = client.post("/menu-types/new", data={"nombre": "", "activo": "activo"})
    assert resp_inv.status_code == 400
    assert "El nombre es obligatorio" in resp_inv.get_data(as_text=True)

    # POST válido
    resp_val = client.post(
        "/menu-types/new",
        data={"nombre": "Nuevo Menú", "activo": "activo"},
        follow_redirects=True,
    )
    assert resp_val.status_code == 200
    assert "se creó correctamente" in resp_val.get_data(as_text=True)
    assert "Nuevo Menú" in resp_val.get_data(as_text=True)

    # POST duplicado
    resp_dup = client.post(
        "/menu-types/new",
        data={"nombre": "Nuevo Menú", "activo": "activo"},
    )
    assert resp_dup.status_code == 400
    assert "Ya existe un tipo de menú con ese nombre" in resp_dup.get_data(as_text=True)


def test_edicion_tipo_menu_flujo(app, client):
    """Permite modificar nombre y alternar estado activo/inactivo."""
    _login(client, rol=ROL_ADMINISTRADOR)
    with app.app_context():
        tipo = TipoMenu(nombre="A Modificar", activo=True)
        otro = TipoMenu(nombre="Existente", activo=True)
        db.session.add_all([tipo, otro])
        db.session.commit()
        tipo_id = tipo.id

    # GET formulario de edición
    resp_get = client.get(f"/menu-types/{tipo_id}/edit")
    assert resp_get.status_code == 200
    assert "Editar tipo de menú" in resp_get.get_data(as_text=True)

    # GET 404 para id inexistente
    assert client.get("/menu-types/999999/edit").status_code == 404

    # POST con colisión de nombre existente
    resp_col = client.post(
        f"/menu-types/{tipo_id}/edit",
        data={"nombre": "Existente", "activo": "activo"},
    )
    assert resp_col.status_code == 400
    assert "Ya existe un tipo de menú con ese nombre" in resp_col.get_data(as_text=True)

    # POST edición válida (cambio a inactivo)
    resp_ok = client.post(
        f"/menu-types/{tipo_id}/edit",
        data={"nombre": "Modificado OK", "activo": "inactivo"},
        follow_redirects=True,
    )
    assert resp_ok.status_code == 200
    assert "se modificó correctamente" in resp_ok.get_data(as_text=True)

    with app.app_context():
        actualizado = db.session.get(TipoMenu, tipo_id)
        assert actualizado.nombre == "Modificado OK"
        assert actualizado.activo is False


def test_retiro_tipo_menu_sin_y_con_asociaciones(app, client):
    """Comprueba pantalla de confirmación, eliminación limpia y desactivación con historial."""
    _login(client, rol=ROL_ADMINISTRADOR)
    with app.app_context():
        libre = TipoMenu(nombre="Sin Uso", activo=True)
        en_uso = TipoMenu(nombre="En Uso", activo=True)
        tipo_per = TipoPersonal(nombre="Fijo")
        db.session.add_all([libre, en_uso, tipo_per])
        db.session.commit()

        per = Personal(
            dni=48000001,
            nombre="Ana",
            apellido="Pérez",
            estado=True,
            tipo_personal=tipo_per,
            tipo_menu=en_uso,
        )
        db.session.add(per)
        db.session.commit()
        libre_id = libre.id
        en_uso_id = en_uso.id

    # 1. Menú libre: confirmación muestra eliminación física
    resp_conf_libre = client.get(f"/menu-types/{libre_id}/delete")
    assert resp_conf_libre.status_code == 200
    assert "Eliminar tipo de menú" in resp_conf_libre.get_data(as_text=True)

    # POST eliminación libre
    resp_del_libre = client.post(f"/menu-types/{libre_id}/delete", follow_redirects=True)
    assert resp_del_libre.status_code == 200
    assert "se eliminó correctamente" in resp_del_libre.get_data(as_text=True)
    with app.app_context():
        assert db.session.get(TipoMenu, libre_id) is None

    # 2. Menú en uso: confirmación muestra desactivación
    resp_conf_uso = client.get(f"/menu-types/{en_uso_id}/delete")
    assert resp_conf_uso.status_code == 200
    assert "Desactivar tipo de menú" in resp_conf_uso.get_data(as_text=True)

    # POST retiro en uso: se desactiva
    resp_del_uso = client.post(f"/menu-types/{en_uso_id}/delete", follow_redirects=True)
    assert resp_del_uso.status_code == 200
    assert "se desactivó y se conserva su historial" in resp_del_uso.get_data(as_text=True)
    with app.app_context():
        menu_persiste = db.session.get(TipoMenu, en_uso_id)
        assert menu_persiste is not None
        assert menu_persiste.activo is False

    # 3. Intento de eliminar cuando ya está inactivo y con datos asociados
    resp_repetido = client.post(f"/menu-types/{en_uso_id}/delete")
    assert resp_repetido.status_code == 409
    assert "ya está inactivo" in resp_repetido.get_data(as_text=True)
