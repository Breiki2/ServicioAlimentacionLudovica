"""Fixtures comunes de tests."""

import pytest

from core.database import BaseModel, db
from web import create_app


@pytest.fixture
def app():
    """Crea una aplicacion Flask con base SQLite en memoria."""
    app = create_app("testing")
    with app.app_context():
        import core.models  # noqa: F401

        BaseModel.metadata.create_all(db.engine)
        yield app
        db.session.rollback()
        db.session.close()
        BaseModel.metadata.drop_all(db.engine)


@pytest.fixture(scope="session")
def password_hash_api():
    """Calcula una sola vez el hash de la contraseña de los usuarios de prueba."""
    from core.auth.services import hash_password

    return hash_password("prueba1234")


@pytest.fixture
def usuarios_api(app, password_hash_api):
    """Crea usuarios reales de los cuatro roles para probar los tokens."""
    from core.constants import ROLES_VALIDOS
    from core.models import Rol, User
    from core.users.queries import find_rol_by_nombre

    usuarios = {}
    for indice, nombre in enumerate(sorted(ROLES_VALIDOS)):
        rol = find_rol_by_nombre(nombre)
        if rol is None:
            rol = Rol(nombre=nombre)
        usuario = User(
            dni=41000000 + indice,
            email=f"api{indice}@example.com",
            nombre="Usuario",
            apellido="API",
            password_hash=password_hash_api,
            rol=rol,
            activo=True,
        )
        db.session.add(usuario)
        db.session.flush()
        usuarios[nombre] = usuario.id
    db.session.commit()
    return usuarios


@pytest.fixture
def bearer_headers(app):
    """Genera credenciales Bearer firmadas para un usuario persistido."""
    from core.auth.services import generar_token_api
    from core.models import User

    def headers(usuario_id):
        """Devuelve la cabecera que debe enviar un cliente de la API."""
        usuario = db.session.get(User, usuario_id)
        token = generar_token_api(usuario, app.config["SECRET_KEY"])
        return {"Authorization": f"Bearer {token}"}

    return headers
