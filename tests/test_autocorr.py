"""Tests of src/autocorr.py: tau of known processes and the census CSV reading.

Need numpy: run with the MLMD venv (skipped otherwise), as tests/test_mlmd.py.
"""
import csv
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HAVE = importlib.util.find_spec("numpy") is not None


def ar1(phi, n, seed):
    import numpy as np
    rng = np.random.default_rng(seed)
    e = rng.standard_normal(n)
    x = np.empty(n)
    x[0] = e[0] / np.sqrt(1 - phi * phi)
    for i in range(1, n):
        x[i] = phi * x[i - 1] + e[i]
    return x


@unittest.skipUnless(HAVE, "needs numpy (MLMD venv)")
class TestAutocorr(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "src"))
        import autocorr
        cls.m = autocorr

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, str(self.tmp))

    def test_ar1_tau(self):
        # tau = (1 + phi) / (1 - phi) in the 1 + 2 sum rho convention: 19 for phi = 0.9
        tau, window, found = self.m.tau_sokal(ar1(0.9, 200000, 1))
        self.assertTrue(found)
        self.assertAlmostEqual(tau, 19.0, delta=1.5)
        self.assertGreaterEqual(window, 5 * tau)

    def test_white_noise_and_constant(self):
        tau, _, found = self.m.tau_sokal(ar1(0.0, 100000, 2))
        self.assertTrue(found)
        self.assertAlmostEqual(tau, 1.0, delta=0.1)
        self.assertEqual(self.m.tau_sokal([0.5] * 100), (None, None, False))

    def write(self, rows):
        p = self.tmp / "c.species.csv"
        with open(str(p), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["frame", "step", "time_fs", "species", "n_al", "dH", "count"])
            w.writerows(rows)
        return p

    def test_series_from_census(self):
        # 4 Al per frame; AlCl4_m absent from frame 1; a free Cl- (n_al 0) does not count
        p = self.write([
            [0, 0, "0.000", "AlCl4_m", 1, 0, 2], [0, 0, "0.000", "Al2Cl6", 2, 0, 1],
            [1, 50, "50.000", "Al2Cl6", 2, 0, 2], [1, 50, "50.000", "AlCl_m", 0, 0, 1],
            [2, 100, "100.000", "AlCl4_m", 1, 0, 1], [2, 100, "100.000", "AlCl3", 1, 0, 3],
        ])
        frames, t, x, n_al = self.m.read_series(str(p), "AlCl4_m")
        self.assertEqual((frames, n_al), ([0, 1, 2], 4))
        self.assertEqual(list(x), [0.5, 0.0, 0.25])
        out = self.tmp / "o.json"
        self.m.main([str(p), "--block-frames", "1", "-o", str(out)])
        s = json.loads(out.read_text())
        self.assertEqual((s["frames"], s["frame_ps"]), (3, 0.05))
        self.assertEqual(s["block_means"]["means"], [0.5, 0.0, 0.25])
        self.assertFalse(s["reliable"])

    def test_bad_series(self):
        gap = self.write([[0, 0, "0", "AlCl3", 1, 0, 1], [2, 100, "100", "AlCl3", 1, 0, 1]])
        with self.assertRaises(ValueError):
            self.m.read_series(str(gap), "AlCl4_m")
        lost = self.write([[0, 0, "0", "AlCl3", 1, 0, 2], [1, 50, "50", "AlCl3", 1, 0, 1]])
        with self.assertRaises(ValueError):
            self.m.read_series(str(lost), "AlCl4_m")


if __name__ == "__main__":
    unittest.main()
