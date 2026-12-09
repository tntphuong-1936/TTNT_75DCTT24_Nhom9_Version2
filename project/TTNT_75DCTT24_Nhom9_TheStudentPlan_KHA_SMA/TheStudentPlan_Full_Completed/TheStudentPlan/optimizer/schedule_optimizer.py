"""Điều phối chạy KHA và SMA độc lập hoặc đồng thời."""
from concurrent.futures import ThreadPoolExecutor
import time

from algorithms.kha import run_kha
from algorithms.sma import run_sma
from algorithms.repair import validate_schedule


def _run_one(name, runner, problem, population_size, iterations, seed):
    started = time.perf_counter()
    result = runner(problem, population_size, iterations, seed)
    result["execution_seconds"] = time.perf_counter() - started
    result["validation"] = validate_schedule(
        result["placements"], problem["candidate_slots"],
        problem["fixed_study_minutes"], problem["max_daily_minutes"]
    )
    result["feasible"] = result["validation"]["valid"] and not result["unscheduled"]
    return name, result


def run_both(problem, population_size=30, iterations=100, seed=42):
    """Chạy KHA và SMA song song trên cùng một bộ dữ liệu đầu vào."""
    jobs = (("KHA", run_kha), ("SMA", run_sma))
    results = {}
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(
                _run_one, name, runner, problem,
                population_size, iterations, seed
            )
            for name, runner in jobs
        ]
        for future in futures:
            name, result = future.result()
            results[name] = result
    return results
