import unittest
from analyze import calculate, describe

class StatisticsTests(unittest.TestCase):
    def test_reference(self):
        rows = [(None, None, None, p, a) for p, a in
                [(12, 10), (8, 8), (9, 7), (15, 14), (10, 9), (11, 10)]]
        result = calculate(rows)
        self.assertEqual(result["planned"]["sum"], 65)
        self.assertEqual(result["actual"]["sum"], 58)
        self.assertAlmostEqual(result["actual"]["mean"], 58/6)
        self.assertAlmostEqual(result["actual"]["median"], 9.5)
        self.assertAlmostEqual(result["pearson_r"], 0.9532048618211664, places=10)

    def test_constant(self):
        rows = [(None, None, None, 2, 1), (None, None, None, 2, 2)]
        self.assertIsNone(calculate(rows)["pearson_r"])

    def test_one_observation(self):
        self.assertIsNone(describe([4])["sample_sd"])

if __name__ == "__main__":
    unittest.main()
