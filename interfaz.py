import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from database import inicializar, consultar, historial
from servicios import registrar, mover, nivel_stock, STOCK_MINIMO
from exportacion import exportar_excel

def main():
    inicializar()
    ventana = tk.Tk()
    ventana.title('AOS | Gestión de inventarios v2.0')
    ventana.geometry('900x480')
    ventana.minsize(650, 350)
    ventana.configure(bg='#f1f5f9')
    encabezado = tk.Frame(ventana, bg='#17365d', padx=24, pady=20)
    encabezado.pack(fill='x')
    tk.Label(encabezado, text='AOS | Gestión de inventarios', font=('Segoe UI', 22, 'bold'), bg='#17365d', fg='white').pack(anchor='w')
    tk.Label(encabezado, text='Consulta de existencias • Versión 2.0', bg='#17365d', fg='#dbeafe', font=('Segoe UI', 11)).pack(anchor='w')
    filtros = ttk.Frame(ventana, padding=(20, 10, 20, 0))
    filtros.pack(fill='x')
    ttk.Label(filtros, text='Buscar producto:').pack(side='left', padx=(0, 8))
    busqueda = tk.StringVar()
    ttk.Entry(filtros, textvariable=busqueda, width=35).pack(side='left')
    ttk.Button(filtros, text='Limpiar', command=lambda: busqueda.set('')).pack(side='left', padx=8)
    cuerpo = ttk.Frame(ventana, padding=20)
    cuerpo.pack(fill='both', expand=True)
    columnas = ('id', 'nombre', 'categoria', 'stock', 'ubicacion', 'estado')
    tabla = ttk.Treeview(cuerpo, columns=columnas, show='headings')
    for col, titulo, ancho in zip(columnas, ('Código', 'Producto', 'Categoría', 'Existencias', 'Ubicación', 'Estado'), (60, 210, 120, 90, 80, 100)):
        tabla.heading(col, text=titulo)
        tabla.column(col, width=ancho, anchor='center' if col in ('id','stock','ubicacion') else 'w')
    tabla.tag_configure('bajo', background='#fee2e2', foreground='#991b1b')
    tabla.tag_configure('normal', background='#dcfce7', foreground='#166534')
    barra = ttk.Scrollbar(cuerpo, orient='vertical', command=tabla.yview)
    tabla.configure(yscrollcommand=barra.set)
    barra.pack(side='right', fill='y')
    tabla.pack(fill='both', expand=True)
    estado = tk.StringVar()
    def actualizar():
        for fila in tabla.get_children():
            tabla.delete(fila)
        datos = consultar(busqueda.get())
        for producto in datos:
            nivel = nivel_stock(producto[3])
            tabla.insert('', 'end', values=(*producto, 'Stock bajo' if nivel == 'bajo' else 'Disponible'), tags=(nivel,))
        bajos = sum(nivel_stock(p[3]) == 'bajo' for p in datos)
        estado.set(f'{len(datos)} productos encontrados | {bajos} con stock bajo (≤ {STOCK_MINIMO})')
    def abrir_registro():
        formulario = tk.Toplevel(ventana)
        formulario.title('Registrar producto')
        formulario.transient(ventana)
        formulario.grab_set()
        campos = []
        for i, etiqueta in enumerate(('Nombre', 'Categoría', 'Cantidad', 'Ubicación')):
            ttk.Label(formulario, text=etiqueta).grid(row=i, column=0, padx=12, pady=8, sticky='w')
            entrada = ttk.Entry(formulario, width=32)
            entrada.grid(row=i, column=1, padx=12, pady=8)
            campos.append(entrada)
        def guardar():
            try:
                registrar(*(campo.get() for campo in campos))
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror('No se pudo registrar', str(error), parent=formulario)
                return
            actualizar()
            formulario.destroy()
        ttk.Button(formulario, text='Guardar producto', command=guardar).grid(row=4, column=0, columnspan=2, pady=12)
        campos[0].focus_set()
    def abrir_movimiento():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning('Inventario', 'Selecciona un producto primero.')
            return
        codigo, nombre, *_ = tabla.item(seleccion[0], 'values')
        formulario = tk.Toplevel(ventana)
        formulario.title('Registrar movimiento')
        formulario.transient(ventana)
        formulario.grab_set()
        ttk.Label(formulario, text=nombre).pack(padx=20, pady=10)
        tipo = ttk.Combobox(formulario, values=('Entrada', 'Salida'), state='readonly')
        tipo.set('Entrada')
        tipo.pack(padx=20, pady=5)
        ttk.Label(formulario, text='Cantidad').pack()
        cantidad = ttk.Entry(formulario)
        cantidad.pack(padx=20, pady=5)
        def guardar():
            try:
                mover(codigo, tipo.get(), cantidad.get())
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror('Movimiento no registrado', str(error), parent=formulario)
                return
            actualizar()
            formulario.destroy()
        ttk.Button(formulario, text='Guardar movimiento', command=guardar).pack(pady=12)
    def guardar_excel():
        ruta = filedialog.asksaveasfilename(parent=ventana, defaultextension='.xlsx', filetypes=[('Excel', '*.xlsx')], initialfile='Inventario_AOS.xlsx')
        if not ruta:
            return
        try:
            exportar_excel(ruta)
        except (ImportError, OSError, sqlite3.Error, ValueError) as error:
            messagebox.showerror('Error de exportación', str(error), parent=ventana)
            return
        messagebox.showinfo('Exportación completada', 'Inventario exportado correctamente.', parent=ventana)
    def abrir_historial():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning('Inventario', 'Selecciona un producto primero.')
            return
        codigo, nombre, *_ = tabla.item(seleccion[0], 'values')
        try:
            datos = historial(codigo)
        except sqlite3.Error as error:
            messagebox.showerror('Error de consulta', str(error), parent=ventana)
            return
        formulario = tk.Toplevel(ventana)
        formulario.title('Historial: ' + nombre)
        ttk.Label(formulario, text='Movimientos registrados (UTC)').pack(pady=8)
        listado = ttk.Treeview(formulario, columns=('tipo', 'cantidad', 'fecha'), show='headings')
        for columna in ('tipo', 'cantidad', 'fecha'):
            listado.heading(columna, text=columna.capitalize())
            listado.column(columna, width=150)
        for dato in datos:
            listado.insert('', 'end', values=dato)
        listado.pack(fill='both', expand=True, padx=10, pady=10)
    acciones = ttk.Frame(ventana)
    acciones.pack(pady=6)
    ttk.Button(acciones, text='Agregar producto', command=abrir_registro).pack(side='left', padx=5)
    ttk.Button(acciones, text='Entradas y salidas', command=abrir_movimiento).pack(side='left', padx=5)
    ttk.Button(acciones, text='Actualizar inventario', command=actualizar).pack(side='left', padx=5)
    ttk.Button(acciones, text='Exportar a Excel', command=guardar_excel).pack(side='left', padx=5)
    ttk.Button(acciones, text='Historial', command=abrir_historial).pack(side='left', padx=5)
    ttk.Label(ventana, textvariable=estado).pack(pady=(0, 12))
    busqueda.trace_add('write', lambda *_: actualizar())
    actualizar()
    ventana.mainloop()

