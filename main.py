from presentation.styles.theme_manager import ThemeManager

"""Punto de entrada y Composition Root de Study Planner."""

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtCore import QStandardPaths

from infrastructure.database.connection import DatabaseConnection
from infrastructure.database.initializer import DatabaseInitializer
from infrastructure.repositories.sqlalchemy_user_repository import (
    SQLAlchemyUserRepository,
)
from infrastructure.security.argon2_password_hasher import (
    Argon2PasswordHasher,
)

from application.services.auth_service import AuthService
from application.services.session_manager import SessionManager

from presentation.windows.login_window import LoginWindow
from presentation.windows.main_window import MainWindow

from infrastructure.repositories.sqlalchemy_task_repository import (
    SQLAlchemyTaskRepository,
)

from application.services.task_service import TaskService

from infrastructure.repositories.sqlalchemy_category_repository import (
    SQLAlchemyCategoryRepository,
)

from application.services.category_service import CategoryService


def main() -> int:
    """Inicializa y coordina la aplicación."""

    app = QApplication(sys.argv)

    app.setApplicationName("Study Planner")
    app.setQuitOnLastWindowClosed(False)

    ThemeManager.apply_light_theme(app)

    if getattr(sys, "frozen", False):
        data_directory = Path(
            QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppLocalDataLocation
            )
        ) / "data"

    else:
        project_root = Path(__file__).resolve().parent
        data_directory = project_root / "data"

    data_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    db_path = data_directory / "study_planner.db"

    db = DatabaseConnection(db_path)

    try:
        DatabaseInitializer(db).initialize()

        repository = SQLAlchemyUserRepository(db)

        hasher = Argon2PasswordHasher()

        auth_service = AuthService(
            user_repository=repository,
            password_hasher=hasher
        )

        session = SessionManager()

        task_repository = SQLAlchemyTaskRepository(db)

        category_repository = SQLAlchemyCategoryRepository(db)

        task_service = TaskService(
            task_repository=task_repository,
            session_manager=session,
            category_repository=category_repository,
        )

        category_service = CategoryService(
            category_repository=category_repository,
            task_repository=task_repository,
            session_manager=session,
        )

        login_window = None
        main_window = None

        def show_login() -> None:
            """Abre la ventana de autenticación."""

            nonlocal login_window

            login_window = LoginWindow(auth_service)

            login_window.finished.connect(
                handle_login_finished
            )

            login_window.open()

        def handle_login_finished(result: int) -> None:
            """Procesa el resultado de la autenticación."""

            nonlocal login_window, main_window

            user = login_window.authenticated_user

            login_window.deleteLater()
            login_window = None

            if result != QDialog.DialogCode.Accepted:
                app.quit()
                return

            if user is None:
                app.quit()
                return

            session.start(user)

            identity = session.current_user

            main_window = MainWindow(
                identity=identity,
                task_service=task_service,
                category_service=category_service,
            )

            main_window.logout_requested.connect(
                handle_logout
            )

            main_window.exit_requested.connect(
                handle_exit
            )

            main_window.show()

        def handle_logout() -> None:
            """Finaliza la sesión y regresa al login."""

            nonlocal main_window

            session.end()

            if main_window is not None:
                main_window.deleteLater()
                main_window = None

            show_login()

        def handle_exit() -> None:
            """Finaliza la sesión y cierra la aplicación."""

            session.end()
            app.quit()

        show_login()

        return app.exec()

    finally:
        db.engine.dispose()


if __name__ == "__main__":
    sys.exit(main())

