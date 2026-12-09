import unittest
import numpy as np

from benchmarks.functions import sphere, rosenbrock, rastrigin, ackley
from benchmarks.original_kha import run_original_kha


class BenchmarkFunctionTests(unittest.TestCase):
    def test_known_global_optima(self):
        zero = np.zeros(5)
        ones = np.ones(5)
        self.assertAlmostEqual(sphere(zero), 0.0, places=12)
        self.assertAlmostEqual(rosenbrock(ones), 0.0, places=12)
        self.assertAlmostEqual(rastrigin(zero), 0.0, places=12)
        self.assertAlmostEqual(ackley(zero), 0.0, places=12)

    def test_kha_returns_finite_history(self):
        result = run_original_kha(
            sphere, dimension=5, population_size=10, iterations=10,
            lower_bound=-5.12, upper_bound=5.12, seed=7
        )
        self.assertEqual(len(result["history"]), 10)
        self.assertTrue(np.isfinite(result["best_fitness"]))
        self.assertEqual(result["best_position"].shape, (5,))


if __name__ == "__main__":
    unittest.main()
