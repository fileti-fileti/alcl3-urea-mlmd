# warm300 at 333 K: urea proton transfer against the AIMD (reading rule fixed 2026-12-15)

Status: written by the agent on 2026-12-15. The owner approved it the same day, before any
output existed: "ok, aprovo a ADR-0021 e a regra de leitura". The agent's question listed
items 1–5 together: design, the thermostat exception, the event, the reading rule and missing
data. The agent reads the answer as approval of all five. ADR-0021 is accepted and claim ID-3 is
pending. Nothing runs until the inputs listed in How to run are in place.

Origin: ADR-0020, and the warm300 card ("the test is yours";
`docs/handoffs/2026-12-15-davi-model-warm300.md`).

## Question
At 333 K, does MLMD with warm300 show urea proton transfer (ureas with 3 or 5 H) more often than
the PBE-D3(BJ) AIMD allows, starting from the same structures?

## Design
- Seeds: every seed with a 333 K AIMD, 15 in all.
  - The 8 existing seeds, from Davi's read-only copy
    `/scratch/acmes/davi.fileti/mlff-efficiency-studies/data/raw/alcl3_urea/dataset_AlCl3urea_AIMD/T333/`:
    r10_ion, r10_mist, r13_ionA, r13_ionB, r13_mist, r15_ionA, r15_ionB, r15_mist. They are read
    in place, with sha256 recorded, as in `results/urea-scan-2026-11-28`.
  - The 7 new seeds (ADR-0020, neumann): r10_reag, r10_neut, r10_fora, r13_reag, r13_neut,
    r15_reag, r15_neut. TODO(owner): their 333 K delivery (init.xyz, prod_pos.xyz, manifest with
    sha256) through `data/inbox/`.
- Start: each seed's 333 K AIMD `init.xyz`. For the new seeds it must equal
  `T400/<seed>/init.xyz` (request of 2026-11-28; sha256 checked on arrival). Cubic AIMD box,
  `pbc=True`, wrapped: r10 L = 19.581168 Å, r13 L = 19.487537 Å, r15 L = 20.550878 Å.
- Model: warm300 (ADR-0021, sha256 `91d2214d…ce58`), float64.
- Protocol: mirrors the AIMD (`docs/handoffs/2026-11-28-request-neumann-aimd-333K.md`) and
  Davi's MLMD on the card.
  - No minimisation. Maxwell-Boltzmann velocities at 333 K, zero total momentum.
  - eq: `massive_ou`, 333 K, τ 10 fs, dt 0.5 fs, 1 ps (2000 steps).
  - prod: `nvt` (global Bussi CSVR), 333 K, τ 100 fs, dt 0.5 fs, 5 ps (10 000 steps).
  - Frames and thermo every 10 steps, which gives 1001 prod frames, as in the AIMD.
  - Exception to ADR-0018 (`massive_ou` in production), for this test only: the reference AIMD
    used global CSVR in its production (owner's ok 2026-12-15, item 2).
- Replicas: R = 3 per seed, with RNG seeds 1, 2 and 3 (velocities and thermostat noise). That
  makes 45 runs.
- Census: `src/urea_scan.py` (neumann radii; an H belongs to an N or O within 1.37 Å) on every
  prod frame, AIMD and MLMD alike, with the seed's box. The same commit is used for both.
- Event: at least 10 consecutive prod frames (at least 50 fs) with one or more ureate (3 H or
  fewer) or uronium (5 H or more).
  - Shorter stretches are flickers across the 1.37 Å cut. They are reported apart.
  - A trajectory "has an event" if it has at least one.
  - `src/pt_events.py events` applies this to the per-frame CSV of `urea_scan.py`, and
    `src/pt_events.py judge` applies the reading rule below. Tests:
    `tests/test_pt_events.py`, written 2026-12-15, before any MLMD output existed (stdlib only).
- Fair comparison: the AIMD and the MLMD share the start, box, temperature, thermostat
  protocol, length (5 ps) and census. Every frame is counted, not the card's 101-frame subset.
- Cost estimate: the card gives 15–17 steps/s on one V100 in float64 for 400–450 atoms (measured
  with run2r10m0, same architecture). That makes 12–14 min per run, 9–11 GPU-h for the 45 runs,
  or about 1.0–1.2k UA (ADR-0017, 106 UA/h). This is an estimate; the ledger gives the real
  cost.

## Reading rule (fixed 2026-12-15, owner's ok, before any MLMD output)
- Per seed s, define:
  - a_s = 1 if the AIMD trajectory has an event, else 0;
  - R_s = the number of complete MLMD replicas;
  - m_s = the number of trajectories with an event among the R_s + 1 of the seed (the AIMD plus
    its replicas).
- Null hypothesis: for this property warm300 behaves like PBE-D3(BJ). Then, in each seed, the
  AIMD is one of R_s + 1 exchangeable trajectories, and given m_s,
  P(a_s = 1) = m_s / (R_s + 1).
- T = Σ_s a_s then follows a Poisson-binomial distribution (independent Bernoulli terms), which
  can be computed exactly. From it:
  - p_excess = P(T ≤ observed Σ a_s);
  - p_deficit = P(T ≥ observed Σ a_s).
- Outcomes:
  - Excess (yes: warm300 transfers more than the AIMD): p_excess < 0.05.
  - Deficit (warm300 transfers less than the AIMD): p_deficit < 0.05.
  - Consistent (no): neither of the two, and no seed without an AIMD event has 2 or more of its
    3 replicas with an event.
  - Inconclusive: any other case.
- Scale, with R = 3: a seed where all 3 replicas have an event and the AIMD has none contributes
  a factor 1/4 to p_excess. Two such seeds alone give 1/16 ≈ 0.06; three give 1/64 ≈ 0.016. An
  excess confined to one or two seeds therefore reads "inconclusive", never "consistent".
- Missing data: the driver stops a replica on non-finite energy or forces, or on a pair closer
  than 0.6 Å.
  - A stopped replica is reported as an instability and left out (R_s drops).
  - A seed with fewer than 2 complete replicas leaves the test.
  - With fewer than 12 of the 15 seeds left, or 5 or more stopped replicas in all, the reading is
    inconclusive.
- Reported, not judged:
  - per trajectory: the fraction of prod frames with a ureate or uronium, the tautomer frames,
    the flickers, and the time of the first event;
  - warm300 against Davi's run2r10m0 MLMD of the 8 existing seeds
    (`results/urea-scan-2026-11-28`). That is a different model, so it never enters this claim
    (ADR-0015).
- Claim: `docs/claims.md` ID-3 (pending).

## Limits (known before the result)
- The boxes have 396–448 atoms and each trajectory lasts 5 ps, as in the AIMD. The 1512-atom
  production at 333 K is bigger and longer, and rare events add up there; this test does not
  certify it.
- The test is in-distribution for most seeds: warm300 trained on frames of these AIMD. Held out
  are `r10_fora` (by the owner) and `T333_r10_mist` (run2r10m0's test split, kept by warm300).
- The reference is PBE-D3(BJ). Whether it is right about the transfer is ID-2 (hybrid check).
- There is one AIMD trajectory per seed, so the test only sees an excess spread over several
  seeds.

## How to run
- Before the 45 replicas (ADR-0021, the rule, ID-3, `src/pt_events.py`, every a_s and the
  neumann delivery are already in place):
  - the T333 = T400 start check for the 7 new seeds (owner; done 2026-12-16, below);
  - the driver check below.
- The AIMD scans fix every a_s before any MLMD output exists, so they can run first.
- Starts: `data/w300pt-starts/<seed>.init.xyz` (store, read-only, `SHA256SUMS`), copied
  2026-12-15 from Davi's copy.
  - The 8 existing seeds come from `T333/<seed>/init.xyz`, which equals `T400/<seed>/init.xyz`
    (checked).
  - The 7 new seeds come from `T400/<seed>/init.xyz`. They equal the T333 starts on neumann
    (owner's check, 2026-12-16): in `/home/eudes/alcl3-urea/runs/aimd-t333-v1/<seed>/`, every
    input (`equil.inp`, `prod.inp`, `run_eq.inp`, `run_prod.inp`) reads `COORD_FILE_NAME
    init.xyz`, and the sha256 of each `init.xyz` equals the T400 table of the handoff and
    `data/w300pt-starts/SHA256SUMS` (7 of 7).
- Configs: `configs/mlmd/w300pt/w300pt-r<NN>-T333-<seed>-s<k>.json`, 45 in all, written
  2026-12-15. They are identical except for the start, `box_A` and the RNG seed. All are
  validated by `src/mlmd.py` `load_config` (eq 2000 steps, prod 10 000 steps). Run dirs:
  `runs/w300pt-r<NN>-T333-<seed>-s<k>` (for example `runs/w300pt-r10-T333-neut-s1`). Each run
  records its commit and needs a clean tree.
- Driver check (a test, never counted in ID-3): `configs/mlmd/w300pt/w300ptcheck-r10-T333-neut.json`
  is the replica protocol on r10_neut with RNG seed 99, outside the replica seeds.
  - Run `runs/w300ptcheck-r10-T333-neut` on `sequana_gpu_dev` (20 min limit), with
    `--margin-s 120` and `--max-chain 2`.
  - It checks that warm300 loads and runs on the GPU in `mace0316_env`, measures steps/s for
    the packing of the 45 runs, and checks that `urea_scan.py` + `pt_events.py events` read its
    1001 prod frames as complete.
  - Expected length: about 12 min. The setup check of 2026-11-24 (432 atoms, float64, same
    architecture) ran eq 1 ps in 2.2 min and prod 5 ps in 9.2 min at 18.4 steps/s.
  - Done 2026-12-15 (owner's go: "continuemos"): job 11788398, COMPLETED 0:0, 13:57 wall on
    sdumont8086 at commit `62fc4ce`, 24.6450 UA (ledger).
    - 2:53 from the job start to the driver's first line (module, imports, model load).
    - eq 2:08; prod 8:41 at 19.7 steps/s.
    - Prod second half: T 331.8 ± 11.9 K; conserved-quantity drift −0.0118 eV over 5 ps.
    - `urea_scan.py` + `pt_events.py events` on its prod: 1001 frames, complete.
    - The outputs stay in the run dir and are never used for ID-3.
- Jobs for the 45 replicas: one job per replica with `scripts/prep_mlmd.py` (`sequana_gpu`,
  `--time 00:30:00`, `--max-chain 2`).
  - The 24 replicas of the 8 existing seeds go first; the 21 of the 7 new seeds follow after
    the start check. This fits the limit of 24 submitted jobs.
  - Estimate: about 25 UA per replica (the driver check measured 24.6 UA), so about 1.1k UA in
    all.
  - Proposed by the agent from the driver check (no new code; a single job in sequence would
    save the ~3 min fixed cost per run but needs a new script). Owner, 2026-12-15: "ok, pode
    preparar e submeter os 24 jobs".
  - First batch: prepared at commit `a3c649b` and submitted 2026-12-15, jobs 11788416–11788439,
    in this order: r10_ion s1–s3, r10_mist, r13_ionA, r13_ionB, r13_mist, r15_ionA, r15_ionB,
    r15_mist.
  - Second batch, after the owner's T333 = T400 start check (2026-12-16):
    - First prepared at `6bf49a4`. Prepared again at `833692b`, after the driver commit
      `cbdef99`, so that the recorded commit is the driver the jobs run. Same configs; no
      `masses_amu`, so the dynamics is unchanged. Journal 2026-12-16.
    - 18 replicas submitted 2026-12-16 (owner: "ok, pode submeter os 18 do ID-3"): jobs
      11788923–11788940, s1–s3 of r10_reag, r10_neut, r10_fora, r13_reag, r13_neut and r15_reag,
      in that order.
    - r15_neut s1–s3 submitted 2026-12-16 once the queue had room (owner: "ok, pode dar push e
      submeter os 3 r15_neut"): jobs 11789585–11789587.

## AIMD reference a_s (fixed before any MLMD output)
- Eight existing seeds, 2026-12-15: a_s = 0 for r10_ion, r10_mist, r13_ionA, r13_ionB, r13_mist,
  r15_ionA, r15_ionB and r15_mist. Each has 1001 frames (complete), no frame with a ureate or
  uronium, no event and no flicker.
  - Source: `pt_events.py events` (sha256 `8bebac15…4b65`) on the registered per-frame CSVs of
    `results/urea-scan-2026-11-28`.
  - Davi's trajectories still match their registered sha256.
  - Evidence: `results/w300pt-aimd333-local-2026-12-15`.
- Seven new seeds, 2026-12-15, from neumann
  (`docs/handoffs/2026-12-15-neumann-pt-events-333K.md`; evidence
  `results/w300pt-aimd333-neumann-2026-12-15`; rerun here with identical events). Each run has
  1001 frames (complete).

  | seed | a_s | events | PT frames | flickers |
  |---|---|---|---|---|
  | r10_reag | 1 | 3 | 379 | 4 |
  | r10_neut | 0 | 0 | 0 | 0 |
  | r10_fora | 1 | 1 | 21 | 3 |
  | r13_reag | 1 | 1 | 1001 | 0 |
  | r13_neut | 0 | 0 | 0 | 0 |
  | r15_reag | 1 | 6 | 152 | 23 |
  | r15_neut | 0 | 0 | 0 | 0 |

- All 15 seeds: a_s = 1 for 4 (r10_reag, r10_fora, r13_reag, r15_reag) and 0 for 11.
- Known before the rule was fixed: per-seed counts of frames with a 3- or 5-H urea in the new
  runs (neumann frame pool, 2026-12-03; card section 8). They are AIMD counts, not MLMD
  outcomes.
- T333 starts of the 7 new seeds: equal to the T400 starts used here (owner's neumann check,
  2026-12-16; see How to run).

## Results
- Reading (2026-12-16, rule as fixed): **consistent**. See Reading below.
- First batch (8 existing seeds, 24 replicas), reported per trajectory, not judged:
  - Jobs 11788416–11788439: all COMPLETED 0:0 (ended 2026-12-15 21:36–23:44), all stages done,
    no stopped replica; 1001 prod frames each. Cost 440.8128 UA (ledger).
  - `urea_scan.py` (`345611aa…7835`) + `pt_events.py events` (`8bebac15…4b65`), run
    2026-12-16 at commit `6d1d290`, clean tree; box and seed from each `run.json`.
  - Every replica: 0 events, 0 frames with a ureate or uronium, 0 tautomer frames, 0 flickers.
    With a_s = 0 for these 8 seeds, m_s = 0 for each.
  - Evidence: `results/w300pt-mlmd333-b1-2026-12-16` (124 files; `MANIFEST.tsv`,
    `out/*.events.json`).
- Second batch (7 new seeds, 21 replicas), reported per trajectory:
  - Jobs 11788923–11788940 and 11789585–11789587: all COMPLETED 0:0, all stages done, no
    stopped replica; 1001 prod frames each. Cost 396.8817 UA (sacct; ledger at end-session).
  - Same scan and hashes as the first batch (`runs/w300pt-mlmd-scan-b2/run_scan.sh`, a copy
    that differs only in its output dir), run 2026-12-16 at commit `859fd7d`, clean tree.
  - Replicas with any ureate or uronium frame (frames 5 fs apart):
    - r10_reag: s1 1 event, 793 PT frames, first event at frame 210, 3 tautomer frames, 1
      flicker; s2 2 events, 754 PT frames, first at frame 134; s3 no event, 1 PT frame (1
      flicker).
    - r13_reag: s1–s3 1 event each, PT in all 1001 frames from frame 0; tautomer frames 1, 194
      and 0.
    - r15_reag: s1 1 event, PT in all 1001 frames from frame 0; s2 no event, 7 PT frames (1
      flicker); s3 none.
  - The 12 replicas of r10_neut, r10_fora, r13_neut and r15_neut: 0 events, 0 PT frames, 0
    tautomer frames, 0 flickers.
  - Evidence: `results/w300pt-mlmd333-b2-2026-12-16` (112 files; `MANIFEST.tsv`,
    `out/*.events.json`, `judge/`).
- Reading: `pt_events.py judge` (`8bebac15…4b65`) on 60 event files
  (`judge/inputs.txt`): the AIMD of the 8 existing seeds from
  `results/w300pt-aimd333-local-2026-12-15`, of the 7 new seeds from
  `results/w300pt-aimd333-neumann-2026-12-15`, and the 45 replicas. Defaults of the rule
  (3 replicas and 15 seeds planned, at least 12 seeds, fewer than 5 stopped).

  | seed | a_s | R_s | replicas with an event | m_s | P(a_s = 1) |
  |---|---|---|---|---|---|
  | r10_fora | 1 | 3 | 0 | 1 | 0.250 |
  | r10_reag | 1 | 3 | 2 | 3 | 0.750 |
  | r13_reag | 1 | 3 | 3 | 4 | 1.000 |
  | r15_reag | 1 | 3 | 1 | 2 | 0.500 |
  | the other 11 seeds | 0 | 3 | 0 | 0 | 0.000 |

  - 15 seeds in the test, 0 stopped replicas. T observed = 4; p_excess = 1; p_deficit =
    0.09375 (= 0.25 × 0.75 × 1 × 0.5). No seed with a_s = 0 has a replica with an event.
  - Outcome: **consistent** (no excess, no deficit at 0.05). Claim ID-3 reads "no".
  - Limit added after the dt check (ADR-0022): ID-3 ran at 0.5 fs with the real H mass. It does
    not certify the production protocol (1 fs, D mass for H).
