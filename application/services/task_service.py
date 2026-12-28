"""Servicio encargado de gestionar las tareas académicas."""

from datetime import datetime

from domain.entities.task import Task
from domain.enums.task_priority import TaskPriority
from domain.repositories.task_repository import TaskRepository

from domain.repositories.category_repository import (
    CategoryRepository,
)

from application.services.session_manager import SessionManager
from application.exceptions import (
    TaskNotFoundError,
    SessionRequiredError,
    InvalidTaskDueDateError,
    CategoryNotFoundError,
)


class TaskService:
    """Coordina las operaciones de gestión de tareas académicas."""

    def __init__(
        self,
        task_repository: TaskRepository,
        session_manager: SessionManager,
        category_repository: CategoryRepository,
    ) -> None:

        self._task_repository = task_repository
        self._session_manager = session_manager
        self._category_repository = category_repository

    def _require_user_id(self) -> int:
        """Obtiene el identificador del usuario autenticado."""

        identity = self._session_manager.current_user

        if identity is None:
            raise SessionRequiredError(
                "Debes iniciar sesión para gestionar tareas."
            )

        return identity.user_id
    def _validate_category(
        self,
        category_id: int | None,
        user_id: int,
    ) -> None:
        """Valida que la categoría pertenezca al usuario."""

        if category_id is None:
            return

        if (
            not isinstance(category_id, int)
            or isinstance(category_id, bool)
            or category_id <= 0
        ):
            raise CategoryNotFoundError(
                "La categoría seleccionada no es válida."
            )

        category = self._category_repository.find_by_id(
            category_id,
            user_id,
        )

        if category is None:
            raise CategoryNotFoundError(
                "La categoría no existe o no pertenece al usuario."
            )

    def create_task(
        self,
        title: str,
        due_date: datetime,
        description: str | None = None,
        priority: TaskPriority = TaskPriority.MEDIUM,
        category_id: int | None = None,
    ) -> Task:
        """Crea y persiste una tarea académica."""

        task = Task(
            user_id=self._require_user_id(),
            title=title,
            due_date=due_date,
            description=description,
            priority=priority,
            category_id=category_id,
        )

        if task.due_date <= datetime.now():
            raise InvalidTaskDueDateError(
                "La fecha límite debe ser posterior a "
                "la fecha y hora actuales."
            )

        self._validate_category(
            task.category_id,
            task.user_id,
        )

        return self._task_repository.create(task)

    def get_task(self, task_id: int) -> Task:
        """Recupera una tarea del usuario autenticado."""

        task = self._task_repository.find_by_id(
            task_id,
            self._require_user_id(),
        )

        if task is None:
            raise TaskNotFoundError(
                "No se encontró la tarea seleccionada."
            )

        return task

    def list_tasks(self) -> list[Task]:
        """Recupera todas las tareas del usuario autenticado."""

        return self._task_repository.find_by_user_id(
            self._require_user_id()
        )

    def update_task(
        self,
        task_id: int,
        title: str,
        due_date: datetime,
        description: str | None,
        priority: TaskPriority,
        category_id: int | None = None,
    ) -> Task:
        """Actualiza los datos de una tarea académica."""

        current_task = self.get_task(task_id)

        self._validate_category(
            category_id,
            current_task.user_id,
        )

        task = Task(
            id=current_task.id,
            user_id=current_task.user_id,
            title=title,
            description=description,
            due_date=due_date,
            category_id=category_id,
            status=current_task.status,
            priority=priority,
            created_at=current_task.created_at,
            updated_at=datetime.now(),
        )

        return self._save_task(task)

    def delete_task(self, task_id: int) -> None:
        """Elimina una tarea del usuario autenticado."""

        deleted = self._task_repository.delete(
            task_id,
            self._require_user_id(),
        )

        if not deleted:
            raise TaskNotFoundError(
                "No se encontró la tarea que deseas eliminar."
            )

    def start_task(self, task_id: int) -> Task:
        """Inicia una tarea pendiente."""

        task = self.get_task(task_id)
        task.start()

        return self._save_task(task)

    def complete_task(self, task_id: int) -> Task:
        """Marca una tarea como completada."""

        task = self.get_task(task_id)
        task.complete()

        return self._save_task(task)

    def cancel_task(self, task_id: int) -> Task:
        """Cancela una tarea activa."""

        task = self.get_task(task_id)
        task.cancel()

        return self._save_task(task)

    def _save_task(self, task: Task) -> Task:
        """Persiste los cambios realizados sobre una tarea."""

        updated_task = self._task_repository.update(task)

        if updated_task is None:
            raise TaskNotFoundError(
                "No se pudo encontrar la tarea para actualizarla."
            )

        return updated_task