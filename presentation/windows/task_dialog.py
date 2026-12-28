"""Formulario para la creación y edición de tareas académicas."""

from datetime import datetime

from PySide6.QtCore import QDate, QDateTime, QTime

from PySide6.QtWidgets import (
    QDialog,
    QWidget,
    QLabel,
    QLineEdit,
    QTextEdit,
    QDateTimeEdit,
    QComboBox,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
)

from application.services.task_service import TaskService
from application.services.category_service import CategoryService

from application.exceptions import (
    SessionRequiredError,
    InvalidTaskDueDateError,
    TaskNotFoundError,
    CategoryNotFoundError,
)

from domain.entities.task import Task
from domain.enums.task_priority import TaskPriority

from domain.exceptions.task_exceptions import (
    InvalidTaskTypeError,
    InvalidTaskValueError,
)


class TaskDialog(QDialog):
    """Formulario reutilizable para crear y editar tareas."""

    def __init__(
        self,
        task_service: TaskService,
        selected_date: QDate,
        category_service: CategoryService,
        parent: QWidget | None = None,
        task: Task | None = None,
    ) -> None:
        super().__init__(parent)

        self._task_service = task_service
        self._category_service = category_service
        self._task = task

        self.setWindowTitle(
            "Nueva tarea" if task is None
            else "Editar tarea"
        )

        self.setMinimumWidth(450)

        self._setup_ui(selected_date)

        if self._task is not None:
            self._load_task()

    def _setup_ui(self, selected_date: QDate) -> None:
        """Construye los componentes del formulario."""

        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        form = QFormLayout()
        form.setSpacing(12)

        # Título
        self._title = QLineEdit()
        self._title.setPlaceholderText("Nombre de la tarea")

        # Descripción
        self._description = QTextEdit()
        self._description.setPlaceholderText(
            "Descripción opcional"
        )
        self._description.setFixedHeight(90)

        # Fecha y hora límite
        if (
            self._task is None
            and selected_date < QDate.currentDate()
        ):
            selected_date = QDate.currentDate()

        self._due_date = QDateTimeEdit(
            QDateTime(
                selected_date,
                QTime(23, 59),
            )
        )

        if self._task is None:
            self._due_date.setMinimumDateTime(
                QDateTime.currentDateTime()
            )

        self._due_date.setCalendarPopup(True)
        self._due_date.setDisplayFormat("dd/MM/yyyy HH:mm")

        # Prioridad
        self._priority = QComboBox()

        self._priority.addItem("Baja", TaskPriority.LOW.value)
        self._priority.addItem("Media", TaskPriority.MEDIUM.value)
        self._priority.addItem("Alta", TaskPriority.HIGH.value)

        self._priority.setCurrentIndex(1)

        # Categoría académica opcional.
        self._category = QComboBox()
        self._category.addItem("Sin categoría", None)

        for category in self._category_service.list_categories():
            self._category.addItem(category.name, category.id)

        form.addRow("Título:", self._title)
        form.addRow("Descripción:", self._description)
        form.addRow("Fecha límite:", self._due_date)
        form.addRow("Prioridad:", self._priority)
        form.addRow("Categoría:", self._category)

        layout.addLayout(form)

        # Mensajes de validación
        self._message = QLabel("")
        self._message.setWordWrap(True)
        self._message.setStyleSheet("color: #DC2626;")

        layout.addWidget(self._message)

        # Botones
        buttons_layout = QHBoxLayout()

        cancel_button = QPushButton("Cancelar")
        save_button = QPushButton("Guardar tarea")

        save_button.setDefault(True)

        buttons_layout.addStretch()
        buttons_layout.addWidget(cancel_button)
        buttons_layout.addWidget(save_button)

        layout.addLayout(buttons_layout)

        cancel_button.clicked.connect(self.reject)
        save_button.clicked.connect(self._save_task)

    def _load_task(self) -> None:
        """Carga los datos de una tarea existente."""

        if self._task is None:
            return

        self._title.setText(self._task.title)

        self._description.setPlainText(
            self._task.description or ""
        )

        due_date = self._task.due_date

        self._due_date.setDateTime(
            QDateTime(
                QDate(
                    due_date.year,
                    due_date.month,
                    due_date.day,
                ),
                QTime(
                    due_date.hour,
                    due_date.minute,
                    due_date.second,
                ),
            )
        )

        index = self._priority.findData(
            self._task.priority.value
        )

        self._priority.setCurrentIndex(index)

        category_index = self._category.findData(
            self._task.category_id
        )

        self._category.setCurrentIndex(
            category_index if category_index >= 0 else 0
        )

    @property
    def selected_date(self) -> QDate:
        """Retorna la fecha seleccionada en el formulario."""

        return self._due_date.date()

    def _save_task(self) -> None:
        """Crea o actualiza una tarea académica."""

        try:
            title = self._title.text().strip()

            description = (
                self._description.toPlainText().strip()
                or None
            )

            due_date = datetime.combine(
                self._due_date.date().toPython(),
                self._due_date.time().toPython(),
            )

            priority = TaskPriority(
                self._priority.currentData()
            )

            category_id = self._category.currentData()

            if self._task is None:

                self._task_service.create_task(
                    title=title,
                    description=description,
                    due_date=due_date,
                    priority=priority,
                    category_id=category_id,
                )

            else:

                self._task_service.update_task(
                    task_id=self._task.id,
                    title=title,
                    description=description,
                    due_date=due_date,
                    priority=priority,
                    category_id=category_id,
                )

        except (
            InvalidTaskTypeError,
            InvalidTaskValueError,
            SessionRequiredError,
            InvalidTaskDueDateError,
            TaskNotFoundError,
            CategoryNotFoundError,
        ) as error:
            self._message.setText(str(error))
            return

        self.accept()
