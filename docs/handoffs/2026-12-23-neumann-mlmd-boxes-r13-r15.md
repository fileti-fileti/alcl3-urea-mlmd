# Delivery from neumann (alcl3-urea), 2026-12-23 — MLMD start boxes for r = 1.3 and 1.5 (v2)

Copied by the owner to `data/inbox/` on 2026-12-23. Answers
`docs/handoffs/2026-12-23-request-neumann-boxes-r13-r15.md`. Written here by the agent from the
files, the owner's message and the input check.

## Files
- `data/inbox/mlmd-boxes-r1.3-r1.5-v2.tar.gz` (202627 bytes), sha256
  `12183c7ffdf592fc9b438a3f0c8cfe542b0adfc19cbe3e08d4e8675d0733a033`, equal to neumann's `.sha256`.
- `data/inbox/mlmd-boxes-a7e2f7a.md`: neumann's `docs/mlmd-boxes.md` at `a7e2f7a` (recipe, checks),
  sha256 `43db523db164e7ae5b2cb85ef7fef24a09c38b94fab6ebfda0a42fec95545e5f` (computed here).
- Extracted read-only to `data/boxes/mlmd-boxes-r1.3-r1.5-v2/`; 8/8 PDB sha256 equal to MANIFEST.csv
  (source commit there: `bad83d1`).

| File | sha256 |
|---|---|
| r1.5_reagentes.pdb | `b8b3e949fb91ef16fe860615f1dd607ee7cc4fabbde42a19ed7befaa59fddc0c` |
| r1.5_ionicoA.pdb | `1ebdc41fb6650b61f1b08918d1cc0af7f48fe46165a02611c5cdd38b98a1cde8` |
| r1.5_neutro.pdb | `7dc35e7bc3230bea7dff70c6c5236c25bc72f107b945d8adc127aabbc8da65ed` |
| r1.3_reagentes.pdb | `bca523fdf037380ee98c1cb8d2ff1e68f81bad261100086a35c17eef531da234` |
| r1.3_ionicoA.pdb | `927dbbb77807c0659f4f71bbc9f0287b4b8ecd0354e307ed150a71594c5035b7` |
| r1.3_neutro.pdb | `f619b1ff4584d7a63f43e157d3bb6cfa95c12674597e06272953c19880417b07` |

- `r1.3_misto.pdb` and `r1.5_misto.pdb` came too: not used (ID-4 and ID-5 are fixed for three
  starts). `ionicoB` was not built.

## Input check here (2026-12-23, login node, no model)
`runs/box-check-r13-r15-2026-12-23/` (`check_boxes.py`, `check.log`): structure read as
`src/mlmd.py` does, census by `src/census.py`, y by `scripts/ion_pairs.py`. All six pass.

| Box | Atoms | AlCl3 : urea | L (Å) | g/cm³ | Census | y | Min Cl–Cl, inter (Å) |
|---|---|---|---|---|---|---|---|
| r1.5 reagentes | 1512 | 162 : 108 | 30.8263 | 1.5921 | Al2Cl6 81, urea 108 | 0 | 3.007 |
| r1.5 ionicoA | 1512 | 162 : 108 | 30.8263 | 1.5921 | AlCl2U2⁺ 54, Al2Cl7⁻ 54 | 0.3333 | 2.735 |
| r1.5 neutro | 1512 | 162 : 108 | 30.8263 | 1.5921 | Al2Cl6U 54, AlCl3U 54 | 0 | 3.008 |
| r1.3 reagentes | 1452 | 143 : 110 | 30.0491 | 1.5712 | Al2Cl6 70, AlCl3 3, urea 110 | 0 | 3.108 |
| r1.3 ionicoA | 1452 | 143 : 110 | 30.0491 | 1.5712 | AlCl2U2⁺ 55, AlCl4⁻ 22, Al2Cl7⁻ 33 | 0.3846 | 2.827 |
| r1.3 neutro | 1452 | 143 : 110 | 30.0491 | 1.5712 | Al2Cl6U 33, AlCl3U 77 | 0 | 3.109 |

- Census equal to neumann's. No proton transfer. Al coordination 4, except the 3 AlCl3 monomers of
  r1.3 reagentes (3).
- No intermolecular contact below neumann's AIMD minimum of its element pair; the minimum of each
  pair equals neumann's within 0.0007 Å.
- L: neumann gives 4 decimals (MANIFEST.csv). Against the AIMD seed box scaled by the atom count:
  equal at r = 1.5 (30.826317 Å); 0.0011 Å smaller at r = 1.3 (30.050204 Å), density +0.011 %.
- Densities here use the ASE masses: 1.5921 and 1.5712, against 1.5922 and 1.5711 written in the
  request. The seed boxes give 1.5921 and 1.5710 with the same masses.

## Still open
- TODO(owner): source of the Al2Cl6U geometry (neutro boxes) and of the r = 1.3 density.
