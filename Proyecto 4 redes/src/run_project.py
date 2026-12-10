"""Entrena y demuestra dos redes neuronales clásicas con datos sintéticos."""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "A": ("01110", "10001", "10001", "11111", "10001"),
    "B": ("11110", "10001", "11110", "10001", "11110"),
}
INK = "#152d3b"
PAPER = "#f6f9fa"
COLORS = {"A": "#155c96", "B": "#ac530e", "C": "#14765a"}


def font(size):
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def bipolar(rows):
    return [1 if char == "1" else -1 for row in rows for char in row]


def fit_hopfield(patterns):
    """Regla de Hebb sin normalización, con pesos simétricos y diagonal cero."""
    size = len(patterns[0])
    return [[sum(p[i] * p[j] for p in patterns) if i != j else 0
             for j in range(size)] for i in range(size)]


def recover(weights, entry, max_sweeps=20):
    """Guarda la entrada y cada barrido asíncrono; los empates conservan el bit."""
    state = entry[:]

    def snapshot(changes):
        energy = -0.5 * sum(bit * sum(w * v for w, v in zip(row, state))
                            for bit, row in zip(state, weights))
        return {"state": state[:], "changes": changes, "energy": energy}

    history = [snapshot(None)]
    for _ in range(max_sweeps):
        changes = 0
        for i, row in enumerate(weights):
            field = sum(w * bit for w, bit in zip(row, state))
            if field and field * state[i] < 0:
                state[i] *= -1
                changes += 1
        history.append(snapshot(changes))
        if changes == 0:
            break
    return history


def flip(pattern, positions):
    indices = set(positions)
    return [-bit if i in indices else bit for i, bit in enumerate(pattern)]


def hamming(a, b):
    return sum(x != y for x, y in zip(a, b))


def render_hopfield(history, target, path):
    cols = min(4, len(history))
    image = Image.new("RGB", (max(800, cols * 255), 68 + 238 * math.ceil(len(history) / cols)), PAPER)
    draw = ImageDraw.Draw(image)
    draw.text((26, 15), "Hopfield · estado después de cada barrido", fill=INK, font=font(28))
    for i, step in enumerate(history):
        x, y = 30 + (i % cols) * 255, 68 + (i // cols) * 238
        for k, value in enumerate(step["state"]):
            cx, cy = x + (k % 5) * 25, y + (k // 5) * 25
            draw.rectangle((cx, cy, cx + 21, cy + 21), fill=COLORS["A"] if value == 1 else "#e1e9ee")
        draw.text((x, y + 129), "Entrada" if i == 0 else f"Barrido {i}", fill=INK, font=font(22))
        label = "" if target is None else f" · errores {hamming(step['state'], target)}"
        draw.text((x, y + 160), f"E = {step['energy']:.0f}{label}", fill=INK, font=font(18))
    image.save(path)


def demo_hopfield(args, data, out):
    patterns = {key: bipolar(rows) for key, rows in PATTERNS.items()}
    weights = fit_hopfield(list(patterns.values()))
    with (data / "patrones.json").open("w", encoding="utf-8") as stream:
        json.dump(PATTERNS, stream, indent=2)
    for key, pattern in patterns.items():
        if recover(weights, pattern)[-1]["state"] != pattern:
            raise RuntimeError(f"El patrón {key} no es estable")
    cases = [("A", [1, 7, 18]), ("B", [0, 6, 19])]
    results = {}
    for key, positions in cases:
        history = recover(weights, flip(patterns[key], positions))
        results[key] = {"flips_zero_based": positions, "history": history,
                        "recovered": history[-1]["state"] == patterns[key]}
        render_hopfield(history, patterns[key], out / f"hopfield_{key}.png")
    rng = random.Random(73)
    sensitivity = []
    for count in (1, 3, 5, 8, 12):
        hits = sum(recover(weights, flip(pattern, rng.sample(range(25), count)))[-1]["state"] == pattern
                   for pattern in patterns.values() for _ in range(50))
        sensitivity.append({"flips": count, "hits": hits, "trials": 100})
    (out / "hopfield_results.json").write_text(json.dumps({"cases": results, "sensitivity": sensitivity}, indent=2), encoding="utf-8")
    if args.input_pattern:
        target = None
        entry = bipolar(args.input_pattern.split("/"))
    else:
        target = patterns[args.pattern]
        entry = flip(target, args.flip)
    history = recover(weights, entry)
    for sweep, step in enumerate(history):
        label = "Entrada" if sweep == 0 else f"Barrido {sweep} · cambios {step['changes']}"
        print(f"{label} · energía {step['energy']:g}")
        bits = ["#" if bit == 1 else "." for bit in step['state']]
        for i in range(0, 25, 5):
            print(" ".join(bits[i:i+5]))
    match = next((key for key, val in patterns.items() if val == history[-1]["state"]), None)
    print(f"Patrón final: {match or 'estado no almacenado'}")
    if args.input_pattern or args.pattern != "A" or args.flip != [1, 7, 18]:
        render_hopfield(history, target, out / "hopfield_personalizada.png")


def winner(value, weights):
    return min(range(len(weights)), key=lambda i: math.dist(value, weights[i]))


def quantization(points, weights):
    return sum(math.dist(point, weights[winner(point, weights)]) for point in points) / len(points)


def fit_som(points, size, epochs, rng):
    """Actualiza prototipos y vecinos con distancia gaussiana en la rejilla."""
    sites = [(i % size, i // size) for i in range(size * size)]
    weights = [(rng.random(), rng.random()) for _ in sites]
    order = points[:]
    errors = [quantization(points, weights)]
    for epoch in range(epochs):
        rate = 0.45 * (0.04 / 0.45) ** (epoch / max(1, epochs - 1))
        radius = 1.8 * (0.25 / 1.8) ** (epoch / max(1, epochs - 1))
        rng.shuffle(order)
        for point in order:
            best = winner(point, weights)
            for i, (x, y) in enumerate(weights):
                strength = rate * math.exp(-math.dist(sites[best], sites[i]) ** 2 / (2 * radius**2))
                weights[i] = (x + strength * (point[0] - x), y + strength * (point[1] - y))
        errors.append(quantization(points, weights))
    return weights, errors


def plot_map(samples, weights, counts, size, path):
    image = Image.new("RGB", (1050, 685), PAPER)
    d = ImageDraw.Draw(image)
    d.text((56, 18), f"Kohonen · prototipos de una rejilla {size} × {size}", fill=INK, font=font(28))
    def xy(point):
        return (78 + point[0] * 610, 578 - point[1] * 485)
    for i in range(6):
        val = i / 5
        x, y = xy((val, val))
        d.line((x, 93, x, 578), fill="#d9e3e9")
        d.line((78, y, 688, y), fill="#d9e3e9")
        d.text((x - 12, 591), f"{val:.1f}", fill=INK, font=font(16))
        d.text((37, y - 8), f"{val:.1f}", fill=INK, font=font(16))
    d.text((372, 620), "x", fill=INK, font=font(20))
    d.text((17, 322), "y", fill=INK, font=font(20))
    for point, group in samples:
        x, y = xy(point)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=COLORS[group])
    for i, point in enumerate(weights):
        if i % size < size - 1:
            d.line([xy(point), xy(weights[i + 1])], fill=INK, width=3)
        if i + size < len(weights):
            d.line([xy(point), xy(weights[i + size])], fill=INK, width=3)
    for i, point in enumerate(weights, 1):
        x, y = xy(point)
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill="white", outline=INK, width=2)
        d.text((x, y), str(i), anchor="mm", fill=INK, font=font(14))
    for i, (label, color) in enumerate(COLORS.items()):
        y = 120 + 41 * i
        d.ellipse((735, y + 6, 750, y + 21), fill=color)
        d.text((766, y), f"Grupo de origen {label}", fill=INK, font=font(20))
    for i, label in enumerate(("Círculos: prototipos", "Líneas: vecinos en la rejilla", f"Unidades ocupadas: {sum(bool(c) for c in counts)}/{len(weights)}")):
        d.text((735, 287 + 42 * i), label, fill=INK, font=font(19))
    image.save(path)


def demo_som(args, data, out):
    rng = random.Random(2026)
    samples = []
    for label, (cx, cy) in zip(COLORS, ((0.2, 0.2), (0.8, 0.25), (0.5, 0.8))):
        for _ in range(50):
            point = tuple(max(0, min(1, rng.gauss(mu, 0.08))) for mu in (cx, cy))
            samples.append((point, label))
    with (data / "som_points.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["x", "y", "grupo_origen"])
        writer.writerows([(*point, label) for point, label in samples])
    weights, errors = fit_som([point for point, _ in samples], args.size, args.epochs, rng)
    counts = [Counter() for _ in weights]
    with (out / "som_asignaciones.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["x", "y", "grupo_origen", "bmu"])
        for point, label in samples:
            index = winner(point, weights)
            counts[index][label] += 1
            writer.writerow([*point, label, index + 1])
    with (out / "som_error_por_epoca.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["epoca", "error_cuantizacion"])
        writer.writerows(enumerate(errors))
    report = {"topology": [args.size, args.size], "epochs": args.epochs, "seed": 2026,
              "weights": weights, "occupied": sum(bool(c) for c in counts),
              "initial_qe": errors[0], "final_qe": errors[-1], "labels_per_bmu": counts}
    (out / "som_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    plot_map(samples, weights, counts, args.size, out / "som_mapa_final.png")
    plot_quantization(errors, out / "som_evolucion.png")
    print(f"SOM {args.size}×{args.size}: error de cuantización de {errors[0]:.4f} a {errors[-1]:.4f}")


def plot_quantization(errors, path):
    """Dibuja la distancia promedio a la BMU desde la inicialización."""
    image = Image.new("RGB", (1000, 520), PAPER)
    draw = ImageDraw.Draw(image)
    draw.text((65, 18), "Error de cuantización por época", fill=INK, font=font(28))
    left, top, right, bottom = 104, 84, 940, 432
    ymax = math.ceil(max(errors) * 20) / 20

    def coordinates(epoch, value):
        return left + (right-left)*epoch/(len(errors)-1), bottom - (bottom-top)*value/ymax

    for tick in range(5):
        value = ymax * tick / 4
        _, y = coordinates(0, value)
        draw.line((left, y, right, y), fill="#d9e3e9")
        draw.text((42, y-10), f"{value:.2f}", fill=INK, font=font(19))
    for epoch in sorted(set(round((len(errors)-1)*i/4) for i in range(5))):
        x, _ = coordinates(epoch, 0)
        draw.text((x, bottom+8), str(epoch), anchor="mt", fill=INK, font=font(19))
    draw.line([coordinates(i, v) for i, v in enumerate(errors)], fill=COLORS["A"], width=4)
    draw.text(((left+right)/2, 486), "Época (0 = inicialización)", anchor="mm", fill=INK, font=font(21))
    image.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=("both", "hopfield", "som"), default="both")
    parser.add_argument("--pattern", choices=PATTERNS, default="A")
    parser.add_argument("--flip", type=int, nargs="*", default=[1, 7, 18], help="Índices de bits entre 0 y 24")
    parser.add_argument("--input-pattern", help="Cinco filas binarias separadas por '/', p. ej. 01110/10001/10001/11111/10001")
    parser.add_argument("--size", type=int, choices=(2, 3, 4, 5), default=3)
    parser.add_argument("--epochs", type=int, default=80)
    parser.add_argument("--out", type=Path, default=ROOT / "resultados")
    args = parser.parse_args()
    if any(i < 0 or i > 24 for i in args.flip) or len(set(args.flip)) != len(args.flip):
        parser.error("--flip admite índices distintos de 0 a 24")
    if args.input_pattern:
        rows = args.input_pattern.split("/")
        if len(rows) != 5 or any(len(row) != 5 or set(row) - {"0", "1"} for row in rows):
            parser.error("--input-pattern requiere cinco filas de cinco bits")
    if args.epochs < 1:
        parser.error("--epochs debe ser positivo")
    args.out.mkdir(parents=True, exist_ok=True)
    data = ROOT / "data"
    data.mkdir(exist_ok=True)
    if args.model in ("both", "hopfield"):
        demo_hopfield(args, data, args.out)
    if args.model in ("both", "som"):
        demo_som(args, data, args.out)


if __name__ == "__main__":
    main()

