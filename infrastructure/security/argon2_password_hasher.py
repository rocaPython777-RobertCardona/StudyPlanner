
"""Implementación del contrato PasswordHasher mediante Argon2id."""

from argon2 import PasswordHasher as Argon2Hasher
from argon2.exceptions import VerifyMismatchError

from domain.security.password_hasher import PasswordHasher


class Argon2PasswordHasher(PasswordHasher):
    """Implementación concreta del hashing de contraseñas.

    Utiliza el algoritmo Argon2id para generar y verificar
    hashes de contraseñas de manera segura.

    Encapsula la dependencia externa argon2-cffi y cumple
    el contrato PasswordHasher definido en el dominio.
    """

    def __init__(self) -> None:
        """Inicializa el componente criptográfico de Argon2."""
        self._hasher = Argon2Hasher()

    def hash(self, password: str) -> str:
        """Genera un hash seguro de la contraseña.

        Args:
            password: Contraseña original del usuario.

        Returns:
            Hash codificado que incluye el algoritmo,
            sus parámetros y el salt generado.
        """
        return self._hasher.hash(password)

    def verify(
        self,
        password: str,
        password_hash: str
    ) -> bool:
        """Verifica una contraseña frente al hash almacenado.

        Args:
            password: Contraseña ingresada por el usuario.
            password_hash: Hash almacenado previamente.

        Returns:
            True si la contraseña coincide.
            False si la contraseña es incorrecta.

        Raises:
            InvalidHashError: Si el hash es inválido.
            VerificationError: Si ocurre otro error
                durante la verificación.
        """
        try:
            return self._hasher.verify(
                password_hash,
                password
            )
        except VerifyMismatchError:
            return False
