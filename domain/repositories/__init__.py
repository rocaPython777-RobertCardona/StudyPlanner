"""
Paquete de contratos de repositorios (Domain Repositories).

Contiene las clases abstractas que definen los contratos
para el acceso y la persistencia de las entidades del
dominio, sin especificar cómo se realizan estas operaciones.

Responsabilidades:
    - Definir los contratos de acceso a datos.
    - Establecer las operaciones de creación, consulta,
      actualización y eliminación de entidades (CRUD).
    - Desacoplar el dominio de la persistencia de datos.
    - Permitir diferentes implementaciones de almacenamiento.

Componentes previstos:
    - UserRepository: contrato de persistencia de usuarios.
    - TaskRepository: contrato de persistencia de tareas.
    - ProjectRepository: contrato de persistencia de proyectos.
    - CategoryRepository: contrato de persistencia de categorías.

Objetivo arquitectónico:
    Establecer un nivel de abstracción entre la lógica
    de negocio y la infraestructura, favoreciendo el
    bajo acoplamiento, el polimorfismo y el principio
    de inversión de dependencias (DIP) de SOLID.
"""