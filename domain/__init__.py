"""
Capa de dominio (Domain Layer).

Representa el núcleo de la aplicación, donde se definen
las entidades, las reglas y la lógica de negocio,
independientemente de la interfaz gráfica y de la
tecnología de almacenamiento.

Responsabilidades:
    - Definir las entidades del negocio.
    - Establecer las reglas y validaciones del dominio.
    - Definir los contratos de los repositorios.
    - Representar los estados y tipos del negocio.
    - Proteger la integridad de las entidades.

Componentes previstos:
    - Entities: usuarios, tareas, proyectos y categorías.
    - Repositories: contratos abstractos de persistencia.
    - Enums: estados y prioridades de las tareas.
    - Exceptions: excepciones propias del dominio.

Objetivo arquitectónico:
    Mantener la lógica de negocio independiente de
    SQLite, SQLAlchemy y PySide6, favoreciendo la
    modularidad, la alta cohesión, el bajo acoplamiento
    y la aplicación de los principios SOLID.
"""