"""Pruebas unitarias de la entidad Category."""

import pytest

from domain.entities.category import Category

from domain.exceptions.category_exceptions import (
    InvalidCategoryTypeError,
    InvalidCategoryValueError,
)


def test_category_creation():
    """Verifica la creación de una categoría válida."""

    category = Category(
        user_id=1,
        name="Programación",
    )

    assert category.user_id == 1
    assert category.name == "Programación"
    assert category.id is None


def test_category_name_normalization():
    """Verifica la eliminación de espacios innecesarios."""

    category = Category(
        user_id=1,
        name="  Bases de datos  ",
    )

    assert category.name == "Bases de datos"


@pytest.mark.parametrize(
    "user_id",
    ["1", 1.5, True, None],
)
def test_invalid_category_user_id_type(user_id):
    """Rechaza identificadores con tipos incorrectos."""

    with pytest.raises(InvalidCategoryTypeError):
        Category(user_id=user_id, name="Matemáticas")


@pytest.mark.parametrize("user_id", [0, -1])
def test_invalid_category_user_id_value(user_id):
    """Rechaza identificadores no positivos."""

    with pytest.raises(InvalidCategoryValueError):
        Category(user_id=user_id, name="Matemáticas")


@pytest.mark.parametrize("name", [123, None])
def test_invalid_category_name_type(name):
    """Rechaza nombres con tipos incorrectos."""

    with pytest.raises(InvalidCategoryTypeError):
        Category(user_id=1, name=name)


@pytest.mark.parametrize("name", ["", "   "])
def test_invalid_category_name_value(name):
    """Rechaza nombres vacíos."""

    with pytest.raises(InvalidCategoryValueError):
        Category(user_id=1, name=name)