"""eq_point.py: end of equilibration from E_pot (prod-T333.md, Equilibration)."""
import random
import tempfile
import unittest
from pathlib import Path

import helpers  # noqa: F401  (puts scripts/ on sys.path)
import eq_point as q


def series(n_ps, f, dt=0.1, seed=1):
    rnd = random.Random(seed)
    return [(i * dt, f(i * dt) + rnd.gauss(0, 2.0)) for i in range(int(n_ps / dt) + 1)]


class ScanTest(unittest.TestCase):
    def test_flat_ends_at_t_min(self):
        r = q.scan(series(400, lambda t: 0.0))
        self.assertEqual(r["t_star_ps"], 200.0)
        self.assertEqual(r["status"], "reached")

    def test_drift_is_not_reached(self):
        r = q.scan(series(400, lambda t: -0.05 * t))
        self.assertIsNone(r["t_star_ps"])
        self.assertIn("not reached yet", r["status"])
        self.assertTrue(all(not c["pass"] for c in r["checks"]))

    def test_relaxation_then_flat(self):
        r = q.scan(series(800, lambda t: -0.05 * min(t, 300.0)))
        self.assertIsNotNone(r["t_star_ps"])
        self.assertGreaterEqual(r["t_star_ps"], 350.0)

    def test_cap(self):
        r = q.scan(series(2100, lambda t: -0.05 * t, dt=1.0))
        self.assertIsNone(r["t_star_ps"])
        self.assertEqual(r["status"], "not reached by t_max")
        self.assertEqual(r["checks"][-1]["t_ps"], 2000.0)


class ReadTest(unittest.TestCase):
    def write(self, d, name, rows):
        p = Path(d) / name
        p.write_text("step,time_ps,epot_eV\n" + "".join(rows))
        return str(p)

    def test_join_offset_duplicate_and_partial_row(self):
        with tempfile.TemporaryDirectory() as d:
            a = self.write(d, "prod.thermo.csv", ["0,0,1\n", "10,1,2\n", "20,2,3\n"])
            # first row repeats prod's last frame; a resumed segment repeats t = 1; last row cut
            b = self.write(d, "prod2.thermo.csv",
                           ["0,0,3\n", "10,1,4\n", "20,2,5\n", "10,1,9\n", "30,3,6\n", "40,4"])
            data = q.read_epot([a, b])
        self.assertEqual(data, [(0.0, 1.0), (1.0, 2.0), (2.0, 3.0), (3.0, 4.0), (4.0, 5.0),
                                (5.0, 6.0)])


if __name__ == "__main__":
    unittest.main()
