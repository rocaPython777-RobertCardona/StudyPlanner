"""Servicio de gestión de categorías académicas."""

from domain.entities.category import Category
from domain.entities.task import Task

from domain.repositories.category_repository import (
    CategoryRepository,
)

from domain.repositories.task_repository import TaskRepository

from application.services.session_manager import SessionManager

from application.exceptions import (
    CategoryNotFoundError,
    CategoryAlreadyExistsError,
    CategoryInUseError,
    SessionRequiredError,
)


class CategoryService:
    """Coordina las operaciones de gestión de categorías."""

    def __init__(
        self,
        category_repository: CategoryRepository,
        task_repository: TaskRepository,
        session_manager: SessionManager,
    ) -> None:

        self._category_repository = category_repository
        self._task_repository = task_repository
        self._session_manager = session_manager

    def _require_user_id(self) -> int:
        """Obtiene el identificador del usuario autenticado."""

        identity = self._session_manager.current_user

        if identity is None:
            raise SessionRequiredError(
                "Debes iniciar sesión para gestionar categorías."
            )

        return identity.user_id

    def _validate_unique_name(
        self,
        category: Category,
    ) -> None:
        """Impide nombres duplicados para un mismo usuario."""

        categories = self._category_repository.find_by_user_id(
            category.user_id
        )

        for current in categories:

            if current.id == category.id:
                continue

            if current.name.casefold() == category.name.casefold():

                raise CategoryAlreadyExistsError(
                    "Ya existe una categoría con ese nombre."
                )

    def create_category(self, name: str) -> Category:
        """Crea y persiste una nueva categoría."""

        category = Category(
            user_id=self._require_user_id(),
            name=name,
        )

        self._validate_unique_name(category)

        return self._category_repository.create(category)

    def list_categories(self) -> list[Category]:
        """Recupera las categorías del usuario autenticado."""

        return self._category_repository.find_by_user_id(
            self._require_user_id()
        )

    def get_category(
        self,
        category_id: int,
    ) -> Category:
        """Recupera una categoría del usuario autenticado."""

        category = self._category_repository.find_by_id(
            category_id,
            self._require_user_id(),
        )

        if category is None:
            raise CategoryNotFoundError(
                "No se encontró la categoría seleccionada."
            )

        return category

    def update_category(
        self,
        category_id: int,
        name: str,
    ) -> Category:
        """Actualiza el nombre de una categoría existente."""

        current = self.get_category(category_id)

        category = Category(
            id=current.id,
            user_id=current.user_id,
            name=name,
        )

        self._validate_unique_name(category)

        updated = self._category_repository.update(
            category
        )

        if updated is None:
            raise CategoryNotFoundError(
                "No se pudo actualizar la categoría."
            )

        return updated

    def list_category_tasks(
        self,
        category_id: int,
    ) -> list[Task]:
        """Recupera las tareas asociadas a una categoría."""

        category = self.get_category(category_id)

        tasks = self._task_repository.find_by_user_id(
            category.user_id
        )

        return [
            task
            for task in tasks
            if task.category_id == category.id
        ]

    def delete_category(
        self,
        category_id: int,
    ) -> None:
        """Elimina una categoría que no tenga tareas asociadas."""

        category = self.get_category(category_id)

        if self.list_category_tasks(category_id):

            raise CategoryInUseError(
                "No se puede eliminar una categoría "
                "que contiene tareas asociadas."
            )

        deleted = self._category_repository.delete(
            category_id,
            category.user_id,
        )

        if not deleted:
            raise CategoryNotFoundError(
                "No se pudo eliminar la categoría."
            )