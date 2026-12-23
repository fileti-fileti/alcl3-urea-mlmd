# Production at 333 K: Al speciation from opposite starts (1512 atoms, warm300)

Status: written by the agent on 2026-12-16 at the owner's request ("ok, começa o doc da
produção").
- The owner approved the design and the shape of the reading rule the same day, before any run:
  "ok, aprovo o desenho e a regra do doc da produção".
- The agent's question also listed the reuse of ID-1 and the agent reads the answer as covering
  it; the owner can correct this.
- Phase 1 runs only after the gates below are open and the owner gives an ok for its cost. The
  phase-2 numbers (τ, block length, W, maximum length) are fixed after phase 1.
- Revised 2026-12-22, before any production census was read (owner: "ok, aprovo os três
  pontos"; "ok, aprovo o prod2 de 2050 ps, prod3 e opção 2"): each run ends its equilibration by
  an E_pot criterion and then has 2 ns of production (Equilibration and production); the τ-based
  error is replaced by a fixed tolerance of 2 Al (Reading rule). Earlier text stays as history.

Origin: the project question (`CLAUDE.md`); ADR-0020 (333 K; "a 333 K equilibration protocol is
fixed in an experiment doc before production"); ADR-0021 (warm300; production after ID-3); the
400 K pilot (`pilot-r10-T400.md`), whose two-phase design this doc keeps.

## Question
At 333 K, with warm300 in 1512-atom boxes, do the molecular (`reagentes`), ionic (`ionico`)
and neutral (`neutro`) starts reach the same Al speciation? If they do, what is it? Asked first
for r = 1.0 (claim ID-1), then for r = 1.3 and 1.5 once their boxes exist (one claim each).
The protocol below is the same for every ratio and start.

## Gates (all open before phase 1 is submitted)
- Claim ID-3 read "consistent" (ADR-0021). Any other reading goes to the owner (and Davi)
  first.
  - Open: ID-3 read "consistent" on 2026-12-16 (`docs/claims.md`).
- dt and H mass fixed by the dt check (`dt-check-r15reag-T333.md`). If they differ from
  ADR-0018/0019 (0.5 fs, real masses), an ADR comes first.
  - Closed 2026-12-16 by ADR-0022: dt 1 fs with H at the D mass. The dt check read
    "inconclusive"; the choice is the owner's.
- The owner's ok of this design and of the phase-1 cost.

## Design
- Boxes (r = 1.0): `data/boxes/mlmd-boxes-r1.0-v2/r1.0_{reagentes,ionico}.pdb` and
  `data/boxes/mlmd-boxes-r1.0-neutro-v2/r1.0_neutro.pdb`.
  - 1512 atoms, 126 AlCl3 and 126 urea.
  - L = 29.729979 Å, which gives 1.5398 g/cm³. That is the experimental 333 K density
    extrapolated to r = 1.0 (ADR-0019, `docs/model.md` Limits).
  - The three starts span the primary quantity: x(AlCl4⁻) = 0 in reagentes and neutro, and
    0.5 in ionico.
- Model: warm300 (ADR-0021, sha256 `91d2214d…ce58`), float64. NVT only (ADR-0019). The sha256
  is checked at start.
- Protocol: the same for every start, with RNG seeds 1 (reagentes), 2 (ionico) and 3
  (neutro), as in the pilot.

  | Stage | Kind | dt | Length | Thermostat | Output |
  |---|---|---|---|---|---|
  | min | FIRE, fixed cell | — | fmax 0.05 eV/Å or 2000 steps | — | log |
  | eq | `massive_ou`, 333 K | 0.25 fs | 2 ps | τ 10 fs | thermo / 10 fs |
  | prod | `massive_ou`, 333 K | 1 fs (ADR-0022) | equilibration ≥ 200 ps + 2 ns of production, in stages (below) | τ 100 fs | thermo / 10 fs, frames / 50 fs |

  - The pilot's protocol (ADR-0018, ADR-0019), at 333 K instead of 400 K.
  - Guards (non-finite energy or forces, a pair closer than 0.6 Å) run every 10 fs. A
    checkpoint is written every 2000 steps.
  - H at the D mass in every stage: `masses_amu` `{"H": 2.014101778}` (ADR-0022).
- Direct at 333 K, without annealing at a higher T.
  - ADR-0020 named "equilibrate at 400 K and cool" as an example. The agent advises against it:
    both starts would then pass through the same 400 K state, and 333 K dynamics may be too slow
    to leave it. Their agreement would then show a common history, not equilibrium, which is
    what the opposite-start test is there to exclude.
  - Slow convergence at 333 K reads as "inconclusive" (rule below), never as a false "yes".
- Frames every 50 fs: 20 per ps, about 56 KB each (pilot). That is about 1.1 MB/ps, or
  1.1 GB per ns per start.
  - Speciation changes over ps to ns, so this is enough for the census and the RDFs.
  - Production does not use the 5 fs PT-event rule of ID-3.
- Census: the neumann criterion (CLAUDE.md, Same model, same census), computed by
  `extract_species.py` on every frame.
  - Received 2026-12-18 (`docs/handoffs/2026-12-18-neumann-extract-species.md`, sha256
    `0dbd8f5e…`): it does not classify ureate or uronium (`_ODD`); `src/census.py` adds dH.
  - It goes into `src/` with a test that reproduces a neumann census on one AIMD frame. That
    is needed before phase 1 is read, not before it runs.
- Phases (as the pilot, ADR-0013; superseded on 2026-12-22 by Equilibration and production
  below, kept as the record of what ran):
  - Phase 1, 0–200 ps of prod, exploration only and never judged. It gives the
    autocorrelation time of the census quantity, the trend of each start and the real speed.
  - Phase 1b, reag only: prod 200–1000 ps (stage `prod1b`, 800 ps, appended to the same run
    as the pilot's extension), exploration only and never judged. Added 2026-12-17 (owner:
    "aprovo a fase 1B."), before any census and before the phase-2 numbers. Reason: reag
    was still relaxing at 200 ps (E_pot ≈ 47 eV per box above ion and neut, −0.065 eV/ps),
    so it needs this burn-in whatever the rule says; ion and neut (flat, in agreement)
    wait. For the rule, reag's phase 1 is prod + prod1b (0–1000 ps). Its phase 2 continues
    from the end of `prod1b`. Estimate ≈ 37.6 h, ≈ 4.0k UA, ≈ 0.87 GB of frames.
  - Phase 2: the same runs extended (a `prod2` stage, as in the pilot doc). It is judged only
    on its own frames.
  - Phase 1 is not an extra test: it is the start of the production runs.
- Jobs: `scripts/prep_mlmd.py configs/mlmd/prod/prod-r10-T333-<start>.json --name
  prod-r10-T333-<start>` on `sequana_gpu`, 1 V100, self-resubmitting segments as long as the
  partition allows: `--time 4-00:00:00`, the account's limit on `sequana_gpu` (sacctmgr,
  2026-12-21; owner, 2026-12-21). Phase 1 and reag's phase 1b ran in 24 h segments.
- Cost estimate (106 UA/h, ADR-0017):
  - warm300 at 1512 atoms has never run. Its architecture is run2r10m0's (warm start), which
    ran at 6.13 steps/s in float64 (smoke bench, ADR-0018); the real speed comes from the
    first segment.

  | | dt 0.5 fs | dt 1 fs (ADR-0022) |
  |---|---|---|
  | phase 1 (200 ps), per start | ≈ 18.6 h, ≈ 2.0k UA | ≈ 9.5 h, ≈ 1.0k UA |
  | phase 1, three starts | ≈ 5.9k UA | ≈ 3.0k UA |
  | each further ns, per start | ≈ 90 h, ≈ 9.6k UA | ≈ 45 h, ≈ 4.8k UA |

  - float32 ran 1.46× faster for run2r10m0 (smoke bench). For warm300 it needs the float32
    check of ADR-0021, which is not proposed here.
  - Budget approved by the owner on 2026-12-23 ("Orçamento aprovado"), against ≥ 65k UA for the
    six r = 1.3 / 1.5 runs and ≥ 92k UA for the series (`mlmd_status.py`, 2026-12-23).
    TODO(owner): the balance of the SDumont allocation.

## Equilibration and production (owner, 2026-12-22; before any production census was read)
- Every run (r = 1.0, 1.3, 1.5; reag, ion, neut): equilibration, then 2 ns of production, on the
  prod time axis (t = 0 at the start of `prod`; `prod1b`, `prod2`, ... continue it).
- Equilibration: at least 200 ps. It ends at t*, the first check point (every 50 ps from 200 ps)
  where E_pot is flat: the means of the two 100 ps halves of the trailing 200 ps differ by less
  than 2·√(SE₁² + SE₂²), SE from 10 ps blocks (`scripts/eq_point.py`).
  - Owner: "para aqueles de equilibração mais lenta a gente prolonga a fase de equilibração até
    ela ser alcançada"; each run has its own t*.
  - E_pot only, read from the thermo files (health), never the census. Agent's justification:
    t* can then be found after the frames exist, and the start of production is never chosen
    by looking at x(AlCl4⁻).
  - Cap: 2 ns. If t* is not reached by then, production starts at 2 ns and the run is flagged
    "equilibration not reached".
- Production: from t_p = t* to t_p + 2000 ps; frames after it are not judged.
  - reag at r = 1.0: t_p = max(t*, 1000 ps), because its census over 0–1000 ps (phases 1 and
    1b) was read on 2026-12-18 and 2026-12-22.
- Stages: a run grows by appended stages (`prod2`, `prod3`, ...). No stage is planned past the
  earliest possible end of production (lower bound of t* + 2000 ps), so nothing runs that the
  rule will not use; the rest is appended once t* is known, with the owner's ok to submit.
  `scripts/mlmd_status.py` prints where each run stands (plan:
  `configs/mlmd/prod/series-T333.json`).
- r = 1.0 on 2026-12-22 (`runs/prod-r10-T333-analysis/eq-{ion,reag}-2026-12-22.json`):
  - ion: t* = 350 ps (ΔE −0.18 eV against 2 SE 0.37 eV); production 350–2350 ps. `prod2`
    (800 ps, job 11795106), then `prod3` of 1350 ps.
  - neut: not reached at 200 ps, its only check point so far; t* ≥ 250 ps. `prod2` set to
    2050 ps before it started (job 11795107).
  - reag: not reached at any check point up to 1000 ps (ΔE −0.47 eV against 2 SE 0.33 eV at
    1000 ps); t* ≥ 1050 ps. `prod2` set to 2050 ps before it started (job 11795738).
- Cost: ≈ 4.8k UA per ns per start (table above); on 2026-12-22 the series needs ≥ 94k UA more
  (`mlmd_status.py`). Budget approved on 2026-12-23 (above).

## Reading rule (revised 2026-12-22 before any production census was read; first shape 2026-12-16)
- Census quantity: per frame, the fraction of Al in each species class
  (`extract_species.py` classes).
  - Primary: x(AlCl4⁻), the fraction of Al that are AlCl4⁻. One Al is 1/126 ≈ 0.008.
  - The full class distribution is reported.
- Convergence at a check point (owner: "opção 2", 2026-12-22): over the trailing W = 250 ps of
  each start's production, |x̄_i − x̄_j| ≤ 2/126 (two Al) for every pair of starts.
  - The error of each mean is the SE of 5 blocks of 50 ps: reported, not used by the test.
- Check points: every 250 ps of production (250, 500, ..., 2000 ps), each start on its own
  production clock; a check point is read once all three starts have reached it.
- Outcomes:
  - "Yes": the criterion holds at two consecutive check points. The speciation reported is the
    mean over W of the three starts, at the later point, with its block error.
  - "Inconclusive": the end of production (2 ns) is reached without that.
  - There is no "no": starts that disagree have not shown non-equilibrium. As in the pilot.
- Why the τ-based error was dropped (history). The first shape (2026-12-16) used blocks of at
  least 2 τ, τ the largest integrated autocorrelation time of x(AlCl4⁻) in phase 1 (estimator
  fixed 2026-12-18, `src/autocorr.py`), W = max(5 blocks, 250 ps), and phase 2 of 800 ps
  (fixed 2026-12-21). Phase 1 gave no usable τ: ion 1.86 ps from blips, neut constant, reag
  141.2 ps over 0–1000 ps with N/τ 7.1 (< 50), the time of a drift. With τ = 141 ps, blocks of
  290 ps and W = 1450 ps exceed the 800 ps of phase 2, so ID-1 was "inconclusive" by
  construction. Agent's justification for 2 Al: the resolution already used for the 400 K pilot
  census, and the data, not the rule's construction, then decide.
- ID-1 entered `docs/claims.md` as pending on 2026-12-22 with this rule.
- ID-1 was reserved for the 400 K pilot. That pilot stays exploration only (ADR-0020) and its
  phase 2 never ran, so ID-1 goes to r = 1.0 at 333 K (owner's ok of 2026-12-16, as read
  above).
- Reported, not judged:
  - t* and the E_pot checks of each run; the full class distribution;
  - T, E_pot, the N-H spread (`bond_width.py`, intact pairs) and PT per frame (`urea_scan.py`);
  - stops by the guards;
  - RDFs against the AIMD references (`docs/rdf-references.md`).

## Limits (known before the result)
- One trajectory per start. The density is extrapolated for r = 1.0 (ADR-0019). There is no
  stress, so NVT only.
- The per-degree-of-freedom thermostat (friction 1/τ = 10 ps⁻¹) slows the kinetics by an
  unmeasured amount (ADR-0018). It does not change the equilibrium.
- With the D mass for H (ADR-0022), motions of H alone are slower by up to √2 and PT rates do
  not compare with the AIMD; the classical equilibrium is the same.
- dt 1 fs is the owner's decision: the dt check read "inconclusive" for 1 fs with either mass
  (448 atoms, 20 ps, one trajectory per variant). It did not test the 1512-atom box.
- The model has no committee, so uncertainty shows only as instability or in comparisons with
  the AIMD (ADR-0021). Whether PBE-D3(BJ) is right about the PT is ID-2.
- `/scratch` purges files unmodified for 60 days. Backup (owner, 2026-12-23):
  `$HOME/backup/alcl3-urea-mlmd-store/`, rsync of the whole store, sha256 checked per file;
  repeated at the end of each stage.
- r = 1.3 and 1.5 wait for their boxes (neumann; `docs/handoffs/2026-12-23-request-neumann-boxes-r13-r15.md`).
  Owner, 2026-12-23: ionA as the ionic start at both r; NVT at the density of the AIMD seed box
  of each r (as ADR-0019 for r = 1.0). The source of the r = 1.3 density stays a TODO for the
  paper (`docs/model.md`), not a blocker.
- The equilibration criterion reads E_pot only. A run can be flat in E_pot and frozen in its
  speciation (ion and neut at r = 1.0 in phase 1); that is what the opposite-start test reads.

## How to run
- After the gates: write the three configs, check them with `load_config`, commit, prepare
  the run dirs and get the owner's ok to submit phase 1.
- During equilibration: `python3 scripts/mlmd_status.py` (all runs) or
  `python3 scripts/eq_point.py runs/<run>/prod.thermo.csv [...]` (stage order); append stages as
  in Equilibration and production, with the owner's ok before each submission.
- After production: census of the production frames (`src/census.py`), then the rule.

## Results
- Phase 1 submitted 2026-12-16 at commit `557833e` (owner: "ok, pode submeter os 3 jobs da fase 1"):
  reag 11789650, ion 11789651, neut 11789652. All three started at 15:13:46 (model sha256 checked,
  `masses_amu` applied). No output read yet.
- Phase 1 ended 2026-12-17 (00:47–01:03): the three jobs COMPLETED 0:0, one segment each, every
  stage done, no guard stop; 4001 prod frames per start. Prod speed 5.90 (reag), 6.07 (ion),
  6.01 (neut) steps/s: 9.2–9.4 h per 200 ps (estimate ≈ 9.5 h). Cost 1041.1850, 1013.7133,
  1023.9600 UA (scheduler accounting).
- Read 2026-12-17 (exploration, not judged; owner: "comece a leitura"), registered as
  `results/prod-r10-t333-phase1-2026-12-17` (36 files): `phase1_thermo.py` (stdlib; one block
  and two slopes checked with awk) and `run_scan.sh` (`bond_width.py` d5c91687…, `urea_scan.py`
  345611aa…, both enforced; 10 blocks of 20 ps) at `cd55fa4`, clean tree.
  - T 333.16 / 332.72 / 333.24 K (reag / ion / neut), std 7.0 K. Conserved-energy drift
    +0.0086 / +0.0080 / +0.0049 meV/atom/ps.
  - ion and neut: no PT frame; all 126 ureas O-bound to Al and normal in every block (at most
    2 free ureas in a frame); intact N-H std 0.0272–0.0276 Å, flat. E_pot, 100–200 ps: neut −
    ion −0.03 ± 0.16 eV per box.
  - reag: E_pot 47.03 ± 0.95 (vs ion) and 47.06 ± 0.95 (vs neut) eV per box higher, still
    falling at −0.065 eV/ps over 100–200 ps (its SE understates the error). PT in all 4001
    frames (3 ureate/uronium pairs at prod frame 0, from min/eq). Means per 20 ps block,
    first → last: free ureas 69.6 → 49.1, Al–O 43.0 → 58.8, pairs 4.9 → 7.7, tautomers 0 → 2.0
    (first at 10.4 ps; at least one in 333 of 400 frames of the 40–60 ps block and in 394–400
    of each later block; two in 384 of the 401 frames of the last block). Intact N-H std
    0.0303 → 0.0294 Å.
  - Census read 2026-12-18 (owner: "commita e roda o censo"), registered as
    `results/prod-r10-t333-census-phase1-2026-12-18` (20 files; `run_census.sh` at `ad4c900`,
    `run_tau.sh` at `60595fb`, clean tree). x(AlCl4⁻) per 20 ps block, first → last: ion 0.499
    → 0.500, neut 0.000 in all blocks, reag 0.027 → 0.065. τ (estimator above): ion 1.86 ps
    (N/τ 108; the blips of 62 frames), neut none (constant), reag 28.1 ps (N/τ 7.1,
    unreliable). So phase 1 gives no τ for the rule; the phase-2 numbers are not fixed
    (journal 2026-12-18).
- reag's phase 1b ended 2026-12-21 20:40 (11792778, COMPLETED 0:0, `prod1b.done`). Its census
  was read 2026-12-22 (exploration; owner: "ok, roda o censo e submete o prod2 do reag"):
  `runs/prod-r10-T333-census/run_census_1b.sh` at `da27e3f`, clean tree, 16000 frames,
  registered at the end of the session. x(AlCl4⁻) per 20 ps block over 0–1000 ps: 0.027 first,
  ≈ 0.095 over 300–580 ps, 0.108–0.118 over 600–920 ps, 0.125–0.127 over 920–980 ps, 0.119
  last. τ 141.2 ps, N/τ 7.1 (unreliable). reag's `prod2` submitted the same day (11795738,
  `da27e3f`).
