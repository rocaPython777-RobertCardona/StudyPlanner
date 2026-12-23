
"""Pruebas de integración del servicio de autenticación."""

import pytest

from domain.entities.user import User

from application.exceptions import (
    InvalidCredentialsError,
    InvalidRegistrationDataError,
    UserAlreadyExistsError,
)


def test_register_success(
    auth_service,
    user_repository,
    password_hasher
):
    """Verifica el registro y persistencia de un usuario."""

    # Arrange
    username = "roca_test"
    password = "StudyPlanner123"

    # Act
    user = auth_service.register(username, password)

    # Assert
    assert user.id is not None
    assert user.username == username
    assert user.is_active is True
    assert isinstance(user.password_hash, str)
    assert user.password_hash != password

    stored_user = user_repository.find_by_username(username)

    assert stored_user is not None
    assert stored_user.id == user.id

    assert password_hasher.verify(
        password,
        stored_user.password_hash
    )


def test_login_success(auth_service):
    """Verifica la autenticación con credenciales correctas."""

    # Arrange
    username = "roca_test"
    password = "StudyPlanner123"

    registered_user = auth_service.register(
        username, password
    )

    # Act
    authenticated_user = auth_service.login(
        username, password
    )

    # Assert
    assert authenticated_user.id == registered_user.id
    assert authenticated_user.username == username
    assert authenticated_user.is_active is True


def test_invalid_password(auth_service):
    """Rechaza una contraseña incorrecta."""

    # Arrange
    auth_service.register(
        "roca_test", "StudyPlanner123"
    )

    # Act y Assert
    with pytest.raises(InvalidCredentialsError):
        auth_service.login(
            "roca_test", "IncorrectPassword"
        )


def test_user_not_found(auth_service):
    """Rechaza la autenticación de usuarios inexistentes."""

    # Act y Assert
    with pytest.raises(InvalidCredentialsError):
        auth_service.login(
            "usuario_inexistente", "StudyPlanner123"
        )


def test_duplicate_username(auth_service):
    """Impide registrar nombres de usuario duplicados."""

    # Arrange
    auth_service.register(
        "roca_test", "StudyPlanner123"
    )

    # Act y Assert
    with pytest.raises(UserAlreadyExistsError):
        auth_service.register(
            "roca_test", "OtraPassword123"
        )


@pytest.mark.parametrize(
    "username,password",
    [
        ("", "StudyPlanner123"),
        ("roca_test", ""),
    ],
    ids=["empty_username", "empty_password"]
)
def test_invalid_registration_data(
    auth_service,
    username,
    password
):
    """Rechaza el registro con campos obligatorios vacíos."""

    # Act y Assert
    with pytest.raises(InvalidRegistrationDataError):
        auth_service.register(username, password)


def test_inactive_user(
    auth_service,
    user_repository,
    password_hasher
):
    """Impide autenticar usuarios inactivos."""

    # Arrange
    password = "StudyPlanner123"

    user = User(
        id=None,
        username="roca_inactive_test",
        password_hash=password_hasher.hash(password),
        is_active=False
    )

    user_repository.create(user)

    stored_user = user_repository.find_by_username(
        "roca_inactive_test"
    )

    assert stored_user is not None
    assert stored_user.is_active is False

    # Act y Assert
    with pytest.raises(InvalidCredentialsError):
        auth_service.login(
            "roca_inactive_test",
            password
        )
