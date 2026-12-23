from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):    
    """
    Clase base declarativa de los modelos ORM.

    Permite registrar las estructuras de las tablas
    mediante el objeto metadata de SQLAlchemy.

    No crea tablas físicamente ni administra
    conexiones a la base de datos.
    """

    pass
