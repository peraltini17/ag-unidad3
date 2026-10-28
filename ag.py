"""
Algoritmo Genetico para maximizar f(x) = x * sin(10*pi*x) + 1 en [-1, 2]
Unidad 3 - Implementacion practica

Representacion: BINARIA (cromosoma de N bits que codifica x en [-1, 2])
Seleccion:      Torneo
Cruce:          Dos puntos
Mutacion:       Bit-flip (por gen, con prob. pm)
Elitismo:       configurable
"""
import json
import math
import random
import sys

# ----------------------- Funcion objetivo / aptitud -----------------------
# f(x) = x*sin(10*pi*x) + 1, dominio [-1, 2]
# Se usa directamente como aptitud (es un problema de maximizacion).
def f(x):
    return x * math.sin(10 * math.pi * x) + 1.0

A, B = -1.0, 2.0  # limites del dominio

# --------------------------- Codificacion ---------------------------------
# Mapeo binario->real: x = A + (B - A) * entero(cromosoma) / (2^N - 1)
def decodificar(cromosoma, num_bits):
    entero = int("".join(map(str, cromosoma)), 2)
    return A + (B - A) * entero / (2 ** num_bits - 1)

def aptitud(cromosoma, num_bits):
    return f(decodificar(cromosoma, num_bits))

# ------------------------- Operadores geneticos ---------------------------
def poblacion_inicial(n, num_bits, rng):
    return [[rng.randint(0, 1) for _ in range(num_bits)] for _ in range(n)]

def seleccion_torneo(poblacion, fits, tam_torneo, rng):
    """Torneo: elige k individuos al azar y devuelve el de mayor aptitud."""
    contendientes = rng.sample(range(len(poblacion)), tam_torneo)
    ganador = max(contendientes, key=lambda i: fits[i])
    return list(poblacion[ganador])

def cruce_dos_puntos(p1, p2, rng):
    """Cruce de dos puntos: intercambia el segmento entre dos cortes."""
    if len(p1) < 3:
        return list(p1), list(p2)
    i, j = sorted(rng.sample(range(1, len(p1)), 2))
    h1 = p1[:i] + p2[i:j] + p1[j:]
    h2 = p2[:i] + p1[i:j] + p2[j:]
    return h1, h2

def mutacion_bitflip(cromosoma, pm, rng):
    """Muta cada gen (bit) con probabilidad pm."""
    return [(1 - g) if rng.random() < pm else g for g in cromosoma]

# ------------------------------ Algoritmo ---------------------------------
def ejecutar_ag(cfg):
    rng = random.Random(cfg["semilla"])
    n, N = cfg["poblacion"], cfg["num_bits"]
    pc, pm = cfg["prob_cruce"], cfg["prob_mutacion"]
    k, elite = cfg["tam_torneo"], cfg["elitismo"]

    pob = poblacion_inicial(n, N, rng)
    historial = []  # mejor aptitud por generacion (para la grafica)
    mejor, mejor_fit = None, -math.inf

    for gen in range(cfg["generaciones"]):
        fits = [aptitud(c, N) for c in pob]
        # Registrar y actualizar el mejor global
        i_best = max(range(n), key=lambda i: fits[i])
        if fits[i_best] > mejor_fit:
            mejor_fit, mejor = fits[i_best], list(pob[i_best])
        historial.append(mejor_fit)

        # Ordenar por aptitud para aplicar elitismo
        orden = sorted(range(n), key=lambda i: fits[i], reverse=True)
        nueva_pob = [list(pob[i]) for i in orden[:elite]]

        # Rellenar el resto con descendencia (seleccion -> cruce -> mutacion)
        while len(nueva_pob) < n:
            p1 = seleccion_torneo(pob, fits, k, rng)
            p2 = seleccion_torneo(pob, fits, k, rng)
            if rng.random() < pc:
                h1, h2 = cruce_dos_puntos(p1, p2, rng)
            else:
                h1, h2 = p1, p2
            nueva_pob.append(mutacion_bitflip(h1, pm, rng))
            if len(nueva_pob) < n:
                nueva_pob.append(mutacion_bitflip(h2, pm, rng))
        pob = nueva_pob

    # Registrar la ultima generacion
    fits = [aptitud(c, N) for c in pob]
    i_best = max(range(n), key=lambda i: fits[i])
    if fits[i_best] > mejor_fit:
        mejor_fit, mejor = fits[i_best], list(pob[i_best])
    historial.append(mejor_fit)
    return mejor, mejor_fit, historial

# ---------------------------- Validacion ----------------------------------
def fuerza_bruta(num_bits=20):
    """Explora la malla con 2^num_bits puntos y devuelve el mejor (x, f)."""
    mejor_x, mejor_f = A, -math.inf
    for i in range(2 ** num_bits):
        x = A + (B - A) * i / (2 ** num_bits - 1)
        if f(x) > mejor_f:
            mejor_x, mejor_f = x, f(x)
    return mejor_x, mejor_f

# -------------------------------- Main ------------------------------------
def main():
    # Menú interactivo: elegir config.json o parametros manuales
    print("=== Algoritmo Genetico: f(x) = x*sin(10*pi*x) + 1 en [-1,2] ===")
    op = input("Cargar config.json? [s/n]: ").strip().lower()
    if op == "s":
        with open("config.json", encoding="utf-8") as fh:
            cfg = json.load(fh)
    else:
        cfg = {
            "poblacion": int(input("Tamaño de poblacion: ")),
            "generaciones": int(input("Generaciones: ")),
            "prob_cruce": float(input("Prob. de cruce: ")),
            "prob_mutacion": float(input("Prob. de mutacion: ")),
            "semilla": int(input("Semilla: ")),
            "num_bits": int(input("Bits por cromosoma: ")),
            "tam_torneo": int(input("Tamaño de torneo: ")),
            "elitismo": int(input("Individuos de elitismo: ")),
        }

    mejor, mejor_fit, hist = ejecutar_ag(cfg)
    mejor_x = decodificar(mejor, cfg["num_bits"])
    bx, bf = fuerza_bruta(20)

    print("\n--- Resultados ---")
    print(f"Mejor individuo (bits): {''.join(map(str, mejor))}")
    print(f"x = {mejor_x:.6f}   f(x) = {mejor_fit:.6f}")
    print(f"Fuerza bruta: x = {bx:.6f}   f(x) = {bf:.6f}")
    print(f"Error absoluto en f: {abs(bf - mejor_fit):.2e}")

    # Grafica de convergencia (matplotlib opcional)
    try:
        import matplotlib.pyplot as plt
        plt.figure(figsize=(7, 4))
        plt.plot(hist, lw=2)
        plt.xlabel("Generacion")
        plt.ylabel("Mejor aptitud")
        plt.title("Convergencia del AG")
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig("convergencia.png", dpi=150)
        print("Grafica guardada en convergencia.png")
    except ImportError:
        print("matplotlib no disponible; se omite la grafica.")

if __name__ == "__main__":
    main()

