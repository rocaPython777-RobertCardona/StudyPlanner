
"""Ventana gráfica para el registro de nuevos usuarios."""

import logging

from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QFormLayout,
    QHBoxLayout,
)

from application.services.auth_service import AuthService
from application.exceptions import AuthenticationError


logger = logging.getLogger(__name__)


class RegisterWindow(QDialog):
    """Interfaz gráfica para el registro de usuarios.

    Captura los datos de registro y delega su validación
    y persistencia al servicio AuthService.

    Mantiene la presentación independiente de las
    tecnologías de persistencia y seguridad.
    """

    def __init__(self, auth_service: AuthService) -> None:
        """Inicializa la ventana y sus dependencias."""

        super().__init__()

        self._auth_service = auth_service
        self.registered_username: str | None = None

        self.setWindowTitle("Study Planner - Registro")
        self.setMinimumWidth(360)

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self) -> None:
        """Construye y organiza los componentes gráficos."""

        self._title_label = QLabel("Crear cuenta")

        self._username_input = QLineEdit()
        self._username_input.setPlaceholderText(
            "Ingresa tu usuario"
        )

        self._password_input = QLineEdit()
        self._password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self._confirm_password_input = QLineEdit()
        self._confirm_password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self._register_button = QPushButton("Registrarse")
        self._register_button.setDefault(True)

        self._cancel_button = QPushButton("Cancelar")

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

        form_layout.addRow(
            "Confirmar contraseña:",
            self._confirm_password_input
        )

        button_layout = QHBoxLayout()

        button_layout.addWidget(self._register_button)
        button_layout.addWidget(self._cancel_button)

        main_layout = QVBoxLayout()

        main_layout.addWidget(self._title_label)
        main_layout.addLayout(form_layout)
        main_layout.addLayout(button_layout)
        main_layout.addWidget(self._message_label)

        self.setLayout(main_layout)

        self._username_input.setFocus()

    def _connect_signals(self) -> None:
        """Conecta los eventos gráficos con sus métodos."""

        self._register_button.clicked.connect(
            self._handle_register
        )

        self._cancel_button.clicked.connect(
            self.reject
        )

    def _handle_register(self) -> None:
        """Procesa la solicitud de registro."""

        username = self._username_input.text()
        password = self._password_input.text()
        confirm_password = self._confirm_password_input.text()

        self._message_label.clear()

        if not username.strip() or not password or not confirm_password:
            self._message_label.setText(
                "Completa todos los campos."
            )
            return

        if password != confirm_password:
            self._message_label.setText(
                "Las contraseñas no coinciden."
            )
            self._confirm_password_input.clear()
            self._confirm_password_input.setFocus()
            return

        try:
            user = self._auth_service.register(
                username=username,
                password=password
            )

        except AuthenticationError as error:
            self._message_label.setText(str(error))

        except Exception as error:
            logger.error(
                "Error técnico de registro: %s",
                type(error).__name__
            )

            self._message_label.setText(
                "No fue posible registrar el usuario."
            )

        else:
            self.registered_username = user.username

            self._password_input.clear()
            self._confirm_password_input.clear()

            self.accept()
