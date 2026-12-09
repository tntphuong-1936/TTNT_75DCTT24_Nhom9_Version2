"""Thống kê so sánh hai thuật toán từ nhiều lần chạy."""
import numpy as np


def summarize_runs(run_records):
    summary = {}
    for name in ("KHA", "SMA"):
        rows = [r[name] for r in run_records if name in r]
        fitness = [x["best_fitness"] for x in rows]
        times = [x["execution_seconds"] for x in rows]
        feasible = [bool(x.get("feasible")) for x in rows]
        summary[name] = {
            "best": float(np.min(fitness)) if fitness else None,
            "mean": float(np.mean(fitness)) if fitness else None,
            "worst": float(np.max(fitness)) if fitness else None,
            "std": float(np.std(fitness)) if fitness else None,
            "mean_seconds": float(np.mean(times)) if times else None,
            "feasible_rate": float(np.mean(feasible)) if feasible else None,
        }
    return summary
