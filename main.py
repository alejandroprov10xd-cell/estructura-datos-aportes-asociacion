"""Guía de Prácticas #01 de Estructura de Datos. Opción C."""

from aportes import (
    MESES, Aporte, Asociacion, Integrante, Resumen, convertir_valor,
    validar_cedula, validar_mes, validar_texto,
)


def leer(mensaje, convertir):
    """Repite solo el campo incorrecto y conserva los anteriores."""
    while True:
        texto = input(mensaje).strip()
        try:
            return convertir(texto)
        except ValueError as error:
            print(f"Error: {error}")


def leer_caracter(mensaje: str, permitidos: str) -> str:
    while True:
        caracter = input(mensaje).strip().upper()
        if len(caracter) == 1 and caracter in permitidos:
            return caracter
        print("Opción inválida. Elija un carácter de", ", ".join(permitidos))


def convertir_mes(texto: str) -> int:
    if not texto.isascii() or not texto.isdigit() or len(texto) > 2:
        raise ValueError("Escriba el número del mes del 1 al 12.")
    return validar_mes(int(texto))


def registrar(asociacion: Asociacion) -> None:
    cedula = leer("Cédula: ", validar_cedula)
    fila = asociacion.buscar(cedula)
    if fila is None:
        nombres = leer("Nombres: ", validar_texto)
        cargo = leer("Cargo: ", validar_texto)
        integrante = Integrante(cedula, nombres, cargo)
    else:
        integrante = asociacion.integrantes[fila]
        print(f"{integrante.nombres} | {integrante.cargo}")

    mes = leer("Mes (1-12): ", convertir_mes)
    anterior = None if fila is None else asociacion.matriz[fila, mes - 1]
    if anterior is not None:
        print(f"{MESES[mes - 1]} ya registrado: {anterior.valor:.2f} ({anterior.estado})")
        if leer_caracter("¿Actualizar este aporte? (S/N): ", "SN") == "N":
            print("El aporte se conserva sin cambios.")
            return

    valor = leer("Valor del aporte: ", convertir_valor)
    estado = leer_caracter("Estado (A = al día, P = pendiente): ", "AP")
    aporte = Aporte(valor, estado == "A")
    asociacion.registrar(integrante, mes, aporte, reemplazar=anterior is not None)
    print("Aporte actualizado." if anterior is not None else "Aporte registrado.")


def visualizar(asociacion: Asociacion, cedula: str | None = None) -> None:
    integrantes = asociacion.integrantes
    matriz = asociacion.matriz
    if cedula is None:
        if len(integrantes) == 0:
            print("No hay registros.")
            return
        filas = range(len(integrantes))
    else:
        fila = asociacion.buscar(cedula)
        if fila is None:
            print("Cédula no registrada.")
            return
        filas = (fila,)

    for fila in filas:
        persona = integrantes[fila]
        print(f"\n{persona.cedula} | {persona.nombres} | {persona.cargo}")
        for mes, aporte in zip(MESES, matriz[fila]):
            if aporte is not None:
                print(f"  {mes}  {aporte.valor:>10.2f}  {aporte.estado}")


def formato_celda(aporte: Aporte | None) -> str:
    if aporte is None:
        return "-"
    marca = "A" if aporte.pagado else "P"
    return f"{aporte.valor:.2f}{marca}"


def imprimir_resumen(etiqueta: str, resumen: Resumen) -> None:
    print(f"{etiqueta:<10} {resumen.pagado:>14.2f} {resumen.pendiente:>14.2f} "
          f"{resumen.total:>14.2f} {resumen.promedio:>14.2f}")


def mostrar_matriz(asociacion: Asociacion) -> None:
    integrantes = asociacion.integrantes
    matriz = asociacion.matriz
    if matriz.size == 0:
        print("No hay registros.")
        return

    print("\nA = al día | P = pendiente | - = sin registro")
    # Dos bloques de seis columnas facilitan la lectura en la consola.
    ancho = max(10, max(len(formato_celda(a)) for a in matriz.flat) + 1)
    for inicio in (0, 6):
        meses = MESES[inicio:inicio + 6]
        print(f"\n{'Cédula':<10}" + "".join(m.rjust(ancho) for m in meses))
        for persona, fila in zip(integrantes, matriz):
            celdas = fila[inicio:inicio + 6]
            print(persona.cedula + "".join(formato_celda(a).rjust(ancho) for a in celdas))

    print("\nEl promedio incluye los aportes pagados y pendientes. Se omiten meses vacíos.")
    print(f"{'Grupo':<10} {'Pagado':>14} {'Pendiente':>14} {'Total':>14} {'Promedio':>14}")
    for persona, fila in zip(integrantes, matriz):
        imprimir_resumen(persona.cedula, Resumen(fila))
    print()
    for columna, mes in enumerate(MESES):
        imprimir_resumen(mes, Resumen(matriz[:, columna]))
    imprimir_resumen("General", Resumen(matriz))


def main() -> None:
    asociacion = Asociacion()
    while True:
        print("\nAPORTES DE LA ASOCIACIÓN DE EMPLEADOS")
        print("1. Registrar o actualizar aportes")
        print("2. Visualizar registros")
        print("3. Consultar por cédula")
        print("4. Mostrar matriz mensual, totales y promedios")
        print("5. Salir")
        opcion = leer_caracter("Opción: ", "12345")
        if opcion == "1":
            registrar(asociacion)
        elif opcion == "2":
            visualizar(asociacion)
        elif opcion == "3":
            visualizar(asociacion, leer("Cédula: ", validar_cedula))
        elif opcion == "4":
            mostrar_matriz(asociacion)
        else:
            print("Fin del programa.")
            return


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nSesión finalizada.")
