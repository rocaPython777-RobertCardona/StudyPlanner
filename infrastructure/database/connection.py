from pathlib import Path

# importacion modulo orm para trabajar con patron
# Oriented-Relational-Mapping
from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL, Engine
from sqlalchemy.orm import Session, sessionmaker


class DatabaseConnection:
    # crea el objeto Inicializador de conexion a la base
    # 1 Motor de acceso a slq configurado
    def __init__(self, database_path: Path) -> None:
        self._engine = create_engine(
            URL.create(drivername="sqlite", database=str(database_path))
        )

        """
        Registra un listener (programación orientada a eventos) sobre el evento
        `connect` de SQLAlchemy para habilitar la integridad referencial.
        Se pasa `self._enable_foreign_keys` como referencia (sin llamarlo con
        paréntesis) para que SQLAlchemy decida cuándo ejecutarlo al abrir la conexión.
        """

        event.listen(self._engine, "connect", self._enable_foreign_keys)


        """
        creacion de fabricas de sesiones para crea instancias desde
        otras clases o instancias
        fz3 factory de sesiones lista para reutilizacion
        """
        self._session_factory = sessionmaker(bind=self._engine)

    @staticmethod
    def _enable_foreign_keys(dbapi_connection, connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()

    @property
    def engine(self) -> Engine:
        return self._engine

    def create_session(self) -> Session:
        return self._session_factory()
