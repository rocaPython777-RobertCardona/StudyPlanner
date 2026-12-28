"""Pruebas de integración del servicio de categorías."""

from datetime import datetime, timedelta

import pytest

from domain.entities.user import User
from domain.entities.task import Task

from application.services.category_service import CategoryService
from application.services.session_manager import SessionManager

from application.exceptions import (
    CategoryNotFoundError,
    CategoryAlreadyExistsError,
    CategoryInUseError,
    SessionRequiredError,
)

from infrastructure.repositories.sqlalchemy_category_repository import (
    SQLAlchemyCategoryRepository,
)

from infrastructure.repositories.sqlalchemy_task_repository import (
    SQLAlchemyTaskRepository,
)


@pytest.fixture
def category_session(user_repository):
    """Proporciona una sesión autenticada."""

    user = user_repository.create(
        User(
            username="category_service_test",
            password_hash="test-only-hash",
        )
    )

    session = SessionManager()
    session.start(user)

    return session


@pytest.fixture
def task_repository(database):
    """Proporciona un repositorio real de tareas."""

    return SQLAlchemyTaskRepository(database)


@pytest.fixture
def category_service(
    database,
    category_session,
    task_repository,
):
    """Proporciona un servicio de categorías configurado."""

    return CategoryService(
        category_repository=SQLAlchemyCategoryRepository(
            database
        ),
        task_repository=task_repository,
        session_manager=category_session,
    )


@pytest.fixture
def saved_category(category_service):
    """Crea una categoría para las pruebas."""

    return category_service.create_category(
        "Programación"
    )


def test_create_category(
    category_service,
    saved_category,
):
    """Verifica la creación y recuperación."""

    assert saved_category.id is not None

    assert category_service.get_category(
        saved_category.id
    ) == saved_category

    assert len(category_service.list_categories()) == 1


def test_update_category(
    category_service,
    saved_category,
):
    """Verifica la edición de una categoría."""

    updated = category_service.update_category(
        saved_category.id,
        "Programación Python",
    )

    assert updated.id == saved_category.id
    assert updated.name == "Programación Python"


def test_duplicate_category(
    category_service,
    saved_category,
):
    """Impide duplicados independientemente de mayúsculas."""

    with pytest.raises(CategoryAlreadyExistsError):

        category_service.create_category(
            " PROGRAMACIÓN "
        )


def test_duplicate_category_on_update(
    category_service,
    saved_category,
):
    """Impide generar duplicados mediante una edición."""

    other = category_service.create_category(
        "Matemáticas"
    )

    with pytest.raises(CategoryAlreadyExistsError):

        category_service.update_category(
            other.id,
            saved_category.name,
        )


def test_delete_empty_category(
    category_service,
    saved_category,
):
    """Permite eliminar categorías vacías."""

    category_service.delete_category(
        saved_category.id
    )

    assert category_service.list_categories() == []


def test_category_with_associated_tasks(
    category_service,
    task_repository,
    saved_category,
):
    """Impide eliminar categorías con tareas asociadas."""

    task = task_repository.create(
        Task(
            user_id=saved_category.user_id,
            title="Estudiar Python",
            due_date=datetime.now() + timedelta(days=1),
            category_id=saved_category.id,
        )
    )

    tasks = category_service.list_category_tasks(
        saved_category.id
    )

    assert len(tasks) == 1
    assert tasks[0].id == task.id

    with pytest.raises(CategoryInUseError):

        category_service.delete_category(
            saved_category.id
        )

    assert category_service.get_category(
        saved_category.id
    ) == saved_category


def test_category_owner_isolation(
    category_service,
    category_session,
    user_repository,
    saved_category,
):
    """Impide gestionar categorías de otros usuarios."""

    other_user = user_repository.create(
        User(
            username="other_category_service_user",
            password_hash="test-only-hash",
        )
    )

    category_session.end()
    category_session.start(other_user)

    assert category_service.list_categories() == []

    with pytest.raises(CategoryNotFoundError):

        category_service.get_category(
            saved_category.id
        )

    with pytest.raises(CategoryNotFoundError):

        category_service.update_category(
            saved_category.id,
            "Otro nombre",
        )

    with pytest.raises(CategoryNotFoundError):

        category_service.delete_category(
            saved_category.id
        )


def test_category_session_required(
    category_service,
    category_session,
):
    """Exige una sesión activa."""

    category_session.end()

    with pytest.raises(SessionRequiredError):

        category_service.list_categories()

    with pytest.raises(SessionRequiredError):

        category_service.create_category(
            "Matemáticas"
        )