# AOS | Gestión de inventarios

Sistema de escritorio para la gestión de inventarios de una entidad pública, desarrollado como proyecto académico de Mantenimiento de Software de la Corporación Universitaria Iberoamericana.

## Funcionalidades

- Consulta de existencias y ubicación de productos.
- Registro de nuevos productos.
- Entradas y salidas de inventario.
- Búsqueda de productos.
- Alertas de stock bajo (5 unidades o menos).
- Exportación del inventario a Excel.

## Tecnologías

Python, Tkinter, SQLite, openpyxl, Git y GitHub.

## Instalación y ejecución

Desde la carpeta del repositorio, ejecutar:

```cmd
python -m pip install -r requirements.txt
python inventario.py
```

## Versiones

| Versión | Funcionalidad |
|---|---|
| 1.0 | Consulta de inventario |
| 1.1 | Registro de productos |
| 1.2 | Entradas y salidas |
| 1.3 | Buscador de productos |
| 1.4 | Alertas de stock mínimo |
| 1.5 | Exportación a Excel |

## Base de datos

El sistema utiliza una base de datos SQLite local, excluida del control de versiones mediante `.gitignore`. Los datos de demostración permiten comprobar las funcionalidades sin utilizar información institucional real.

## Autor

Dylan Alexander García Suárez

Ingeniería de Software — Corporación Universitaria Iberoamericana.
