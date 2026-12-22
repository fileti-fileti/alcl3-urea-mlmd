"""mlmd_status.py: status of the production series from run dirs (no Slurm in the tests)."""
import datetime
import json
import random
import tempfile
import unittest
from pathlib import Path

import helpers  # noqa: F401  (puts scripts/ on sys.path)
import mlmd_status as ms

PLAN = {"doc": "docs/experiments/prod-T333.md", "eq_min_ps": 200, "eq_max_ps": 2000,
        "prod_ps": 2000, "gpus": 1, "cpus": 6, "default_steps_per_s": 6.0}


def thermo(path, t0, t1, speed=6.0, seed=1):
    rnd = random.Random(seed)
    rows = ["step,time_ps,epot_eV,steps_per_s\n"]
    for i in range(int(t1 - t0) + 1):
        rows.append("{},{},{},{}\n".format(i * 1000, float(i), rnd.gauss(0, 2.0),
                                           "nan" if i == 0 else speed))
    path.write_text("".join(rows))


def make_run(root, name, stages, done, thermo_ps, jobs=()):
    d = root / "runs" / name
    d.mkdir(parents=True)
    cfg = {"stages": [{"name": "min", "kind": "minimise"},
                      {"name": "eq", "kind": "massive_ou", "ps": 2.0}] +
           [{"name": n, "kind": "massive_ou", "ps": ps} for n, ps in stages],
           "provenance": {"slurm": {"cpus": 6}}}
    (d / "run.json").write_text(json.dumps(cfg))
    for n in done:
        (d / (n + ".done")).write_text("x\n")
    for k, (n, ps) in enumerate(thermo_ps):
        thermo(d / (n + ".thermo.csv"), 0, ps, seed=k)
    for j in jobs:
        (d / "slurm-{}-{}.out".format(name, j)).write_text("")
    return d


class StatusTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_running_run_with_known_t_star(self):
        e = {"system": "r1.0 ion", "run": "prod-x-ion"}
        d = make_run(self.root, e["run"], [("prod", 200.0), ("prod2", 800.0)], ["prod"],
                     [("prod", 200), ("prod2", 100)], jobs=["123"])
        p = ms.progress(d, PLAN, e)
        self.assertEqual(p["t_star_ps"], 200.0)
        self.assertTrue(p["known"])
        self.assertEqual((p["prod_start_ps"], p["prod_end_ps"], p["planned_ps"]),
                         (200.0, 2200.0, 1000.0))
        self.assertEqual(p["prod_done_ps"], 100.0)
        self.assertEqual(p["current"], {"name": "prod2", "ps": 800.0, "done_ps": 100.0})
        self.assertEqual((p["next_stage"], p["job_ids"]), ("prod3", ["123"]))
        queue = {e["run"]: [{"id": "124", "name": e["run"], "state": "RUNNING",
                             "start": "2026-12-21T15:56:35", "elapsed": "1:00"}]}
        cells, spent, left, exact, est = ms.row(e, p, PLAN, queue, {}, {"123": 1000.0}, "UA",
                                                datetime.datetime(2026, 12, 22, 5, 0))
        self.assertIn("prod2 running (100/800 ps", cells[3])
        self.assertIn("then append prod3 of 1200 ps and submit", cells[3])
        self.assertEqual(cells[4], "123 ?, 124 ▶")
        self.assertEqual(spent, 1000.0)
        self.assertTrue(exact)
        self.assertAlmostEqual(left, 1900 * 1000.0 / 6.0 / 3600.0 * 106)

    def test_start_minimum_and_unknown_t_star(self):
        e = {"system": "r1.0 reag", "run": "prod-x-reag", "prod_start_min_ps": 1000}
        d = make_run(self.root, e["run"], [("prod", 200.0)], ["prod"], [("prod", 200)])
        p = ms.progress(d, PLAN, e)
        self.assertEqual(p["t_star_ps"], 200.0)
        self.assertEqual((p["prod_start_ps"], p["prod_end_ps"]), (1000.0, 3000.0))
        cells = ms.row(e, p, PLAN, {}, {}, {}, "UA", datetime.datetime(2026, 12, 22))[0]
        self.assertIn("prod from ≥ 1000 ps", cells[1])
        self.assertIn("then append prod2 of 2800 ps", cells[3])

    def test_not_prepared(self):
        e = {"system": "r1.5 reag", "run": "prod-y-reag", "waiting": "boxes"}
        p = ms.progress(self.root / "runs" / e["run"], PLAN, e)
        cells, spent, left, exact, est = ms.row(e, p, PLAN, {}, {}, {}, "UA",
                                                datetime.datetime(2026, 12, 22))
        self.assertEqual(cells[3], "⬜ not submitted: boxes")
        self.assertFalse(exact)
        self.assertAlmostEqual(left, 2200 * 1000.0 / 6.0 / 3600.0 * 106)


if __name__ == "__main__":
    unittest.main()
