# Handoff from neumann (alcl3-urea), 2026-12-23 — 333 K AIMD of seven seeds (`aimd-t333-v1`)

Received 2026-12-23. It answers `2026-11-28-request-neumann-aimd-333K.md` and the status-block
item "neumann handoff of the 333 K AIMD (manifest, sha256, commit)". The owner copied the
tarball and its `.sha256` from the laptop with `scp`. It does not contain the r = 1.3 / 1.5
MLMD boxes (`2026-12-23-request-neumann-boxes-r13-r15.md` stays open).

## What arrived
- `data/inbox/aimd-t333-v1.tar.gz` (read-only), sha256
  `34d9f43eff385166b8f16a31c7f390ebd4cd6be396b7d90b05b940e2e86f5f3c`, equal to the `.sha256`
  that came with it. Added to `data/inbox/SHA256SUMS`.
- Extracted read-only to `data/aimd-t333-v1/`. Commits in alcl3-urea (`MANIFEST.csv`): setup
  `c379c52`, QC `36e27ac`, export `a7e2f7a`.
- Per seed: start, CP2K inputs, trajectories, `.ener`, final restart, per-frame census and QC.
  Protocol and file list: `data/aimd-t333-v1/README.md`.

| Seed | Atoms | L (Å) | Mean T, production (K) |
|---|---|---|---|
| r10_reag | 432 | 19.581168 | 337.4 |
| r10_neut | 432 | 19.581168 | 336.7 |
| r10_fora | 432 | 19.581168 | 336.1 |
| r13_reag | 396 | 19.487537 | 339.3 |
| r13_neut | 396 | 19.487537 | 336.2 |
| r15_reag | 448 | 20.550878 | 341.0 |
| r15_neut | 448 | 20.550878 | 341.2 |

## Checks here (2026-12-23)
- `sha256sum -c SHA256SUMS` in `data/aimd-t333-v1/`: 94 of 94 OK.
- Every seed: 201 equilibration frames (steps 0–2000) and 1001 production frames (steps
  0–10000), every 10 steps, none missing or truncated, coordinates finite, same atom order in
  every frame; `prod.ener` has steps 0–10000. The mean T above was recomputed from `prod.ener`
  and equals `MANIFEST.csv`.
- `eq_pos.xyz` and `prod_pos.xyz` have the sha256 recorded in
  `data/w300pt-aimd-t333-v1/export/` (the AIMD side of ID-3). That bundle did not record the
  `.ener` files, so they are not cross-checked.
- `init.xyz` of each seed equals `data/w300pt-starts/<seed>.init.xyz`.

## Limits
- Production mean T is 3–8 K above the 333 K target in all seven; the README gives the cause as
  not verified. Use the measured T when comparing with the MLMD.
- 5 ps of production per seed: local structure, not equilibrium speciation.
- Energies are at the sampling level (CUTOFF 350): never labels, never mixed with
  reference-level labels (README).
- Three runs were resumed after a node failure (r10_neut, r13_reag, r13_neut); details in the
  README, Known issues.
