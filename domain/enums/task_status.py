from enum import Enum


class TaskStatus(str, Enum):
    """Representa los posibles estados de una tarea académica."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"