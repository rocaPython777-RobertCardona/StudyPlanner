from infrastructure.database.base import Base
from infrastructure.database.connection import DatabaseConnection
from infrastructure.database.models.user_model import UserModel
from infrastructure.database.models.task_model import TaskModel
from infrastructure.database.models.category_model import CategoryModel


class DatabaseInitializer:
    def __init__(self, database: DatabaseConnection) -> None:
        self._database = database

    def initialize(self) -> None:
        Base.metadata.create_all(bind=self._database.engine)
