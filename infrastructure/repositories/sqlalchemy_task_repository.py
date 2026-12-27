from sqlalchemy import select

from domain.entities.task import Task
from domain.enums.task_status import TaskStatus
from domain.enums.task_priority import TaskPriority
from domain.repositories.task_repository import TaskRepository

from infrastructure.database.connection import DatabaseConnection
from infrastructure.database.models.task_model import TaskModel


class SQLAlchemyTaskRepository(TaskRepository):
    """Implementa la persistencia de tareas mediante SQLAlchemy."""

    def __init__(self, database: DatabaseConnection) -> None:
        self._database = database

    def create(self, task: Task) -> Task:
        with self._database.create_session() as session:
            model = TaskModel(
                user_id=task.user_id,
                title=task.title,
                description=task.description,
                due_date=task.due_date,
                category_id=task.category_id,
                status=task.status.value,
                priority=task.priority.value,
                created_at=task.created_at,
                updated_at=task.updated_at,
            )

            session.add(model)
            session.commit()
            session.refresh(model)

            return self._to_entity(model)

    def find_by_id(
        self, task_id: int, user_id: int
    ) -> Task | None:
        with self._database.create_session() as session:
            statement = select(TaskModel).where(
                TaskModel.id == task_id,
                TaskModel.user_id == user_id,
            )

            model = session.scalars(statement).one_or_none()

            if model is None:
                return None

            return self._to_entity(model)

    def find_by_user_id(self, user_id: int) -> list[Task]:
        with self._database.create_session() as session:
            statement = select(TaskModel).where(
                TaskModel.user_id == user_id
            )

            models = session.scalars(statement).all()

            return [self._to_entity(model) for model in models]

    def update(self, task: Task) -> Task | None:
        if task.id is None:
            return None

        with self._database.create_session() as session:
            statement = select(TaskModel).where(
                TaskModel.id == task.id,
                TaskModel.user_id == task.user_id,
            )

            model = session.scalars(statement).one_or_none()

            if model is None:
                return None

            model.title = task.title
            model.description = task.description
            model.due_date = task.due_date
            model.category_id = task.category_id
            model.status = task.status.value
            model.priority = task.priority.value
            model.updated_at = task.updated_at

            session.commit()
            session.refresh(model)

            return self._to_entity(model)

    def delete(self, task_id: int, user_id: int) -> bool:
        with self._database.create_session() as session:
            statement = select(TaskModel).where(
                TaskModel.id == task_id,
                TaskModel.user_id == user_id,
            )

            model = session.scalars(statement).one_or_none()

            if model is None:
                return False

            session.delete(model)
            session.commit()

            return True

    @staticmethod
    def _to_entity(model: TaskModel) -> Task:
        return Task(
            id=model.id,
            user_id=model.user_id,
            title=model.title,
            description=model.description,
            due_date=model.due_date,
            category_id=model.category_id,
            status=TaskStatus(model.status),
            priority=TaskPriority(model.priority),
            created_at=model.created_at,
            updated_at=model.updated_at,
        )