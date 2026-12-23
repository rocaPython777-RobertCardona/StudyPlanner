
"""Gestiona la identidad del usuario autenticado."""

from dataclasses import dataclass

from domain.entities.user import User


@dataclass(frozen=True)
class SessionIdentity:
    """Representa la identidad del usuario en la sesión.

    Conserva únicamente los datos necesarios para
    identificar al usuario autenticado.
    """

    user_id: int
    username: str


class SessionManager:
    """Administra el ciclo de vida de la sesión.

    Mantiene la identidad del usuario autenticado
    durante la ejecución de la aplicación, sin
    almacenar su contraseña ni su hash criptográfico.
    """

    def __init__(self) -> None:
        """Inicializa una sesión sin usuario autenticado."""

        self._current_user: SessionIdentity | None = None

    @property
    def current_user(self) -> SessionIdentity | None:
        """Devuelve la identidad del usuario actual."""

        return self._current_user

    @property
    def is_authenticated(self) -> bool:
        """Indica si existe una sesión activa."""

        return self._current_user is not None

    def start(self, user: User) -> None:
        """Inicia una sesión para un usuario autenticado."""

        if user.id is None or not user.is_active:
            raise ValueError(
                "El usuario no puede iniciar una sesión."
            )

        self._current_user = SessionIdentity(
            user_id=user.id,
            username=user.username
        )

    def end(self) -> None:
        """Finaliza la sesión actual."""

        self._current_user = None
