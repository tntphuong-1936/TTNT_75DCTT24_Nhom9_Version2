"""Slime Mould Algorithm (SMA) continuous optimizer for benchmark functions.

Implements the SMA search equations for minimization and is intentionally
separate from algorithms/sma.py, which optimizes THE STUDENT PLAN schedules.
"""
from __future__ import annotations

import time
import numpy as np


def run_original_sma(
    objective,
    dimension=30,
    population_size=30,
    iterations=500,
    lower_bound=-100.0,
    upper_bound=100.0,
    seed=2026,
    z=0.03,
):
    """Minimize objective with SMA; return best solution, history and runtime."""
    if dimension < 1:
        raise ValueError("dimension must be >= 1")
    if population_size < 4:
        raise ValueError("population_size must be >= 4")
    if iterations < 1:
        raise ValueError("iterations must be >= 1")
    if lower_bound >= upper_bound:
        raise ValueError("lower_bound must be smaller than upper_bound")

    rng = np.random.default_rng(seed)
    lb = np.full(dimension, float(lower_bound))
    ub = np.full(dimension, float(upper_bound))
    population = rng.uniform(lb, ub, size=(population_size, dimension))
    values = np.asarray([objective(x) for x in population], dtype=float)

    best_idx = int(np.argmin(values))
    best_position = population[best_idx].copy()
    best_fitness = float(values[best_idx])
    history = []

    started = time.perf_counter()

    for iteration in range(iterations):
        order = np.argsort(values)
        sorted_values = values[order]
        best_idx = int(order[0])
        worst_idx = int(order[-1])
        current_best = float(sorted_values[0])
        current_worst = float(sorted_values[-1])
        span = current_worst - current_best

        # Adaptive weights: stronger individuals receive larger positive weights.
        weights = np.ones((population_size, dimension), dtype=float)
        half = population_size // 2
        for rank, idx in enumerate(order):
            ratio = (current_best - values[idx]) / (span + 1e-12) + 1.0
            magnitude = np.log10(max(ratio, 1e-12) + 1.0)
            if rank < half:
                weights[idx] = 1.0 + rng.random(dimension) * magnitude
            else:
                weights[idx] = 1.0 - rng.random(dimension) * magnitude

        # a decreases from atanh(1) toward 0; b decreases linearly toward 0.
        progress = (iteration + 1) / iterations
        a = np.arctanh(np.clip(1.0 - progress, -0.999999, 0.999999))
        b = 1.0 - progress

        new_population = population.copy()
        for i in range(population_size):
            fitness_probability = np.tanh(
                abs(float(values[i]) - current_best) / (span + 1e-12)
            )
            vb = rng.uniform(-a, a, dimension)
            vc = rng.uniform(-b, b, dimension)

            if rng.random() < z:
                candidate = rng.uniform(lb, ub)
            elif rng.random() < fitness_probability:
                # Select two individuals; SMA uses their weighted difference.
                r1, r2 = rng.choice(population_size, size=2, replace=False)
                candidate = (
                    best_position
                    + vb * (weights[i] * population[r1] - population[r2])
                )
            else:
                candidate = vc * population[i]

            new_population[i] = np.clip(candidate, lb, ub)

        new_values = np.asarray(
            [objective(x) for x in new_population], dtype=float
        )
        population, values = new_population, new_values

        generation_best_idx = int(np.argmin(values))
        if values[generation_best_idx] < best_fitness:
            best_fitness = float(values[generation_best_idx])
            best_position = population[generation_best_idx].copy()

        # Elitism: preserve the best-so-far solution.
        current_worst_idx = int(np.argmax(values))
        if best_fitness < float(values[current_worst_idx]):
            population[current_worst_idx] = best_position.copy()
            values[current_worst_idx] = best_fitness

        history.append(best_fitness)

    elapsed = time.perf_counter() - started
    return {
        "algorithm": "SMA-original",
        "best_position": best_position,
        "best_fitness": float(best_fitness),
        "history": history,
        "execution_seconds": float(elapsed),
        "iterations": int(iterations),
        "population_size": int(population_size),
        "dimension": int(dimension),
    }
