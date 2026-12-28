"""Pruebas de integración del repositorio de categorías."""

import pytest

from sqlalchemy.exc import IntegrityError

from domain.entities.user import User
from domain.entities.category import Category

from infrastructure.repositories.sqlalchemy_category_repository import (
    SQLAlchemyCategoryRepository,
)


@pytest.fixture
def category_repository(database):
    """Proporciona un repositorio real de categorías."""

    return SQLAlchemyCategoryRepository(database)


@pytest.fixture
def category_user(user_repository):
    """Crea un usuario propietario de categorías."""

    return user_repository.create(
        User(
            username="category_test",
            password_hash="test-only-hash",
        )
    )


@pytest.fixture
def saved_category(category_repository, category_user):
    """Crea una categoría para las pruebas."""

    return category_repository.create(
        Category(
            user_id=category_user.id,
            name="Programación",
        )
    )


def test_create_category(
    category_repository,
    saved_category,
):
    """Verifica la creación y persistencia."""

    assert saved_category.id is not None

    stored = category_repository.find_by_id(
        saved_category.id,
        saved_category.user_id,
    )

    assert stored == saved_category


def test_list_categories(
    category_repository,
    category_user,
    saved_category,
):
    """Recupera las categorías del usuario."""

    category_repository.create(
        Category(
            user_id=category_user.id,
            name="Matemáticas",
        )
    )

    categories = category_repository.find_by_user_id(
        category_user.id
    )

    assert len(categories) == 2


def test_update_category(
    category_repository,
    saved_category,
):
    """Verifica la actualización de una categoría."""

    saved_category.name = "Programación Python"

    updated = category_repository.update(
        saved_category
    )

    assert updated is not None
    assert updated.id == saved_category.id
    assert updated.name == "Programación Python"


def test_delete_category(
    category_repository,
    saved_category,
):
    """Verifica la eliminación de una categoría."""

    assert category_repository.delete(
        saved_category.id,
        saved_category.user_id,
    )

    assert category_repository.find_by_id(
        saved_category.id,
        saved_category.user_id,
    ) is None


def test_duplicate_category(
    category_repository,
    saved_category,
):
    """Verifica la restricción de unicidad."""

    with pytest.raises(IntegrityError):

        category_repository.create(
            Category(
                user_id=saved_category.user_id,
                name=saved_category.name,
            )
        )


def test_category_owner_isolation(
    category_repository,
    user_repository,
    saved_category,
):
    """Garantiza el aislamiento entre usuarios."""

    other_user = user_repository.create(
        User(
            username="other_category_user",
            password_hash="test-only-hash",
        )
    )

    assert category_repository.find_by_id(
        saved_category.id,
        other_user.id,
    ) is None

    assert category_repository.find_by_user_id(
        other_user.id
    ) == []

    assert not category_repository.delete(
        saved_category.id,
        other_user.id,
    )

    # Otro usuario puede utilizar el mismo nombre.
    other_category = category_repository.create(
        Category(
            user_id=other_user.id,
            name=saved_category.name,
        )
    )

    assert other_category.id != saved_category.id