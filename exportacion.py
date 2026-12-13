from database import consultar
from servicios import nivel_stock

def exportar_excel(ruta):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    libro = Workbook()
    hoja = libro.active
    hoja.title = 'Inventario'
    hoja.append(['Código', 'Producto', 'Categoría', 'Existencias', 'Ubicación', 'Estado'])
    for producto in consultar():
        hoja.append([*producto, 'Stock bajo' if nivel_stock(producto[3]) == 'bajo' else 'Disponible'])
        for celda in hoja[hoja.max_row]:
            if isinstance(celda.value, str):
                celda.data_type = 's'
            celda.fill = PatternFill('solid', fgColor='FEE2E2' if nivel_stock(producto[3]) == 'bajo' else 'DCFCE7')
    for celda in hoja[1]:
        celda.font = Font(bold=True, color='FFFFFF')
        celda.fill = PatternFill('solid', fgColor='17365D')
    for columna, ancho in zip('ABCDEF', (12, 32, 22, 16, 16, 18)):
        hoja.column_dimensions[columna].width = ancho
    hoja.freeze_panes = 'A2'
    hoja.auto_filter.ref = hoja.dimensions
    libro.save(ruta)


