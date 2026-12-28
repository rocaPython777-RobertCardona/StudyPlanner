"""Calendario académico con indicadores visuales de tareas."""

from datetime import date

from PySide6.QtCore import QDate, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QCalendarWidget,
    QWidget,
    QLabel,
    QGridLayout,
)

from domain.entities.task import Task
from domain.enums.task_status import TaskStatus
from domain.enums.task_priority import TaskPriority


class AcademicCalendar(QCalendarWidget):
    """Extiende el calendario de Qt con indicadores académicos."""

    TODAY_COLOR = "#EDE9FE"
    SELECTED_COLOR = "#6366F1"

    PRIORITY_COLORS = {
        TaskPriority.HIGH: "#EF4444",
        TaskPriority.MEDIUM: "#F59E0B",
        TaskPriority.LOW: "#22C55E",
    }

    STATE_COLORS = {
        "overdue": "#EF4444",
        TaskStatus.IN_PROGRESS.value: "#F59E0B",
        TaskStatus.PENDING.value: "#3B82F6",
        TaskStatus.COMPLETED.value: "#22C55E",
        TaskStatus.CANCELLED.value: "#94A3B8",
    }

    def __init__(
        self,
        parent: QWidget | None = None,
    ) -> None:
        """Inicializa el calendario especializado."""

        super().__init__(parent)

        self._tasks_by_date: dict[date, list[Task]] = {}

        self.selectionChanged.connect(self.updateCells)

    def set_tasks(self, tasks: list[Task]) -> None:
        """Agrupa las tareas por fecha y actualiza el calendario."""

        self._tasks_by_date.clear()

        for task in tasks:
            task_date = task.due_date.date()

            self._tasks_by_date.setdefault(
                task_date, []
            ).append(task)

        self.updateCells()

    def _get_priorities(
        self,
        tasks: list[Task],
    ) -> set[TaskPriority]:
        """Obtiene las prioridades únicas de las tareas activas."""

        return {
            task.priority
            for task in tasks
            if task.status in (
                TaskStatus.PENDING,
                TaskStatus.IN_PROGRESS,
            )
        }

    def _get_states(
        self,
        tasks: list[Task],
    ) -> set[str]:
        """Obtiene los estados únicos presentes en una fecha."""

        return {
            "overdue" if task.is_overdue()
            else task.status.value
            for task in tasks
        }

    def paintCell(
        self,
        painter: QPainter,
        rect: QRect,
        day: QDate,
    ) -> None:
        """Personaliza visualmente las celdas del calendario."""

        tasks = self._tasks_by_date.get(
            day.toPython(), []
        )

        is_today = day == QDate.currentDate()
        is_selected = day == self.selectedDate()

        # Conserva el comportamiento original de Qt
        # en las fechas que no requieren personalización.
        if not tasks and not is_today:
            super().paintCell(painter, rect, day)
            return

        painter.save()
        painter.setClipRect(rect)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        # Fondo de la celda.
        if is_selected:
            background = self.SELECTED_COLOR
            text_color = "#FFFFFF"

        elif is_today:
            background = self.TODAY_COLOR
            text_color = "#6D28D9"

        else:
            background = "#FFFFFF"

            if day.month() != self.monthShown():
                text_color = "#94A3B8"
            elif day.dayOfWeek() in (6, 7):
                text_color = "#DC2626"
            else:
                text_color = "#334155"

        painter.fillRect(
            rect,
            QColor(background),
        )

        # Número principal del día.
        day_rect = QRectF(rect)

        if tasks:
            day_rect.adjust(0, 0, 0, -18)

        painter.setPen(QColor(text_color))

        painter.drawText(
            day_rect,
            int(Qt.AlignmentFlag.AlignCenter),
            str(day.day()),
        )

        if tasks:
            self._draw_task_count(
                painter, rect, tasks, is_selected
            )

            self._draw_priorities(
                painter, rect, tasks
            )

            self._draw_states(
                painter, rect, tasks
            )

        painter.restore()

    def _draw_task_count(
        self,
        painter: QPainter,
        rect: QRect,
        tasks: list[Task],
        is_selected: bool,
    ) -> None:
        """Dibuja la cantidad total de tareas de la fecha."""

        painter.save()

        count = str(len(tasks))

        font = painter.font()
        font.setPixelSize(11)
        painter.setFont(font)

        width = painter.fontMetrics().horizontalAdvance(count) + 10

        counter_rect = QRectF(
            rect.right() - width - 3,
            rect.top() + 3,
            width,
            15,
        )

        background = "#818CF8" if is_selected else "#E2E8F0"
        foreground = "#FFFFFF" if is_selected else "#334155"

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(background))

        painter.drawRoundedRect(
            counter_rect, 6, 6
        )

        painter.setPen(QColor(foreground))

        painter.drawText(
            counter_rect,
            int(Qt.AlignmentFlag.AlignCenter),
            count,
        )

        painter.restore()

    def _draw_priorities(
        self,
        painter: QPainter,
        rect: QRect,
        tasks: list[Task],
    ) -> None:
        """Dibuja un punto por cada prioridad activa presente."""

        priorities = self._get_priorities(tasks)

        colors = [
            color
            for priority, color in self.PRIORITY_COLORS.items()
            if priority in priorities
        ]

        if not colors:
            return

        diameter = 7
        spacing = 5

        total_width = (
            len(colors) * diameter
            + (len(colors) - 1) * spacing
        )

        x = rect.center().x() - total_width / 2
        y = rect.bottom() - 15

        painter.setPen(Qt.PenStyle.NoPen)

        for color in colors:
            painter.setBrush(QColor(color))

            painter.drawEllipse(
                QRectF(
                    x,
                    y,
                    diameter,
                    diameter,
                )
            )

            x += diameter + spacing

    def _draw_states(
        self,
        painter: QPainter,
        rect: QRect,
        tasks: list[Task],
    ) -> None:
        """Dibuja una línea segmentada según los estados presentes."""

        states = self._get_states(tasks)

        colors = [
            color
            for state, color in self.STATE_COLORS.items()
            if state in states
        ]

        if not colors:
            return

        line_width = rect.width() * 0.80
        segment_width = line_width / len(colors)

        x = rect.left() + (rect.width() - line_width) / 2
        y = rect.bottom() - 6

        for color in colors:
            painter.fillRect(
                QRectF(
                    x,
                    y,
                    segment_width,
                    5,
                ),
                QColor(color),
            )

            x += segment_width

    def build_legend(self) -> QWidget:
        """Construye el panel visual de indicadores del calendario."""

        legend = QWidget()
        legend.setObjectName("calendarLegend")

        legend.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground,
            True,
        )

        legend.setStyleSheet("""
            QWidget#calendarLegend {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
            }

            QWidget#calendarLegend QLabel {
                background: transparent;
                border: none;
                color: #475569;
                font-size: 12px;
            }

            QLabel#legendHeading {
                color: #334155;
                font-weight: bold;
            }
        """)

        layout = QGridLayout(legend)

        layout.setContentsMargins(14, 10, 14, 10)
        layout.setHorizontalSpacing(16)
        layout.setVerticalSpacing(6)
        layout.setColumnStretch(1, 1)

        rows = [
            (
                "Prioridades",
                "<span style='color:#EF4444;'>●</span> Alta"
                "&nbsp;&nbsp;&nbsp;"
                "<span style='color:#F59E0B;'>●</span> Media"
                "&nbsp;&nbsp;&nbsp;"
                "<span style='color:#22C55E;'>●</span> Baja"
                "&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;"
                "<b>N.º</b> Total de tareas"
            ),
            (
                "Estados",
                "<span style='color:#3B82F6;'>━</span> Pendiente"
                "&nbsp;&nbsp;"
                "<span style='color:#F59E0B;'>━</span> En progreso"
                "&nbsp;&nbsp;"
                "<span style='color:#22C55E;'>━</span> Completada"
                "&nbsp;&nbsp;"
                "<span style='color:#94A3B8;'>━</span> Cancelada"
                "&nbsp;&nbsp;"
                "<span style='color:#EF4444;'>━</span> Vencida"
            ),
            (
                "Fechas",
                "<span style='color:#C4B5FD;'>■</span> Hoy"
                "&nbsp;&nbsp;&nbsp;"
                "<span style='color:#6366F1;'>■</span> Seleccionada"
            ),
        ]

        for row, (title, content) in enumerate(rows):

            heading = QLabel(title)
            heading.setObjectName("legendHeading")

            description = QLabel(content)

            description.setTextFormat(
                Qt.TextFormat.RichText
            )

            description.setWordWrap(True)

            layout.addWidget(heading, row, 0)
            layout.addWidget(description, row, 1)

        return legend