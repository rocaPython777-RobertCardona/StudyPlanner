"""Pruebas de integración del servicio de tareas académicas."""

from datetime import datetime

import pytest

from application.services.task_service import TaskService
from application.services.session_manager import SessionManager
from application.exceptions import (
    TaskNotFoundError,
    SessionRequiredError,
)

from domain.entities.user import User
from domain.enums.task_status import TaskStatus
from domain.enums.task_priority import TaskPriority
from domain.exceptions.task_exceptions import (
    InvalidTaskValueError,
    InvalidTaskTransitionError,
)

from infrastructure.repositories.sqlalchemy_task_repository import (
    SQLAlchemyTaskRepository,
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
    )


@pytest.fixture
def saved_task(task_service):
    """Crea una tarea mediante el servicio."""

    return task_service.create_task(
        title="Estudiar programación",
        due_date=datetime(2027, 1, 15),
    )


def test_create_task(task_service, task_session):
    """Verifica la creación y consulta de tareas."""

    task = task_service.create_task(
        title="Estudiar Python",
        due_date=datetime(2027, 1, 15),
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
        due_date=datetime(2027, 1, 20),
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
            due_date=datetime(2027, 1, 15),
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
            due_date=datetime(2027, 1, 15),
        )


def test_invalid_task_transition(task_service, saved_task):
    """Verifica el rechazo de transiciones no permitidas."""

    task_service.cancel_task(saved_task.id)

    with pytest.raises(InvalidTaskTransitionError):
        task_service.complete_task(saved_task.id)