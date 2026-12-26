from datetime import datetime, timedelta

import pytest

from domain.entities.task import Task
from domain.enums.task_status import TaskStatus
from domain.enums.task_priority import TaskPriority
from domain.exceptions.task_exceptions import (
    InvalidTaskTypeError,
    InvalidTaskValueError,
    InvalidTaskTransitionError,
)


def test_task_creation_success():
    """Verifica la creación correcta de una tarea académica."""

    task = Task(
        user_id=1,
        title="Estudiar programación",
        due_date=datetime(2027, 1, 15),
    )

    assert task.user_id == 1
    assert task.title == "Estudiar programación"
    assert task.due_date == datetime(2027, 1, 15)


def test_task_default_values():
    """Verifica los valores predeterminados de una tarea."""

    task = Task(
        user_id=1,
        title="Estudiar programación",
        due_date=datetime(2027, 1, 15),
    )

    assert task.id is None
    assert task.description is None
    assert task.category_id is None
    assert task.status == TaskStatus.PENDING
    assert task.priority == TaskPriority.MEDIUM
    assert isinstance(task.created_at, datetime)
    assert task.updated_at is None


@pytest.mark.parametrize("user_id", ["1", 1.5, True, None])
def test_invalid_user_id_type(user_id):
    """Verifica el rechazo de identificadores con tipos inválidos."""

    with pytest.raises(InvalidTaskTypeError):
        Task(
            user_id=user_id,
            title="Estudiar programación",
            due_date=datetime(2027, 1, 15),
        )


@pytest.mark.parametrize("user_id", [0, -1])
def test_invalid_user_id_value(user_id):
    """Verifica el rechazo de identificadores no positivos."""

    with pytest.raises(InvalidTaskValueError):
        Task(
            user_id=user_id,
            title="Estudiar programación",
            due_date=datetime(2027, 1, 15),
        )


@pytest.mark.parametrize("title", [123, None])
def test_invalid_title_type(title):
    """Verifica el rechazo de títulos con tipos incorrectos."""

    with pytest.raises(InvalidTaskTypeError):
        Task(
            user_id=1,
            title=title,
            due_date=datetime(2027, 1, 15),
        )


@pytest.mark.parametrize("title", ["", "   "])
def test_invalid_title_value(title):
    """Verifica el rechazo de títulos vacíos."""

    with pytest.raises(InvalidTaskValueError):
        Task(
            user_id=1,
            title=title,
            due_date=datetime(2027, 1, 15),
        )


def test_invalid_due_date():
    """Verifica el rechazo de una fecha límite incorrecta."""

    with pytest.raises(InvalidTaskTypeError):
        Task(
            user_id=1,
            title="Estudiar programación",
            due_date="2027-01-15",
        )


def test_invalid_status():
    """Verifica el rechazo de un estado incorrecto."""

    with pytest.raises(InvalidTaskTypeError):
        Task(
            user_id=1,
            title="Estudiar programación",
            due_date=datetime(2027, 1, 15),
            status="pending",
        )


def test_invalid_priority():
    """Verifica el rechazo de una prioridad incorrecta."""

    with pytest.raises(InvalidTaskTypeError):
        Task(
            user_id=1,
            title="Estudiar programación",
            due_date=datetime(2027, 1, 15),
            priority="medium",
        )

def test_start_task():
    """Verifica el inicio de una tarea pendiente."""

    task = Task(
        user_id=1,
        title="Estudiar programación",
        due_date=datetime.now() + timedelta(days=1),
    )

    task.start()

    assert task.status == TaskStatus.IN_PROGRESS
    assert isinstance(task.updated_at, datetime)


@pytest.mark.parametrize("status", [
    TaskStatus.IN_PROGRESS,
    TaskStatus.COMPLETED,
    TaskStatus.CANCELLED,
])
def test_invalid_start_task(status):
    """Verifica que solo se puedan iniciar tareas pendientes."""

    task = Task(
        user_id=1,
        title="Estudiar programación",
        due_date=datetime.now(),
        status=status,
    )

    with pytest.raises(InvalidTaskTransitionError):
        task.start()

    assert task.status == status
    assert task.updated_at is None

@pytest.mark.parametrize("status", [
    TaskStatus.PENDING,
    TaskStatus.IN_PROGRESS,
])
def test_complete_task(status):
    """Verifica que una tarea activa pueda completarse."""

    task = Task(
        user_id=1,
        title="Estudiar programación",
        due_date=datetime.now(),
        status=status,
    )

    task.complete()

    assert task.status == TaskStatus.COMPLETED
    assert isinstance(task.updated_at, datetime)


@pytest.mark.parametrize("status", [
    TaskStatus.COMPLETED,
    TaskStatus.CANCELLED,
])
def test_invalid_complete_task(status):
    """Verifica el rechazo de transiciones inválidas."""

    task = Task(
        user_id=1,
        title="Estudiar programación",
        due_date=datetime.now(),
        status=status,
    )

    with pytest.raises(InvalidTaskTransitionError):
        task.complete()

    assert task.status == status
    assert task.updated_at is None

@pytest.mark.parametrize("status", [
    TaskStatus.PENDING,
    TaskStatus.IN_PROGRESS,
])
def test_cancel_task(status):
    """Verifica que una tarea activa pueda cancelarse."""

    task = Task(
        user_id=1,
        title="Estudiar programación",
        due_date=datetime.now(),
        status=status,
    )

    task.cancel()

    assert task.status == TaskStatus.CANCELLED
    assert isinstance(task.updated_at, datetime)


@pytest.mark.parametrize("status", [
    TaskStatus.COMPLETED,
    TaskStatus.CANCELLED,
])
def test_invalid_cancel_task(status):
    """Verifica que una tarea finalizada no pueda cancelarse."""

    task = Task(
        user_id=1,
        title="Estudiar programación",
        due_date=datetime.now(),
        status=status,
    )

    with pytest.raises(InvalidTaskTransitionError):
        task.cancel()

    assert task.status == status
    assert task.updated_at is None


@pytest.mark.parametrize("status, days, expected", [
    (TaskStatus.PENDING, -1, True),
    (TaskStatus.IN_PROGRESS, -1, True),
    (TaskStatus.PENDING, 1, False),
    (TaskStatus.IN_PROGRESS, 1, False),
    (TaskStatus.COMPLETED, -1, False),
    (TaskStatus.CANCELLED, -1, False),
])
def test_is_overdue(status, days, expected):
    """Verifica si una tarea está vencida sin modificarla."""

    task = Task(
        user_id=1,
        title="Estudiar programación",
        due_date=datetime.now() + timedelta(days=days),
        status=status,
    )

    assert task.is_overdue() is expected
    assert task.status == status
    assert task.updated_at is None