"""Các hàm benchmark chuẩn dùng để đánh giá KHA liên tục."""
from __future__ import annotations
import numpy as np


def sphere(x):
    x = np.asarray(x, dtype=float)
    return float(np.sum(x ** 2))


def rosenbrock(x):
    x = np.asarray(x, dtype=float)
    return float(np.sum(100.0 * (x[1:] - x[:-1] ** 2) ** 2 + (x[:-1] - 1.0) ** 2))


def rastrigin(x):
    x = np.asarray(x, dtype=float)
    d = x.size
    return float(10.0 * d + np.sum(x ** 2 - 10.0 * np.cos(2.0 * np.pi * x)))


def ackley(x):
    x = np.asarray(x, dtype=float)
    d = x.size
    sum_sq = np.sum(x ** 2) / d
    sum_cos = np.sum(np.cos(2.0 * np.pi * x)) / d
    return float(
        -20.0 * np.exp(-0.2 * np.sqrt(sum_sq))
        - np.exp(sum_cos) + 20.0 + np.e
    )


BENCHMARKS = {
    "Sphere": {"function": sphere, "lower": -100.0, "upper": 100.0, "optimum": 0.0},
    "Rosenbrock": {"function": rosenbrock, "lower": -30.0, "upper": 30.0, "optimum": 0.0},
    "Rastrigin": {"function": rastrigin, "lower": -5.12, "upper": 5.12, "optimum": 0.0},
    "Ackley": {"function": ackley, "lower": -32.768, "upper": 32.768, "optimum": 0.0},
}
