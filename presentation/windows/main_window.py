"""Ventana principal de Study Planner."""

from PySide6.QtCore import Signal, Qt, QLocale, QDate
from application.services.task_service import TaskService
from application.services.category_service import CategoryService
from domain.enums.task_status import TaskStatus
from domain.enums.task_priority import TaskPriority
from presentation.windows.task_dialog import TaskDialog
from domain.entities.task import Task
from domain.entities.category import Category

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
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QGridLayout,
    QScrollArea,
    QInputDialog,
)

from PySide6.QtGui import (
    QCloseEvent,
    QColor,
    QTextCharFormat,
    QBrush,
)

from application.services.session_manager import SessionIdentity

from collections.abc import Callable

from application.exceptions import (
    TaskNotFoundError,
    SessionRequiredError,
    CategoryNotFoundError,
    CategoryAlreadyExistsError,
    CategoryInUseError,
)

from domain.exceptions.category_exceptions import (
    InvalidCategoryTypeError,
    InvalidCategoryValueError,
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

    def __init__(
        self,
        identity: SessionIdentity,
        task_service: TaskService,
        category_service: CategoryService,
    ) -> None:
        """Inicializa la ventana principal."""

        super().__init__()

        self._identity = identity
        self._task_service = task_service
        self._category_service = category_service
        self._selected_category_id: int | None = None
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
            self._build_tasks_page()
        )

        self._pages.addWidget(
            self._build_categories_page()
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

    def _build_tasks_page(self) -> QWidget:
        """Construye la vista general de tareas académicas."""

        page = QWidget()
        layout = QVBoxLayout(page)

        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        # Encabezado.
        header = QHBoxLayout()

        title = QLabel("Mis tareas")
        title.setObjectName("dashboardTitle")

        self._all_new_task_button = QPushButton(
            "+ Nueva tarea"
        )

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self._all_new_task_button)

        layout.addLayout(header)

        # Tarjetas de resumen.
        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(12)

        self._task_summary_labels = {}

        summaries = [
            (TaskStatus.PENDING, "Pendientes", "#2563EB"),
            (TaskStatus.IN_PROGRESS, "En progreso", "#D97706"),
            (TaskStatus.COMPLETED, "Completadas", "#16A34A"),
        ]

        for status, name, color in summaries:

            card = QFrame()
            card.setObjectName("contentPanel")

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(18, 14, 18, 14)

            title_label = QLabel(name)
            title_label.setObjectName("sectionTitle")

            count_label = QLabel("0")
            count_label.setStyleSheet(
                f"font-size: 28px;"
                f"font-weight: bold;"
                f"color: {color};"
            )

            self._task_summary_labels[status] = count_label

            card_layout.addWidget(title_label)
            card_layout.addWidget(count_label)

            summary_layout.addWidget(card)

        layout.addLayout(summary_layout)

        # Panel principal.
        tasks_panel = QFrame()
        tasks_panel.setObjectName("contentPanel")

        tasks_layout = QVBoxLayout(tasks_panel)
        tasks_layout.setContentsMargins(18, 18, 18, 18)
        tasks_layout.setSpacing(14)

        self._all_tasks_table = QTableWidget()

        self._all_tasks_table.setColumnCount(4)

        self._all_tasks_table.setHorizontalHeaderLabels(
            ["Tarea", "Fecha límite", "Prioridad", "Estado"]
        )

        self._all_tasks_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self._all_tasks_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self._all_tasks_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self._all_tasks_table.setAlternatingRowColors(True)
        self._all_tasks_table.setShowGrid(False)
        self._all_tasks_table.setMinimumHeight(250)

        self._all_tasks_table.verticalHeader().setVisible(False)
        self._all_tasks_table.verticalHeader().setDefaultSectionSize(44)

        table_header = self._all_tasks_table.horizontalHeader()

        table_header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )

        for column in (1, 2, 3):
            table_header.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.ResizeToContents,
            )

        tasks_layout.addWidget(self._all_tasks_table, 1)

        # Controles de gestión.
        actions_layout = QHBoxLayout()

        self._all_task_action_buttons = tuple(
            QPushButton(name)
            for name in (
                "Editar",
                "Iniciar",
                "Completar",
                "Cancelar",
                "Eliminar",
            )
        )

        for button in self._all_task_action_buttons:
            button.setEnabled(False)
            actions_layout.addWidget(button)

        tasks_layout.addLayout(actions_layout)

        layout.addWidget(tasks_panel, 1)

        return page

    def _build_categories_page(self) -> QWidget:
        """Construye la vista de categorías académicas."""

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        header = QHBoxLayout()

        title = QLabel("Categorías")
        title.setObjectName("dashboardTitle")

        self._new_category_button = QPushButton("+ Nueva categoría")

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self._new_category_button)

        layout.addLayout(header)

        self._categories_message = QLabel(
            "No hay categorías registradas."
        )
        self._categories_message.setWordWrap(True)
        layout.addWidget(self._categories_message)

        # Tarjetas desplazables de categorías.
        cards_scroll = QScrollArea()
        cards_scroll.setWidgetResizable(True)
        cards_scroll.setFrameShape(QFrame.Shape.NoFrame)
        cards_scroll.setMinimumHeight(200)

        cards_container = QWidget()

        self._category_grid = QGridLayout(cards_container)
        self._category_grid.setContentsMargins(0, 0, 0, 0)
        self._category_grid.setHorizontalSpacing(12)
        self._category_grid.setVerticalSpacing(12)
        self._category_grid.setColumnStretch(0, 1)
        self._category_grid.setColumnStretch(1, 1)
        self._category_grid.setAlignment(Qt.AlignmentFlag.AlignTop)

        self._category_cards: dict[int, QPushButton] = {}

        cards_scroll.setWidget(cards_container)

        layout.addWidget(cards_scroll, 1)

        # Tareas de la categoría seleccionada.
        panel = QFrame()
        panel.setObjectName("contentPanel")

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(18, 18, 18, 18)
        panel_layout.setSpacing(14)

        self._category_tasks_title = QLabel("Tareas de la categoría")
        self._category_tasks_title.setObjectName("sectionTitle")
        self._category_tasks_title.setTextFormat(Qt.TextFormat.PlainText)
        self._category_tasks_title.setWordWrap(True)

        self._category_tasks_message = QLabel(
            "Selecciona una categoría para consultar sus tareas."
        )
        self._category_tasks_message.setWordWrap(True)

        self._category_task_list = QListWidget()
        self._category_task_list.setMinimumHeight(140)

        panel_layout.addWidget(self._category_tasks_title)
        panel_layout.addWidget(self._category_tasks_message)
        panel_layout.addWidget(self._category_task_list, 1)

        actions = QHBoxLayout()

        self._edit_category_button = QPushButton("Editar categoría")
        self._delete_category_button = QPushButton("Eliminar categoría")

        self._edit_category_button.setEnabled(False)
        self._delete_category_button.setEnabled(False)

        actions.addWidget(self._edit_category_button)
        actions.addWidget(self._delete_category_button)
        panel_layout.addLayout(actions)

        layout.addWidget(panel, 1)

        return page

    def _refresh_categories(
        self,
        tasks: list[Task],
        status_labels: dict[TaskStatus, str],
        priority_labels: dict[TaskPriority, str],
    ) -> None:
        """Actualiza las categorías y sus cantidades de tareas."""

        self._categories = self._category_service.list_categories()
        self._category_tasks = tasks
        self._category_status_labels = status_labels
        self._category_priority_labels = priority_labels

        # Las cantidades se derivan de la lista ya consultada.
        counts: dict[int, int] = {}

        for task in tasks:
            if task.category_id is not None:
                counts[task.category_id] = (
                    counts.get(task.category_id, 0) + 1
                )

        # Elimina las tarjetas anteriores antes de reconstruirlas.
        while self._category_grid.count():
            item = self._category_grid.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.hide()
                widget.deleteLater()

        self._category_cards.clear()

        self._categories_message.setVisible(not self._categories)

        for index, category in enumerate(self._categories):

            if category.id is None:
                continue

            count = counts.get(category.id, 0)
            name = category.name.replace("&", "&&")

            task_label = "tarea asociada" if count == 1 else "tareas asociadas"

            card = QPushButton(f"{name}\n{count} {task_label}")

            card.setCheckable(True)
            card.setMinimumHeight(88)
            card.setStyleSheet("""
                QPushButton {
                    background-color: #FFFFFF;
                    border: 1px solid #E2E8F0;
                    border-radius: 10px;
                    color: #334155;
                    text-align: left;
                    padding: 14px;
                    font-weight: bold;
                }

                QPushButton:hover {
                    background-color: #F8FAFC;
                    border-color: #A5B4FC;
                }

                QPushButton:checked {
                    background-color: #EDE9FE;
                    border-color: #818CF8;
                    color: #4338CA;
                }
            """)

            card.clicked.connect(
                lambda checked=False, category_id=category.id:
                    self._select_category(category_id)
            )

            self._category_cards[category.id] = card

            self._category_grid.addWidget(
                card,
                index // 2,
                index % 2,
            )

        if self._selected_category_id not in self._category_cards:
            self._selected_category_id = None

        self._update_category_details()

    def _select_category(self, category_id: int) -> None:
        """Selecciona una categoría y presenta sus tareas."""

        self._selected_category_id = category_id
        self._update_category_details()

    def _update_category_details(self) -> None:
        """Muestra las tareas pertenecientes a la categoría seleccionada."""

        selected = next(
            (
                category for category in self._categories
                if category.id == self._selected_category_id
            ),
            None,
        )

        for category_id, card in self._category_cards.items():
            card.setChecked(category_id == self._selected_category_id)

        self._category_task_list.clear()

        self._edit_category_button.setEnabled(selected is not None)
        self._delete_category_button.setEnabled(selected is not None)

        if selected is None:
            self._category_tasks_title.setText("Tareas de la categoría")
            self._category_tasks_message.setText(
                "Selecciona una categoría para consultar sus tareas."
            )
            self._category_tasks_message.setVisible(True)
            return

        self._category_tasks_title.setText(f"Tareas de {selected.name}")

        tasks = sorted(
            (
                task for task in self._category_tasks
                if task.category_id == selected.id
            ),
            key=lambda task: task.due_date,
        )

        for task in tasks:

            if task.is_overdue():
                status = "Vencida"
            else:
                status = self._category_status_labels[task.status]

            priority = self._category_priority_labels[task.priority]

            item = QListWidgetItem(
                f"{task.title} | {status} | Prioridad: {priority}"
                f" | {task.due_date.strftime('%d/%m/%Y')}"
            )

            self._category_task_list.addItem(item)

        self._category_tasks_message.setText(
            "Esta categoría no tiene tareas asociadas."
        )

        self._category_tasks_message.setVisible(not tasks)

    def _create_category(self) -> None:
        """Solicita y registra una categoría nueva."""

        name, accepted = QInputDialog.getText(
            self,
            "Nueva categoría",
            "Nombre de la categoría:",
        )

        if not accepted:
            return

        try:
            category = self._category_service.create_category(name)

        except (
            InvalidCategoryTypeError,
            InvalidCategoryValueError,
            CategoryAlreadyExistsError,
            SessionRequiredError,
        ) as error:
            QMessageBox.warning(self, "Advertencia", str(error))
            return

        self._selected_category_id = category.id
        self._refresh_tasks()

    def _edit_category(self) -> None:
        """Permite renombrar la categoría seleccionada."""

        category_id = self._selected_category_id

        if category_id is None:
            return

        try:
            category = self._category_service.get_category(category_id)

            name, accepted = QInputDialog.getText(
                self,
                "Editar categoría",
                "Nombre de la categoría:",
                text=category.name,
            )

            if not accepted:
                return

            self._category_service.update_category(category_id, name)

        except (
            InvalidCategoryTypeError,
            InvalidCategoryValueError,
            CategoryNotFoundError,
            CategoryAlreadyExistsError,
            SessionRequiredError,
        ) as error:
            QMessageBox.warning(self, "Advertencia", str(error))
            return

        self._refresh_tasks()

    def _delete_category(self) -> None:
        """Solicita confirmación para eliminar una categoría vacía."""

        category_id = self._selected_category_id

        if category_id is None:
            return

        result = QMessageBox.question(
            self,
            "Eliminar categoría",
            "¿Deseas eliminar esta categoría?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if result != QMessageBox.StandardButton.Yes:
            return

        try:
            self._category_service.delete_category(category_id)

        except (
            CategoryNotFoundError,
            CategoryInUseError,
            SessionRequiredError,
        ) as error:
            QMessageBox.warning(self, "Advertencia", str(error))
            return

        self._selected_category_id = None
        self._refresh_tasks()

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

        self._refresh_all_tasks(
            tasks,
            status_labels,
            priority_labels,
        )

        self._refresh_categories(
            tasks,
            status_labels,
            priority_labels,
        )

    def _refresh_all_tasks(
        self,
        tasks: list[Task],
        status_labels: dict[TaskStatus, str],
        priority_labels: dict[TaskPriority, str],
    ) -> None:
        """Actualiza la tabla general y sus indicadores."""

        # Actualiza los contadores.
        for status, label in self._task_summary_labels.items():

            count = sum(
                task.status == status
                for task in tasks
            )

            label.setText(str(count))

        # Ordena las tareas por fecha límite.
        ordered_tasks = sorted(
            tasks,
            key=lambda task: task.due_date,
        )

        self._all_tasks_table.setRowCount(0)

        self._all_tasks_table.setRowCount(
            len(ordered_tasks)
        )

        for row, task in enumerate(ordered_tasks):

            title_item = QTableWidgetItem(task.title)

            title_item.setData(
                Qt.ItemDataRole.UserRole,
                task.id,
            )

            date_item = QTableWidgetItem(
                task.due_date.strftime("%d/%m/%Y")
            )

            priority_item = QTableWidgetItem(
                priority_labels[task.priority]
            )

            priority_color = QColor(
                AcademicCalendar.PRIORITY_COLORS[
                    task.priority
                ]
            )

            priority_item.setForeground(
                QBrush(priority_color.darker(150))
            )

            if task.is_overdue():
                status_text = "Vencida"
                status_key = "overdue"
            else:
                status_text = status_labels[task.status]
                status_key = task.status.value

            status_item = QTableWidgetItem(status_text)

            status_color = QColor(
                AcademicCalendar.STATE_COLORS[status_key]
            )

            status_item.setForeground(
                QBrush(status_color.darker(150))
            )

            self._all_tasks_table.setItem(row, 0, title_item)
            self._all_tasks_table.setItem(row, 1, date_item)
            self._all_tasks_table.setItem(row, 2, priority_item)
            self._all_tasks_table.setItem(row, 3, status_item)

    def _refresh_calendar_indicators(
        self,
        tasks: list[Task],
    ) -> None:
        """Actualiza los indicadores visuales del calendario."""

        self._calendar.set_tasks(tasks)

    def _open_task_dialog(self) -> None:
        """Abre el formulario de creación de tareas."""

        if self._pages.currentIndex() == 1:
            selected_date = QDate.currentDate()
        else:
            selected_date = self._calendar.selectedDate()

        dialog = TaskDialog(
            task_service=self._task_service,
            category_service=self._category_service,
            selected_date=selected_date,
            parent=self,
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:

            if self._calendar.selectedDate() != dialog.selected_date:
                self._calendar.setSelectedDate(dialog.selected_date)
            else:
                self._refresh_tasks()

    def _selected_task_id(self) -> int | None:
        """Obtiene el identificador de la tarea seleccionada."""

        if self._pages.currentIndex() == 1:

            items = self._all_tasks_table.selectedItems()

            if not items:
                return None

            row = items[0].row()
            item = self._all_tasks_table.item(row, 0)

            if item is None:
                return None

            return item.data(Qt.ItemDataRole.UserRole)

        if self._pages.currentIndex() == 0:

            items = self._task_list.selectedItems()

            if not items:
                return None

            return items[0].data(Qt.ItemDataRole.UserRole)

        return None

    def _update_task_buttons(self) -> None:
        """Actualiza los controles de ambas vistas."""

        daily_selection = bool(self._task_list.selectedItems())

        all_tasks_selection = bool(
            self._all_tasks_table.selectedItems()
        )

        for button in self._task_action_buttons:
            button.setEnabled(daily_selection)

        for button in self._all_task_action_buttons:
            button.setEnabled(all_tasks_selection)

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
            category_service=self._category_service,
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

        # Eventos de la vista Mis tareas.
        self._all_new_task_button.clicked.connect(
            self._open_task_dialog
        )

        self._all_tasks_table.itemSelectionChanged.connect(
            self._update_task_buttons
        )

        edit, start, complete, cancel, delete = (
            self._all_task_action_buttons
        )

        edit.clicked.connect(
            self._edit_selected_task
        )

        start.clicked.connect(
            lambda: self._change_task_status(
                self._task_service.start_task
            )
        )

        complete.clicked.connect(
            lambda: self._change_task_status(
                self._task_service.complete_task
            )
        )

        cancel.clicked.connect(
            lambda: self._change_task_status(
                self._task_service.cancel_task
            )
        )

        delete.clicked.connect(
            self._delete_selected_task
        )

        # Eventos de la vista Categorías.
        self._new_category_button.clicked.connect(
            self._create_category
        )

        self._edit_category_button.clicked.connect(
            self._edit_category
        )

        self._delete_category_button.clicked.connect(
            self._delete_category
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
