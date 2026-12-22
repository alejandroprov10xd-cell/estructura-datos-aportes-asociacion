"""Pruebas con identificadores y nombres ficticios."""

from contextlib import redirect_stdout
from decimal import Decimal
from io import StringIO
import unittest
from unittest.mock import patch

import numpy as np

from aportes import Aporte, Asociacion, Integrante, Resumen, convertir_valor
from main import convertir_mes, main


ALFA = Integrante("0000000001", "Ejemplo Alfa", "Auxiliar")
BETA = Integrante("0000000002", "Ejemplo Beta", "Analista")
PAGO = Aporte(Decimal("10.10"), True)
DEUDA = Aporte(Decimal("10.11"), False)


class PruebasValidacion(unittest.TestCase):
    def test_cedula_de_diez_digitos(self):
        for cedula in ("", "123", "00000000000", "000000000X", "０" * 10):
            with self.subTest(cedula=cedula), self.assertRaises(ValueError):
                Integrante(cedula, "Ejemplo", "Auxiliar")

    def test_nombres_y_cargo(self):
        for nombres, cargo in (("", "Auxiliar"), ("Ejemplo", "  "), ("123", "Auxiliar")):
            with self.assertRaises(ValueError):
                Integrante(ALFA.cedula, nombres, cargo)

    def test_conversion_mes(self):
        self.assertEqual(convertir_mes("01"), 1)
        self.assertEqual(convertir_mes("12"), 12)
        for texto in ("", "0", "-2", "13", "1.5", "abc", "²"):
            with self.subTest(texto=texto), self.assertRaises(ValueError):
                convertir_mes(texto)

    def test_conversion_monetaria(self):
        for texto in ("10,1", "10.10"):
            self.assertEqual(convertir_valor(texto), PAGO.valor)
        self.assertIsInstance(convertir_valor("15"), Decimal)

    def test_importes_invalidos(self):
        for texto in ("", "0", "-1", "1.001", "2,3.4", "NaN", "Inf", "1e3", "9" * 13):
            with self.subTest(texto=texto), self.assertRaises(ValueError):
                convertir_valor(texto)

    def test_registro_rechaza_valores_invalidos(self):
        for valor in (0.1, Decimal("NaN"), Decimal("Infinity"), Decimal("0.001"), Decimal("-2")):
            with self.assertRaises(ValueError):
                Aporte(valor, True)
        with self.assertRaises(ValueError):
            Aporte(Decimal("1"), "P")


class PruebasAsociacion(unittest.TestCase):
    def setUp(self):
        self.grupo = Asociacion()

    def test_arreglos_numpy_y_meses_extremos(self):
        self.grupo.registrar(ALFA, 1, PAGO)
        self.grupo.registrar(BETA, 12, DEUDA)
        self.grupo.registrar(ALFA, 12, PAGO)
        self.assertIsInstance(self.grupo.integrantes, np.ndarray)
        self.assertIsInstance(self.grupo.matriz, np.ndarray)
        self.assertEqual(self.grupo.integrantes.shape, (2,))
        self.assertEqual(self.grupo.matriz.shape, (2, 12))
        self.assertEqual(self.grupo.matriz[0, 0], PAGO)
        self.assertEqual(self.grupo.matriz[0, 11], PAGO)
        self.assertEqual(self.grupo.matriz[1, 11], DEUDA)
        self.assertIsNone(self.grupo.matriz[1, 0])

    def test_consultar_cedula(self):
        self.grupo.registrar(ALFA, 3, PAGO)
        self.assertEqual(self.grupo.buscar("0000000001"), 0)
        self.assertIsNone(self.grupo.buscar(BETA.cedula))

    def test_copias_protegen_los_arreglos(self):
        self.grupo.registrar(ALFA, 1, PAGO)
        self.grupo.integrantes[0] = BETA
        self.grupo.matriz[0, 0] = DEUDA
        self.assertEqual(self.grupo.integrantes[0], ALFA)
        self.assertEqual(self.grupo.matriz[0, 0], PAGO)

    def test_mes_incorrecto_no_crea_fila(self):
        for mes in (0, 13, True, 2.5):
            with self.assertRaises(ValueError):
                self.grupo.registrar(ALFA, mes, PAGO)
        self.assertEqual(self.grupo.matriz.shape, (0, 12))

    def test_duplicado_sin_autorizacion(self):
        self.grupo.registrar(ALFA, 3, DEUDA)
        with self.assertRaises(ValueError):
            self.grupo.registrar(ALFA, 3, PAGO)
        self.assertEqual(self.grupo.matriz[0, 2], DEUDA)

    def test_cedula_con_otros_datos(self):
        self.grupo.registrar(ALFA, 1, PAGO)
        otra = Integrante(ALFA.cedula, BETA.nombres, BETA.cargo)
        with self.assertRaises(ValueError):
            self.grupo.registrar(otra, 2, PAGO)
        self.assertIsNone(self.grupo.matriz[0, 1])

    def test_actualizar_reemplaza_sin_sumar_dos_veces(self):
        self.grupo.registrar(ALFA, 4, DEUDA)
        self.grupo.registrar(ALFA, 4, PAGO, reemplazar=True)
        resumen = Resumen(self.grupo.matriz)
        self.assertEqual(self.grupo.matriz.shape, (1, 12))
        self.assertEqual(resumen.pagado, PAGO.valor)
        self.assertEqual(resumen.pendiente, Decimal("0"))
        self.assertEqual(resumen.total, PAGO.valor)

    def test_totales_y_promedios_por_fila_columna_y_general(self):
        self.grupo.registrar(ALFA, 1, PAGO)
        self.grupo.registrar(ALFA, 2, DEUDA)
        self.grupo.registrar(BETA, 1, Aporte(Decimal("5.00"), True))
        matriz = self.grupo.matriz
        self.assertEqual(Resumen(matriz[0]).total, Decimal("20.21"))
        self.assertEqual(Resumen(matriz[0]).promedio, Decimal("10.11"))
        self.assertEqual(Resumen(matriz[:, 0]).promedio, Decimal("7.55"))
        self.assertEqual(Resumen(matriz[:, 1]).promedio, Decimal("10.11"))
        general = Resumen(matriz)
        self.assertEqual(general.pagado, Decimal("15.10"))
        self.assertEqual(general.pendiente, Decimal("10.11"))
        self.assertEqual(general.total, Decimal("25.21"))
        self.assertEqual(general.promedio, Decimal("8.40"))

    def test_sin_aportes(self):
        resumen = Resumen(self.grupo.matriz)
        self.assertEqual(resumen.total, Decimal("0.00"))
        self.assertEqual(resumen.promedio, Decimal("0.00"))

    def test_suma_decimal_exacta(self):
        self.grupo.registrar(ALFA, 1, Aporte(Decimal("0.10"), True))
        self.grupo.registrar(ALFA, 2, Aporte(Decimal("0.20"), True))
        self.assertEqual(Resumen(self.grupo.matriz).total, Decimal("0.30"))


def ejecutar_menu(*entradas):
    salida = StringIO()
    with patch("builtins.input", side_effect=entradas), redirect_stdout(salida):
        main()
    return salida.getvalue()


class PruebasMenu(unittest.TestCase):
    def test_sin_datos_y_salida(self):
        salida = ejecutar_menu("2", "3", ALFA.cedula, "4", "5")
        self.assertEqual(salida.count("No hay registros."), 2)
        self.assertIn("Cédula no registrada.", salida)
        self.assertIn("Fin del programa.", salida)

    def test_reintentos_y_visualizacion(self):
        salida = ejecutar_menu("", "12", "1", "abc", ALFA.cedula, "", ALFA.nombres,
                               "  ", ALFA.cargo, "13", "1", "0", "10,10", "AP", "a", "2", "5")
        self.assertEqual(salida.count("Error:"), 5)
        self.assertEqual(salida.count("Opción inválida"), 3)
        self.assertIn("0000000001 | Ejemplo Alfa | Auxiliar", salida)
        self.assertRegex(salida, r"Ene\s+10\.10\s+Al día")

    def test_consulta_filtrada(self):
        salida = ejecutar_menu("1", ALFA.cedula, ALFA.nombres, ALFA.cargo, "2", "8", "P",
                               "1", BETA.cedula, BETA.nombres, BETA.cargo, "3", "7", "A",
                               "3", ALFA.cedula, "5")
        self.assertIn(ALFA.nombres, salida)
        self.assertIn("Pendiente", salida)
        self.assertNotIn(BETA.nombres, salida)

    def test_cancelar_y_confirmar_actualizacion(self):
        salida = ejecutar_menu("1", ALFA.cedula, ALFA.nombres, ALFA.cargo, "12", "5", "p",
                               "1", ALFA.cedula, "12", "n", "4",
                               "1", ALFA.cedula, "12", "s", "10.10", "a", "4", "5")
        self.assertIn("sin cambios", salida)
        self.assertIn("5.00P", salida)
        self.assertIn("Aporte actualizado.", salida)
        self.assertIn("10.10A", salida)
        self.assertRegex(salida, r"General\s+10\.10\s+0\.00\s+10\.10\s+10\.10")


if __name__ == "__main__":
    unittest.main()
