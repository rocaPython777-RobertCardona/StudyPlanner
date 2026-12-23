"""
Paquete de ventanas de la interfaz gráfica (Windows).

Contiene las clases responsables de representar y gestionar
las diferentes ventanas de la aplicación, utilizando
PySide6 como framework de interfaz gráfica.

Responsabilidades:
    - Definir la estructura visual de las ventanas.
    - Gestionar los eventos e interacciones del usuario.
    - Organizar e integrar los componentes gráficos.
    - Gestionar la navegación entre ventanas.
    - Presentar información al usuario.
    - Delegar las operaciones de negocio a la capa
      de aplicación.

Componentes:
    - main_window.py: define la ventana principal de
      la aplicación y coordina sus componentes gráficos.

Componentes previstos:
    - Ventana de inicio de sesión.
    - Ventana de registro de usuarios.
    - Ventanas de gestión de tareas y proyectos.

Objetivo arquitectónico:
    Centralizar la gestión de las ventanas de la aplicación,
    manteniendo la interfaz gráfica separada de la lógica
    de negocio y de la persistencia de datos, favoreciendo
    la modularidad, la reutilización de componentes,
    la alta cohesión y el bajo acoplamiento.
"""