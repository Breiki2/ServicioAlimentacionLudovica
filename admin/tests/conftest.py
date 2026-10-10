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
