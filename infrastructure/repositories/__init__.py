"""
Paquete de implementación de repositorios (Infrastructure Repositories).

Contiene las implementaciones concretas de los contratos
definidos en los repositorios del dominio, utilizando
SQLAlchemy y SQLite como tecnologías de persistencia.

Responsabilidades:
    - Implementar los contratos de domain/repositories.
    - Ejecutar las operaciones de creación, consulta,
      actualización y eliminación de entidades (CRUD).
    - Interactuar con las sesiones de SQLAlchemy.
    - Gestionar la persistencia y recuperación de datos.
    - Realizar la conversión entre entidades del dominio
      y modelos ORM, cuando corresponda.

Componentes previstos:
    - Repositorio de usuarios.
    - Repositorio de tareas.
    - Repositorio de proyectos.
    - Repositorio de categorías.

Objetivo arquitectónico:
    Encapsular los detalles técnicos de persistencia,
    evitando que la lógica de negocio dependa directamente
    de SQLAlchemy o SQLite, favoreciendo el bajo acoplamiento,
    la reutilización de código y la inversión de dependencias.
"""