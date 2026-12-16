# Time-step check: does warm300 keep its behaviour at dt = 1 fs, with real or heavy H? (r15_reag, 333 K)

A test (exempt from the claim rule, CLAUDE.md), as `thermostat-check-r10neut-T400.md` was, with
its reading fixed here before the runs. Written by the agent on 2026-12-16 at the owner's request
("Escreve doc do teste de dt"; "inclua a opção/teste a 1 fs com H pesado").
Status: design and reading rule approved by the owner on 2026-12-16, before any run. The agent
asked: "Você aprova a regra de leitura como está (corte de 3 %, sem claim), a aplicação dos dois
diffs com commit, e a recriação dos 21 run dirs do ID-3?" The owner answered "ok".

## Question
The owner wants the MLMD at dt ≥ 1 fs (2026-12-16). So far every MLMD ran at dt ≤ 0.5 fs: 34
run dirs, Davi's warm300 validation included (`docs/model.md`). ADR-0018 and ADR-0019 fix the
production at 0.5 fs. With warm300 at 333 K and dt = 1 fs, does the MLMD stay stable, conserve
energy and keep the N-H bond width of the 0.5 fs run? Asked twice: (a) with the real H mass;
(b) with H at the deuterium mass.

## Background (before the runs)
- N-H stretch: the model's curvature along the bond is 40.5–41.9 eV/Å² (run2r10m0,
  `thermostat-check-r10neut-T400.md`). With the N-H reduced mass that gives ω ≈ 0.65 fs⁻¹
  (≈ 3450 cm⁻¹, period ≈ 9.7 fs). With the D mass, ω ≈ 0.47 fs⁻¹.
  - ω·dt is 0.32 for H at 0.5 fs, 0.65 for H at 1 fs and 0.47 for D at 1 fs.
  - Velocity Verlet becomes unstable at ω·dt ≥ 2.
- Harmonic expectation (written before the runs; not part of the rule): the driver's
  `massive_ou` applies an exact OU update before each velocity Verlet step. For a harmonic
  coordinate it samples the variance kT/k × 1/(1 − (ω·dt)²/4).
  - Std relative to the 0.5 fs run: +4.3 % for H at 1 fs and +1.6 % for D at 1 fs.
  - The real N-H is anharmonic, so the measured ratio may differ.
- Heavy H:
  - In classical MD the equilibrium distribution of positions does not depend on the masses.
    The equilibrium speciation is therefore the same with the D mass.
  - The kinetics is slower: vibrations, PT rates and the time to equilibrate, by up to √2 for
    motions of H alone. Event rates of a D-mass run are not comparable with the AIMD. ID-3 stays
    at 0.5 fs with the real mass (owner, 2026-12-16).
  - The nuclei are classical either way. The D mass is a numerical device, not a model of a
    deuterated liquid.
- Conserved-energy drift at 0.5 fs, for scale (432 atoms): 0.004–0.009 meV/atom/ps.
  - run2r10m0 at 400 K (thermostat check): −0.0032, −0.0018 and +0.0038 eV/ps.
  - warm300 driver check: −0.0118 eV over 5 ps.
- From a fresh start, the NVE run of the thermostat check heated from 400 to 468 K as its
  structure relaxed. Here NVE gives only the conserved-energy drift, which is valid whatever the
  temperature does.
- Speed of warm300 in float64 on the r15 boxes (448 atoms, first ID-3 batch): 19.95–20.31
  steps/s. The driver check took about 3 min from the job start to the first step.

## Design
- Start: `data/w300pt-starts/r15_reag.init.xyz` (448 atoms; sha256 in the store's `SHA256SUMS`;
  equal to the T333 AIMD start). L = 20.550878 Å, `pbc=True`, wrapped.
  - Chosen as the seed with the most PT in the AIMD: 6 events, 152 PT frames and 23 flickers
    (`warm300-pt-333K.md`). The H moves most there, so a time step that is too long shows up there
    first.
- Model: warm300 (ADR-0021, sha256 `91d2214d…ce58`), float64. RNG seed 1, `min_distance_A` 0.6.
- Equilibration, the same in every run and done with the run's masses: `massive_ou`, 333 K,
  τ 10 fs, dt 0.5 fs, 1 ps (2000 steps), as in ID-3.
- Production: 20 ps, with one variant per run:

  | Run | Production | dt (fs) | H mass (amu) | prod steps |
  |---|---|---|---|---|
  | `dtcheck-r15-T333-reag-ou05` | `massive_ou`, τ 100 fs (ADR-0018) | 0.5 | 1.008 (ASE) | 40 000 |
  | `dtcheck-r15-T333-reag-ou10` | `massive_ou`, τ 100 fs | 1.0 | 1.008 (ASE) | 20 000 |
  | `dtcheck-r15-T333-reag-ou10d` | `massive_ou`, τ 100 fs | 1.0 | 2.014101778 | 20 000 |
  | `dtcheck-r15-T333-reag-nve05` | NVE | 0.5 | 1.008 (ASE) | 40 000 |
  | `dtcheck-r15-T333-reag-nve10` | NVE | 1.0 | 1.008 (ASE) | 20 000 |
  | `dtcheck-r15-T333-reag-nve10d` | NVE | 1.0 | 2.014101778 | 20 000 |

- Output and guards:
  - Thermo and frames every 5 fs in every run: every 10 steps at 0.5 fs, every 5 at 1 fs.
    `check_every` is 10 and 5, so the guards (non-finite energy or forces, a pair closer than
    0.6 Å) also run every 5 fs. That gives 4001 prod frames per run.
  - The seed is the same in all runs, so the four real-mass runs share one equilibration
    trajectory (up to GPU nondeterminism). The two D-mass runs share another.
- H mass: a new optional `masses_amu` in `run.json` (`{"H": 2.014101778}`).
  - The driver applies it to every structure it loads: the start, each stage end and the
    checkpoint.
  - In these runs the thermo density column is that of the D-mass system. The box is unchanged.
- Analysis tools, fixed before the runs:
  - `src/bond_width.py` with intact-pair statistics. This is new: a pair counts in a frame only
    if it is shorter than the cut, and the pair-frames beyond the cut are counted apart.
  - `src/urea_scan.py` (`345611aa…7835`) and `src/pt_events.py events` (`8bebac15…4b65`), as in
    ID-3.
- Cost estimate: 172 000 steps at about 20 steps/s, plus 6 × 3 min, is about 2.7 GPU-h, or about
  285 UA (106 UA/h, ADR-0017). The ledger gives the real cost.

## Reading rule (fixed 2026-12-16, owner's ok, before the runs)
- Metrics:
  - M1, stability: the run ends with every stage done (no `STOPPED`).
  - M2, conservation: the least-squares slope of `conserved_eV` against `time_ps` over the 20 ps
    NVE prod, per atom. It passes if |slope| ≤ 0.026 meV/atom/ps, which is 0.0116 eV/ps for the
    box.
    - If all of it went into heat, that slope would warm the box by 1 K per 10 ps (3 k_B per atom,
      harmonic).
    - The 0.5 fs references above are 0.004–0.009 meV/atom/ps.
  - M3, N-H width: run `bond_width.py <run>/prod.xyz --box 20.550878 --pair N H --cut 1.2
    --blocks 20` (1 ps blocks) and take `intact_std_A` per block.
    - w is the mean of the 20 block values, with SE = their std / √20.
    - R = w(ou<k>) / w(ou05), with SE_R by error propagation.
- Reference check: ou05 and nve05 must pass M1, and nve05 must pass M2. Otherwise the whole test
  is inconclusive.
- For each candidate k, either 10 (H mass) or 10d (D mass):
  - pass: ou<k> and nve<k> pass M1, nve<k> passes M2, and |R − 1| + 2·SE_R ≤ 0.03;
  - fail: either run fails M1, or nve<k> fails M2, or |R − 1| − 2·SE_R > 0.03;
  - inconclusive: any other case.
- Why 3 %: the N-H first-peak heights of one run differ by up to about 6 % between protocols
  (MLMD 104.8 and 118.7 against AIMD 111.2; thermostat check, Background). A dt bias of 3 % or
  less stays at most half of the differences we already accept.
- Consequence: each outcome is a proposal to the owner, and an ADR comes before any production.
  - 10 passes: production at dt 1 fs with the real masses, in an ADR that supersedes the dt of
    ADR-0018/0019.
  - Otherwise, if 10d passes: production at dt 1 fs with the D mass for H (same ADR route).
  - Neither passes: production stays at 0.5 fs, and the next options are the owner's.
- Reported, not judged:
  - mean T, the temperature rise in NVE, σ(etot) in NVE and the conserved drift of the ou runs;
  - E_pot, the mean N-H length and the pair-frames beyond the cut, per 1 ps block;
  - PT on the ou prods (events, PT frames, flickers, first event);
  - steps/s.

## Limits (known before the result)
- The test uses one start, one seed per variant, 448 atoms, 20 ps and 333 K. The 1512-atom box
  over long times is the next test, at the dt chosen here.
- Only float64 is tested, and only up to 1 fs (no 1.5 or 2 fs).
- The reag start relaxes during the runs: E_pot falls and the chemistry moves. Only the fast,
  local metrics (M2, M3) are judged; E_pot and the PT counts are only reported.
- The harmonic expectation uses run2r10m0's N-H curvature, not warm300's.

## How to run
- Before the runs, each step with the owner's ok:
  1. `src/mlmd.py`: add `masses_amu`, with a test.
  2. `src/bond_width.py`: add intact-pair statistics, with a test.
  3. Run the tests with the MLMD venv, then commit.
  4. Write the six configs `configs/mlmd/dtcheck/<run>.json`, validate them with `load_config`,
     and commit.
- The 21 ID-3 run dirs were prepared at `6bf49a4`, and their jobs run the working-tree
  `src/mlmd.py`. After the driver commit, prepare them again so that their recorded commit is
  the driver they run. They have no `masses_amu`, so their dynamics is the same.
- Jobs: `scripts/prep_mlmd.py configs/mlmd/dtcheck/<run>.json --name <run> --partition
  sequana_gpu --time 01:00:00 --max-chain 2`, then `cd runs/<run> && sbatch job.sbatch`.
  - One job per run, about 38 min at 0.5 fs and 21 min at 1 fs (estimates).
  - That makes 6 jobs. Together with the 21 of ID-3 they exceed the limit of 24 submitted jobs,
    so the two sets go in two rounds.
- After the jobs:
  - `bond_width.py` (M3) on each ou prod;
  - the M2 slope with a stdlib script in `runs/dtcheck-r15-T333-analysis/`;
  - `urea_scan.py` and `pt_events.py events` on the ou prods.
  - Register everything as `results/dtcheck-r15-T333-<date>`.

## Results
- Jobs submitted 2026-12-16 at commit `833692b` (owner: "ok, pode submeter os 6 jobs do teste de
  dt"): ou05 11788904, nve05 11788905, ou10 11788906, nve10 11788907, ou10d 11788908, nve10d
  11788909. All six COMPLETED (exit 0:0), 283.4911 UA in all (ledger).
- Read 2026-12-16 with `runs/dtcheck-r15-T333-analysis/dtcheck_read.py` (stdlib; written after
  the runs, applies the rule above as written). Registered: `results/dtcheck-r15-t333-2026-12-16`
  (script sha256 in its `MANIFEST.tsv`).
- Reference check: pass. M1: 6 of 6 pass (every stage done, no `STOPPED`).
- M2 (slope of `conserved_eV`, 20 ps, meV/atom/ps; limit 0.026): nve05 −0.0010, nve10 −0.0035,
  nve10d −0.0031. All pass.
- M3 (`intact_std_A`, 20 blocks of 1 ps; 128 N-H pairs):

  | Run | w ± SE (Å) | R ± SE_R | \|R − 1\| + 2·SE_R | Outcome |
  |---|---|---|---|---|
  | ou05 | 0.02975 ± 0.00018 | — | — | reference |
  | ou10 | 0.03024 ± 0.00014 | 1.0166 ± 0.0078 | 0.0323 | 10: **inconclusive** |
  | ou10d | 0.03022 ± 0.00017 | 1.0157 ± 0.0085 | 0.0326 | 10d: **inconclusive** |

- Consequence under the rule: neither candidate passes, so the production stays at 0.5 fs and
  the next options are the owner's.
- Reported, not judged:
  - Mean T of the ou runs 332.5, 333.2 and 333.9 K. The NVE runs heat as the start relaxes:
    first to last ps 348 → 462 K (nve05), 347 → 466 K (nve10), 360 → 472 K (nve10d).
    σ(etot) in NVE: 0.006, 0.024 and 0.014 eV.
  - Conserved drift of the ou runs: ou05 0.0031, ou10 0.0240, ou10d 0.0099 meV/atom/ps.
  - E_pot, first to last ps (eV): ou05 −100020.77 → −100033.43; ou10 −100020.98 → −100034.01;
    ou10d −100020.80 → −100033.57.
  - Intact N-H mean 1.0277, 1.0271 and 1.0275 Å; pair-frames beyond the cut 4088, 4819 and 343
    (ou05, ou10, ou10d).
  - PT (`urea_scan.py` + `pt_events.py events`, 4001 frames, events ≥ 10 frames = 50 fs):

    | Run | PT frames | tautomer frames | events | flickers |
    |---|---|---|---|---|
    | ou05 | 234 | 0 | 3 | 12 |
    | ou10 | 1859 | 3450 | 7 | 5 |
    | ou10d | 181 | 0 | 2 | 16 |
    | nve05 | 4001 | 0 | 1 | 0 |
    | nve10 | 4001 | 0 | 1 | 0 |
    | nve10d | 32 | 0 | 0 | 12 |

    In ou10 a tautomer first appears at 1.7 ps and is in every frame from 4 ps to the end, and
    PT is in every frame of the last 6 ps. nve05 and nve10 share their start state; the D-mass runs start from another
    equilibration. One trajectory per variant cannot tell a dt effect from chance.
  - Speed 19.5–20.1 steps/s.
  - Harmonic expectation (Background, not part of the rule): +4.3 % (H) and +1.6 % (D);
    measured R − 1: +1.7 % and +1.6 %.
- Decision (owner, 2026-12-16): dt 1 fs with H at the D mass for the production, ADR-0022.
  - The agent first offered the options before reading the PT part; the owner chose "opcao 2.
    1fs H real.".
  - After the PT part, the agent recommended the D mass; the owner: "troca para 1 fs com massa
    D".
