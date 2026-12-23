
"""Pruebas unitarias del administrador de sesiones."""

import pytest

from domain.entities.user import User

from application.services.session_manager import (
    SessionManager,
    SessionIdentity,
)


def create_test_user(
    user_id: int | None = 1,
    username: str = "roca_test",
    is_active: bool = True
) -> User:
    """Construye una entidad de usuario para las pruebas."""

    return User(
        id=user_id,
        username=username,
        password_hash="test_hash",
        is_active=is_active
    )


def test_initial_session():
    """Verifica que la sesión comienza sin usuario."""

    # Arrange y Act
    session = SessionManager()

    # Assert
    assert session.current_user is None
    assert session.is_authenticated is False


def test_start_session():
    """Verifica el inicio correcto de una sesión."""

    # Arrange
    session = SessionManager()
    user = create_test_user()

    # Act
    session.start(user)

    # Assert
    assert session.is_authenticated is True

    assert session.current_user == SessionIdentity(
        user_id=1,
        username="roca_test"
    )

    assert not hasattr(
        session.current_user,
        "password_hash"
    )


def test_end_session():
    """Verifica que el cierre elimina la identidad."""

    # Arrange
    session = SessionManager()
    session.start(create_test_user())

    # Act
    session.end()

    # Assert
    assert session.current_user is None
    assert session.is_authenticated is False


@pytest.mark.parametrize(
    "user_id,is_active",
    [
        (1, False),
        (None, True),
    ],
    ids=["inactive_user", "user_without_id"]
)
def test_invalid_session_user(user_id, is_active):
    """Rechaza usuarios no habilitados para una sesión."""

    # Arrange
    session = SessionManager()

    user = create_test_user(
        user_id=user_id,
        is_active=is_active
    )

    # Act y Assert
    with pytest.raises(ValueError):
        session.start(user)

    assert session.current_user is None
    assert session.is_authenticated is False


def test_switch_user_session():
    """Verifica el cambio de identidad entre sesiones."""

    # Arrange
    session = SessionManager()

    first_user = create_test_user(
        user_id=1,
        username="roca_test"
    )

    second_user = create_test_user(
        user_id=2,
        username="second_user"
    )

    # Act
    session.start(first_user)
    session.end()
    session.start(second_user)

    # Assert
    assert session.is_authenticated is True

    assert session.current_user == SessionIdentity(
        user_id=2,
        username="second_user"
    )
