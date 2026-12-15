"""Tests of src/pt_events.py: events on synthetic per-frame tables, and the reading rule of
claim ID-3 (docs/experiments/warm300-pt-333K.md) on synthetic seeds. Standard library only."""
import contextlib
import csv
import io
import itertools
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import pt_events  # noqa: E402

COLUMNS = ["frame", "free", "al_O", "al_N", "al_NO", "normal", "tautomer", "ureate", "uronium",
           "h_on_O", "orphan_NO", "unbonded_H"]


def rows(n, pt=(), taut=()):
    """n frames; frames in pt have one ureate and one uronium; frames in taut one tautomer."""
    pt, taut = set(pt), set(taut)
    return [{"frame": i, "free": 1, "al_O": 30, "al_N": 0, "al_NO": 0, "normal": 31,
             "tautomer": int(i in taut), "ureate": int(i in pt), "uronium": int(i in pt),
             "h_on_O": int(i in pt or i in taut), "orphan_NO": 0, "unbonded_H": 0}
            for i in range(n)]


def summary(seed, kind, has_event, replica=None, complete=True):
    return {"seed": seed, "kind": kind, "replica": replica, "has_event": has_event,
            "complete": complete}


def seed_set(name, aimd_event, replicas):
    """replicas: list of True (event), False (no event) or None (not complete)."""
    out = [summary(name, "aimd", aimd_event)]
    for k, r in enumerate(replicas, 1):
        out.append(summary(name, "mlmd", bool(r), k, complete=r is not None))
    return out


def quiet(n, start=0):
    """n seeds without any event, all replicas complete."""
    out = []
    for i in range(start, start + n):
        out += seed_set("q{:02d}".format(i), False, [False, False, False])
    return out


class TestEvents(unittest.TestCase):
    def test_threshold_ten_frames(self):
        nine = pt_events.pt_events(rows(100, pt=range(20, 29)), 10)
        ten = pt_events.pt_events(rows(100, pt=range(20, 30)), 10)
        self.assertFalse(nine["has_event"])
        self.assertEqual((nine["flickers"], nine["flicker_frames"]), (1, 9))
        self.assertTrue(ten["has_event"])
        self.assertEqual(ten["events"], [[20, 29]])
        self.assertEqual(ten["first_event_frame"], 20)
        self.assertEqual(ten["flickers"], 0)

    def test_stretches_at_both_ends_and_a_flicker(self):
        pt = list(range(0, 12)) + [40, 41, 42] + list(range(990, 1001))
        s = pt_events.pt_events(rows(1001, pt=pt), 10)
        self.assertEqual(s["events"], [[0, 11], [990, 1000]])
        self.assertEqual(s["n_events"], 2)
        self.assertEqual((s["flickers"], s["flicker_frames"]), (1, 3))
        self.assertEqual(s["pt_frames"], 26)
        self.assertAlmostEqual(s["pt_fraction"], 26 / 1001)

    def test_tautomer_alone_is_not_pt(self):
        s = pt_events.pt_events(rows(50, taut=range(0, 50)), 10)
        self.assertEqual(s["tautomer_frames"], 50)
        self.assertEqual(s["pt_frames"], 0)
        self.assertFalse(s["has_event"])

    def test_frame_gap_raises(self):
        r = rows(20)
        del r[5]
        with self.assertRaises(ValueError):
            pt_events.pt_events(r, 10)

    def test_cli_events_then_judge(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            files = []
            for i in range(15):
                for kind, rep in [("aimd", None), ("mlmd", 1), ("mlmd", 2), ("mlmd", 3)]:
                    tag = "s{:02d}.{}{}".format(i, kind, rep or "")
                    pt = range(100, 120) if (i == 0 and kind == "aimd") else ()
                    with open(str(d / (tag + ".csv")), "w", newline="") as f:
                        w = csv.DictWriter(f, fieldnames=COLUMNS)
                        w.writeheader()
                        w.writerows(rows(1001, pt=pt))
                    argv = ["events", str(d / (tag + ".csv")), "--seed", "s{:02d}".format(i),
                            "--kind", kind, "-o", str(d / (tag + ".json"))]
                    if rep:
                        argv += ["--replica", str(rep)]
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(pt_events.main(argv), 0)
                    files.append(str(d / (tag + ".json")))
            with contextlib.redirect_stdout(io.StringIO()):
                pt_events.main(["judge"] + files + ["-o", str(d / "judge.json")])
            with open(str(d / "judge.json")) as f:
                out = json.load(f)
        # seed s00: AIMD event, no replica event -> p = 1/4; T = 1 observed: P(T >= 1) = 1/4
        self.assertEqual(out["t_obs"], 1)
        self.assertAlmostEqual(out["p_deficit"], 0.25)
        self.assertAlmostEqual(out["p_excess"], 1.0)
        self.assertEqual(out["outcome"], "consistent")

    def test_cli_replica_flag_required_for_mlmd(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.csv"
            with open(str(p), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=COLUMNS)
                w.writeheader()
                w.writerows(rows(5))
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                pt_events.main(["events", str(p), "--seed", "a", "--kind", "mlmd"])


class TestJudge(unittest.TestCase):
    def test_poisson_binomial_matches_enumeration(self):
        ps = [0.25, 0.5, 0.75, 1.0, 0.0, 1 / 3]
        pmf = pt_events.poisson_binomial(ps)
        brute = [0.0] * (len(ps) + 1)
        for bits in itertools.product([0, 1], repeat=len(ps)):
            w = 1.0
            for b, p in zip(bits, ps):
                w *= p if b else 1 - p
            brute[sum(bits)] += w
        for a, b in zip(pmf, brute):
            self.assertAlmostEqual(a, b)

    def test_all_quiet_is_consistent(self):
        out = pt_events.judge(quiet(15))
        self.assertEqual((out["p_excess"], out["p_deficit"]), (1.0, 1.0))
        self.assertEqual(out["outcome"], "consistent")

    def test_three_seeds_all_replicas_transfer_is_excess(self):
        s = quiet(12)
        for name in ("x1", "x2", "x3"):
            s += seed_set(name, False, [True, True, True])
        out = pt_events.judge(s)
        self.assertAlmostEqual(out["p_excess"], 1 / 64)
        self.assertEqual(out["outcome"], "excess")

    def test_two_such_seeds_are_inconclusive_not_consistent(self):
        s = quiet(13)
        for name in ("x1", "x2"):
            s += seed_set(name, False, [True, True, True])
        out = pt_events.judge(s)
        self.assertAlmostEqual(out["p_excess"], 1 / 16)
        self.assertEqual(out["flagged_seeds"], ["x1", "x2"])
        self.assertEqual(out["outcome"], "inconclusive")

    def test_one_replica_with_event_is_consistent(self):
        s = quiet(14) + seed_set("x1", False, [True, False, False])
        out = pt_events.judge(s)
        self.assertAlmostEqual(out["p_excess"], 0.75)
        self.assertEqual(out["flagged_seeds"], [])
        self.assertEqual(out["outcome"], "consistent")

    def test_aimd_events_matched_by_replicas_are_consistent(self):
        s = quiet(11)
        for name in ("r1", "r2", "r3", "r4"):
            s += seed_set(name, True, [True, True, True])
        out = pt_events.judge(s)
        self.assertEqual(out["t_obs"], 4)
        self.assertAlmostEqual(out["p_excess"], 1.0)
        self.assertAlmostEqual(out["p_deficit"], 1.0)
        self.assertEqual(out["outcome"], "consistent")

    def test_aimd_events_without_replica_events_is_deficit(self):
        s = quiet(12)
        for name in ("d1", "d2", "d3"):
            s += seed_set(name, True, [False, False, False])
        out = pt_events.judge(s)
        self.assertAlmostEqual(out["p_deficit"], 1 / 64)
        self.assertEqual(out["outcome"], "deficit")

    def test_stopped_replica_lowers_R(self):
        s = quiet(14) + seed_set("x1", False, [True, True, None])
        out = pt_events.judge(s)
        row = [r for r in out["seeds"] if r["seed"] == "x1"][0]
        self.assertEqual((row["R"], row["stopped"], row["m"]), (2, 1, 2))
        self.assertAlmostEqual(row["p_event"], 2 / 3)
        self.assertAlmostEqual(out["p_excess"], 1 / 3)
        self.assertEqual(out["outcome"], "inconclusive")   # flagged: 2 replicas with an event

    def test_seed_with_one_complete_replica_leaves_the_test(self):
        s = quiet(14) + seed_set("x1", False, [True, None, None])
        out = pt_events.judge(s)
        row = [r for r in out["seeds"] if r["seed"] == "x1"][0]
        self.assertFalse(row["in_test"])
        self.assertIsNone(row["p_event"])
        self.assertEqual(out["seeds_in_test"], 14)
        self.assertEqual(out["stopped_total"], 2)
        self.assertEqual(out["outcome"], "consistent")

    def test_fewer_than_twelve_seeds_is_inconclusive(self):
        out = pt_events.judge(quiet(11))      # 4 planned seeds absent: 12 replicas missing too
        self.assertEqual(out["seeds_in_test"], 11)
        self.assertTrue(out["missing_data_inconclusive"])
        self.assertEqual(out["outcome"], "inconclusive")

    def test_five_stopped_replicas_is_inconclusive(self):
        s = quiet(10)
        for i in range(5):
            s += seed_set("p{}".format(i), False, [False, False, None])
        out = pt_events.judge(s)
        self.assertEqual((out["seeds_in_test"], out["stopped_total"]), (15, 5))
        self.assertEqual(out["outcome"], "inconclusive")
        s = s[:-4] + seed_set("p4", False, [False, False, False])
        self.assertEqual(pt_events.judge(s)["outcome"], "consistent")   # 4 stopped

    def test_missing_or_incomplete_aimd_raises(self):
        s = quiet(14) + [summary("x1", "aimd", False, complete=False)]
        with self.assertRaises(ValueError):
            pt_events.judge(s)
        s = quiet(14) + [summary("x1", "mlmd", False, 1)]
        with self.assertRaises(ValueError):
            pt_events.judge(s)

    def test_duplicates_raise(self):
        s = quiet(14) + seed_set("x1", False, [False, False, False])
        with self.assertRaises(ValueError):
            pt_events.judge(s + [summary("x1", "mlmd", False, 2)])
        with self.assertRaises(ValueError):
            pt_events.judge(s + [summary("x1", "aimd", False)])


if __name__ == "__main__":
    unittest.main()
