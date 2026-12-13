import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB = Path(__file__).with_name("inventario.db")

@contextmanager
def conectar():
    conexion = sqlite3.connect(DB)
    try:
        with conexion:
            conexion.execute("PRAGMA foreign_keys = ON")
            yield conexion
    finally:
        conexion.close()

def inicializar():
    with conectar() as conexion:
        conexion.execute('''CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
            categoria TEXT NOT NULL, stock INTEGER NOT NULL CHECK(stock >= 0),
            ubicacion TEXT NOT NULL)''')
        conexion.execute("""CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY, producto_id INTEGER NOT NULL REFERENCES productos(id),
            tipo TEXT NOT NULL, cantidad INTEGER NOT NULL, fecha TEXT DEFAULT CURRENT_TIMESTAMP)""")
        conexion.executemany('INSERT OR IGNORE INTO productos VALUES (?, ?, ?, ?, ?)', [
            (1, 'Cuaderno institucional', 'Papelería', 12, 'A1'),
            (2, 'Memoria USB 32 GB', 'Tecnología', 8, 'B1'),
            (3, 'Papel carta', 'Papelería', 20, 'A2')])

def consultar(busqueda=""):
    with conectar() as conexion:
        datos = conexion.execute('SELECT * FROM productos ORDER BY id').fetchall()
        texto = busqueda.strip().casefold()
        return [fila for fila in datos if any(texto in str(fila[i]).casefold() for i in (1, 2, 4))]


def historial(codigo):
    with conectar() as conexion:
        return conexion.execute("SELECT tipo, cantidad, fecha FROM movimientos WHERE producto_id=? ORDER BY id DESC", (codigo,)).fetchall()
