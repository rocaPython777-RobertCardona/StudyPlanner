"""Excepciones relacionadas con las entidades de categoría."""


class InvalidCategoryTypeError(TypeError):
    """Indica que un atributo tiene un tipo incorrecto."""

    pass


class InvalidCategoryValueError(ValueError):
    """Indica que un atributo tiene un valor inválido."""

    pass