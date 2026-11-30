import sqlite3
import tkinter as tk
from tkinter import ttk
from pathlib import Path

DB = Path(__file__).with_name('inventario.db')

def inicializar():
    with sqlite3.connect(DB) as conexion:
        conexion.execute('''CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY, nombre TEXT NOT NULL,
            categoria TEXT NOT NULL, stock INTEGER NOT NULL CHECK(stock >= 0),
            ubicacion TEXT NOT NULL)''')
        conexion.executemany('INSERT OR IGNORE INTO productos VALUES (?, ?, ?, ?, ?)', [
            (1, 'Cuaderno institucional', 'Papelería', 12, 'A1'),
            (2, 'Memoria USB 32 GB', 'Tecnología', 8, 'B1'),
            (3, 'Papel carta', 'Papelería', 20, 'A2')])

def consultar():
    with sqlite3.connect(DB) as conexion:
        return conexion.execute('SELECT * FROM productos ORDER BY id').fetchall()

def main():
    inicializar()
    ventana = tk.Tk()
    ventana.title('AOS | Gestión de inventarios v1.0')
    ventana.geometry('900x480')
    ventana.minsize(650, 350)
    ventana.configure(bg='#f1f5f9')
    encabezado = tk.Frame(ventana, bg='#17365d', padx=24, pady=20)
    encabezado.pack(fill='x')
    tk.Label(encabezado, text='AOS | Gestión de inventarios', font=('Segoe UI', 22, 'bold'), bg='#17365d', fg='white').pack(anchor='w')
    tk.Label(encabezado, text='Consulta de existencias • Versión inicial 1.0', bg='#17365d', fg='#dbeafe', font=('Segoe UI', 11)).pack(anchor='w')
    cuerpo = ttk.Frame(ventana, padding=20)
    cuerpo.pack(fill='both', expand=True)
    columnas = ('id', 'nombre', 'categoria', 'stock', 'ubicacion')
    tabla = ttk.Treeview(cuerpo, columns=columnas, show='headings')
    for col, titulo, ancho in zip(columnas, ('Código', 'Producto', 'Categoría', 'Existencias', 'Ubicación'), (70, 240, 140, 100, 100)):
        tabla.heading(col, text=titulo)
        tabla.column(col, width=ancho, anchor='center' if col in ('id','stock','ubicacion') else 'w')
    barra = ttk.Scrollbar(cuerpo, orient='vertical', command=tabla.yview)
    tabla.configure(yscrollcommand=barra.set)
    barra.pack(side='right', fill='y')
    tabla.pack(fill='both', expand=True)
    estado = tk.StringVar()
    def actualizar():
        for fila in tabla.get_children():
            tabla.delete(fila)
        datos = consultar()
        for producto in datos:
            tabla.insert('', 'end', values=producto)
        estado.set(f'{len(datos)} productos registrados | Datos de demostración')
    ttk.Button(ventana, text='Actualizar inventario', command=actualizar).pack(pady=6)
    ttk.Label(ventana, textvariable=estado).pack(pady=(0, 12))
    actualizar()
    ventana.mainloop()

if __name__ == '__main__':
    main()
