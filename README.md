# AOS | Gestión de inventarios v2.0

Reingeniería del sistema v1.5: separación de interfaz, persistencia, servicios y exportación; consulta del historial existente y pruebas automatizadas. Se conserva el esquema SQLite y las funcionalidades previas.

## Ejecución

```bash
python -m pip install -r requirements.txt
python inventario.py
```

## Pruebas

```bash
python -m unittest -v
```

Las pruebas utilizan una base temporal independiente. La aplicación requiere Python con Tkinter. Los datos iniciales son de demostración. No publicar bases de datos institucionales.
