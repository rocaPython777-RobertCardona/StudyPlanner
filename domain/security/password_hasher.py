
"""Define el contrato abstracto para la seguridad de contraseñas."""

from abc import ABC, abstractmethod


class PasswordHasher(ABC):
    """Contrato abstracto para generar y verificar hashes
    de contraseñas.
    """

    @abstractmethod
    def hash(self, password: str) -> str:
        """Genera un hash seguro de la contraseña.

        Args:
            password: Contraseña original del usuario.

        Returns:
            Hash de la contraseña.
        """
        raise NotImplementedError

    @abstractmethod
    def verify(
        self,
        password: str,
        password_hash: str
    ) -> bool:
        """Verifica una contraseña frente a un hash almacenado.

        Args:
            password: Contraseña ingresada por el usuario.
            password_hash: Hash almacenado previamente.

        Returns:
            True si la contraseña coincide; False si no.
        """
        raise NotImplementedError
