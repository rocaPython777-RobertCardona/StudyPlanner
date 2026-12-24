"""Administración de los estilos visuales de Study Planner."""

from pathlib import Path

from PySide6.QtWidgets import QApplication


class ThemeManager:
    """Gestiona la aplicación de temas visuales."""

    @staticmethod
    def apply_light_theme(app: QApplication) -> None:
        """Carga y aplica el tema claro de la aplicación."""

        styles_directory = Path(__file__).resolve().parent

        theme_path = styles_directory / "light.qss"

        stylesheet = theme_path.read_text(
            encoding="utf-8"
        )

        app.setStyle("Fusion")
        app.setStyleSheet(stylesheet)