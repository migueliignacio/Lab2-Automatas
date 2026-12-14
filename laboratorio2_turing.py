#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autómatas y Lenguajes Formales - Laboratorio 2 (Solución Programada, Tarea 2)
Desencriptado César con una Máquina de Turing de tipo Traductor.

Contenido:
  1. AFD  : valida que la cadena pertenezca a [0-9]{1,2}[a-z]*
  2. MT   : implementada EXACTAMENTE según la tabla de transiciones δ de la
            solución teórica (estados q0..q9 y qf, blanco '#').
  3. Registro de cambios: cada símbolo que la MT modifica en la cinta, más
     el estado de la cinta al inicio de cada iteración.
  4. Menú por consola y salida por pantalla (cadena resultante + cambios).
"""

DIGITOS = "0123456789"
LETRAS = "abcdefghijklmnopqrstuvwxyz"
BLANCO = "#"


# =====================================================================
# 1. AUTÓMATA FINITO DETERMINÍSTICO  M = (Q, Σ, δ, q0, F)
# =====================================================================
class AFD:
    """AFD que reconoce [0-9]{1,2}[a-z]* (misma tabla del informe teórico)."""

    Q = {"q0", "q1", "q2", "q3", "qs"}
    SIGMA = set(DIGITOS) | set(LETRAS)
    INICIAL = "q0"
    FINALES = {"q1", "q2", "q3"}

    # Tabla de transiciones: estado -> (si dígito, si letra)   ("otro" -> qs)
    TABLA = {
        "q0": ("q1", "qs"),
        "q1": ("q2", "q3"),
        "q2": ("qs", "q3"),
        "q3": ("qs", "q3"),
        "qs": ("qs", "qs"),
    }

    def transicion(self, estado, simbolo):
        if simbolo in DIGITOS:
            return self.TABLA[estado][0]
        if simbolo in LETRAS:
            return self.TABLA[estado][1]
        return "qs"  # cualquier otro símbolo -> estado sumidero

    def validar(self, cadena):
        """Devuelve (aceptada, recorrido) donde recorrido es la lista de estados."""
        estado = self.INICIAL
        recorrido = [estado]
        for simbolo in cadena:
            estado = self.transicion(estado, simbolo)
            recorrido.append(estado)
        return estado in self.FINALES, recorrido


# =====================================================================
# 2. MÁQUINA DE TURING  M = (Q, Σ, Γ, δ, q0, B, F)
# =====================================================================
def retroceder(letra):
    """b->a, c->b, ..., a->z (desplazamiento circular de 1 hacia atrás)."""
    return LETRAS[(LETRAS.index(letra) - 1) % 26]


def construir_delta():
    """
    Construye δ como diccionario explícito:
        (estado, símbolo leído) -> (símbolo escrito, movimiento, nuevo estado)
    Es la tabla 5.2 del informe teórico, con las clases (1-9, a-z) expandidas.
    """
    d = {}

    def add(q, leido, escribe, mov, nuevo):
        d[(q, leido)] = (escribe, mov, nuevo)

    # q0: lectura y verificación de cero / identificación de longitud
    add("q0", "0", "0", "R", "q1")
    for c in "123456789":
        add("q0", c, c, "R", "q2")

    # q1: se leyó un '0' al inicio
    for c in LETRAS + BLANCO:
        add("q1", c, c, "L", "q9")          # contador "0" -> limpieza
    add("q1", "0", "0", "L", "q9")          # contador "00" -> limpieza
    for c in "123456789":
        add("q1", c, c, "S", "q4")          # contador "0X" (X != 0)

    # q2: se leyó un dígito 1-9 al inicio
    for c in LETRAS + BLANCO:
        add("q2", c, c, "L", "q3")          # prefijo de 1 dígito
    for c in DIGITOS:
        add("q2", c, c, "S", "q4")          # prefijo de 2 dígitos

    # q3: restar 1 al contador de 1 dígito
    for c in "123456789":
        add("q3", c, str(int(c) - 1), "R", "q7")

    # q4: restar 1 a las unidades (o cambio de decena)
    for c in "123456789":
        add("q4", c, str(int(c) - 1), "R", "q7")
    add("q4", "0", "9", "L", "q5")          # 10 -> 09, 20 -> 19 ...

    # q5: restar 1 a las decenas
    for c in "123456789":
        add("q5", c, str(int(c) - 1), "R", "q6")

    # q6: saltar las unidades (que ahora valen 9)
    add("q6", "9", "9", "R", "q7")

    # q7: transformación alfabética hacia la derecha
    for c in LETRAS:
        add("q7", c, retroceder(c), "R", "q7")
    add("q7", BLANCO, BLANCO, "L", "q8")

    # q8: retorno del cabezal hacia la izquierda hasta el blanco
    for c in DIGITOS + LETRAS:
        add("q8", c, c, "L", "q8")
    add("q8", BLANCO, BLANCO, "R", "q0")

    # q9: eliminación de dígitos '0' -> '#', luego estado final
    add("q9", "0", BLANCO, "R", "q9")
    for c in LETRAS + BLANCO:
        add("q9", c, c, "S", "qf")

    return d


class MaquinaTuring:
    ESTADOS = {"q0", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "qf"}
    INICIAL = "q0"
    FINALES = {"qf"}
    MAX_PASOS = 100000  # protección contra bucles infinitos

    def __init__(self):
        self.delta = construir_delta()
        self.reiniciar("")

    # ---------------- manejo de cinta ----------------
    def reiniciar(self, cadena, margen=3):
        """Cinta bi-infinita: el blanco '#' rodea la cadena. Cabezal en el 1er símbolo."""
        self.cinta = {}
        for i, simbolo in enumerate(cadena):
            self.cinta[margen + i] = simbolo
        self.cabezal = margen
        self.estado = self.INICIAL
        self.margen = margen
        self.pasos = []        # traza completa (todas las transiciones)
        self.cambios = []      # sólo las modificaciones de símbolos
        self.iteraciones = []  # cinta al inicio de cada iteración

    def leer(self):
        return self.cinta.get(self.cabezal, BLANCO)

    def texto_cinta(self, relleno=3):
        """Representación de la cinta con un poco de blanco a cada lado."""
        if not self.cinta:
            return BLANCO * (2 * relleno)
        lo = min(self.cinta) - relleno
        hi = max(self.cinta) + relleno
        return "".join(self.cinta.get(i, BLANCO) for i in range(lo, hi + 1))

    def resultado(self):
        """Contenido de la cinta sin los blancos de los bordes."""
        return self.texto_cinta(0).strip(BLANCO)

    # ---------------- ejecución ----------------
    def paso(self):
        """Ejecuta una transición. Devuelve False si la máquina se detiene."""
        leido = self.leer()
        clave = (self.estado, leido)
        if clave not in self.delta:
            return False  # sin transición definida: la máquina se detiene

        escribe, mov, nuevo = self.delta[clave]
        pos_antes = self.cabezal
        estado_antes = self.estado

        # escribir
        if escribe != leido:
            self.cinta[self.cabezal] = escribe
            self.cambios.append({
                "paso": len(self.pasos) + 1,
                "pos": pos_antes - self.margen,
                "antes": leido,
                "despues": escribe,
                "estado": estado_antes,
            })
        # mover
        if mov == "R":
            self.cabezal += 1
        elif mov == "L":
            self.cabezal -= 1
        self.estado = nuevo

        self.pasos.append({
            "n": len(self.pasos) + 1,
            "estado": estado_antes,
            "leido": leido,
            "escribe": escribe,
            "mov": mov,
            "nuevo": nuevo,
            "pos": pos_antes - self.margen,
            "cinta": self.texto_cinta(),
        })
        return True

    def ejecutar(self, cadena):
        """Ejecuta la MT completa. Devuelve True si termina en el estado final."""
        self.reiniciar(cadena)
        self.iteraciones.append(self.texto_cinta())  # iteración 0 = entrada
        while self.estado not in self.FINALES:
            if len(self.pasos) >= self.MAX_PASOS:
                return False
            # cada vez que el cabezal vuelve a q0 comienza una nueva iteración
            if self.estado == "q0" and self.pasos and self.pasos[-1]["nuevo"] == "q0":
                self.iteraciones.append(self.texto_cinta())
            if not self.paso():
                return False
        return True


# =====================================================================
# 3. SALIDA POR PANTALLA
# =====================================================================
def mostrar_resultado(mt, cadena_original):
    print("\n" + "=" * 60)
    print(" RESULTADO DE LA MÁQUINA DE TURING")
    print("=" * 60)
    print(f" Cadena de entrada : {cadena_original}")
    print(f" Cinta inicial     : {mt.iteraciones[0]}")
    print(f" Cinta final       : {mt.texto_cinta()}")
    print(f" Cadena de salida  : {mt.resultado()}")
    print(f" Pasos ejecutados  : {len(mt.pasos)}")
    print(f" Estado final      : {mt.estado}")

    print("\n --- Cinta al inicio de cada iteración ---")
    for i, cinta in enumerate(mt.iteraciones):
        etiqueta = "entrada" if i == 0 else f"iteración {i}"
        print(f"  {etiqueta:<12}: {cinta}")
    print(f"  {'final':<12}: {mt.texto_cinta()}")

    print("\n --- Cambios realizados en la cadena ---")
    if not mt.cambios:
        print("  (la MT no modificó ningún símbolo)")
    for c in mt.cambios:
        print(f"  paso {c['paso']:>3} | pos {c['pos']:>3} | "
              f"'{c['antes']}' -> '{c['despues']}'  (estado {c['estado']})")
    print("=" * 60)


def mostrar_traza(mt):
    if not mt.pasos:
        print("\n Aún no se ha ejecutado ninguna cadena.")
        return
    print("\n --- Traza completa de transiciones ---")
    print(f" {'N':>4} {'estado':<7}{'lee':<5}{'escribe':<9}{'mov':<5}{'nuevo':<7}cinta (después)")
    for p in mt.pasos:
        print(f" {p['n']:>4} {p['estado']:<7}{p['leido']:<5}{p['escribe']:<9}"
              f"{p['mov']:<5}{p['nuevo']:<7}{p['cinta']}")


def guardar_registro(mt, cadena, ruta="registro_mt.txt"):
    if not mt.pasos:
        print("\n Aún no se ha ejecutado ninguna cadena.")
        return
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(f"Cadena de entrada: {cadena}\n")
        f.write(f"Cadena de salida : {mt.resultado()}\n\nCambios:\n")
        for c in mt.cambios:
            f.write(f"paso {c['paso']} | pos {c['pos']} | "
                    f"'{c['antes']}' -> '{c['despues']}' ({c['estado']})\n")
        f.write("\nTraza:\n")
        for p in mt.pasos:
            f.write(f"{p['n']}: {p['estado']} lee '{p['leido']}' escribe "
                    f"'{p['escribe']}' mueve {p['mov']} -> {p['nuevo']} | {p['cinta']}\n")
    print(f"\n Registro guardado en '{ruta}'.")


def mostrar_definicion():
    print("""
 AFD  : M = (Q, Σ, δ, q0, F)
        Q = {q0, q1, q2, q3, qs}   F = {q1, q2, q3}
        Lenguaje: [0-9]{1,2}[a-z]*

 MT   : M = (Q, Σ, Γ, δ, q0, B, F)
        Q = {q0..q9, qf}   Σ = {0-9, a-z}   Γ = Σ ∪ {#}   B = '#'   F = {qf}
        q0 : lee el contador (0 -> q1, 1-9 -> q2)
        q1 : contador en 0 -> limpieza (q9) o "0X" -> q4
        q2 : separa prefijo de 1 dígito (q3) y de 2 dígitos (q4)
        q3/q4/q5/q6 : restan 1 al contador (con cambio de decena)
        q7 : retrocede cada letra una posición (a -> z) hacia la derecha
        q8 : regresa el cabezal al blanco izquierdo y reinicia en q0
        q9 : reemplaza los dígitos '0' por '#' y pasa a qf
        qf : único estado final
""")


# =====================================================================
# 4. MENÚ PRINCIPAL
# =====================================================================
def pedir_cadena():
    """Pide la cadena al usuario (se aceptan '#' alrededor, se ignoran)."""
    texto = input("\n Ingrese la cadena cifrada (ej: 2jqnc o 13ubyn): ").strip()
    return texto.strip(BLANCO)


def main():
    afd = AFD()
    mt = MaquinaTuring()
    ultima = ""

    while True:
        print("\n" + "=" * 60)
        print("  DESENCRIPTADO CÉSAR - MÁQUINA DE TURING")
        print("=" * 60)
        print("  1) Ingresar cadena y desencriptar")
        print("  2) Ver traza completa de la última ejecución")
        print("  3) Guardar registro de la última ejecución en archivo")
        print("  4) Ver definición formal (AFD y MT)")
        print("  5) Salir")
        opcion = input("\n Seleccione una opción: ").strip()

        if opcion == "1":
            cadena = pedir_cadena()
            aceptada, recorrido = afd.validar(cadena)
            print("\n [AFD] Recorrido de estados: " + " -> ".join(recorrido))
            if not aceptada:
                print(" [AFD] Cadena RECHAZADA: no pertenece a [0-9]{1,2}[a-z]*")
                continue
            print(" [AFD] Cadena ACEPTADA. Se inicia la Máquina de Turing.")
            ok = mt.ejecutar(cadena)
            ultima = cadena
            if not ok:
                print(" [MT] La máquina se detuvo sin llegar al estado final.")
                continue
            mostrar_resultado(mt, cadena)

        elif opcion == "2":
            mostrar_traza(mt)

        elif opcion == "3":
            guardar_registro(mt, ultima)

        elif opcion == "4":
            mostrar_definicion()

        elif opcion == "5":
            print("\n ¡Hasta luego!")
            break
        else:
            print("\n Opción inválida.")


if __name__ == "__main__":
    main()
