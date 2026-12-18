"""Tests of src/census.py: the verbatim copy of neumann's extract_species.py, the two neumann
reference censuses (docs/handoffs/2026-12-18-neumann-extract-species.md), dH, and the files.

The sha256 test is stdlib only. The others need numpy, scipy and ase: run with the MLMD venv
(skipped otherwise), as tests/test_mlmd.py. The reference tests also need the handoff in
data/inbox/ (skipped if absent).
"""
import collections
import csv
import hashlib
import importlib.util
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HANDOFF = ROOT / "data" / "inbox" / "handoff-extract-species"
NEUMANN_SHA256 = "0dbd8f5edfc254325380457e3c309b8a0db7c53c3799d58e237d5cfbce590c3e"
REFERENCES = {"r10_ion_f1000": 19.581168, "r13_reag_init": 19.487537}  # documented AIMD boxes
HAVE = all(importlib.util.find_spec(m) is not None for m in ("numpy", "scipy", "ase"))


class TestVerbatimCopy(unittest.TestCase):
    def test_sha256_equals_neumann(self):
        data = (ROOT / "src" / "extract_species.py").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), NEUMANN_SHA256)


def read_csv(path):
    with open(str(path), newline="") as f:
        return list(csv.DictReader(f))


def neumann_census(path):
    """Counter {name: n} and Counter {CN: n} from a neumann *.census.txt."""
    names, cn = collections.Counter(), collections.Counter()
    for line in Path(path).read_text().splitlines():
        if "coordination numbers" in line:
            for k, v in re.findall(r"CN(\d+): (\d+)", line):
                cn[int(k)] = int(v)
            break
        m = re.match(r"^\s+(\d+)\s+(\S+)$", line)
        if m:
            names[m.group(2)] = int(m.group(1))
    return names, cn


@unittest.skipUnless(HAVE, "needs numpy, scipy and ase (MLMD venv)")
class TestCensus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "src"))
        import census
        cls.m = census

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, str(self.tmp))

    def frame(self, name):
        info = {}
        sym, X, _, _ = next(self.m.iter_frames(str(HANDOFF / (name + ".xyz")),
                                               REFERENCES[name], info))
        return self.m.census_frame(sym, X, REFERENCES[name])

    @unittest.skipUnless(HANDOFF.is_dir(), "handoff not in data/inbox")
    def test_reproduces_neumann_censuses(self):
        for name in REFERENCES:
            species, cn = self.frame(name)
            by_name = collections.Counter()
            for (nm, _, _), n in species.items():
                by_name[nm] += n
            ref_names, ref_cn = neumann_census(HANDOFF / (name + ".census.txt"))
            self.assertTrue(ref_names and ref_cn, name)
            self.assertEqual(by_name, ref_names, name)
            self.assertEqual(cn, ref_cn, name)

    @unittest.skipUnless(HANDOFF.is_dir(), "handoff not in data/inbox")
    def test_dh_marks_uronium_and_ureate(self):
        species, _ = self.frame("r13_reag_init")
        odd = {k: n for k, n in species.items() if k[2] != 0}
        self.assertEqual(odd, {("urea_ODD", 0, 1): 1, ("Al2Cl6U_ODD", 2, -1): 1})
        species, _ = self.frame("r10_ion_f1000")
        self.assertTrue(all(dh == 0 for _, _, dh in species))

    def write(self, path, frames, L, truncate=False):
        """AlCl4- with Al at x = 0.5 (two Cl across the x boundary); frame 1 moves one Cl away."""
        import numpy as np
        lines = []
        for k in frames:
            d = 2.15 / np.sqrt(3)
            cl = [[d, d, d], [-d, -d, d], [-d, d, -d], [d, -d, -d]]
            if k == 1:
                cl[3] = [8.0, 8.0, 8.0]
            atoms = [("Al", [0.5, 10, 10])] + [("Cl", np.add([0.5, 10, 10], c)) for c in cl]
            lines += ["5", 'i = {}, time = {:.3f} fs, Lattice="{L} 0 0 0 {L} 0 0 0 {L}"'.format(
                k * 50, k * 50.0, L=L)]
            lines += ["{} {:.6f} {:.6f} {:.6f}".format(e, *(np.asarray(p, float) % L))
                      for e, p in atoms]
        if truncate:
            lines = lines[:-2]
        Path(path).write_text("\n".join(lines) + "\n")

    def test_files_minimum_image_and_truncated_frame(self):
        p, out = self.tmp / "t.xyz", self.tmp / "c"
        self.write(p, [0, 1, 1], 20.0, truncate=True)
        self.m.main([str(p), "--box", "20.0", "-o", str(out)])
        rows = read_csv(str(out) + ".species.csv")
        got = [(r["frame"], r["step"], r["time_fs"], r["species"], r["n_al"], r["dH"], r["count"])
               for r in rows]
        self.assertEqual(got, [("0", "0", "0.000", "AlCl4_m", "1", "0", "1"),
                               ("1", "50", "50.000", "AlCl3", "1", "0", "1"),
                               ("1", "50", "50.000", "AlCl_m", "0", "0", "1")])  # free Cl-: neumann's name
        cn = [(r["frame"], r["cn"], r["count"]) for r in read_csv(str(out) + ".cn.csv")]
        self.assertEqual(cn, [("0", "4", "1"), ("1", "3", "1")])
        s = json.loads(Path(str(out) + ".json").read_text())
        self.assertEqual((s["frames"], s["partial_last_frame"]), (2, True))
        self.assertEqual(s["extract_species_sha256"], NEUMANN_SHA256)

    def test_start_stop(self):
        p, out = self.tmp / "t.xyz", self.tmp / "c"
        self.write(p, [0, 1, 0], 20.0)
        self.m.main([str(p), "--box", "20.0", "-o", str(out), "--start", "1", "--stop", "2"])
        frames = {r["frame"] for r in read_csv(str(out) + ".species.csv")}
        self.assertEqual(frames, {"1"})

    def test_lattice_must_equal_box(self):
        p = self.tmp / "t.xyz"
        self.write(p, [0], 20.0)
        with self.assertRaises(ValueError):
            self.m.main([str(p), "--box", "20.5", "-o", str(self.tmp / "c")])


if __name__ == "__main__":
    unittest.main()
