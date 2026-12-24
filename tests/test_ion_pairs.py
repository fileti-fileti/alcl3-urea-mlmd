"""ion_pairs.py: y, ion pairs per Al (prod-T333-r13-r15.md, Reading rule; claims ID-4, ID-5)."""
import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

import helpers
import ion_pairs as ip

SEEDS = helpers.ROOT / "runs" / "seed-census-r13-r15-2026-12-23"   # store, not in git
SEED_Y = {"r15_ionA": 16 / 48, "r15_ionB": 12 / 48, "r15_reag": 0, "r15_neut": 0,
          "r13_ionA": 15 / 39, "r13_ionB": 10 / 39, "r13_reag": 2 / 39, "r13_neut": 0}
HEAD = "frame,step,time_fs,species,n_al,dH,count\n"


class ChargeTest(unittest.TestCase):
    def test_names(self):
        for name, n_al, want in [
                ("AlCl4_m", 1, (4, -1)), ("Al2Cl7_m", 2, (7, -1)), ("AlCl2U2_p", 1, (2, 1)),
                ("AlCl5_2m", 1, (5, -2)), ("AlCl3", 1, (3, 0)), ("Al2Cl6U_ODD", 2, (6, 0)),
                ("Al3Cl8U2_p_iso1-0-0", 3, (8, 1)), ("Al2Cl9_q-3", 2, (9, -3)),
                ("AlClU4_2p", 1, (1, 2)), ("AlClU6_q3", 1, (0, 3))]:   # one Cl; no Cl
            self.assertEqual(ip.al_cl_charge(name, n_al), want, name)

    def test_refused(self):
        for name, n_al in [("AlCl4", 1), ("AlCl4_p", 1), ("AlCl", 1), ("AlCl4_m", 2),
                           ("urea", 1)]:
            with self.assertRaises(ValueError, msg=name):
                ip.al_cl_charge(name, n_al)


class FrameTest(unittest.TestCase):
    def test_r15_ionA_composition(self):
        d = ip.frame_y([("AlCl2U2_p", 1, 16), ("Al2Cl7_m", 2, 16)])
        self.assertEqual(d["n_al"], 48)
        self.assertAlmostEqual(d["y"], 1 / 3)
        self.assertEqual(d["x_AlCl4_m"], 0)
        self.assertAlmostEqual(d["x_Al2Cl7_m"], 2 / 3)
        self.assertAlmostEqual(d["x_cation"], 1 / 3)

    def test_equals_x_alcl4_when_it_is_the_only_anion(self):
        d = ip.frame_y([("AlCl2U2_p", 1, 63), ("AlCl4_m", 1, 63)])
        self.assertEqual((d["y"], d["x_AlCl4_m"]), (0.5, 0.5))

    def test_dianion_counts_twice_and_al_free_fragments_do_not(self):
        d = ip.frame_y([("AlCl5_2m", 1, 1), ("AlCl3", 1, 3), ("AlCl_m", 0, 2), ("urea", 0, 5)])
        self.assertEqual((d["n_al"], d["y"]), (4, 0.5))   # `AlCl_m` with n_al 0 is a free Cl-


class FileTest(unittest.TestCase):
    def write(self, d, name, text):
        (Path(d) / name).write_text(HEAD + text)
        return str(Path(d) / name)

    def test_two_pieces_and_output(self):
        with tempfile.TemporaryDirectory() as d:
            a = self.write(d, "a.csv", "0,0,0.0,AlCl3,1,0,2\n1,50,50.0,AlCl2U2_p,1,0,1\n"
                                       "1,50,50.0,AlCl4_m,1,0,1\n")
            b = self.write(d, "b.csv", "2,100,100.0,AlCl3,1,0,2\n")
            out, buf = str(Path(d) / "y.csv"), io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(ip.main([a, b, "-o", out]), 0)
            with open(out, newline="") as f:
                rows = list(csv.DictReader(f))
        self.assertEqual([r["frame"] for r in rows], ["0", "1", "2"])
        self.assertEqual([float(r["y"]) for r in rows], [0.0, 0.5, 0.0])
        self.assertIn("frames 3  N_Al 2", buf.getvalue())

    def test_changing_n_al_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            a = self.write(d, "a.csv", "0,0,0,AlCl3,1,0,2\n1,1,1,AlCl3,1,0,3\n")
            with self.assertRaises(ValueError):
                ip.series([a])


@unittest.skipUnless(SEEDS.is_dir(), "seed census not in runs/")
class SeedTest(unittest.TestCase):
    def test_seed_census(self):
        for seed, y in SEED_Y.items():
            s = ip.series([str(SEEDS / (seed + ".species.csv"))])
            self.assertEqual(len(s), 1)
            self.assertAlmostEqual(s[0]["y"], y, msg=seed)


if __name__ == "__main__":
    unittest.main()
