
"""Ventana gráfica de autenticación de usuarios."""
from PySide6.QtCore import Qt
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
        self._register_window: RegisterWindow | None = None

        self.setWindowTitle("Study Planner - Login")
        self.setMinimumSize(460, 480)
        self.resize(480, 520)

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self) -> None:
        """Construye y organiza los componentes gráficos."""

        # Encabezado
        self._title_label = QLabel("Study Planner")
        self._title_label.setObjectName("authTitle")
        self._title_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self._subtitle_label = QLabel(
            "Organiza tu vida académica"
        )

        self._subtitle_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self._subtitle_label.setObjectName("authSubtitle")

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
            "Ingresa tu contraseña"
        )

        self._password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        # Botones
        self._login_button = QPushButton("Iniciar sesión")
        self._login_button.setDefault(True)

        self._register_button = QPushButton("Crear cuenta")

        # Mensajes
        self._message_label = QLabel("")
        self._message_label.setWordWrap(True)
        self._message_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self._message_label.setStyleSheet("color: #B91C1C;")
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

        # Layout principal
        main_layout = QVBoxLayout()

        main_layout.setContentsMargins(36, 32, 36, 32)
        main_layout.setSpacing(16)

        main_layout.addStretch(1)

        main_layout.addLayout(header_layout)
        main_layout.addSpacing(12)

        main_layout.addLayout(form_layout)

        main_layout.addWidget(self._login_button)
        main_layout.addWidget(self._register_button)
        main_layout.addWidget(self._message_label)

        main_layout.addStretch(1)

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
        self._message_label.setStyleSheet("color: #B91C1C;")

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

        if self._register_window is not None:
            return

        self._register_window = RegisterWindow(
            self._auth_service
        )

        self._register_window.finished.connect(
            self._handle_register_finished
        )

        self.hide()

        self._register_window.open()

    def _handle_register_finished(self, result: int) -> None:
        """Procesa el resultado de la ventana de registro."""

        register_window = self._register_window

        if register_window is None:
            return

        if result == QDialog.DialogCode.Accepted:

            if register_window.registered_username is not None:
                self._username_input.setText(
                    register_window.registered_username
                )

            self._password_input.clear()

            self._message_label.setStyleSheet(
                "color: #15803D;"
            )

            self._message_label.setText(
                "Usuario registrado correctamente."
            )

        register_window.deleteLater()

        self._register_window = None

        self.show()
        self.raise_()
        self.activateWindow()

        self._password_input.setFocus()

