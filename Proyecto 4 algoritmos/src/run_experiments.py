"""Genera dataset, tres corridas, CSV de resultados y figuras del proyecto."""
from __future__ import annotations

import csv
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from ga_route_optimizer import Point, genetic_algorithm, random_baseline, write_csv

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "resultados"
DATA.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)


def make_dataset() -> list[Point]:
    # Coordenadas sintéticas de un centro de distribución y 12 clientes.
    vals = [
        ("DEP", 50, 50), ("A", 12, 76), ("B", 25, 88), ("C", 44, 92),
        ("D", 72, 85), ("E", 91, 68), ("F", 84, 42), ("G", 96, 18),
        ("H", 69, 10), ("I", 43, 20), ("J", 18, 12), ("K", 7, 39),
        ("L", 34, 55),
    ]
    points = [Point(*v) for v in vals]
    with open(DATA / "clientes.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["code", "x", "y", "type"])
        for p in points:
            writer.writerow([p.code, p.x, p.y, "depot" if p.code == "DEP" else "customer"])
    return points


def font(size: int):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def chart_convergence(runs: list[dict], baseline: dict, path: Path) -> None:
    w, h = 1200, 700
    image = Image.new("RGB", (w, h), (250, 252, 255)); draw = ImageDraw.Draw(image)
    # axes
    draw.line((90, 610, 1120, 610), fill=(60, 70, 80), width=2); draw.line((90, 70, 90, 610), fill=(60, 70, 80), width=2)
    all_vals = [v for r in runs for v in r["convergence"]] + [baseline["best_distance"]]
    lo, hi = min(all_vals) - 5, max(all_vals) + 5
    def point(i, val, n, color):
        x = 90 + int(i / max(1, n - 1) * 1030)
        y = 610 - int((val - lo) / (hi - lo) * 530)
        draw.ellipse((x-3,y-3,x+3,y+3), fill=color)
    colors = [(22, 95, 160), (30, 145, 80), (205, 105, 25)]
    for run, color in zip(runs, colors):
        vals = run["convergence"]
        for i in range(1, len(vals)):
            point(i, vals[i], len(vals), color)
    # baseline as dashed horizontal line at its best value
    by = 610 - int((baseline["best_distance"] - lo) / (hi - lo) * 530)
    for x in range(90, 1120, 12): draw.line((x, by, min(x+7,1120), by), fill=(170,45,45), width=2)
    draw.text((90, 20), "Convergencia del algoritmo genético", fill=(30,40,50), font=font(28))
    draw.text((490, 635), "Generación", fill=(30,40,50), font=font(20)); draw.text((10, 260), "Distancia", fill=(30,40,50), font=font(20))
    for idx, (label, color) in enumerate(zip(["Semilla 42", "Semilla 123", "Semilla 2026", "Base aleatoria"], colors+[(170,45,45)])):
        x=760+(idx%2)*190; y=50+(idx//2)*30; draw.rectangle((x,y,x+18,y+12),fill=color); draw.text((x+25,y-3),label,fill=(30,40,50),font=font(16))
    image.save(path.with_suffix('.png'))


def chart_bars(runs: list[dict], baseline: dict, path: Path) -> None:
    w, h = 1100, 650
    image = Image.new("RGB", (w, h), (250, 252, 255)); draw = ImageDraw.Draw(image)
    vals = [r["best_distance"] for r in runs] + [baseline["best_distance"]]
    hi = max(vals) * 1.10; basey = 560; top = 90
    draw.line((80, basey, 1040, basey), fill=(60,70,80), width=2); draw.line((80, top, 80, basey), fill=(60,70,80), width=2)
    colors = [(22, 95, 160), (30, 145, 80), (205, 105, 25), (170, 45, 45)]
    for i, val in enumerate(vals):
        x0 = 150 + i * 220; x1 = x0 + 100
        y = basey - int((val / hi) * (basey - top))
        draw.rectangle((x0, y, x1, basey), fill=colors[i]); draw.text((x0-20, basey+15), ["GA 42","GA 123","GA 2026","Aleatoria"][i], fill=(30,40,50), font=font(18)); draw.text((x0+6,y-30), f"{val:.1f}", fill=(30,40,50), font=font(16))
    draw.text((80, 20), "Distancia final: algoritmo genético y línea base", fill=(30,40,50), font=font(28)); draw.text((10, 260), "Unidades", fill=(30,40,50), font=font(18))
    image.save(path.with_suffix('.png'))


def route_plot(points: list[Point], route: list[int], path: Path) -> None:
    w, h = 900, 700
    image = Image.new("RGB", (w, h), (250, 252, 255)); draw = ImageDraw.Draw(image)
    def xy(p): return (70 + int(p.x/100*760), 620 - int(p.y/100*550))
    seq = [0] + route + [0]
    for i in range(len(seq)-1): draw.line((*xy(points[seq[i]]), *xy(points[seq[i+1]])), fill=(22,95,160), width=3)
    for i,p in enumerate(points):
        x,y=xy(p); c=(170,45,45) if i==0 else (30,145,80)
        draw.ellipse((x-7,y-7,x+7,y+7), fill=c); draw.text((x+9,y-10), p.code, fill=(30,40,50), font=font(16))
    draw.text((70, 20), "Mejor ruta encontrada", fill=(30,40,50), font=font(28)); draw.text((70, 650), "Inicio y fin: depósito DEP", fill=(30,40,50), font=font(18))
    image.save(path.with_suffix('.png'))


def main() -> None:
    points = make_dataset()
    seeds = [42, 123, 2026]
    runs = [genetic_algorithm(points, seed=s) for s in seeds]
    baselines = [random_baseline(points, seed=s + 1000) for s in seeds]
    baseline = min(baselines, key=lambda x: x["best_distance"])
    rows = []
    for run, bl in zip(runs, baselines):
        improvement = 100 * (bl["best_distance"] - run["best_distance"]) / bl["best_distance"]
        rows.append({"seed": run["seed"], "ga_distance": f'{run["best_distance"]:.3f}', "baseline_distance": f'{bl["best_distance"]:.3f}', "improvement_pct": f'{improvement:.2f}', "route": "-".join(run["best_route_codes"])})
    write_csv(OUT / "resumen_corridas.csv", rows, list(rows[0]))
    with open(OUT / "convergencia.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh); writer.writerow(["generation", *[f"seed_{s}" for s in seeds], "baseline_best"])
        for i in range(len(runs[0]["convergence"])):
            writer.writerow([i, *[f'{r["convergence"][i]:.4f}' for r in runs], f'{baseline["best_distance"]:.4f}'])
    with open(OUT / "corridas_completas.json", "w", encoding="utf-8") as fh:
        json.dump({"dataset": [p.__dict__ for p in points], "runs": runs, "baselines": baselines}, fh, indent=2, ensure_ascii=False)
    chart_convergence(runs, baseline, OUT / "convergencia.png")
    chart_bars(runs, baseline, OUT / "comparacion.png")
    best = min(runs, key=lambda r: r["best_distance"])
    route_plot(points, best["best_route_indices"], OUT / "mejor_ruta.png")
    print(json.dumps({"runs": rows, "best_seed": best["seed"], "best_distance": best["best_distance"], "baseline_distance": baseline["best_distance"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
