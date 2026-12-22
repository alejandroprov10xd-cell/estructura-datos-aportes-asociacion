# Aportes de una asociación de empleados

Universidad Estatal Amazónica · Tecnologías de la Información

Estructura de Datos · Guía de Prácticas #01 · Opción C · Modalidad individual

Aplicación de consola para registrar, consultar y resumir los aportes de un año.
Los registros se mantienen en memoria y se pierden al cerrar el programa.
Utiliza datos ficticios para las demostraciones.

## Ejecución en PyCharm

1. Abre la carpeta que contiene `main.py` desde **File → Open**.
2. Selecciona un intérprete de Python 3.11 o posterior. Puedes crear un entorno
   virtual `.venv` o usar el que ya tenga el proyecto.
3. En la terminal de PyCharm, con ese entorno activo, ejecuta
   `python -m pip install -r requirements.txt`. La única dependencia externa es NumPy.
4. Abre `main.py`, pulsa el triángulo verde y selecciona **Run 'main'**.
5. Escribe el número de la opción en la consola y pulsa **Enter**.

En PowerShell, si la terminal no activó el entorno, puedes usar directamente
el intérprete de la carpeta `.venv` del proyecto.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Uso del menú

| Opción | Función |
| --- | --- |
| 1 | Registra un aporte. Si la cédula ya existe, reutiliza los datos del integrante. Si el mes está ocupado, pide confirmar el cambio con S o N. |
| 2 | Muestra cédula, nombres, cargo y aportes de cada integrante en orden mensual. |
| 3 | Busca por cédula y muestra únicamente los registros de esa persona. |
| 4 | Muestra la matriz en dos semestres y los resúmenes por integrante, por mes y de toda la asociación. |
| 5 | Finaliza la sesión. |

La cédula debe contener diez dígitos. Se comprueba el formato, sin verificar
la identidad ni el dígito de control. Nombres y cargo deben incluir alguna letra.
El mes va del 1 al 12. El importe debe ser positivo, con hasta 12 cifras enteras
y dos decimales. Se acepta punto o coma decimal, sin separador de miles.
El programa solicita de nuevo el campo incorrecto.

## Ejemplo para la defensa

1. Elige **1** e ingresa `0000000001`, `Ejemplo Alfa`, `Auxiliar`, `1`, `10,10` y `A`.
2. Elige **1** otra vez e ingresa la misma cédula, `12`, `10,11` y `P`.
3. Elige **4**. Enero muestra `10.10A` (al día), diciembre muestra `10.11P`
   (pendiente) y los demás meses muestran `-` (sin registro).

| Pagado | Pendiente | Total registrado | Promedio |
| ---: | ---: | ---: | ---: |
| 10.10 | 10.11 | 20.21 | 10.11 |

El dinero recibido es **10.10**. El total registrado suma ambos estados.
El promedio divide ese total entre los aportes registrados, omitiendo las celdas
vacías. En el ejemplo, 20.21 dividido entre 2 da 10.105, que se redondea a 10.11.
Si faltan todos los datos de un grupo, su promedio se muestra como 0.00.
El promedio general se calcula sobre todos los registros individuales.

Para simular el pago de diciembre, vuelve a elegir **1**, escribe la misma
cédula y el mes `12`, confirma con `S` e ingresa `10,11` y `A`. El pagado pasa
a 20.21, el pendiente baja a 0.00 y el total registrado sigue siendo 20.21.

## Estructuras y tipos de datos

En `aportes.py`, la clase `Asociacion` encapsula el vector y la matriz. Devuelve
copias para consulta, de modo que la escritura se hace mediante `registrar`.
La clase `Resumen` mantiene privados los acumuladores y el contador.
`main.py` gestiona el menú y las conversiones de entrada.

| Estructura | Ventaja | Desventaja |
| --- | --- | --- |
| Vector NumPy de forma `(n,)` | Cada integrante ocupa una posición que coincide con su fila. | Buscar una cédula exige recorrer hasta n posiciones. Agregar un integrante copia el arreglo. |
| Matriz NumPy de forma `(n, 12)` | Con la fila conocida, se accede directamente al aporte con `matriz[fila, mes - 1]`. Es fácil seleccionar una columna para resumir el mes. | Reserva 12 celdas por persona incluso cuando hay meses vacíos. Ampliarla requiere copiar datos. |
| Registros inmutables con `@dataclass` | `Integrante` agrupa cédula, nombres y cargo. `Aporte` agrupa valor y estado. Los nombres de los campos facilitan la lectura. | Cada actualización requiere crear un nuevo registro. |
| `Decimal` | Conserva los centavos al sumar valores convertidos directamente desde texto. | Requiere más procesamiento que un número de punto flotante. |

Los arreglos usan `dtype=object` para guardar los registros de Python.
Una celda vacía contiene `None`. Un pendiente conserva su importe y tiene
`pagado=False`. El mes se convierte a `int` y la cédula se conserva como `str`
para mantener los ceros iniciales. Un carácter se representa con una cadena
de longitud uno. La comparación `estado == "A"` produce un booleano.
Los promedios se redondean a centavos con `ROUND_HALF_UP` al final del cálculo.

## Pruebas automáticas

Desde la raíz del proyecto, con el entorno activo, ejecuta
`python -m unittest discover -v`. También puedes ejecutar `test_aportes.py`
desde PyCharm. Las pruebas usan `unittest` de la biblioteca estándar.

Se comprueban las dimensiones y posiciones de los arreglos, validaciones,
duplicados, actualizaciones confirmadas y canceladas, consultas, los cinco
caminos del menú, sumas decimales y promedios con y sin registros.
