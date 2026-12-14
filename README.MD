# Laboratorio 2: Desencriptado César con Máquina de Turing

**Autómatas y Lenguajes Formales, Universidad de Los Lagos**
Integrantes: Matías Rocha, Miguel Rocha y Joaquín González

Este programa recibe un texto cifrado con el método César (con el desplazamiento escrito al principio) y lo desencripta usando una **Máquina de Turing**. Antes de traducir, un **Autómata Finito Determinístico (AFD)** revisa que lo que escribiste tenga el formato correcto.

Por ejemplo:

| Entrada   | Salida |
|-----------|--------|
| `2jqnc`   | `hola` |
| `13ubyn`  | `hola` |

---

## Qué necesitas

Solo **Python 3.6 o superior**. No hay que instalar nada más.

Para saber si lo tienes, abre una terminal y escribe:

```
python3 --version
```

(En Windows a veces es `python --version`.)

## Cómo ejecutarlo

1. Deja el archivo `laboratorio2_turing.py` en una carpeta.
2. Abre una terminal en esa carpeta.
3. Ejecuta:

```
python3 laboratorio2_turing.py
```

(En Windows: `python laboratorio2_turing.py`.)

## Cómo se usa

Al iniciar aparece un menú:

```
1) Ingresar cadena y desencriptar
2) Ver traza completa de la última ejecución
3) Guardar registro de la última ejecución en archivo
4) Ver definición formal (AFD y MT)
5) Salir
```

**Opción 1:** escribe la cadena cifrada. Primero 1 o 2 dígitos con el desplazamiento y después la palabra en minúsculas, sin espacios. Por ejemplo `2jqnc`. Si quieres puedes ponerle `#` alrededor (`###2jqnc###`), el programa los ignora.

Si la cadena es válida, el programa muestra:

- el recorrido del AFD por sus estados,
- la cadena de salida (la palabra ya descifrada),
- cómo estaba la cinta al comienzo de cada iteración,
- la lista de cambios que hizo la Máquina de Turing, símbolo por símbolo.

Si la cadena no es válida (por ejemplo `abc`, `2J` o `123a`), el AFD la rechaza y vuelves al menú.

**Opción 2:** muestra todas las transiciones de la última ejecución (estado, símbolo leído, símbolo escrito, movimiento y cinta resultante).

**Opción 3:** guarda esa misma información en un archivo llamado `registro_mt.txt`, en la carpeta donde ejecutaste el programa.

**Opción 4:** recuerda cómo están definidos el AFD y la Máquina de Turing.

## Un ejemplo rápido

```
Seleccione una opción: 1
Ingrese la cadena cifrada: 2jqnc

[AFD] Recorrido de estados: q0 -> q1 -> q3 -> q3 -> q3 -> q3
[AFD] Cadena ACEPTADA. Se inicia la Máquina de Turing.

Cinta inicial     : ###2jqnc###
Cadena de salida  : hola
Estado final      : qf
```

## Cómo está organizado el código

Todo está en un solo archivo, dividido en partes:

- **`AFD`**: valida que la cadena tenga la forma `[0-9]{1,2}[a-z]*`.
- **`construir_delta()`**: la tabla de transiciones de la Máquina de Turing, igual a la del informe teórico (estados `q0` a `q9` y `qf`).
- **`MaquinaTuring`**: la cinta, el cabezal y la ejecución paso a paso. También guarda el registro de cambios.
- **`main()`**: el menú y la salida por pantalla.

## Cosas que conviene saber

- Se usa el alfabeto de 26 letras (`a-z`), sin la `ñ`.
- El desplazamiento puede ir de 0 a 99. La letra `a` retrocede a `z`, igual que en un cifrado César normal.
- Si ingresas solo dígitos (por ejemplo `5`), la palabra descifrada queda vacía y la salida aparece en blanco.
