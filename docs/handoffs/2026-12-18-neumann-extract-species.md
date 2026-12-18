# Handoff from neumann (alcl3-urea), 2026-12-18 — `extract_species.py` and two reference censuses

Received 2026-12-18. It answers the status-block item "`extract_species.py` from neumann
(sha256)". The owner copied the directory `~/handoff-extract-species` from the Mac to
`$HOME` on SDumont with `scp -r` and ran `sha256sum -c SHA256SUMS` there: all 34 entries OK
(owner's terminal, chat 2026-12-18).

## What arrived
- Copied as received to `data/inbox/handoff-extract-species/` (read-only); its `SHA256SUMS`
  passes there (34 files). sha256 of that `SHA256SUMS`:
  `1293c23e870bdfbce772a6488910d25e066785212a2d76ddcb3c9f56b92bdffd`.
- `extract_species.py`, sha256 `0dbd8f5edfc254325380457e3c309b8a0db7c53c3799d58e237d5cfbce590c3e`.
  `COMMIT.txt`: alcl3-urea commit `23fa66e13ec038dbaa3162dcadfa4990e7b3246b` (2026-11-24).
- `VERSIONS.txt`: `3.10.20 2.2.6 1.15.3 3.28.0`, unlabeled. The first three equal Python,
  numpy and scipy of `mace0316_env`; the last is read as ASE (3.29.0 here). Inferred, not stated.
- Two reference frames with neumann's census and per-species PDB/XYZ:
  - `r10_ion_f1000.xyz` (432 atoms, header `i = 10000, time = 5000.000`), sha256
    `b39189c6655e565b3d6198cfd9a62745f88b771d2ae305a4a35d0ed46125d4f1`. Source in
    `SOURCES.sha256`: neumann `runs/aimd-t333-joined-v1/r10_ion/prod_pos.xyz`, sha256
    `3106d2cd…3f35`, which equals `prod_pos.xyz` in `data/w300pt-aimd-t333-v1/export/r10_ion.EXPORT.json`
    (1001 frames, steps 0–10000, box 19.581168 Å): the 333 K AIMD, last frame.
  - `r13_reag_init.xyz` (396 atoms, header `i = 300`), sha256 `69f499fc…eb35`, equal to the
    r13_reag T400/T333 start (`docs/handoffs/2026-12-15-neumann-pt-events-333K.md`).
- The frames carry no cell; neumann's reports say `--cell` (L printed as 19.581 and 19.488 Å).

## Checks here (2026-12-18)
- The received script, run verbatim with `mace0316_env` (`python -I`) and `--cell 19.581168` /
  `--cell 19.487537` (the documented AIMD boxes), reproduces both `*.census.txt` and every file
  of both `*.species/` directories byte for byte.
- Census r10_ion_f1000: 18 AlCl2U2_p, 18 AlCl4_m; CN4: 36.
- Census r13_reag_init: 19 urea, 7 Al2Cl6, 4 Al2Cl6U, 1 each of Al2Cl6U_ODD,
  Al3Cl8U2_p_iso1-0-0, Al4Cl12U, Al6Cl19_m, AlCl2U2_p, AlCl4_m, urea_ODD; CN4: 37, CN5: 2.

## What the script does not do
- It does not classify ureate or uronium. A fragment whose O, N, H counts are not those of
  whole ureas (n_O = n_U, n_N = 2 n_U, n_H = 4 n_U, n_U = n_C) gets the suffix `_ODD`, and its
  charge is the formal 3 n_Al − n_Cl, which ignores the H.
- In r13_reag_init: `urea_ODD` has 5 H (one N with 3 H): uronium, formal charge +1, labelled
  0. `Al2Cl6U_ODD` has 3 H and its urea is N-bound to Al (Al–N 1.85 Å): ureate, formal
  charge −1, labelled 0. So this start already holds one proton-transfer pair by the bond graph.
- `urea_ODD` names both a free uronium (5 H) and a free ureate (3 H).

## Open
- TODO(owner): the exact `--cell` values and command line used on neumann (the documented L
  reproduces the output, so this is a record item only).
