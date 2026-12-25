# RDF references for the model's quality

Two references, kept apart. warm300 was compared with the first at 333 K, all 15 seeds
(2026-12-21 and 2026-12-25; Comparison rule, below).

## 1. AIMD RDFs (quantum reference): on SDumont for the 15 seeds at 333 K
- What: g(r) of the owner's AIMD (CP2K, PBE-D3(BJ)/DZVP, 350 Ry), computed on neumann with
  the owner's `rdf.py` (sha256
  `7c710bba297009d50a4714a032a20b4d9c28e5eb4cc621b311cc11d6722767a1`, `rdf_version` 1).
  This is the test `rdf-aimd-v1`.
- Coverage on 2026-11-19 (card): AIMD RDF for 20 of the 30 trajectories. Without one then:
  T333 r13_ionB, r15_ionA, r15_ionB, r15_mist; T450 r10_fora, r10_neut, r10_reag,
  r13_neut, r15_neut, r15_reag.
- The script is in this repo: `src/rdf_aimd_v1/rdf.py` + the owner's `LEIA-ME.md`, copied
  2026-11-24 from Davi's code snapshot `2ea4809ba93a/third_party/rdf-aimd-v1/` (sha256 equal
  to the value above). It refuses to run with uncommitted changes and records the commit.
- At 333 K, all 15 seeds are here (csv + json, same `rdf.py`):
  - `results/rdf-w300-t333-2026-12-21/aimd/`: r10_ion, r10_mist, r13_ionA, r13_mist (the
    owner's, copied as received); r13_ionB, r15_ionA, r15_ionB, r15_mist (computed here from
    the `prod_pos.xyz` in Davi's area).
  - `results/rdf-w300-t333-b2-2026-12-25/aimd/`: r10_fora, r10_neut, r10_reag, r13_neut,
    r13_reag, r15_neut, r15_reag (computed here from `data/aimd-t333-v1/`).
- At 400 and 450 K: the owner's tables (15 at T400, r13_reag at T450) are in Davi's area
  (seen 2026-11-24, read-only), not copied here:
  `/scratch/acmes/davi.fileti/mlff-efficiency-studies/data/raw/alcl3_urea/rdf-aimd-v1/`.
  Figures only: `data/models/run2r10m0/plots/<system>.T<T>.png` (AIMD blue, MLMD orange
  dashed, ±2 standard errors, 5 blocks; the title says whether the trajectory was held out).

## 2. MLMD RDFs of the model (model baseline)
- `results/legacy-mlmd-rdf-run2r10m0/` (registered 2026-11-24: 30 csv + 30 json + the card):
  Davi's MLMD with run2r10m0 repeating each of the 30 AIMD runs (same start, box and T;
  1 ps equilibration + 5 ps production; `docs/model.md`), RDFs by the owner's `rdf.py`
  unchanged (same sha256 as above, in each JSON).
- Format: CSV columns `r_center_A`, `r_upper_A`, then `g_<pair>`, `se_<pair>`, `cn_<pair>`;
  dr 0.02 Å; r_max per file in its JSON (9.7 Å for r10_mist T333); 5 blocks; g over all
  pairs (intra + inter), minimum image, cubic box. Pairs: Al-Cl, Al-O, Al-N, Al-Al, Cl-Cl,
  Cl-H, O-H, C-O, C-N, N-H.
- Uses: check of our MD setup (same model and system → same RDF within error), and
  baseline for the 1512-atom runs.
- 27 of the 30 trajectories gave frames to training; only T333 r10_mist, T400 r13_ionB and
  T450 r15_neut are independent tests.

## Comparison rule of rdf-aimd-v1 (owner's, quoted in the card)
- First-peak position and coordination number at the first minimum; a difference larger
  than 2 × the combined error is a disagreement.
- Applied to warm300 at 333 K, 3 replicas of 5 ps per seed (the ID-3 runs). Fixed before each
  reading: |Δr_peak| ≤ 0.04 Å and |Δcn| ≤ 2σ per replica; a seed fails for a pair if ≥ 2 of 3
  replicas fail on the same quantity and sign; a pair disagrees if ≥ 4 of 8 (2026-12-21), ≥ 4
  of 7 or ≥ 8 of 15 seeds (2026-12-25) fail.
  - 8 seeds (`results/rdf-w300-t333-2026-12-21/summary.txt`): agreement for every pair.
  - The other 7, and all 15 (`results/rdf-w300-t333-b2-2026-12-25/summary.txt`): agreement for
    every pair. Closest to the limit: Al-Al peak shorter than the AIMD's in 6 of 15 seeds.
  - r10_fora alone (held out of warm300 at 333 K): fails on the peak position of Al-Al and
    Cl-H. Both peaks are broad; after a 0.10 Å running mean the shifts are ≤ 0.02 Å, but after
    0.20 Å up to 0.04 Å (Al-Al) and 0.06 Å (Cl-H), so the smoothing does not settle it
    (`peak_shape.txt`, written after the reading; it does not change it).
  - Limits: 13 of the 15 seeds gave 333 K frames to training; the cn error is an upper bound,
    so that test is lenient; 5 ps per trajectory.
- The owner's `LEIA-ME.md` also judges the height of the first peak; the card and the rule above
  do not. Judged the same way, no pair reaches 8 of 15 (`peak_height.txt`; most: Cl-H, lower in 6).
  TODO(owner): should the height enter the rule from now on?
- run2r10m0: not applied ("Nada aqui foi julgado", card, 2026-11-19).

## For the pilot (r = 1.0, 400 K)
- AIMD with RDF figure at r10, T400: r10_fora, r10_ion, r10_mist, r10_neut, r10_reag.
- The 1512-atom box allows r up to L/2 = 14.86 Å; compare with the AIMD only up to the
  AIMD r_max.
