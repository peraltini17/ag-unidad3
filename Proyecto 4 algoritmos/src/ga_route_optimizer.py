"""Optimización de una ruta de reparto con un algoritmo genético.

El programa no depende de librerías externas. Lee un CSV de puntos, ejecuta
una corrida reproducible y escribe resultados de convergencia y la mejor ruta.
"""
from __future__ import annotations

import csv
import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Point:
    code: str
    x: float
    y: float


def load_points(path: str | Path) -> list[Point]:
    with open(path, newline="", encoding="utf-8") as fh:
        return [Point(r["code"], float(r["x"]), float(r["y"])) for r in csv.DictReader(fh)]


def distance(a: Point, b: Point) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def route_distance(route: list[int], points: list[Point]) -> float:
    seq = [0] + route + [0]
    return sum(distance(points[seq[i]], points[seq[i + 1]]) for i in range(len(seq) - 1))


def initial_population(n_customers: int, size: int, rng: random.Random) -> list[list[int]]:
    base = list(range(1, n_customers + 1))
    return [rng.sample(base, len(base)) for _ in range(size)]


def tournament(population: list[list[int]], scores: list[float], rng: random.Random, k: int = 3) -> list[int]:
    candidates = rng.sample(range(len(population)), k)
    winner = min(candidates, key=lambda idx: scores[idx])
    return population[winner][:]


def order_crossover(a: list[int], b: list[int], rng: random.Random) -> tuple[list[int], list[int]]:
    i, j = sorted(rng.sample(range(len(a)), 2))
    def child(first: list[int], second: list[int]) -> list[int]:
        out = [None] * len(first)
        out[i:j] = first[i:j]
        rest = [gene for gene in second if gene not in out]
        ptr = 0
        for pos in list(range(0, i)) + list(range(j, len(first))):
            out[pos] = rest[ptr]
            ptr += 1
        return out  # type: ignore[return-value]
    return child(a, b), child(b, a)


def swap_mutation(route: list[int], probability: float, rng: random.Random) -> None:
    if rng.random() < probability:
        i, j = rng.sample(range(len(route)), 2)
        route[i], route[j] = route[j], route[i]


def genetic_algorithm(
    points: list[Point],
    seed: int,
    population_size: int = 80,
    generations: int = 250,
    crossover_rate: float = 0.90,
    mutation_rate: float = 0.12,
    elite_size: int = 2,
) -> dict:
    rng = random.Random(seed)
    population = initial_population(len(points) - 1, population_size, rng)
    convergence: list[float] = []
    for _ in range(generations + 1):
        scores = [route_distance(route, points) for route in population]
        convergence.append(min(scores))
        if len(convergence) == generations + 1:
            break
        ranked = sorted(zip(scores, population), key=lambda item: item[0])
        next_population = [route[:] for _, route in ranked[:elite_size]]
        while len(next_population) < population_size:
            p1 = tournament(population, scores, rng)
            p2 = tournament(population, scores, rng)
            if rng.random() < crossover_rate:
                c1, c2 = order_crossover(p1, p2, rng)
            else:
                c1, c2 = p1, p2
            swap_mutation(c1, mutation_rate, rng)
            swap_mutation(c2, mutation_rate, rng)
            next_population.extend([c1, c2])
        population = next_population[:population_size]
    final_scores = [route_distance(route, points) for route in population]
    idx = min(range(len(population)), key=lambda i: final_scores[i])
    return {
        "seed": seed,
        "best_route_indices": population[idx],
        "best_route_codes": [points[i].code for i in [0] + population[idx] + [0]],
        "best_distance": final_scores[idx],
        "convergence": convergence,
        "parameters": {
            "population_size": population_size,
            "generations": generations,
            "crossover_rate": crossover_rate,
            "mutation_rate": mutation_rate,
            "elite_size": elite_size,
        },
    }


def random_baseline(points: list[Point], seed: int, samples: int = 5000) -> dict:
    rng = random.Random(seed)
    best_route = None
    best_score = float("inf")
    history: list[float] = []
    base = list(range(1, len(points)))
    for _ in range(samples):
        route = rng.sample(base, len(base))
        score = route_distance(route, points)
        if score < best_score:
            best_score, best_route = score, route
        history.append(best_score)
    return {
        "seed": seed,
        "samples": samples,
        "best_route_indices": best_route,
        "best_route_codes": [points[i].code for i in [0] + best_route + [0]],
        "best_distance": best_score,
        "convergence": history,
    }


def write_csv(path: str | Path, rows: Iterable[dict], fieldnames: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="run.json")
    args = parser.parse_args()
    points = load_points(args.dataset)
    result = genetic_algorithm(points, args.seed)
    baseline = random_baseline(points, args.seed + 1000)
    result["baseline"] = baseline
    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, ensure_ascii=False)
    print(json.dumps({"seed": args.seed, "ga_distance": result["best_distance"], "baseline_distance": baseline["best_distance"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
