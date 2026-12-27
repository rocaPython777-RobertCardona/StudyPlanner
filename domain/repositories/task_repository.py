from abc import ABC, abstractmethod

from domain.entities.task import Task


class TaskRepository(ABC):
    """Define el contrato de persistencia de las tareas académicas."""

    @abstractmethod
    def create(self, task: Task) -> Task:
        pass

    @abstractmethod
    def find_by_id(self, task_id: int, user_id: int) -> Task | None:
        pass

    @abstractmethod
    def find_by_user_id(self, user_id: int) -> list[Task]:
        pass

    @abstractmethod
    def update(self, task: Task) -> Task | None:
        pass

    @abstractmethod
    def delete(self, task_id: int, user_id: int) -> bool:
        pass