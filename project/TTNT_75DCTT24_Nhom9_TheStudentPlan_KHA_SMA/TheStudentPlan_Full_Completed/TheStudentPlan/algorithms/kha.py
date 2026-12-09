"""Krill Herd Algorithm (KHA) trên vector random-key liên tục."""
from __future__ import annotations
import numpy as np
from algorithms.fitness import fitness
from algorithms.encoding import decode_random_keys


def run_kha(problem, population_size=30, iterations=100, seed=42):
    rng = np.random.default_rng(seed)
    units = problem["units"]
    dim = len(units)
    if dim == 0:
        return {"algorithm": "KHA", "position": np.array([]), "placements": [], "unscheduled": [],
                "best_fitness": 0.0, "history": [0.0], "components": {}}

    pop = rng.random((population_size, dim))
    velocity = np.zeros_like(pop)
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
        idx = int(np.argmin(values))
        if values[idx] < best_value:
            best_value = float(values[idx])
            best_position = pop[idx].copy()
            best_result = evaluated[idx]
        history.append(best_value)

        # Induced movement: attraction to better neighbours.
        new_pop = pop.copy()
        for i in range(population_size):
            better = np.where(values < values[i])[0]
            if len(better):
                nearest = min(better, key=lambda j: np.linalg.norm(pop[j] - pop[i]))
                alpha = pop[nearest] - pop[i]
            else:
                alpha = np.zeros(dim)

            # Foraging movement toward current best and previous best.
            beta = best_position - pop[i]
            # Physical diffusion: random exploration decreases over time.
            diffusion = rng.uniform(-1.0, 1.0, dim) * (1.0 - iteration / max(1, iterations))
            inertia = 0.35 * velocity[i]
            velocity[i] = 0.35 * inertia + 0.55 * alpha + 0.45 * beta + 0.08 * diffusion
            new_pop[i] = np.clip(pop[i] + 0.12 * velocity[i], 0.0, 0.999999)

        # Preserve elite and update population.
        new_pop[0] = best_position
        pop = new_pop

    value, placements, unscheduled, parts = evaluate(best_position)
    return {
        "algorithm": "KHA", "position": best_position, "placements": placements,
        "unscheduled": unscheduled, "best_fitness": value, "history": history,
        "components": parts
    }
