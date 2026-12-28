"""Entidad que representa una categoría académica."""

from dataclasses import dataclass

from domain.exceptions.category_exceptions import (
    InvalidCategoryTypeError,
    InvalidCategoryValueError,
)


@dataclass
class Category:
    """Representa una agrupación de tareas académicas."""

    user_id: int
    name: str

    id: int | None = None

    def __post_init__(self) -> None:
        """Valida los atributos iniciales de la categoría."""

        if not isinstance(self.user_id, int) or isinstance(
            self.user_id, bool
        ):
            raise InvalidCategoryTypeError(
                "El identificador del usuario debe ser entero."
            )

        if self.user_id <= 0:
            raise InvalidCategoryValueError(
                "El identificador del usuario debe ser positivo."
            )

        if not isinstance(self.name, str):
            raise InvalidCategoryTypeError(
                "El nombre debe ser una cadena de texto."
            )

        if not self.name.strip():
            raise InvalidCategoryValueError(
                "El nombre de la categoría es obligatorio."
            )

        self.name = self.name.strip()