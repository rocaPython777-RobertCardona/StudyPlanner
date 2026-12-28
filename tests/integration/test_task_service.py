"""Pruebas de integración del servicio de tareas académicas."""

from datetime import datetime, timedelta

import pytest

from application.services.task_service import TaskService
from application.services.session_manager import SessionManager
from application.exceptions import (
    TaskNotFoundError,
    SessionRequiredError,
    InvalidTaskDueDateError,
    CategoryNotFoundError,
)

from domain.entities.user import User
from domain.entities.category import Category
from domain.enums.task_status import TaskStatus
from domain.enums.task_priority import TaskPriority
from domain.exceptions.task_exceptions import (
    InvalidTaskValueError,
    InvalidTaskTransitionError,
)

from infrastructure.repositories.sqlalchemy_task_repository import (
    SQLAlchemyTaskRepository,
)

from infrastructure.repositories.sqlalchemy_category_repository import (
    SQLAlchemyCategoryRepository,
)


@pytest.fixture
def task_session(user_repository):
    """Proporciona una sesión autenticada para las pruebas."""

    user = user_repository.create(
        User(
            username="task_service_test",
            password_hash="test-only-hash",
        )
    )

    session = SessionManager()
    session.start(user)

    return session


@pytest.fixture
def task_service(database, task_session):
    """Proporciona un servicio de tareas configurado."""

    return TaskService(
        task_repository=SQLAlchemyTaskRepository(database),
        session_manager=task_session,
        category_repository=SQLAlchemyCategoryRepository(database),
    )


@pytest.fixture
def saved_task(task_service):
    """Crea una tarea mediante el servicio."""

    return task_service.create_task(
        title="Estudiar programación",
        due_date=datetime.now() + timedelta(days=1),
    )


def test_create_task(task_service, task_session):
    """Verifica la creación y consulta de tareas."""

    task = task_service.create_task(
        title="Estudiar Python",
        due_date=datetime.now() + timedelta(days=1),
    )

    assert task.id is not None
    assert task.user_id == task_session.current_user.user_id
    assert task.status == TaskStatus.PENDING

    stored_task = task_service.get_task(task.id)

    assert stored_task.title == "Estudiar Python"
    assert len(task_service.list_tasks()) == 1


def test_update_task(task_service, saved_task):
    """Verifica la edición de una tarea académica."""

    updated_task = task_service.update_task(
        task_id=saved_task.id,
        title="Estudiar principios SOLID",
        due_date=datetime.now() + timedelta(days=2),
        description="Repasar los cinco principios",
        priority=TaskPriority.HIGH,
    )

    assert updated_task.title == "Estudiar principios SOLID"
    assert updated_task.priority == TaskPriority.HIGH
    assert updated_task.updated_at is not None
    assert updated_task.created_at == saved_task.created_at

    stored_task = task_service.get_task(saved_task.id)

    assert stored_task.title == updated_task.title


def test_delete_task(task_service, saved_task):
    """Verifica la eliminación de una tarea."""

    task_service.delete_task(saved_task.id)

    with pytest.raises(TaskNotFoundError):
        task_service.get_task(saved_task.id)


def test_start_and_complete_task(task_service, saved_task):
    """Verifica las transiciones de estado."""

    started_task = task_service.start_task(saved_task.id)

    assert started_task.status == TaskStatus.IN_PROGRESS

    completed_task = task_service.complete_task(saved_task.id)

    assert completed_task.status == TaskStatus.COMPLETED

    stored_task = task_service.get_task(saved_task.id)

    assert stored_task.status == TaskStatus.COMPLETED


def test_cancel_task(task_service, saved_task):
    """Verifica la cancelación de una tarea."""

    cancelled_task = task_service.cancel_task(saved_task.id)

    assert cancelled_task.status == TaskStatus.CANCELLED


def test_task_not_found(task_service):
    """Verifica el manejo de tareas inexistentes."""

    with pytest.raises(TaskNotFoundError):
        task_service.get_task(9999)

    with pytest.raises(TaskNotFoundError):
        task_service.delete_task(9999)


def test_session_required(task_service, task_session):
    """Verifica que se requiera una sesión activa."""

    task_session.end()

    with pytest.raises(SessionRequiredError):
        task_service.list_tasks()

    with pytest.raises(SessionRequiredError):
        task_service.create_task(
            title="Tarea sin sesión",
            due_date=datetime.now() + timedelta(days=1),
        )


def test_task_owner_isolation(
    task_service,
    task_session,
    user_repository,
    saved_task,
):
    """Impide acceder a las tareas de otro usuario."""

    other_user = user_repository.create(
        User(
            username="other_service_user",
            password_hash="test-only-hash",
        )
    )

    task_session.end()
    task_session.start(other_user)

    assert task_service.list_tasks() == []

    with pytest.raises(TaskNotFoundError):
        task_service.get_task(saved_task.id)

    with pytest.raises(TaskNotFoundError):
        task_service.delete_task(saved_task.id)


def test_invalid_task_data(task_service):
    """Verifica la reutilización de las validaciones del dominio."""

    with pytest.raises(InvalidTaskValueError):
        task_service.create_task(
            title="",
            due_date=datetime.now() + timedelta(days=1),
        )


def test_invalid_task_transition(task_service, saved_task):
    """Verifica el rechazo de transiciones no permitidas."""

    task_service.cancel_task(saved_task.id)

    with pytest.raises(InvalidTaskTransitionError):
        task_service.complete_task(saved_task.id)


def test_create_task_with_past_due_date(task_service):
    """Impide registrar tareas con fechas límite pasadas."""

    with pytest.raises(InvalidTaskDueDateError):
        task_service.create_task(
            title="Tarea con fecha pasada",
            due_date=datetime.now() - timedelta(days=1),
        )

    assert task_service.list_tasks() == []


def test_multiple_tasks_same_date(task_service):
    """Permite registrar varias tareas en una misma fecha."""

    due_date = datetime.now() + timedelta(days=1)

    first_task = task_service.create_task(
        title="Estudiar Python",
        due_date=due_date,
        priority=TaskPriority.HIGH,
    )

    second_task = task_service.create_task(
        title="Estudiar SQL",
        due_date=due_date,
        priority=TaskPriority.MEDIUM,
    )

    third_task = task_service.create_task(
        title="Organizar documentación",
        due_date=due_date,
        priority=TaskPriority.LOW,
    )

    tasks = task_service.list_tasks()

    assert len(tasks) == 3

    assert len({
        first_task.id,
        second_task.id,
        third_task.id,
    }) == 3

    assert all(
        task.due_date == due_date
        for task in tasks
    )

    assert {task.priority for task in tasks} == {
        TaskPriority.HIGH,
        TaskPriority.MEDIUM,
        TaskPriority.LOW,
    }


def test_create_task_with_category(task_service, task_session, database):
    """Persiste una tarea asociada a una categoría propia."""

    repository = SQLAlchemyCategoryRepository(database)

    category = repository.create(
        Category(
            user_id=task_session.current_user.user_id,
            name="Programación",
        )
    )

    task = task_service.create_task(
        title="Estudiar Python",
        due_date=datetime.now() + timedelta(days=1),
        category_id=category.id,
    )

    assert task.category_id == category.id
    assert task_service.get_task(task.id).category_id == category.id


def test_update_task_category(
    task_service,
    task_session,
    database,
    saved_task,
):
    """Permite asignar, cambiar y retirar una categoría."""

    repository = SQLAlchemyCategoryRepository(database)
    user_id = task_session.current_user.user_id

    first = repository.create(
        Category(user_id=user_id, name="Programación")
    )

    second = repository.create(
        Category(user_id=user_id, name="Matemáticas")
    )

    for category_id in (first.id, second.id, None):

        updated = task_service.update_task(
            task_id=saved_task.id,
            title=saved_task.title,
            due_date=saved_task.due_date,
            description=saved_task.description,
            priority=saved_task.priority,
            category_id=category_id,
        )

        assert updated.category_id == category_id
        assert (
            task_service.get_task(saved_task.id).category_id
            == category_id
        )


def test_reject_foreign_category(
    task_service,
    user_repository,
    database,
    saved_task,
):
    """Impide asignar categorías pertenecientes a otro usuario."""

    other_user = user_repository.create(
        User(
            username="foreign_category_owner",
            password_hash="test-only-hash",
        )
    )

    category = SQLAlchemyCategoryRepository(database).create(
        Category(
            user_id=other_user.id,
            name="Categoría ajena",
        )
    )

    with pytest.raises(CategoryNotFoundError):

        task_service.create_task(
            title="Tarea con categoría ajena",
            due_date=datetime.now() + timedelta(days=1),
            category_id=category.id,
        )

    with pytest.raises(CategoryNotFoundError):

        task_service.update_task(
            task_id=saved_task.id,
            title=saved_task.title,
            due_date=saved_task.due_date,
            description=saved_task.description,
            priority=saved_task.priority,
            category_id=category.id,
        )

    assert len(task_service.list_tasks()) == 1
    assert task_service.get_task(saved_task.id).category_id is None


def test_reject_missing_category(task_service):
    """Impide asignar categorías inexistentes."""

    with pytest.raises(CategoryNotFoundError):

        task_service.create_task(
            title="Tarea con categoría inexistente",
            due_date=datetime.now() + timedelta(days=1),
            category_id=999999,
        )

    assert task_service.list_tasks() == []
