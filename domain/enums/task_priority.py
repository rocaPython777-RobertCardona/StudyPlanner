from enum import Enum


class TaskPriority(str, Enum):
    """Representa los niveles de prioridad de una tarea académica."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"