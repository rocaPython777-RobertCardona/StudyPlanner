class InvalidTaskTypeError(TypeError):
    """Indica que un atributo de la tarea tiene un tipo incorrecto."""

    pass


class InvalidTaskValueError(ValueError):
    """Indica que un atributo de la tarea tiene un valor inválido."""

    pass


class InvalidTaskTransitionError(ValueError):
    """Indica una transición de estado no permitida."""

    pass