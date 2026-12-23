from sqlalchemy import select

from domain.entities.user import User
from domain.repositories.user_repository import UserRepository
from infrastructure.database.connection import DatabaseConnection
from infrastructure.database.models.user_model import UserModel


class SQLAlchemyUserRepository(UserRepository):
    def __init__(self, database: DatabaseConnection) -> None:
        self._database = database

    def find_by_username(self, username: str) -> User | None:
        with self._database.create_session() as session:
            statement = select(UserModel).where(UserModel.username == username)

            model = session.scalars(statement).one_or_none()

            if model is None:
                return None

            return self._to_entity(model)

    def create(self, user: User) -> User:
        with self._database.create_session() as session:
            model = UserModel(
                username=user.username,
                password_hash=user.password_hash,
                is_active=user.is_active,
            )

            session.add(model)
            session.commit()
            session.refresh(model)

            return self._to_entity(model)

    @staticmethod
    def _to_entity(model: UserModel) -> User:
        return User(
            id=model.id,
            username=model.username,
            password_hash=model.password_hash,
            is_active=model.is_active,
        )
