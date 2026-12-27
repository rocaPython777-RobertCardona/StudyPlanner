"""Pruebas de integración del repositorio de tareas."""

from datetime import datetime

import pytest

from domain.entities.task import Task
from domain.entities.user import User
from domain.enums.task_status import TaskStatus
from domain.enums.task_priority import TaskPriority

from infrastructure.repositories.sqlalchemy_task_repository import (
    SQLAlchemyTaskRepository,
)


@pytest.fixture
def task_repository(database):
    """Proporciona un repositorio real de tareas."""

    return SQLAlchemyTaskRepository(database)


@pytest.fixture
def task_owner(user_repository):
    """Crea un usuario propietario para las pruebas."""

    return user_repository.create(
        User(
            username="task_owner_test",
            password_hash="test-only-hash",
        )
    )


@pytest.fixture
def saved_task(task_repository, task_owner):
    """Crea y persiste una tarea de prueba."""

    return task_repository.create(
        Task(
            user_id=task_owner.id,
            title="Estudiar programación",
            due_date=datetime(2027, 1, 15),
            description="Repasar los pilares de POO",
        )
    )


def test_create_task(task_repository, saved_task):
    """Verifica la creación y persistencia de una tarea."""

    assert saved_task.id is not None

    stored_task = task_repository.find_by_id(
        saved_task.id,
        saved_task.user_id,
    )

    assert stored_task is not None
    assert stored_task.title == "Estudiar programación"
    assert stored_task.description == "Repasar los pilares de POO"
    assert stored_task.status == TaskStatus.PENDING
    assert stored_task.priority == TaskPriority.MEDIUM
    assert stored_task.due_date == datetime(2027, 1, 15)


def test_find_by_user_id(task_repository, saved_task):
    """Verifica la consulta de tareas por usuario."""

    tasks = task_repository.find_by_user_id(
        saved_task.user_id
    )

    assert len(tasks) == 1
    assert tasks[0].id == saved_task.id


def test_update_task(task_repository, saved_task):
    """Verifica la actualización de una tarea."""

    saved_task.title = "Estudiar principios SOLID"
    saved_task.complete()

    updated_task = task_repository.update(saved_task)

    assert updated_task is not None
    assert updated_task.title == "Estudiar principios SOLID"
    assert updated_task.status == TaskStatus.COMPLETED
    assert updated_task.updated_at is not None

    stored_task = task_repository.find_by_id(
        saved_task.id,
        saved_task.user_id,
    )

    assert stored_task is not None
    assert stored_task.status == TaskStatus.COMPLETED
    assert stored_task.title == "Estudiar principios SOLID"


def test_delete_task(task_repository, saved_task):
    """Verifica la eliminación de una tarea."""

    deleted = task_repository.delete(
        saved_task.id,
        saved_task.user_id,
    )

    assert deleted is True

    assert task_repository.find_by_id(
        saved_task.id,
        saved_task.user_id,
    ) is None


def test_task_not_found(task_repository, task_owner):
    """Verifica la búsqueda de una tarea inexistente."""

    assert task_repository.find_by_id(
        9999,
        task_owner.id,
    ) is None

    assert task_repository.delete(
        9999,
        task_owner.id,
    ) is False


def test_task_owner_isolation(
    task_repository,
    user_repository,
    saved_task,
):
    """Verifica el aislamiento de tareas entre usuarios."""

    other_user = user_repository.create(
        User(
            username="other_user_test",
            password_hash="test-only-hash",
        )
    )

    assert task_repository.find_by_id(
        saved_task.id,
        other_user.id,
    ) is None

    assert task_repository.find_by_user_id(
        other_user.id
    ) == []

    saved_task.user_id = other_user.id

    assert task_repository.update(saved_task) is None

    assert task_repository.delete(
        saved_task.id,
        other_user.id,
    ) is False