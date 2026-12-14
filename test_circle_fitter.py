import unittest
import math

from problem2_best_fit_circle.circle_fitter import (
    CircleFitter,
    CircleFitError
)


class TestCircleFitter(unittest.TestCase):

    def test_valid_circle(self):
        points = [
            (10, 0),
            (0, 10),
            (-10, 0),
            (0, -10),
            (7.0710678, 7.0710678)
        ]

        result = CircleFitter.fit(points)

        self.assertAlmostEqual(result.center_x, 0, places=5)
        self.assertAlmostEqual(result.center_y, 0, places=5)
        self.assertAlmostEqual(result.radius, 10, places=5)

    def test_insufficient_points(self):
        with self.assertRaises(CircleFitError):
            CircleFitter.fit([(1, 2), (3, 4)])

    def test_collinear_points(self):
        with self.assertRaises(CircleFitError):
            CircleFitter.fit([
                (1, 1),
                (2, 2),
                (3, 3),
                (4, 4)
            ])

    def test_duplicate_points(self):
        with self.assertRaises(CircleFitError):
            CircleFitter.fit([
                (1, 1),
                (1, 1),
                (1, 1)
            ])

    def test_non_finite_points(self):
        with self.assertRaises(CircleFitError):
            CircleFitter.fit([
                (0, 0),
                (1, 1),
                (math.inf, 2)
            ])

    def test_nearly_collinear_points(self):
        with self.assertRaises(CircleFitError):
            CircleFitter.fit([
                (0, 0),
                (1, 1),
                (2, 2.000000001),
                (3, 3)
            ])

    def test_more_than_three_points(self):
        points = [
            (10, 0),
            (0, 10),
            (-10, 0),
            (0, -10),
            (7.0710678, 7.0710678),
            (-7.0710678, 7.0710678),
            (7.0710678, -7.0710678),
            (-7.0710678, -7.0710678)
        ]

        result = CircleFitter.fit(points)

        self.assertAlmostEqual(result.center_x, 0, places=5)
        self.assertAlmostEqual(result.center_y, 0, places=5)
        self.assertAlmostEqual(result.radius, 10, places=5)


if __name__ == "__main__":
    unittest.main(verbosity=2)