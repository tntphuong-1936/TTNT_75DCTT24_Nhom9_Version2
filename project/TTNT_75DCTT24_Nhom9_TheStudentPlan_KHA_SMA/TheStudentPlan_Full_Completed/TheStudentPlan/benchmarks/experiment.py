"""Chạy thực nghiệm KHA trên các hàm benchmark và tổng hợp thống kê."""
from __future__ import annotations
import time
import numpy as np
import pandas as pd
from benchmarks.functions import BENCHMARKS
from benchmarks.original_kha import run_original_kha


def run_benchmark_experiments(
    dimension=30,
    population_size=30,
    iterations=500,
    runs=30,
    seed=2026,
    progress_callback=None,
):
    rows = []
    convergence = {}
    raw_runs = {}
    total = len(BENCHMARKS) * runs
    completed = 0

    for function_name, spec in BENCHMARKS.items():
        function_results = []
        histories = []
        for run_index in range(runs):
            run_seed = seed + run_index
            result = run_original_kha(
                objective=spec["function"],
                dimension=dimension,
                population_size=population_size,
                iterations=iterations,
                lower_bound=spec["lower"],
                upper_bound=spec["upper"],
                seed=run_seed,
            )
            function_results.append(result)
            histories.append(result["history"])
            completed += 1
            if progress_callback:
                progress_callback(completed / total, function_name, run_index + 1, runs)

        fitness_values = np.asarray(
            [item["best_fitness"] for item in function_results], dtype=float
        )
        times = np.asarray(
            [item["execution_seconds"] for item in function_results], dtype=float
        )
        best_run = int(np.argmin(fitness_values))
        rows.append({
            "Hàm Benchmark": function_name,
            "f* lý thuyết": spec["optimum"],
            "Best": float(np.min(fitness_values)),
            "Mean": float(np.mean(fitness_values)),
            "Std": float(np.std(fitness_values, ddof=1)) if runs > 1 else 0.0,
            "Thời gian TB (s)": float(np.mean(times)),
            "Số lần chạy": int(runs),
            "Số chiều": int(dimension),
            "Quần thể (N)": int(population_size),
            "Vòng lặp": int(iterations),
        })
        convergence[function_name] = np.median(np.asarray(histories), axis=0).tolist()
        raw_runs[function_name] = [
            {
                "seed": seed + i,
                "best_fitness": float(item["best_fitness"]),
                "execution_seconds": float(item["execution_seconds"]),
                "history": item["history"],
                "best_position": item["best_position"].tolist(),
            }
            for i, item in enumerate(function_results)
        ]

    return pd.DataFrame(rows), convergence, raw_runs
