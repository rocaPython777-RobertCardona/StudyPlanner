
"""Excepciones propias de la capa de aplicación."""


class AuthenticationError(Exception):
    """Clase base para los errores de autenticación."""

    pass


class InvalidRegistrationDataError(AuthenticationError):
    """Indica que los datos de registro no son válidos."""

    pass


class UserAlreadyExistsError(AuthenticationError):
    """Indica que el nombre de usuario ya está registrado."""

    pass


class InvalidCredentialsError(AuthenticationError):
    """Indica que no se pudo autenticar al usuario."""

    pass


class TaskNotFoundError(Exception):
    """Indica que no se encontró la tarea del usuario."""

    pass


class SessionRequiredError(Exception):
    """Indica que la operación requiere una sesión activa."""

    pass

class InvalidTaskDueDateError(Exception):
    """Indica que la fecha límite de una nueva tarea es inválida."""

    pass
    