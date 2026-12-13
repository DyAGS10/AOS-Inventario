import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from openpyxl import load_workbook
import database
from servicios import registrar, mover, nivel_stock
from exportacion import exportar_excel

class InventarioTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        cambio = patch.object(database, 'DB', Path(self.tmp.name) / 'prueba.db')
        cambio.start()
        self.addCleanup(cambio.stop)
        database.inicializar()

    def test_consulta(self):
        self.assertEqual(len(database.consultar()), 3)
        self.assertEqual(len(database.consultar('USB')), 1)

    def test_registro(self):
        registrar('Marcadores', 'Papelería', '10', 'C1')
        self.assertEqual(database.consultar('Marcadores')[0][3], 10)

    def test_registro_invalido(self):
        with self.assertRaises(ValueError):
            registrar('', 'Papelería', '10', 'C1')
        with self.assertRaises(ValueError):
            registrar('X', 'Y', '-1', 'Z')

    def test_movimientos_historial(self):
        mover(1, 'Entrada', 5)
        mover(1, 'Salida', 14)
        self.assertEqual(database.consultar()[0][3], 3)
        self.assertEqual([x[:2] for x in database.historial(1)], [('Salida', 14), ('Entrada', 5)])

    def test_salida_invalida(self):
        with self.assertRaises(ValueError):
            mover(1, 'Salida', 99)
        self.assertEqual(database.consultar()[0][3], 12)
        self.assertEqual(database.historial(1), [])

    def test_alerta(self):
        self.assertEqual(nivel_stock(5), 'bajo')
        self.assertEqual(nivel_stock(6), 'normal')

    def test_excel(self):
        ruta = Path(self.tmp.name) / 'prueba.xlsx'
        exportar_excel(ruta)
        libro = load_workbook(ruta)
        self.addCleanup(libro.close)
        self.assertEqual(libro.active.max_row, 4)
        self.assertEqual(libro.active['B2'].value, 'Cuaderno institucional')

if __name__ == '__main__':
    unittest.main()
