# w300pt-aimd-t333-v1 — AIMD side of claim ID-3 (urea proton transfer, 333 K)

Unpublished data of the alcl3-urea project: do not share or upload outside the group.

## What
Per-frame urea scan and proton-transfer (PT) events of the 333 K AIMD production
trajectories held on neumann: **11 of the 15 seeds**. Input for `pt_events.py judge`
(rule: `docs/experiments/warm300-pt-333K.md` of `alcl3-urea-mlmd`). `judge` was not run here.

**Missing:** r13_ionB, r15_ionA, r15_ionB, r15_mist. Their 333 K AIMD ran on SDumont
(CP2K 2024.3) and the trajectories are not on neumann. Scan them there with the commands
below, after joining their restart segments the same way; `judge` stops if a seed's AIMD is
missing.

## Files
| Path | Content |
|---|---|
| `scan/<seed>.csv` | `urea_scan.py --csv`: one row per production frame, frames 0..1000 |
| `scan/<seed>.json` | `urea_scan.py -o` summary (`traj` is the neumann path, relative to the run dir) |
| `events/<seed>.json` | `pt_events.py events --kind aimd` |
| `export/<seed>.EXPORT.json` | provenance of the joined trajectory: source segments + sha256, output sha256, commit |
| `SCRIPTS.sha256` | sha256 of `urea_scan.py` and `pt_events.py` as run |
| `SHA256SUMS` | sha256 of every other file (`sha256sum -c SHA256SUMS`) |

## How (neumann, 2026-12-15)
1. Joined production trajectory per seed: `src/frame_pool.py export` (alcl3-urea commit
   `3ff034f`). Steps 0-10000 every 10 (1001 frames, 5 fs apart); restart segments joined
   keeping the last written copy of a repeated step; frames copied verbatim from CP2K and
   checked against the sources (steps, atom order, coordinates). Repeated steps per seed:
   6-27; their two copies always differ (a restart does not reproduce them bit for bit).
2. `urea_scan.py <seed>/prod_pos.xyz --box <L> --csv scan/<seed>.csv -o scan/<seed>.json`
3. `pt_events.py events scan/<seed>.csv --seed <seed> --kind aimd --expect-frames 1001
   --min-frames 10 -o events/<seed>.json`

Env: conda `analysis` on neumann (Python 3.11.15, numpy 2.4.6). Scripts: sha256 in
`SCRIPTS.sha256`; TODO(owner): commit of `alcl3-urea-mlmd` they came from.

## Runs
CP2K 2024.1 on neumann (version string of every run's output), PBE-D3(BJ)/DZVP-MOLOPT-SR-GTH,
NVT 0.5 fs, CSVR massive 10 fs for 1 ps then global 100 fs for 5 ps at 333 K; production
frames every 5 fs. Same `prod.inp` for all 11 runs except PROJECT and cell length (checked
by diff). New runs: alcl3-urea `runs/aimd-t333-v1` (2026-11-28 to 2026-12-03); legacy:
`alcl3_urea_data/02_aimd/T333` (2026-10).

| Seed | r | Run | Atoms | Ureas | L (A) | PT frames | Events (>= 10 frames) | Flickers | a_s |
|---|---|---|---|---|---|---|---|---|---|
| r10_reag | 1.0 | 2026-11/12 (new) | 432 | 36 | 19.581168 | 379 | 3 | 4 | 1 |
| r10_neut | 1.0 | 2026-11/12 (new) | 432 | 36 | 19.581168 | 0 | 0 | 0 | 0 |
| r10_fora | 1.0 | 2026-11/12 (new) | 432 | 36 | 19.581168 | 21 | 1 | 3 | 1 |
| r10_ion | 1.0 | legacy | 432 | 36 | 19.581168 | 0 | 0 | 0 | 0 |
| r10_mist | 1.0 | legacy | 432 | 36 | 19.581168 | 0 | 0 | 0 | 0 |
| r13_reag | 1.3 | 2026-11/12 (new) | 396 | 30 | 19.487537 | 1001 | 1 | 0 | 1 |
| r13_neut | 1.3 | 2026-11/12 (new) | 396 | 30 | 19.487537 | 0 | 0 | 0 | 0 |
| r13_ionA | 1.3 | legacy | 396 | 30 | 19.487537 | 0 | 0 | 0 | 0 |
| r13_mist | 1.3 | legacy | 396 | 30 | 19.487537 | 0 | 0 | 0 | 0 |
| r15_reag | 1.5 | 2026-11/12 (new) | 448 | 32 | 20.550878 | 152 | 6 | 23 | 1 |
| r15_neut | 1.5 | 2026-11/12 (new) | 448 | 32 | 20.550878 | 0 | 0 | 0 | 0 |

PT frame: at least one ureate (3 H or fewer) or uronium (5 H or more), as `pt_events.py`
defines it. a_s = 1 if the trajectory has an event.

## Notes
- **Census seen before the rule.** The neumann frame pool (journal 2026-12-03) counted, per
  seed, production frames with a urea of 3 or 5 H (bond graph of SI S2.2) before the rule of
  2026-12-15 was fixed. The events by the rule were computed on 2026-12-15 only.
- **Difference with that census** (7 new seeds; the legacy four were not in the pool):
  `urea_scan` finds fewer PT frames in r10_reag (379 vs 423), r10_fora (21 vs 40) and
  r15_reag (152 vs 274), the same in the other four. Every `urea_scan` PT frame is in the
  census; all 185 census-only frames have an H within 1.37 A of two N/O atoms (shared during
  a transfer): the bond graph counts it on both ureas, `urea_scan` gives it to the nearest
  atom only. A difference of definition, recorded; nothing was tuned.
