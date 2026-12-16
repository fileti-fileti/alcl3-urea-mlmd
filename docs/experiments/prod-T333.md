# Production at 333 K: Al speciation from opposite starts (1512 atoms, warm300)

Status: written by the agent on 2026-12-16 at the owner's request ("ok, começa o doc da
produção").
- The owner approved the design and the shape of the reading rule the same day, before any run:
  "ok, aprovo o desenho e a regra do doc da produção".
- The agent's question also listed the reuse of ID-1 and the agent reads the answer as covering
  it; the owner can correct this.
- Phase 1 runs only after the gates below are open and the owner gives an ok for its cost. The
  phase-2 numbers (τ, block length, W, maximum length) are fixed after phase 1.

Origin: the project question (`CLAUDE.md`); ADR-0020 (333 K; "a 333 K equilibration protocol is
fixed in an experiment doc before production"); ADR-0021 (warm300; production after ID-3); the
400 K pilot (`pilot-r10-T400.md`), whose two-phase design this doc keeps.

## Question
At 333 K, with warm300 in 1512-atom boxes, do the molecular (`reagentes`), ionic (`ionico`)
and neutral (`neutro`) starts reach the same Al speciation? If they do, what is it? Asked first
for r = 1.0 (claim ID-1), then for r = 1.3 and 1.5 once their boxes exist (one claim each).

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
  | prod | `massive_ou`, 333 K | 1 fs (ADR-0022) | phase 1: 200 ps; phase 2: extensions | τ 100 fs | thermo / 10 fs, frames / 50 fs |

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
  - TODO(owner): the script from neumann (sha256), and whether it classifies ureate and
    uronium.
  - It goes into `src/` with a test that reproduces a neumann census on one AIMD frame. That
    is needed before phase 1 is read, not before it runs.
- Phases (as the pilot, ADR-0013):
  - Phase 1, 0–200 ps of prod, exploration only and never judged. It gives the
    autocorrelation time of the census quantity, the trend of each start and the real speed.
  - Phase 2: the same runs extended (a `prod2` stage, as in the pilot doc). It is judged only
    on its own frames.
  - Phase 1 is not an extra test: it is the start of the production runs.
- Jobs: `scripts/prep_mlmd.py configs/mlmd/prod/prod-r10-T333-<start>.json --name
  prod-r10-T333-<start>` on `sequana_gpu`, 1 V100, 24 h self-resubmitting segments.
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
  - TODO(owner): the SDumont allocation and the budget for this production. The maximum length
    (below) follows from it.

## Reading rule (shape fixed 2026-12-16, owner's ok; numbers fixed after phase 1, before phase 2)
- Census quantity: per frame, the fraction of Al in each species class
  (`extract_species.py` classes).
  - Primary: x(AlCl4⁻), the fraction of Al that are AlCl4⁻. One Al is 1/126 ≈ 0.008.
  - The full class distribution is reported.
- Error: block averages with blocks of at least 2 τ, where τ is the largest integrated
  autocorrelation time of x(AlCl4⁻) over the three starts in phase 1. The block length is
  rounded up to a multiple of 10 ps.
- Convergence at a check point: over the trailing window W, the following must hold.
  - For every pair of starts, |x̄_i − x̄_j| < 2·√(SE_i² + SE_j²).
  - Each SE ≤ 0.02, so that a noisy run cannot pass by its large error.
  - W holds at least 5 blocks.
- Check points: at fixed prod lengths, every 250 ps of phase 2. This avoids reading after each
  segment.
- Outcomes:
  - "Yes": the criterion holds at two consecutive check points. The speciation reported is the
    mean over W of the three starts, at the later point, with its block error.
  - "Inconclusive": the maximum length is reached without that.
  - There is no "no": starts that disagree have not shown non-equilibrium. As in the pilot.
- Fixed after phase 1 and before phase 2, from phase-1 numbers only and with the owner's ok:
  - τ, and from it the block length;
  - W, proposed as max(5 blocks, 250 ps);
  - the maximum length per start (from the budget).

  Then the pending claim ID-1 enters `docs/claims.md`.
- ID-1 was reserved for the 400 K pilot. That pilot stays exploration only (ADR-0020) and its
  phase 2 never ran, so ID-1 goes to r = 1.0 at 333 K (owner's ok of 2026-12-16, as read
  above).
- Reported, not judged:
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
- `/scratch` purges files unmodified for 60 days. TODO(owner): the backup location for the
  trajectories and census outputs outside `/scratch`.
- r = 1.3 and 1.5 wait for their boxes (neumann) and, for r = 1.3, the source of the density
  (`docs/model.md`).

## How to run
- After the gates: write the three configs, check them with `load_config`, commit, prepare
  the run dirs and get the owner's ok to submit phase 1.
- After phase 1: run the census (once `extract_species.py` is in `src/`), compute τ, fix the
  phase-2 numbers above with the owner, add the pending ID-1, then extend.

## Results
- Phase 1 submitted 2026-12-16 at commit `557833e` (owner: "ok, pode submeter os 3 jobs da fase 1"):
  reag 11789650, ion 11789651, neut 11789652. All three started at 15:13:46 (model sha256 checked,
  `masses_amu` applied). No output read yet.
