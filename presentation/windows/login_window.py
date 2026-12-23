
"""Ventana gráfica de autenticación de usuarios."""

import logging

from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QFormLayout,
)

from application.services.auth_service import AuthService
from application.exceptions import InvalidCredentialsError
from domain.entities.user import User
from presentation.windows.register_window import RegisterWindow


logger = logging.getLogger(__name__)


class LoginWindow(QDialog):
    """Interfaz gráfica para el inicio de sesión.

    Captura las credenciales del usuario y delega su
    validación al servicio AuthService.

    No realiza operaciones directas de persistencia
    ni procesamiento criptográfico.
    """

    def __init__(self, auth_service: AuthService) -> None:
        """Inicializa la ventana y sus dependencias."""

        super().__init__()

        self._auth_service = auth_service

        self.authenticated_user: User | None = None

        self.setWindowTitle("Study Planner - Login")
        self.setMinimumWidth(360)

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self) -> None:
        """Construye y organiza los componentes gráficos."""

        self._title_label = QLabel("Study Planner")

        self._username_input = QLineEdit()
        self._username_input.setPlaceholderText(
            "Ingresa tu usuario"
        )

        self._password_input = QLineEdit()
        self._password_input.setPlaceholderText(
            "Ingresa tu contraseña"
        )
        self._password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self._login_button = QPushButton("Iniciar sesión")
        self._login_button.setDefault(True)
        self._register_button = QPushButton("Crear cuenta")
        self._message_label = QLabel("")
        self._message_label.setWordWrap(True)
        self._message_label.setStyleSheet("color: #DC2626;")

        form_layout = QFormLayout()

        form_layout.addRow(
            "Usuario:", self._username_input
        )

        form_layout.addRow(
            "Contraseña:", self._password_input
        )

        main_layout = QVBoxLayout()

        main_layout.addWidget(self._title_label)
        main_layout.addLayout(form_layout)
        main_layout.addWidget(self._login_button)
        main_layout.addWidget(self._register_button)
        main_layout.addWidget(self._message_label)

        self.setLayout(main_layout)

        self._username_input.setFocus()

    def _connect_signals(self) -> None:
        """Conecta los eventos gráficos con sus métodos."""

        self._login_button.clicked.connect(
            self._handle_login
        )

        self._register_button.clicked.connect(
            self._open_register_window
        )

    def _handle_login(self) -> None:
        """Procesa la solicitud de inicio de sesión."""

        username = self._username_input.text()
        password = self._password_input.text()

        self._message_label.clear()

        if not username.strip() or not password:
            self._message_label.setText(
                "Completa todos los campos."
            )
            return

        try:
            self.authenticated_user = self._auth_service.login(
                username=username,
                password=password
            )

        except InvalidCredentialsError as error:
            self._message_label.setText(str(error))
            self._password_input.clear()
            self._password_input.setFocus()

        except Exception as error:
            logger.error(
                "Error técnico de autenticación: %s",
                type(error).__name__
            )

            self._message_label.setText(
                "No fue posible iniciar sesión."
            )

            self._password_input.clear()

        else:
            self._password_input.clear()
            self.accept()

    
    def _open_register_window(self) -> None:
        """Abre la ventana de registro de usuarios."""

        register_window = RegisterWindow(
            self._auth_service
        )

        result = register_window.exec()

        if result == QDialog.DialogCode.Accepted:

            if register_window.registered_username is not None:
                self._username_input.setText(
                    register_window.registered_username
                )

            self._password_input.clear()

            self._message_label.setStyleSheet(
                "color: #16A34A;"
            )

            self._message_label.setText(
                "Usuario registrado correctamente."
            )

            self._password_input.setFocus()

