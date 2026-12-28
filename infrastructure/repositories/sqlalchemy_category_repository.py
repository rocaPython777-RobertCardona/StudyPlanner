"""Repositorio SQLAlchemy de categorías académicas."""

from sqlalchemy import select

from domain.entities.category import Category
from domain.repositories.category_repository import (
    CategoryRepository,
)

from infrastructure.database.connection import DatabaseConnection
from infrastructure.database.models.category_model import (
    CategoryModel,
)


class SQLAlchemyCategoryRepository(CategoryRepository):
    """Implementa la persistencia de categorías."""

    def __init__(self, database: DatabaseConnection) -> None:

        self._database = database

    def create(self, category: Category) -> Category:

        with self._database.create_session() as session:

            model = CategoryModel(
                user_id=category.user_id,
                name=category.name,
            )

            session.add(model)
            session.commit()
            session.refresh(model)

            return self._to_entity(model)

    def find_by_id(
        self,
        category_id: int,
        user_id: int,
    ) -> Category | None:

        with self._database.create_session() as session:

            statement = select(CategoryModel).where(
                CategoryModel.id == category_id,
                CategoryModel.user_id == user_id,
            )

            model = session.scalars(statement).one_or_none()

            if model is None:
                return None

            return self._to_entity(model)

    def find_by_user_id(
        self,
        user_id: int,
    ) -> list[Category]:

        with self._database.create_session() as session:

            statement = (
                select(CategoryModel)
                .where(CategoryModel.user_id == user_id)
                .order_by(CategoryModel.name)
            )

            models = session.scalars(statement).all()

            return [
                self._to_entity(model)
                for model in models
            ]

    def update(
        self,
        category: Category,
    ) -> Category | None:

        if category.id is None:
            return None

        with self._database.create_session() as session:

            statement = select(CategoryModel).where(
                CategoryModel.id == category.id,
                CategoryModel.user_id == category.user_id,
            )

            model = session.scalars(statement).one_or_none()

            if model is None:
                return None

            model.name = category.name

            session.commit()
            session.refresh(model)

            return self._to_entity(model)

    def delete(
        self,
        category_id: int,
        user_id: int,
    ) -> bool:

        with self._database.create_session() as session:

            statement = select(CategoryModel).where(
                CategoryModel.id == category_id,
                CategoryModel.user_id == user_id,
            )

            model = session.scalars(statement).one_or_none()

            if model is None:
                return False

            session.delete(model)
            session.commit()

            return True

    @staticmethod
    def _to_entity(model: CategoryModel) -> Category:
        """Convierte el modelo ORM en una entidad del dominio."""

        return Category(
            id=model.id,
            user_id=model.user_id,
            name=model.name,
        )