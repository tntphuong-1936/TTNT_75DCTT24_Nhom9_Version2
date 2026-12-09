"""Slime Mould Algorithm (SMA) trên vector random-key liên tục."""
from __future__ import annotations
import numpy as np
from algorithms.fitness import fitness
from algorithms.encoding import decode_random_keys


def run_sma(problem, population_size=30, iterations=100, seed=42):
    rng = np.random.default_rng(seed)
    units = problem["units"]
    dim = len(units)
    if dim == 0:
        return {"algorithm": "SMA", "position": np.array([]), "placements": [], "unscheduled": [],
                "best_fitness": 0.0, "history": [0.0], "components": {}}

    pop = rng.random((population_size, dim))
    history = []
    best_position = None
    best_value = float("inf")
    best_result = None

    def evaluate(pos):
        placements, unscheduled = decode_random_keys(
            pos, units, problem["candidate_slots"], problem["daily_study_minutes"],
            problem["fixed_study_minutes"], problem["max_daily_minutes"]
        )
        value, parts = fitness(placements, unscheduled, units, problem["fixed_study_minutes"])
        return value, placements, unscheduled, parts

    for iteration in range(iterations):
        evaluated = [evaluate(ind) for ind in pop]
        values = np.array([x[0] for x in evaluated])
        order = np.argsort(values)
        if values[order[0]] < best_value:
            best_value = float(values[order[0]])
            best_position = pop[order[0]].copy()
            best_result = evaluated[order[0]]
        history.append(best_value)

        worst = float(values[order[-1]])
        best = float(values[order[0]])
        fitness_span = max(abs(worst - best), 1e-12)
        signed_span = best - worst if abs(best - worst) > 1e-12 else -1e-12
        a = np.arctanh(np.clip(1 - (iteration + 1) / iterations, -0.999, 0.999))
        b = 1 - (iteration + 1) / iterations

        new_pop = pop.copy()
        for rank, i in enumerate(order):
            # W được tính từ thứ hạng và chênh lệch fitness như cơ chế trọng số SMA.
            if rank < population_size / 2:
                weight = 1 + rng.random(dim) * np.log10((best - values[i]) / signed_span + 1)
            else:
                weight = 1 - rng.random(dim) * np.log10((best - values[i]) / signed_span + 1)

            p = np.tanh(abs(values[i] - best_value) / fitness_span)
            vb = rng.uniform(-a, a, dim)
            vc = rng.uniform(-b, b, dim)
            if rng.random() < p:
                j, k = rng.integers(0, population_size, 2)
                new_pop[i] = best_position + vb * (weight * pop[j] - pop[k])
            else:
                new_pop[i] = vc * pop[i]
            new_pop[i] = np.clip(new_pop[i], 0.0, 0.999999)

        new_pop[order[0]] = best_position
        pop = new_pop

    value, placements, unscheduled, parts = evaluate(best_position)
    return {
        "algorithm": "SMA", "position": best_position, "placements": placements,
        "unscheduled": unscheduled, "best_fitness": value, "history": history,
        "components": parts
    }
