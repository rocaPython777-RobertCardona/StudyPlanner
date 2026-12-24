
"""Ventana gráfica para el registro de nuevos usuarios."""
from PySide6.QtCore import Qt
import logging

from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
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
        self.setMinimumSize(460, 560)
        self.resize(480, 620)

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self) -> None:
        """Construye y organiza los componentes gráficos."""

        # Encabezado
        self._title_label = QLabel("Crear cuenta")
        self._title_label.setObjectName("authTitle")
        self._title_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self._subtitle_label = QLabel(
            "Comienza a organizar tus estudios"
        )

        self._subtitle_label.setObjectName("authSubtitle")
        self._subtitle_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        # Usuario
        username_label = QLabel("Usuario")

        self._username_input = QLineEdit()
        self._username_input.setPlaceholderText(
            "Ingresa tu usuario"
        )

        # Contraseña
        password_label = QLabel("Contraseña")

        self._password_input = QLineEdit()
        self._password_input.setPlaceholderText(
            "Crea tu contraseña"
        )

        self._password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        # Confirmación de contraseña
        confirm_password_label = QLabel(
            "Confirmar contraseña"
        )

        self._confirm_password_input = QLineEdit()
        self._confirm_password_input.setPlaceholderText(
            "Repite tu contraseña"
        )

        self._confirm_password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        # Botones
        self._register_button = QPushButton("Registrarse")
        self._register_button.setDefault(True)

        self._cancel_button = QPushButton("Cancelar")
        self._cancel_button.setAutoDefault(False)

        # Mensajes
        self._message_label = QLabel("")
        self._message_label.setWordWrap(True)

        self._message_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self._message_label.setStyleSheet(
            "color: #B91C1C;"
        )

        self._message_label.setMinimumHeight(24)

        # Layout del encabezado
        header_layout = QVBoxLayout()
        header_layout.setSpacing(8)

        header_layout.addWidget(self._title_label)
        header_layout.addWidget(self._subtitle_label)

        # Layout del formulario
        form_layout = QVBoxLayout()
        form_layout.setSpacing(8)

        form_layout.addWidget(username_label)
        form_layout.addWidget(self._username_input)

        form_layout.addSpacing(8)

        form_layout.addWidget(password_label)
        form_layout.addWidget(self._password_input)

        form_layout.addSpacing(8)

        form_layout.addWidget(confirm_password_label)
        form_layout.addWidget(
            self._confirm_password_input
        )

        # Layout principal
        main_layout = QVBoxLayout()

        main_layout.setContentsMargins(36, 32, 36, 32)
        main_layout.setSpacing(16)

        main_layout.addStretch(1)

        main_layout.addLayout(header_layout)
        main_layout.addSpacing(12)

        main_layout.addLayout(form_layout)

        main_layout.addWidget(self._register_button)
        main_layout.addWidget(self._cancel_button)
        main_layout.addWidget(self._message_label)

        main_layout.addStretch(1)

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
