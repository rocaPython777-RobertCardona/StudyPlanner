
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
    