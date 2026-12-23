
"""Configuración compartida para las pruebas del proyecto."""

import pytest

from infrastructure.database.connection import DatabaseConnection
from infrastructure.database.initializer import DatabaseInitializer
from infrastructure.repositories.sqlalchemy_user_repository import (
    SQLAlchemyUserRepository,
)
from infrastructure.security.argon2_password_hasher import (
    Argon2PasswordHasher,
)
from application.services.auth_service import AuthService


@pytest.fixture
def database(tmp_path):
    """Crea una base de datos temporal para cada prueba."""

    db_path = tmp_path / "test_auth.db"

    db = DatabaseConnection(db_path)

    try:
        DatabaseInitializer(db).initialize()

        yield db

    finally:
        db.engine.dispose()


@pytest.fixture
def user_repository(database):
    """Proporciona un repositorio real de usuarios."""

    return SQLAlchemyUserRepository(database)


@pytest.fixture
def password_hasher():
    """Proporciona el componente criptográfico Argon2."""

    return Argon2PasswordHasher()


@pytest.fixture
def auth_service(user_repository, password_hasher):
    """Proporciona un servicio de autenticación configurado."""

    return AuthService(
        user_repository=user_repository,
        password_hasher=password_hasher
    )
