# Handoff from neumann (alcl3-urea), 2026-12-15 — proton-transfer events of the 333 K AIMD

Received 2026-12-15. It answers `docs/handoffs/2026-12-15-request-neumann-pt-events-333K.md`.
The owner ran it on neumann and copied it through the Mac. Its README is kept verbatim in the
registered result: `results/w300pt-aimd333-neumann-2026-12-15/README.md`.

## What arrived
- `data/inbox/w300pt-aimd-t333-v1.tar.gz`, sha256
  `dc1de4cc44a6ee5ad6f8c14b3b2674c71eea0105fa5676a5c063c0a2b3934470`.
  - It equals the sender's `.sha256` file (on the Mac and here) and has its own line in
    `data/inbox/SHA256SUMS`.
  - Extracted read-only to `data/w300pt-aimd-t333-v1/`. Its `SHA256SUMS` passes (46 files).
  - Registered as `results/w300pt-aimd333-neumann-2026-12-15` (47 files).
- Contents: `scan/`, `events/` and `export/` for 11 seeds (the 7 new ones plus r10_ion,
  r10_mist, r13_ionA, r13_mist); `SCRIPTS.sha256`; `README.md`.
- Joined trajectories made with alcl3-urea `src/frame_pool.py export`, commit `3ff034f`.
  Environment: conda `analysis`, Python 3.11.15, numpy 2.4.6 (README).

## Checks here (2026-12-15)
- `SCRIPTS.sha256` equals the request: urea_scan `345611aa…7835`, pt_events `8bebac15…4b65`.
- `pt_events.py events`, rerun here on each delivered CSV, gives exactly the delivered events
  JSON for all 11 seeds.
- Every seed has 1001 frames (steps 0–10000), is complete, has no truncated frame, and has the
  box and urea count of its r.
- The 4 legacy seeds delivered twice: neumann's joined trajectory has a different sha256 from
  Davi's copy, but the per-frame scan CSVs are identical. Both give a_s = 0. ID-3 uses Davi's
  copy for these, as the experiment doc fixed.
- The README's 4 "missing" seeds (r13_ionB, r15_ionA, r15_ionB, r15_mist) are already covered
  from Davi's copy (`results/w300pt-aimd333-local-2026-12-15`).

## Differences from the request
- The tarball came from `~/alcl3-urea/data/outbox/`, not from `~/w300pt-scan`.
- No `init_check.txt`: the check that `T333/<seed>/init.xyz` equals `T400/<seed>/init.xyz` was
  missing. Done by the owner on neumann, 2026-12-16 (`sha256sum` of the 7 T333 starts, pasted in
  chat): all 7 equal the T400 starts of Davi's copy (sha256 computed here on 2026-12-15):

  | seed | T400 init.xyz sha256 |
  |---|---|
  | r10_reag | dbeba416ec84d32f07c0c10e4b9bb4de94e07955492262a6d42f29a46bcd387e |
  | r10_neut | 2fe053fe3d290e85f0d0b53fa67cbdd0efb04169a398b6098bc86ead3d8c4106 |
  | r10_fora | 232aed18962ae1c34c10149074bf905f4e96c5e94575bf7c89e75105b68352f4 |
  | r13_reag | 69f499fc1f54aa2de813b8f942f6f9da08355b23f01b535dfb48daea2edfeb35 |
  | r13_neut | 0103bce3be9737f1a4c6f91eebcce258c8909913c62a7744f6f2d62d4092330d |
  | r15_reag | a43bdea2a8847dc142282fec6022af2ba1f1293c7bc555b878f89eb1358ad624 |
  | r15_neut | ee53a06d05129325eb4657db37af5569eaa097af15bcd671c0c074c9c6963f44 |

- No `inputs.sha256` or `versions.txt`. The `export/*.EXPORT.json` files carry the sha256 of
  every source segment and of the joined trajectory, plus the versions and the commit.
- The README states that per-seed counts of frames with a 3- or 5-H urea (neumann frame pool,
  2026-12-03) were known before the ID-3 rule was fixed. These are AIMD (reference) counts, not
  MLMD outcomes. The events by the rule were computed on 2026-12-15.
- The README also states a difference of definition from the neumann bond-graph census:
  `urea_scan` assigns a shared H to its nearest N or O only. That gives fewer PT frames in
  r10_reag, r10_fora and r15_reag; no frame is found by `urea_scan` alone.
