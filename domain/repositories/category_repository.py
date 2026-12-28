"""Contrato de persistencia de categorías académicas."""

from abc import ABC, abstractmethod

from domain.entities.category import Category


class CategoryRepository(ABC):
    """Define las operaciones de persistencia de categorías."""

    @abstractmethod
    def create(self, category: Category) -> Category:
        """Persiste una nueva categoría."""

        pass

    @abstractmethod
    def find_by_id(
        self,
        category_id: int,
        user_id: int,
    ) -> Category | None:
        """Recupera una categoría perteneciente al usuario."""

        pass

    @abstractmethod
    def find_by_user_id(
        self,
        user_id: int,
    ) -> list[Category]:
        """Recupera las categorías del usuario."""

        pass

    @abstractmethod
    def update(
        self,
        category: Category,
    ) -> Category | None:
        """Actualiza una categoría existente."""

        pass

    @abstractmethod
    def delete(
        self,
        category_id: int,
        user_id: int,
    ) -> bool:
        """Elimina una categoría perteneciente al usuario."""

        pass