
"""Prueba manual de la ventana gráfica de autenticación."""

from pathlib import Path
from tempfile import TemporaryDirectory

from PySide6.QtWidgets import QApplication, QDialog

from infrastructure.database.connection import DatabaseConnection
from infrastructure.database.initializer import DatabaseInitializer
from infrastructure.repositories.sqlalchemy_user_repository import (
    SQLAlchemyUserRepository,
)
from infrastructure.security.argon2_password_hasher import (
    Argon2PasswordHasher,
)

from application.services.auth_service import AuthService
from presentation.windows.login_window import LoginWindow


def main() -> None:
    """Prepara y ejecuta la prueba gráfica."""

    app = QApplication([])

    with TemporaryDirectory() as temp_dir:

        db_path = Path(temp_dir) / "test_login.db"

        db = DatabaseConnection(db_path)

        try:
            DatabaseInitializer(db).initialize()

            repository = SQLAlchemyUserRepository(db)

            hasher = Argon2PasswordHasher()

            auth_service = AuthService(
                user_repository=repository,
                password_hasher=hasher
            )

            auth_service.register(
                username="roca_test",
                password="StudyPlanner123"
            )

            window = LoginWindow(auth_service)

            result = window.exec()

            if result == QDialog.DialogCode.Accepted:
                user = window.authenticated_user

                if user is not None:
                    print(
                        f"Usuario autenticado: {user.username}"
                    )

            else:
                print("Inicio de sesión cancelado.")

        finally:
            db.engine.dispose()


if __name__ == "__main__":
    main()
