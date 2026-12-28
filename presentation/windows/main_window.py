"""Ventana principal de Study Planner."""

from PySide6.QtCore import Signal, Qt, QLocale, QDate
from PySide6.QtGui import QCloseEvent, QColor, QTextCharFormat
from application.services.task_service import TaskService
from domain.enums.task_status import TaskStatus
from domain.enums.task_priority import TaskPriority
from presentation.windows.task_dialog import TaskDialog
from domain.entities.task import Task

from PySide6.QtWidgets import (
    QDialog,
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QButtonGroup,
    QCalendarWidget,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
)

from application.services.session_manager import SessionIdentity

from collections.abc import Callable

from application.exceptions import (
    TaskNotFoundError,
    SessionRequiredError,
)

from domain.exceptions.task_exceptions import (
    InvalidTaskTransitionError,
)

from presentation.windows.academic_calendar import AcademicCalendar

class MainWindow(QMainWindow):
    """Ventana principal del usuario autenticado.

    Organiza la navegación y presenta los módulos
    académicos de Study Planner.
    """

    logout_requested = Signal()
    exit_requested = Signal()

    def __init__(self,identity: 
        SessionIdentity,task_service: 
        TaskService,
    ) -> None:
        """Inicializa la ventana principal."""

        super().__init__()

        self._identity = identity
        self._task_service = task_service
        self._logging_out = False

        self.setWindowTitle("Study Planner")
        self.setMinimumSize(900, 680)
        self.resize(1100, 860)

        self._setup_ui()
        self._connect_signals()
        self._refresh_tasks()

    def _setup_ui(self) -> None:
        """Construye la estructura general del dashboard."""

        central_widget = QWidget()

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Contenedor de páginas
        self._pages = QStackedWidget()

        self._pages.addWidget(
            self._build_dashboard()
        )

        self._pages.addWidget(
            self._build_pending_page("Mis tareas")
        )

        self._pages.addWidget(
            self._build_pending_page("Categorías")
        )

        # Menú lateral
        sidebar = self._build_sidebar()

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self._pages, 1)

        self.setCentralWidget(central_widget)

    def _build_sidebar(self) -> QFrame:
        """Construye el menú lateral de navegación."""

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        sidebar_layout = QVBoxLayout(sidebar)

        sidebar_layout.setContentsMargins(18, 28, 18, 24)
        sidebar_layout.setSpacing(12)

        brand_label = QLabel("Study Planner")
        brand_label.setObjectName("sidebarBrand")

        sidebar_layout.addWidget(brand_label)
        sidebar_layout.addSpacing(24)

        # Grupo de botones de navegación
        self._navigation_group = QButtonGroup(self)
        self._navigation_group.setExclusive(True)

        navigation_items = [
            "Inicio",
            "Mis tareas",
            "Categorías",
        ]

        for index, name in enumerate(navigation_items):

            button = QPushButton(name)

            button.setObjectName("navButton")
            button.setCheckable(True)

            self._navigation_group.addButton(
                button,
                index
            )

            sidebar_layout.addWidget(button)

            if index == 0:
                button.setChecked(True)

        sidebar_layout.addStretch()

        # Información del usuario
        user_label = QLabel(self._identity.username)

        user_label.setTextFormat(
            Qt.TextFormat.PlainText
        )

        user_label.setWordWrap(True)
        user_label.setObjectName("sidebarUser")

        sidebar_layout.addWidget(user_label)

        # Cierre de sesión
        self._logout_button = QPushButton(
            "Cerrar sesión"
        )

        self._logout_button.setObjectName(
            "logoutButton"
        )

        sidebar_layout.addWidget(self._logout_button)

        return sidebar

    def _build_dashboard(self) -> QWidget:
        """Construye la página de inicio."""

        dashboard = QWidget()

        dashboard_layout = QVBoxLayout(dashboard)

        dashboard_layout.setContentsMargins(
            28, 24, 28, 24
        )

        dashboard_layout.setSpacing(18)

        # Encabezado
        welcome_label = QLabel(
            f"¡Bienvenido, {self._identity.username}!"
        )

        welcome_label.setTextFormat(
            Qt.TextFormat.PlainText
        )

        welcome_label.setObjectName("dashboardTitle")
        welcome_label.setWordWrap(True)

        dashboard_layout.addWidget(welcome_label)

        # Calendario académico
        calendar_title = QLabel("Calendario académico")

        calendar_title.setObjectName("sectionTitle")

        dashboard_layout.addWidget(calendar_title)

        self._calendar = AcademicCalendar()

        self._calendar.setObjectName("academicCalendar")

        self._calendar.setLocale(
            QLocale("es_CO")
        )

        self._calendar.setSelectedDate(
            QDate.currentDate()
        )

        self._calendar.setGridVisible(True)

        self._calendar.setMinimumHeight(360)

        dashboard_layout.addWidget(self._calendar, 1)

        dashboard_layout.addWidget(
            self._calendar.build_legend()
        )

        # Fecha seleccionada
        self._selected_date_label = QLabel("")

        self._selected_date_label.setObjectName(
            "sectionTitle"
        )

        dashboard_layout.addWidget(
            self._selected_date_label
        )

        self._update_selected_date()

        # Área reservada para tareas
        tasks_panel = QFrame()
        tasks_panel.setObjectName("contentPanel")

        tasks_layout = QVBoxLayout(tasks_panel)

        tasks_layout.setContentsMargins(
            20, 20, 20, 20
        )

        tasks_title = QLabel("Tareas del día")
        tasks_title.setObjectName("sectionTitle")

        self._tasks_message = QLabel(
            "No hay tareas para la fecha seleccionada."
        )

        self._tasks_message.setWordWrap(True)

        self._task_list = QListWidget()

        self._task_list.setObjectName("dailyTaskList")
        self._task_list.setMaximumHeight(140)

        tasks_header = QHBoxLayout()

        self._new_task_button = QPushButton("+ Nueva tarea")

        tasks_header.addWidget(tasks_title)
        tasks_header.addStretch()
        tasks_header.addWidget(self._new_task_button)

        tasks_layout.addLayout(tasks_header)
        tasks_layout.addWidget(self._tasks_message)
        tasks_layout.addWidget(self._task_list)
        actions_layout = QHBoxLayout()

        self._edit_task_button = QPushButton("Editar")
        self._start_task_button = QPushButton("Iniciar")
        self._complete_task_button = QPushButton("Completar")
        self._cancel_task_button = QPushButton("Cancelar")
        self._delete_task_button = QPushButton("Eliminar")

        self._task_action_buttons = (
            self._edit_task_button,
            self._start_task_button,
            self._complete_task_button,
            self._cancel_task_button,
            self._delete_task_button,
        )

        for button in self._task_action_buttons:
            button.setEnabled(False)
            actions_layout.addWidget(button)

        tasks_layout.addLayout(actions_layout)

        dashboard_layout.addWidget(tasks_panel)

        return dashboard

    def _build_pending_page(self, title: str) -> QWidget:
        """Construye una página provisional."""

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        title_label = QLabel(title)
        title_label.setObjectName("dashboardTitle")

        message_label = QLabel(
            "Módulo pendiente de implementación."
        )

        layout.addWidget(title_label)
        layout.addWidget(message_label)
        layout.addStretch()

        return page

    def _update_selected_date(self) -> None:
        """Actualiza la fecha seleccionada del calendario."""

        selected_date = self._calendar.selectedDate()

        formatted_date = selected_date.toString(
            "dd/MM/yyyy"
        )

        self._selected_date_label.setText(
            f"Fecha seleccionada: {formatted_date}"
        )
    def _refresh_tasks(self) -> None:
        """Carga las tareas correspondientes a la fecha seleccionada."""

        selected_date = self._calendar.selectedDate().toPython()

        tasks = self._task_service.list_tasks()
        self._refresh_calendar_indicators(tasks)

        daily_tasks = [
            task for task in tasks
            if task.due_date.date() == selected_date
        ]

        status_labels = {
            TaskStatus.PENDING: "Pendiente",
            TaskStatus.IN_PROGRESS: "En progreso",
            TaskStatus.COMPLETED: "Completada",
            TaskStatus.CANCELLED: "Cancelada",
        }

        priority_labels = {
            TaskPriority.LOW: "Baja",
            TaskPriority.MEDIUM: "Media",
            TaskPriority.HIGH: "Alta",
        }

        self._task_list.clear()

        for task in daily_tasks:
            status = status_labels[task.status]
            priority = priority_labels[task.priority]

            item = QListWidgetItem(
                f"{task.title} | {status} | Prioridad: {priority}"
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                task.id,
            )

            self._task_list.addItem(item)

        self._tasks_message.setVisible(
            not daily_tasks
        )

    def _refresh_calendar_indicators(
        self,
        tasks: list[Task],
    ) -> None:
        """Actualiza los indicadores visuales del calendario."""

        self._calendar.set_tasks(tasks)

    def _open_task_dialog(self) -> None:
        """Abre el formulario de creación de tareas."""

        dialog = TaskDialog(
            task_service=self._task_service,
            selected_date=self._calendar.selectedDate(),
            parent=self,
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            if self._calendar.selectedDate() != dialog.selected_date:
                self._calendar.setSelectedDate(
                    dialog.selected_date
                )
            else:
                self._refresh_tasks()

    def _selected_task_id(self) -> int | None:
        """Obtiene el identificador de la tarea seleccionada."""

        items = self._task_list.selectedItems()

        if not items:
            return None

        return items[0].data(Qt.ItemDataRole.UserRole)

    def _update_task_buttons(self) -> None:
        """Actualiza la disponibilidad de los controles."""

        has_selection = self._selected_task_id() is not None

        for button in self._task_action_buttons:
            button.setEnabled(has_selection)

    def _edit_selected_task(self) -> None:
        """Abre el formulario de edición."""

        task_id = self._selected_task_id()

        if task_id is None:
            return

        try:
            task = self._task_service.get_task(task_id)

        except (
            TaskNotFoundError,
            SessionRequiredError,
        ) as error:
            QMessageBox.warning(self, "Advertencia", str(error))
            return

        dialog = TaskDialog(
            task_service=self._task_service,
            selected_date=self._calendar.selectedDate(),
            parent=self,
            task=task,
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            if self._calendar.selectedDate() != dialog.selected_date:
                self._calendar.setSelectedDate(dialog.selected_date)
            else:
                self._refresh_tasks()

    def _change_task_status(
        self,
        action: Callable[[int], Task],
    ) -> None:
        """Ejecuta una operación de cambio de estado."""

        task_id = self._selected_task_id()

        if task_id is None:
            return

        try:
            action(task_id)

        except (
            TaskNotFoundError,
            SessionRequiredError,
            InvalidTaskTransitionError,
        ) as error:
            QMessageBox.warning(self, "Advertencia", str(error))
            return

        self._refresh_tasks()

    def _delete_selected_task(self) -> None:
        """Elimina la tarea seleccionada previa confirmación."""

        task_id = self._selected_task_id()

        if task_id is None:
            return

        result = QMessageBox.question(
            self,
            "Eliminar tarea",
            "¿Deseas eliminar esta tarea?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if result != QMessageBox.StandardButton.Yes:
            return

        try:
            self._task_service.delete_task(task_id)

        except (
            TaskNotFoundError,
            SessionRequiredError,
        ) as error:
            QMessageBox.warning(self, "Advertencia", str(error))
            return

        self._refresh_tasks()

    def _connect_signals(self) -> None:
        """Conecta los eventos de la ventana."""

        self._navigation_group.idClicked.connect(
            self._pages.setCurrentIndex
        )

        self._calendar.selectionChanged.connect(
            self._update_selected_date
        )

        self._calendar.selectionChanged.connect(
            self._refresh_tasks
        )

        self._logout_button.clicked.connect(
            self._handle_logout
        )

        self._new_task_button.clicked.connect(
            self._open_task_dialog
        )

        self._task_list.itemSelectionChanged.connect(
            self._update_task_buttons
        )

        self._edit_task_button.clicked.connect(
            self._edit_selected_task
        )

        self._start_task_button.clicked.connect(
            lambda: self._change_task_status(
                self._task_service.start_task
            )
        )

        self._complete_task_button.clicked.connect(
            lambda: self._change_task_status(
                self._task_service.complete_task
            )
        )

        self._cancel_task_button.clicked.connect(
            lambda: self._change_task_status(
                self._task_service.cancel_task
            )
        )

        self._delete_task_button.clicked.connect(
            self._delete_selected_task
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
