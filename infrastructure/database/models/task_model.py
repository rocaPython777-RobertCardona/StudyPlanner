from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database.base import Base


class TaskModel(Base):
    """Representa la tabla de tareas académicas en la base de datos."""

    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    title: Mapped[str] = mapped_column(String, nullable=False)

    description: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    due_date: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id"),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(String, nullable=False)

    priority: Mapped[str] = mapped_column(String, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )