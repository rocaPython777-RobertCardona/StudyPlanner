
"""Servicio encargado del registro y autenticación de usuarios."""

from domain.entities.user import User
from domain.repositories.user_repository import UserRepository
from domain.security.password_hasher import PasswordHasher

from application.exceptions import (
    InvalidRegistrationDataError,
    UserAlreadyExistsError,
    InvalidCredentialsError,
)


class AuthService:
    """Coordina las operaciones de registro y autenticación.

    Utiliza los contratos UserRepository y PasswordHasher
    mediante inyección de dependencias, manteniendo la
    lógica de autenticación independiente de las tecnologías
    de persistencia y seguridad utilizadas.
    """

    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher
    ) -> None:
        """Inicializa las dependencias del servicio."""

        self._user_repository = user_repository
        self._password_hasher = password_hasher

    def register(
        self,
        username: str,
        password: str
    ) -> User:
        """Registra un nuevo usuario en la aplicación.

        Args:
            username: Nombre del usuario.
            password: Contraseña original.

        Returns:
            Usuario creado y persistido.

        Raises:
            InvalidRegistrationDataError:
                Si los datos de registro no son válidos.
            UserAlreadyExistsError:
                Si el nombre de usuario ya está registrado.
        """

        username = username.strip()

        if not username or not password:
            raise InvalidRegistrationDataError(
                "El usuario y la contraseña son obligatorios."
            )

        existing_user = self._user_repository.find_by_username(
            username
        )

        if existing_user is not None:
            raise UserAlreadyExistsError(
                "El nombre de usuario ya está registrado."
            )

        password_hash = self._password_hasher.hash(password)

        user = User(
            id=None,
            username=username,
            password_hash=password_hash,
            is_active=True
        )

        return self._user_repository.create(user)

    def login(
        self,
        username: str,
        password: str
    ) -> User:
        """Autentica un usuario mediante sus credenciales.

        Args:
            username: Nombre del usuario.
            password: Contraseña ingresada.

        Returns:
            Usuario autenticado.

        Raises:
            InvalidCredentialsError:
                Si las credenciales son incorrectas o
                el usuario no se encuentra activo.
        """

        username = username.strip()

        user = self._user_repository.find_by_username(
            username
        )

        if user is None or not user.is_active:
            raise InvalidCredentialsError(
                "Credenciales incorrectas."
            )

        is_valid = self._password_hasher.verify(
            password,
            user.password_hash
        )

        if not is_valid:
            raise InvalidCredentialsError(
                "Credenciales incorrectas."
            )

        return user
