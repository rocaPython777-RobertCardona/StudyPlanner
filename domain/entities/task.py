from dataclasses import dataclass, field
from datetime import datetime

from domain.enums.task_status import TaskStatus
from domain.enums.task_priority import TaskPriority
from domain.exceptions.task_exceptions import (
    InvalidTaskTypeError,
    InvalidTaskValueError,
    InvalidTaskTransitionError,
)

@dataclass
class Task:
    """Representa una tarea académica dentro del dominio."""

    user_id: int
    title: str
    due_date: datetime

    id: int | None = None
    description: str | None = None
    category_id: int | None = None

    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.MEDIUM

    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        """Valida los atributos iniciales de la tarea académica."""

        if not isinstance(self.user_id, int) or isinstance(
            self.user_id, bool
        ):
            raise InvalidTaskTypeError(
                "El identificador del usuario debe ser entero."
            )

        if self.user_id <= 0:
            raise InvalidTaskValueError(
                "El identificador del usuario debe ser positivo."
            )

        if not isinstance(self.title, str):
            raise InvalidTaskTypeError(
                "El título debe ser una cadena de texto."
            )

        if not self.title.strip():
            raise InvalidTaskValueError(
                "El título de la tarea es obligatorio."
            )

        if not isinstance(self.due_date, datetime):
            raise InvalidTaskTypeError(
                "La fecha límite debe ser de tipo datetime."
            )

        if not isinstance(self.status, TaskStatus):
            raise InvalidTaskTypeError(
                "El estado debe ser de tipo TaskStatus."
            )

        if not isinstance(self.priority, TaskPriority):
            raise InvalidTaskTypeError(
                "La prioridad debe ser de tipo TaskPriority."
            )

    def start(self) -> None:
        """Inicia una tarea pendiente."""

        if self.status != TaskStatus.PENDING:
            raise InvalidTaskTransitionError(
                "Solo se pueden iniciar tareas pendientes."
            )

        self.status = TaskStatus.IN_PROGRESS
        self.updated_at = datetime.now()

    def complete(self) -> None:
        """Marca una tarea activa como completada."""

        if self.status not in (
            TaskStatus.PENDING,
            TaskStatus.IN_PROGRESS,
        ):
            raise InvalidTaskTransitionError(
                "Solo se pueden completar tareas activas."
            )

        self.status = TaskStatus.COMPLETED
        self.updated_at = datetime.now()

    def cancel(self) -> None:
        """Cancela una tarea activa."""

        if self.status not in (
            TaskStatus.PENDING,
            TaskStatus.IN_PROGRESS,
        ):
            raise InvalidTaskTransitionError(
                "Solo se pueden cancelar tareas activas."
            )

        self.status = TaskStatus.CANCELLED
        self.updated_at = datetime.now()

    def is_overdue(self) -> bool:
        """Determina si una tarea activa está vencida."""

        return (
            self.status in (
                TaskStatus.PENDING,
                TaskStatus.IN_PROGRESS,
            )
            and datetime.now() > self.due_date
        )