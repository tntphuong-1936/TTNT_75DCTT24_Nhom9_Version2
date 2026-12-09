"""KHA liên tục cho benchmark, độc lập với KHA lập lịch trong algorithms/kha.py.

Cài đặt dựa trên mô hình chuyển động Krill Herd của Gandomi & Alavi (2012):
induced movement, foraging, physical diffusion, bước thời gian và hai toán tử
di truyền thích nghi. Tham số mặc định được đối chiếu với implementation
tham chiếu NiaPy (tài liệu nguồn có dẫn bài báo gốc).
"""
from __future__ import annotations
import time
import numpy as np


def _direction(x, y, eps=1e-31):
    return (np.asarray(y) - np.asarray(x) + eps) / (
        np.linalg.norm(np.asarray(y) - np.asarray(x)) + eps
    )


def _normalized_fitness(value, best, worst, eps=1e-31):
    return (float(value) - float(best) + eps) / (float(worst) - float(best) + eps)


def run_original_kha(
    objective,
    dimension=30,
    population_size=50,
    iterations=500,
    lower_bound=-100.0,
    upper_bound=100.0,
    seed=42,
    n_max=0.01,
    foraging_speed=0.02,
    diffusion_speed=0.002,
    inertia_neighbor=0.42,
    inertia_foraging=0.38,
    time_step_coefficient=0.93,
    max_neighbors=5,
    crossover_rate=0.2,
    mutation_rate=0.05,
):
    """Tối thiểu hóa objective bằng KHA; trả về nghiệm và lịch sử hội tụ."""
    if dimension < 2:
        raise ValueError("dimension phải >= 2.")
    if population_size < 5:
        raise ValueError("population_size phải >= 5.")
    if iterations < 1:
        raise ValueError("iterations phải >= 1.")

    rng = np.random.default_rng(seed)
    lb = np.full(dimension, float(lower_bound))
    ub = np.full(dimension, float(upper_bound))
    span = ub - lb
    delta_t = float(time_step_coefficient * np.sum(span))

    population = rng.uniform(lb, ub, size=(population_size, dimension))
    values = np.asarray([objective(x) for x in population], dtype=float)
    induced_memory = np.zeros_like(population)
    foraging_memory = np.zeros_like(population)

    best_idx = int(np.argmin(values))
    global_best = population[best_idx].copy()
    global_best_value = float(values[best_idx])
    history = []

    started = time.perf_counter()

    for iteration in range(iterations):
        best_idx = int(np.argmin(values))
        worst_idx = int(np.argmax(values))
        best_value = float(values[best_idx])
        worst_value = float(values[worst_idx])
        best_position = population[best_idx].copy()
        fitness_span = max(worst_value - best_value, 1e-31)

        # Food location: inverse-fitness weighted mean after shifting fitness.
        shifted = values - best_value
        positive = shifted + 1e-12
        inverse_weights = 1.0 / positive
        inverse_weights /= np.sum(inverse_weights)
        food_position = np.sum(population * inverse_weights[:, None], axis=0)
        food_position = np.clip(food_position, lb, ub)
        food_value = float(objective(food_position))

        new_population = np.empty_like(population)
        new_induced = np.empty_like(induced_memory)
        new_foraging = np.empty_like(foraging_memory)

        for i in range(population_size):
            distances = np.linalg.norm(population - population[i], axis=1)
            sensing_distance = float(np.sum(distances) / (
                max(1, max_neighbors) * population_size
            ))
            neighbor_ids = [
                j for j in range(population_size)
                if j != i and distances[j] < sensing_distance
            ]
            if not neighbor_ids:
                nearest = np.argsort(distances)
                neighbor_ids = [int(j) for j in nearest if j != i][:1]

            # Induced movement: local effect of neighboring krill + target effect.
            alpha_local = np.zeros(dimension)
            for j in neighbor_ids:
                energy = _normalized_fitness(values[i], best_value, worst_value)
                energy_j = _normalized_fitness(values[j], best_value, worst_value)
                alpha_local += (energy - energy_j) * _direction(
                    population[i], population[j]
                )

            # Target coefficient follows the time-varying KH expression.
            c_best = 2.0 * (
                rng.random() + iteration / max(1, iterations)
            )
            k_i_best = _normalized_fitness(values[i], best_value, worst_value)
            alpha_target = (
                c_best * k_i_best * _direction(population[i], best_position)
            )
            induced = (
                n_max * (alpha_local + alpha_target)
                + inertia_neighbor * induced_memory[i]
            )
            new_induced[i] = induced

            # Foraging movement: attraction to estimated food and best krill.
            k_food = _normalized_fitness(food_value, best_value, worst_value)
            k_i = _normalized_fitness(values[i], best_value, worst_value)
            if best_value < values[i]:
                beta_food = (
                    2.0 * (1.0 - iteration / max(1, iterations))
                    * (k_i - k_food)
                    * _direction(population[i], food_position)
                )
            else:
                beta_food = np.zeros(dimension)

            beta_best = (
                k_i * _direction(population[i], best_position)
            )
            foraging = (
                foraging_speed * (beta_food + beta_best)
                + inertia_foraging * foraging_memory[i]
            )
            new_foraging[i] = foraging

            # Physical diffusion decreases linearly with iteration.
            diffusion = (
                diffusion_speed
                * (1.0 - iteration / max(1, iterations))
                * rng.uniform(-1.0, 1.0, dimension)
            )

            moved = np.clip(
                population[i] + delta_t * (induced + foraging + diffusion),
                lb, ub
            )

            # Adaptive differential-style crossover and mutation.
            k_best = float(np.clip(k_i, 0.0, 1.0))
            cr = float(np.clip(crossover_rate * k_best, 0.0, 1.0))
            mu = float(np.clip(mutation_rate / max(k_best, 1e-12), 0.0, 1.0))
            other_ids = [j for j in range(population_size) if j != i]
            r = int(rng.choice(other_ids))
            crossover_mask = rng.random(dimension) < cr
            crossed = moved.copy()
            crossed[crossover_mask] = population[r, crossover_mask]

            p, q = rng.choice(other_ids, size=2, replace=False)
            mutant = best_position + rng.random(dimension) * (
                population[p] - population[q]
            )
            mutation_mask = rng.random(dimension) < mu
            crossed[mutation_mask] = mutant[mutation_mask]
            new_population[i] = np.clip(crossed, lb, ub)

        population = new_population
        values = np.asarray([objective(x) for x in population], dtype=float)
        induced_memory = new_induced
        foraging_memory = new_foraging

        generation_best_idx = int(np.argmin(values))
        generation_best_value = float(values[generation_best_idx])
        if generation_best_value < global_best_value:
            global_best_value = generation_best_value
            global_best = population[generation_best_idx].copy()
        history.append(global_best_value)

        # Keep the global best in the herd (elitist preservation).
        worst_current = int(np.argmax(values))
        if global_best_value < float(values[worst_current]):
            population[worst_current] = global_best.copy()
            values[worst_current] = global_best_value

    execution_seconds = time.perf_counter() - started
    return {
        "algorithm": "KHA-original",
        "best_position": global_best,
        "best_fitness": float(global_best_value),
        "history": history,
        "execution_seconds": float(execution_seconds),
        "iterations": int(iterations),
        "population_size": int(population_size),
        "dimension": int(dimension),
    }
