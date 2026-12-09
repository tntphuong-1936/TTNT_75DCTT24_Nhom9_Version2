"""Chạy thực nghiệm KHA benchmark độc lập từ dòng lệnh."""
from benchmarks.experiment import run_benchmark_experiments


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description="KHA benchmark experiment")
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
            end="",
            flush=True,
        )

    frame, _, _ = run_benchmark_experiments(
        dimension=args.dimension,
        population_size=args.population,
        iterations=args.iterations,
        runs=args.runs,
        seed=args.seed,
        progress_callback=report,
    )
    print("\n\nKẾT QUẢ THỰC NGHIỆM KHA")
    print(frame.to_string(index=False))
    output = Path("benchmarks") / "results"
    output.mkdir(parents=True, exist_ok=True)
    output_file = output / "kha_benchmark_results.csv"
    frame.to_csv(output_file, index=False, encoding="utf-8-sig")
    print(f"\nĐã lưu: {output_file}")
