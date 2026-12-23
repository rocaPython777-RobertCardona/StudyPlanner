
"""Ventana principal de Study Planner."""

from PySide6.QtCore import Signal, Qt

from PySide6.QtGui import QCloseEvent

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
)

from application.services.session_manager import SessionIdentity


class MainWindow(QMainWindow):
    """Ventana principal del usuario autenticado.

    Presenta las funcionalidades principales del sistema
    y permite solicitar el cierre de la sesión.
    """

    logout_requested = Signal()
    exit_requested = Signal()

    def __init__(self, identity: SessionIdentity) -> None:
        """Inicializa la ventana con la identidad del usuario."""

        super().__init__()

        self._identity = identity
        self._logging_out = False

        self.setWindowTitle("Study Planner")
        self.resize(1000, 750)

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self) -> None:
        """Construye los componentes gráficos principales."""

        self._welcome_label = QLabel(
            f"Bienvenido, {self._identity.username}"
        )

        self._welcome_label.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self._user_id_label = QLabel(
            f"Usuario ID: {self._identity.user_id}"
        )

        self._logout_button = QPushButton("Cerrar sesión")

        header_layout = QHBoxLayout()

        header_layout.addWidget(self._welcome_label)
        header_layout.addStretch()
        header_layout.addWidget(self._logout_button)

        main_layout = QVBoxLayout()

        main_layout.addLayout(header_layout)
        main_layout.addWidget(self._user_id_label)
        main_layout.addStretch()

        central_widget = QWidget()

        central_widget.setLayout(main_layout)

        self.setCentralWidget(central_widget)

    def _connect_signals(self) -> None:
        """Conecta los eventos de la interfaz."""

        self._logout_button.clicked.connect(
            self._handle_logout
        )

    def _handle_logout(self) -> None:
        """Solicita finalizar la sesión del usuario."""

        self._logging_out = True

        self.close()

    def closeEvent(self, event: QCloseEvent) -> None:
        """Diferencia el logout del cierre de la aplicación."""

        super().closeEvent(event)

        if event.isAccepted():

            if self._logging_out:
                self.logout_requested.emit()

            else:
                self.exit_requested.emit()

