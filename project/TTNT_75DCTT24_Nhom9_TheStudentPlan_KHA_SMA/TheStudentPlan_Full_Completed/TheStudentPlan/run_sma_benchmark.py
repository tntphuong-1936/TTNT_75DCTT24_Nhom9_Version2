"""Run SMA benchmark experiments on Sphere, Rosenbrock, Rastrigin and Ackley."""
from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
import pandas as pd

from benchmarks.functions import BENCHMARKS
from benchmarks.original_sma import run_original_sma


def run_sma_benchmark_experiments(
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
        results = []
        histories = []
        for run_index in range(runs):
            run_seed = seed + run_index
            result = run_original_sma(
                objective=spec["function"],
                dimension=dimension,
                population_size=population_size,
                iterations=iterations,
                lower_bound=spec["lower"],
                upper_bound=spec["upper"],
                seed=run_seed,
            )
            results.append(result)
            histories.append(result["history"])
            completed += 1
            if progress_callback:
                progress_callback(completed / total, function_name, run_index + 1, runs)

        fitness_values = np.asarray([r["best_fitness"] for r in results], dtype=float)
        times = np.asarray([r["execution_seconds"] for r in results], dtype=float)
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
            for i, item in enumerate(results)
        ]

    return pd.DataFrame(rows), convergence, raw_runs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SMA benchmark experiment")
    parser.add_argument("--dimension", type=int, default=30)
    parser.add_argument("--population", type=int, default=30)
    parser.add_argument("--iterations", type=int, default=500)
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()

    def report(progress, function_name, run_no, total_runs):
        print(
            f"\r{function_name}: {run_no}/{total_runs} | "
            f"Tổng tiến độ: {progress * 100:.1f}%",
            end="", flush=True,
        )

    frame, _, raw = run_sma_benchmark_experiments(
        dimension=args.dimension,
        population_size=args.population,
        iterations=args.iterations,
        runs=args.runs,
        seed=args.seed,
        progress_callback=report,
    )
    print("\n\nKẾT QUẢ THỰC NGHIỆM SMA")
    print(frame.to_string(index=False))

    output = Path("benchmarks") / "results"
    output.mkdir(parents=True, exist_ok=True)
    csv_path = output / "sma_benchmark_results.csv"
    raw_path = output / "sma_benchmark_raw_runs.json"
    frame.to_csv(csv_path, index=False, encoding="utf-8-sig")
    import json
    raw_path.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nĐã lưu bảng tổng hợp: {csv_path}")
    print(f"Đã lưu dữ liệu 30 lần chạy: {raw_path}")
