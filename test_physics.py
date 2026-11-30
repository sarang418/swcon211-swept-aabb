"""Boundary cases plus exact-rational, independent inequality oracle."""
import random
import unittest
from fractions import Fraction as F
from physics import Box, discrete_hit, first_hit, overlap, swept_aabb, stop_at_contact


def exact_oracle(a, delta, b):
    # Solve all four strict inequalities for positive-area overlap.
    # Unlike the implementation, this clips a global time interval one
    # inequality at a time and uses exact rational arithmetic.
    if overlap(a, b):
        return F(0)
    low, high = F(0), None
    constraints = [
        (F(a.x + a.w - b.x), F(delta[0])),
        (F(b.x + b.w - a.x), -F(delta[0])),
        (F(a.y + a.h - b.y), F(delta[1])),
        (F(b.y + b.h - a.y), -F(delta[1])),
    ]
    for c, d in constraints:
        # c + d*t > 0
        if d == 0:
            if c <= 0:
                return None
        elif d > 0:
            low = max(low, -c / d)
        else:
            bound = -c / d
            high = bound if high is None else min(high, bound)
    if low > 1 or (high is not None and high <= low):
        return None
    return low


class PhysicsTests(unittest.TestCase):
    def setUp(self):
        self.a = Box(0, 0, 10, 10)
        self.wall = Box(50, -10, 2, 40)

    def test_tunneling(self):
        self.assertFalse(discrete_hit(self.a, (100, 0), self.wall))
        hit = swept_aabb(self.a, (100, 0), self.wall)
        self.assertAlmostEqual(hit.time, 0.4)
        self.assertEqual(hit.normal, (-1, 0))

    def test_stop_at_contact(self):
        a, hit = stop_at_contact(self.a, (100, 0), self.wall)
        self.assertEqual(a.x, 40)
        self.assertFalse(overlap(a, self.wall))

    def test_slow_overlap(self):
        self.assertTrue(discrete_hit(self.a, (45, 0), self.wall))
        self.assertIsNotNone(swept_aabb(self.a, (45, 0), self.wall))

    def test_endpoint_contact(self):
        self.assertEqual(swept_aabb(self.a, (40, 0), self.wall).time, 1)

    def test_negative_motion(self):
        hit = swept_aabb(Box(100, 0, 10, 10), (-100, 0), self.wall)
        self.assertAlmostEqual(hit.time, 0.48)
        self.assertEqual(hit.normal, (1, 0))

    def test_vertical(self):
        hit = swept_aabb(self.a, (0, 100), Box(-10, 50, 40, 2))
        self.assertAlmostEqual(hit.time, 0.4)
        self.assertEqual(hit.normal, (0, -1))

    def test_diagonal(self):
        self.assertAlmostEqual(swept_aabb(self.a, (100, 50), Box(50, 20, 2, 20)).time, 0.4)

    def test_miss(self):
        self.assertIsNone(swept_aabb(self.a, (100, 0), Box(50, 30, 2, 40)))

    def test_zero_motion(self):
        self.assertIsNone(swept_aabb(self.a, (0, 0), self.wall))

    def test_initial_overlap(self):
        self.assertTrue(swept_aabb(self.a, (0, 0), Box(5, 5, 4, 4)).initial_overlap)

    def test_touch_inward(self):
        self.assertEqual(swept_aabb(self.a, (10, 0), Box(10, 0, 2, 10)).time, 0)

    def test_touch_outward(self):
        self.assertIsNone(swept_aabb(self.a, (-10, 0), Box(10, 0, 2, 10)))

    def test_parallel_graze(self):
        self.assertIsNone(swept_aabb(self.a, (100, 0), Box(50, 10, 2, 20)))

    def test_corner_only_graze(self):
        self.assertIsNone(swept_aabb(self.a, (20, 20), Box(20, 0, 10, 10)))

    def test_earliest_wall(self):
        self.assertEqual(first_hit(self.a, (100, 0), [Box(80, 0, 2, 20), self.wall])[0], 1)

    def test_invalid_box(self):
        with self.assertRaises(ValueError):
            Box(0, 0, 0, 10)

    def test_random_against_exact_oracle(self):
        rng = random.Random(211)
        for _ in range(6000):
            a = Box(rng.randrange(-100, 101), rng.randrange(-100, 101), rng.randrange(1, 25), rng.randrange(1, 25))
            b = Box(rng.randrange(-100, 101), rng.randrange(-100, 101), rng.randrange(1, 25), rng.randrange(1, 25))
            delta = rng.randrange(-250, 251), rng.randrange(-250, 251)
            expected, actual = exact_oracle(a, delta, b), swept_aabb(a, delta, b)
            self.assertEqual(expected is None, actual is None, (a, delta, b))
            if actual is not None:
                self.assertAlmostEqual(actual.time, float(expected), places=10)


if __name__ == '__main__':
    unittest.main(verbosity=2)
