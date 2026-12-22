"""Registros, almacenamiento y cálculos de los aportes de un año."""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
import re

import numpy as np


MESES = ("Ene", "Feb", "Mar", "Abr", "May", "Jun",
         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic")
CENTAVO = Decimal("0.01")


def validar_cedula(cedula: str) -> str:
    # Conservar el texto evita perder los ceros iniciales.
    if not re.fullmatch(r"[0-9]{10}", cedula):
        raise ValueError("La cédula debe tener 10 dígitos.")
    return cedula


def validar_mes(mes: int) -> int:
    if type(mes) is not int or not 1 <= mes <= len(MESES):
        raise ValueError("El mes debe ser un entero del 1 al 12.")
    return mes


def validar_texto(texto: str) -> str:
    if not texto.isprintable() or not any(letra.isalpha() for letra in texto):
        raise ValueError("Escriba un texto legible con al menos una letra.")
    return texto.strip()


def validar_valor(valor: Decimal) -> Decimal:
    if not isinstance(valor, Decimal) or not valor.is_finite():
        raise ValueError("Se requiere un valor Decimal finito.")
    if not 0 < valor < Decimal("1e12"):
        raise ValueError("El aporte debe ser positivo y tener hasta 12 cifras enteras.")
    if valor.as_tuple().exponent < -2:
        raise ValueError("Se admiten hasta dos decimales.")
    return valor


def convertir_valor(texto: str) -> Decimal:
    if not re.fullmatch(r"[0-9]{1,12}([.,][0-9]{1,2})?", texto):
        raise ValueError("Use hasta 12 cifras enteras y dos decimales, por ejemplo 12,50.")
    return validar_valor(Decimal(texto.replace(",", ".")))


@dataclass(frozen=True)
class Integrante:
    cedula: str
    nombres: str
    cargo: str

    def __post_init__(self):
        validar_cedula(self.cedula)
        validar_texto(self.nombres)
        validar_texto(self.cargo)


@dataclass(frozen=True)
class Aporte:
    valor: Decimal
    pagado: bool

    def __post_init__(self):
        validar_valor(self.valor)
        if not isinstance(self.pagado, bool):
            raise ValueError("El estado debe ser booleano.")

    @property
    def estado(self) -> str:
        return "Al día" if self.pagado else "Pendiente"


class Asociacion:
    """El índice de cada integrante coincide con su fila en la matriz."""

    def __init__(self):
        self.__integrantes = np.empty(0, dtype=object)
        self.__matriz = np.empty((0, len(MESES)), dtype=object)

    # Las copias permiten consultar los datos sin modificar los arreglos privados.
    @property
    def integrantes(self) -> np.ndarray:
        return self.__integrantes.copy()

    @property
    def matriz(self) -> np.ndarray:
        return self.__matriz.copy()

    def buscar(self, cedula: str) -> int | None:
        validar_cedula(cedula)
        for indice, integrante in enumerate(self.__integrantes):
            if integrante.cedula == cedula:
                return indice
        return None

    def registrar(self, integrante: Integrante, mes: int, aporte: Aporte,
                  reemplazar: bool = False) -> None:
        columna = validar_mes(mes) - 1
        if not isinstance(aporte, Aporte):
            raise ValueError("Se requiere un aporte válido.")
        fila = self.buscar(integrante.cedula)
        if fila is None:
            fila = len(self.__integrantes)
            self.__integrantes = np.append(self.__integrantes, integrante)
            # None significa que aún no hay registro para ese mes.
            nueva_fila = np.full((1, len(MESES)), None, dtype=object)
            self.__matriz = np.vstack((self.__matriz, nueva_fila))
        elif self.__integrantes[fila] != integrante:
            raise ValueError("La cédula ya pertenece a un integrante con otros datos.")
        elif self.__matriz[fila, columna] is not None and not reemplazar:
            raise ValueError("Ya existe un aporte para ese mes.")
        self.__matriz[fila, columna] = aporte


class Resumen:
    """Calcula los importes de una fila, una columna o toda la matriz."""

    def __init__(self, aportes: np.ndarray):
        self.__pagado = Decimal("0.00")
        self.__pendiente = Decimal("0.00")
        self.__cantidad = 0
        for aporte in aportes.flat:
            if aporte is None:
                continue
            self.__cantidad += 1
            if aporte.pagado:
                self.__pagado += aporte.valor
            else:
                self.__pendiente += aporte.valor

    @property
    def pagado(self) -> Decimal:
        return self.__pagado

    @property
    def pendiente(self) -> Decimal:
        return self.__pendiente

    @property
    def total(self) -> Decimal:
        return self.__pagado + self.__pendiente

    @property
    def promedio(self) -> Decimal:
        if self.__cantidad == 0:
            return Decimal("0.00")
        media = self.total / self.__cantidad
        return media.quantize(CENTAVO, rounding=ROUND_HALF_UP)
