"""
Paquete de infraestructura de base de datos (Database).

Contiene los componentes técnicos necesarios para
establecer la comunicación con la base de datos,
registrar las estructuras de las tablas e inicializar
el sistema de persistencia mediante SQLAlchemy y SQLite.

Responsabilidades:
    - Configurar el motor de conexión a la base de datos.
    - Gestionar la creación de sesiones.
    - Proporcionar la clase base declarativa del ORM.
    - Registrar las estructuras de las tablas en la metadata.
    - Inicializar las tablas de la base de datos.

Componentes:
    - base.py: define la clase base declarativa que
      permite registrar los modelos ORM en la metadata.

    - connection.py: gestiona la configuración del motor
      de conexión y las sesiones de la base de datos.

    - initializer.py: coordina la metadata y el motor
      de conexión para crear las tablas que no existen.

Objetivo arquitectónico:
    Centralizar los mecanismos técnicos de acceso e
    inicialización de la base de datos, manteniéndolos
    independientes de la lógica de negocio y de la
    interfaz gráfica, favoreciendo la modularidad,
    la alta cohesión y el bajo acoplamiento.
"""