#!/usr/bin/env python3
"""Status table of the MLMD production series: one row per planned run (prod-T333.md).

Reads the series plan (configs/mlmd/prod/series-T333.json), each run dir under runs/ (run.json,
<stage>.done, <stage>.thermo.csv, DONE, STOPPED, slurm-<run>-<job>.out), the Slurm queue and
accounting (one squeue and one sacct call) and the cost ledger. The end of equilibration t*
comes from scripts/eq_point.py, on E_pot only (never the census). Read-only; prints a markdown
table. Standard library only, Python >= 3.6.

  python3 scripts/mlmd_status.py [--series configs/mlmd/prod/series-T333.json] [--no-slurm]
"""
import argparse
import datetime
import getpass
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cost_ledger  # noqa: E402  (same directory; works under python -I too)
import eq_point  # noqa: E402
import machine_config  # noqa: E402

DEFAULT_REPO = Path(__file__).resolve().parent.parent
DEFAULT_SERIES = "configs/mlmd/prod/series-T333.json"
OUT_RE = re.compile(r"^slurm-(?P<name>.+)-(?P<id>[0-9]+)\.out$")
STAGE_NO_RE = re.compile(r"^prod(\d*)")
ICON = {"COMPLETED": "✅", "RUNNING": "▶", "PENDING": "⏳"}


def prod_stages(cfg):
    return [s for s in cfg["stages"] if s["name"].startswith("prod")]


def next_stage_name(stages):
    nums = [int(m.group(1) or 1) for m in (STAGE_NO_RE.match(s["name"]) for s in stages) if m]
    return "prod{}".format(max(nums + [1]) + 1)


def last_speed(path):
    """steps_per_s of the last complete row of a thermo CSV, or None."""
    with open(str(path), "rb") as f:
        header = f.readline().decode().strip().split(",")
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 8192))
        lines = f.read().decode(errors="replace").splitlines()
    if "steps_per_s" not in header:
        return None
    col = header.index("steps_per_s")
    for line in reversed(lines):
        parts = line.split(",")
        if len(parts) == len(header):
            try:
                v = float(parts[col])
            except ValueError:
                continue
            if v == v and v > 0:            # not nan
                return v
    return None


def progress(run_dir, plan, entry):
    """Where one run stands, from its run dir only (no Slurm)."""
    p = {"prepared": (run_dir / "run.json").exists()}
    if not p["prepared"]:
        return p
    with open(str(run_dir / "run.json")) as f:
        cfg = json.load(f)
    stages = prod_stages(cfg)
    files = []
    for s in stages:                       # thermo files of the stages begun, in order
        f = run_dir / (s["name"] + ".thermo.csv")
        if not f.exists():
            break
        files.append(f)
    data = eq_point.read_epot([str(f) for f in files]) if files else []
    cur = data[-1][0] if data else 0.0
    eq_min, eq_max, prod = float(plan["eq_min_ps"]), float(plan["eq_max_ps"]), float(plan["prod_ps"])
    res = eq_point.scan(data, t_min=eq_min, t_max=eq_max) if data else None
    t_star = res["t_star_ps"] if res else None
    capped = res is not None and t_star is None and cur >= eq_max
    smin = float(entry.get("prod_start_min_ps", 0.0))
    failed = [c["t_ps"] for c in res["checks"] if not c["pass"]] if res else []
    t_star_min = max(failed) + 50.0 if failed else eq_min     # 50 ps: eq_point's check step
    if t_star is not None or capped:
        known, start = True, max(t_star if t_star is not None else eq_max, smin)
    else:
        known, start = False, max(t_star_min, smin)
    done_before, current = 0.0, None
    for s in stages:
        if (run_dir / (s["name"] + ".done")).exists():
            done_before += float(s["ps"])
        else:
            current = {"name": s["name"], "ps": float(s["ps"]),
                       "done_ps": max(cur - done_before, 0.0)}
            break
    speed = last_speed(files[-1]) if files else None
    gpus = int(plan.get("gpus", 1))
    cpus = int(cfg.get("provenance", {}).get("slurm", {}).get("cpus", plan.get("cpus", 1)))
    stopped = run_dir / "STOPPED"
    p.update({
        "planned_ps": sum(float(s["ps"]) for s in stages), "data_end_ps": cur,
        "t_star_ps": t_star, "t_star_min_ps": t_star_min, "capped": capped, "known": known, "prod_start_ps": start,
        "prod_end_ps": start + prod, "prod_done_ps": min(max(cur - start, 0.0), prod) if known else 0.0,
        "checks": res["checks"] if res else [], "current": current,
        "next_stage": next_stage_name(stages), "all_done": (run_dir / "DONE").exists(),
        "stopped": stopped.read_text().strip() if stopped.exists() else None,
        "steps_per_s": speed or float(plan["default_steps_per_s"]),
        "speed_measured": speed is not None,
        "ua_per_h": cpus + cost_ledger.UA_PER_GPU_HOUR * gpus,
        "job_ids": sorted({m.group("id") for m in (OUT_RE.match(x.name) for x in run_dir.iterdir())
                           if m and m.group("name") == entry["run"]}, key=int),
    })
    return p


def ua_left(p, plan):
    """Remaining cost to the end of production (a lower bound while t* is unknown)."""
    if not p["prepared"]:
        ps = float(plan["eq_min_ps"]) + float(plan["prod_ps"])
        sps = float(plan["default_steps_per_s"])
        uah = int(plan.get("cpus", 1)) + cost_ledger.UA_PER_GPU_HOUR * int(plan.get("gpus", 1))
        return ps * 1000.0 / sps / 3600.0 * uah, False
    ps = max(p["prod_end_ps"] - p["data_end_ps"], 0.0)
    return ps * 1000.0 / p["steps_per_s"] / 3600.0 * p["ua_per_h"], p["known"]


def slurm_info(repo, ids):
    """(queue by job name, sacct by job id); empty dicts if Slurm is not reachable."""
    queue, acct = {}, {}
    if shutil.which("squeue"):
        r = subprocess.run(["squeue", "-h", "-u", getpass.getuser(), "-o", "%i|%j|%T|%S|%M"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           universal_newlines=True)
        for line in r.stdout.splitlines():
            parts = line.split("|")
            if len(parts) == 5:
                queue.setdefault(parts[1], []).append(dict(zip(
                    ["id", "name", "state", "start", "elapsed"], parts)))
    if ids and shutil.which("sacct"):
        try:
            for j in cost_ledger.parse_sacct(cost_ledger.run_sacct(jobs=ids)):
                acct[j["JobID"]] = j
        except cost_ledger.LedgerError:
            pass
    return queue, acct


def fmt_k(x):
    return "{:.1f}k".format(x / 1000.0)


def row(entry, p, plan, queue, acct, ledger, unit, now):
    """Cells of one table row, plus (spent, left, left_exact, estimated_spent)."""
    prod = float(plan["prod_ps"])
    q = queue.get(entry["run"], [])
    if not p["prepared"]:
        left, _ = ua_left(p, plan)
        return ([entry["system"], "—", "—",
                 "⬜ not submitted: " + entry.get("waiting", "run dir not prepared"), "—", "0",
                 "≥ " + fmt_k(left)], 0.0, left, False, False)
    # Equilibration
    if p["t_star_ps"] is not None:
        eq = "✅ 0–{0:.0f} ps (t* = {0:.0f})".format(p["t_star_ps"])
    elif p["capped"]:
        eq = "⚠ not reached by {:.0f} ps (cap)".format(float(plan["eq_max_ps"]))
    elif p["data_end_ps"] > 0:
        eq = "0–{:.0f} ps run, not reached; t* ≥ {:.0f} ps".format(
            p["data_end_ps"], p["t_star_min_ps"])
    else:
        eq = "not started"
    t_eq = p["t_star_ps"] if p["known"] and p["t_star_ps"] is not None else (
        float(plan["eq_max_ps"]) if p["known"] else p["t_star_min_ps"])
    if entry.get("prod_start_min_ps") and p["prod_start_ps"] > t_eq:
        eq += "; prod from ≥ {:.0f} ps ({})".format(p["prod_start_ps"], entry.get("why", "rule"))
    # Production
    if p["known"]:
        mark = "✅ " if p["prod_done_ps"] >= prod else ""
        pr = "{}{:.0f}–{:.0f} ps: **{:.0f}/{:.0f} ps**".format(
            mark, p["prod_start_ps"], p["prod_end_ps"], p["prod_done_ps"], prod)
    else:
        pr = "from t* ≥ {:.0f} ps: 0/{:.0f} ps".format(p["prod_start_ps"], prod)
    # Status
    st, cur = [], p["current"]
    running = [j for j in q if j["state"] == "RUNNING"]
    pending = [j for j in q if j["state"] == "PENDING"]
    if p["stopped"]:
        st.append("⚠ STOPPED: " + p["stopped"])
    elif running and cur:
        eta = now + datetime.timedelta(
            seconds=(cur["ps"] - cur["done_ps"]) * 1000.0 / p["steps_per_s"])
        st.append("▶ {} running ({:.0f}/{:.0f} ps, {:.2f} steps/s), ends ≈ {}".format(
            cur["name"], cur["done_ps"], cur["ps"], p["steps_per_s"], eta.strftime("%m-%d %H:%M")))
    elif pending and cur:
        st.append("⏳ {} ({:.0f} ps) pending, start est. {}".format(
            cur["name"], cur["ps"], pending[0]["start"].replace("T", " ")[5:16]))
    elif p["known"] and p["prod_done_ps"] >= prod:
        st.append("✅ done")
    elif p["all_done"]:
        st.append("stages done")
    elif q:
        st.append(", ".join("{} {}".format(j["id"], j["state"]) for j in q))
    else:
        st.append("⚠ not in the queue, stages not done")
    if not (p["known"] and p["prod_done_ps"] >= prod) and not p["stopped"]:
        ext = p["prod_end_ps"] - p["planned_ps"]
        if p["known"] and ext > 0:
            st.append("then append {} of {:.0f} ps and submit".format(p["next_stage"], ext))
        elif p["known"] and ext < 0:
            st.append("plan passes the production end by {:.0f} ps".format(-ext))
        elif not p["known"]:
            st.append("t* decides any extension")
    # Jobs and cost
    ids = list(p["job_ids"])
    for j in q:
        if j["id"] not in ids:
            ids.append(j["id"])
    jobs, spent, est = [], 0.0, False
    for i in ids:
        state = next((j["state"] for j in q if j["id"] == i), None)
        a = acct.get(i)
        state = state or (a["State"].split()[0] if a else "?")
        jobs.append("{} {}".format(i, ICON.get(state, state)))
        if i in ledger:
            spent += ledger[i]
        elif a:
            c = cost_ledger.estimate(a, unit)
            if c != "unknown" and float(c) > 0:
                spent += float(c)
                est = True
    left, exact = ua_left(p, plan)
    cells = [entry["system"], eq, pr, "; ".join(st), ", ".join(jobs) or "—",
             fmt_k(spent) + ("*" if est else ""), ("≈ " if exact else "≥ ") + fmt_k(left)]
    return cells, spent, left, exact, est


def table(repo, series, use_slurm=True, now=None):
    plan = json.loads((repo / series).read_text())
    now = now or datetime.datetime.now()
    progs = [progress(repo / "runs" / e["run"], plan, e) for e in plan["runs"]]
    ids = sorted({i for p in progs if p["prepared"] for i in p["job_ids"]}, key=int)
    queue, acct = slurm_info(repo, ids) if use_slurm else ({}, {})
    try:
        machine = machine_config.detect(repo)
        unit = machine_config.load(machine, repo)["cost"]["unit"]
        ledger = {r["job_id"]: float(r["cost"]) for r in
                  cost_ledger.read_ledger(cost_ledger.ledger_path(repo, machine))
                  if r["cost"] not in ("", "unknown")}
    except (machine_config.ConfigError, cost_ledger.LedgerError, KeyError):
        unit, ledger = "UA", {}
    head = ["System", "Equilibration", "Production ({:.0f} ns)".format(plan["prod_ps"] / 1000.0),
            "Status", "Jobs", "{} spent".format(unit), "{} left".format(unit)]
    out = ["MLMD series ({}), {}: equilibration ≥ {:.0f} ps by E_pot (`scripts/eq_point.py`, cap "
           "{:.0f} ps), then {:.0f} ps of production. Times in ps of prod.".format(
               plan["doc"], now.strftime("%Y-%m-%d %H:%M"), plan["eq_min_ps"], plan["eq_max_ps"],
               plan["prod_ps"]), "",
           "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    tot_spent, tot_left, all_exact, any_est = 0.0, 0.0, True, False
    for e, p in zip(plan["runs"], progs):
        cells, s, l, x, est = row(e, p, plan, queue, acct, ledger, unit, now)
        out.append("| " + " | ".join(cells) + " |")
        tot_spent += s
        tot_left += l
        all_exact = all_exact and x
        any_est = any_est or est
    out += ["", "Total: {} {} spent{}; {} {} {} left ({} per GPU-hour + cores; speed from the "
            "last thermo row, else {:g} steps/s).".format(
                fmt_k(tot_spent), unit, " (* includes scheduler estimates of jobs not in the "
                "ledger yet)" if any_est else "", "≈" if all_exact else "≥", fmt_k(tot_left), unit,
                cost_ledger.UA_PER_GPU_HOUR, plan["default_steps_per_s"])]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=str(DEFAULT_REPO))
    ap.add_argument("--series", default=DEFAULT_SERIES)
    ap.add_argument("--no-slurm", action="store_true", help="skip squeue and sacct")
    a = ap.parse_args(argv)
    print(table(Path(a.repo), a.series, use_slurm=not a.no_slurm))
    return 0


if __name__ == "__main__":
    sys.exit(main())
