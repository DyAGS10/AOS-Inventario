from database import conectar

STOCK_MINIMO = 5

def nivel_stock(cantidad):
    return 'bajo' if cantidad <= STOCK_MINIMO else 'normal'

def registrar(nombre, categoria, stock, ubicacion):
    nombre, categoria, ubicacion = (v.strip() for v in (nombre, categoria, ubicacion))
    if not all((nombre, categoria, ubicacion)):
        raise ValueError('Completa todos los campos.')
    try:
        cantidad = int(stock)
    except ValueError:
        raise ValueError('La cantidad debe ser un número entero.')
    if not 0 <= cantidad <= 2147483647:
        raise ValueError('La cantidad debe estar entre 0 y 2147483647.')
    with conectar() as conexion:
        conexion.execute('INSERT INTO productos (nombre, categoria, stock, ubicacion) VALUES (?, ?, ?, ?)', (nombre, categoria, cantidad, ubicacion))


def mover(codigo, tipo, cantidad):
    cantidad = int(cantidad)
    if tipo not in ('Entrada', 'Salida') or not 0 < cantidad <= 2147483647:
        raise ValueError('Selecciona un tipo y una cantidad positiva válida.')
    with conectar() as conexion:
        conexion.execute('BEGIN IMMEDIATE')
        fila = conexion.execute('SELECT stock FROM productos WHERE id=?', (codigo,)).fetchone()
        if fila is None:
            raise ValueError('Producto no encontrado.')
        nuevo = fila[0] + cantidad if tipo == 'Entrada' else fila[0] - cantidad
        if not 0 <= nuevo <= 2147483647:
            raise ValueError('Existencias insuficientes o límite excedido.')
        conexion.execute('UPDATE productos SET stock=? WHERE id=?', (nuevo, codigo))
        conexion.execute('INSERT INTO movimientos (producto_id, tipo, cantidad) VALUES (?, ?, ?)', (codigo, tipo, cantidad))


