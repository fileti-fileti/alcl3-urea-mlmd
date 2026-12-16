# 0022. Production time step 1 fs, with the deuterium mass for H
- Status: Accepted. Supersedes the production time step (0.5 fs, real masses) of
  [0018](0018-per-dof-thermostat.md) and [0019](0019-nvt-at-training-density.md); the rest of
  both stays.
- Date: 2026-12-16. Decided by: owner (Eudes Fileti), proposed by the agent. Process: ADR-0013.
  The test behind it read "inconclusive": this is the owner's decision, not a pass.

## Context
- Owner (2026-12-16, chat): "as simulacoes MLMD devem ser feitas em 1ft de time step ou maior".
  ADR-0018 and ADR-0019 fix the production at `massive_ou`, τ 100 fs, dt 0.5 fs, real masses.
- dt check (`docs/experiments/dt-check-r15reag-T333.md`, reading rule fixed before the runs;
  jobs 11788904–11788909 at `833692b`; `results/dtcheck-r15-t333-2026-12-16`): warm300 in
  float64, r15_reag start (448 atoms), 333 K, 20 ps of production per run, one trajectory per
  variant.
  - Reference check: pass. M1 (stability): 6 of 6. M2 (NVE drift, limit 0.026 meV/atom/ps):
    nve05 −0.0010, nve10 −0.0035, nve10d −0.0031.
  - M3 (N-H width against ou05, cut 3 %): H at 1 fs R = 1.0166 ± 0.0078, |R − 1| + 2·SE =
    0.0323; D at 1 fs R = 1.0157 ± 0.0085, 0.0326. Both "inconclusive". Under the rule the
    production stays at 0.5 fs and the next options are the owner's.
  - Reported, not judged:
    - Conserved drift of the thermostatted runs: ou05 0.0031, ou10 0.0240, ou10d 0.0099
      meV/atom/ps.
    - PT (`urea_scan.py` + `pt_events.py events`, events ≥ 50 fs): ou05 234 PT frames, no
      tautomer, 3 events; ou10 1859 PT frames, 3450 tautomer frames, 7 events (a tautomer
      first at 1.7 ps and in every frame from 4 ps on; PT in every frame of the last 6 ps); ou10d 181 PT frames, no
      tautomer, 2 events. NVE: nve05 and nve10 PT in all 4001 frames, no tautomer; nve10d 32
      PT frames, no event. nve05 and nve10 share their start state; nve10d starts from the
      D-mass equilibration.
  - One trajectory per variant cannot tell whether the ou10 tautomer comes from the time step
    or from chance.

## Decision
- Production MLMD: every stage runs with H at the deuterium mass, `masses_amu`
  `{"H": 2.014101778}` in `run.json` (`src/mlmd.py` applies it to every structure it loads);
  the other masses are ASE's.
- Production stage: `massive_ou`, 333 K, τ 100 fs, **dt 1.0 fs**.
- The rest stays: FIRE minimisation; `massive_ou` equilibration at τ 10 fs, dt 0.25 fs, 2 ps
  (ADR-0019); NVT at the training density (ADR-0019); warm300 in float64 (ADR-0021).
- Scope: the productions of `docs/experiments/prod-T333.md` (r = 1.0 now; r = 1.3 and 1.5
  later). ID-3 stays at 0.5 fs with real masses (owner, 2026-12-16). Runs already done keep
  their protocol.

## Owner's decision (verbatim) and agent's justification
- The agent first offered three options (0.5 fs by the rule; 1 fs with real H as an owner's
  decision; a new test) before it had read the reported PT part. Owner: "opcao 2. 1fs H real.".
- The agent then read the PT part, reported it, and recommended the D mass ("Recomendação:
  1 fs com massa D"). Owner: "troca para 1 fs com massa D".
- Agent's justification:
  - Same number of steps as 1 fs with real H: phase 1 of the three starts ≈ 3.0k UA, against
    ≈ 5.9k UA at 0.5 fs (`prod-T333.md` estimate).
  - In the test, D at 1 fs had the same R as H at 1 fs, a smaller integration error (ω·dt of
    the N-H stretch 0.47 against 0.65; thermostatted drift 0.010 against 0.024 meV/atom/ps)
    and no tautomer, like 0.5 fs.
  - In classical MD the equilibrium distribution of positions does not depend on the masses.
    The production reads an equilibrium quantity (the census, `prod-T333.md`).
  - The D mass leaves the open question of the ou10 tautomer out of the production, at no
    extra cost.

## Consequences
- Motions of H alone are slower by up to √2. PT rates and times from the production do not
  compare with the AIMD or with ID-3, and steps limited by H motion may take longer to
  equilibrate.
- The thermo density column is that of the D-mass system; the box (L = 29.729979 Å) and the
  stated density (1.5398 g/cm³) are those of the real liquid.
- Not certified: 1 fs on the 1512-atom box over long times. Phase 1 reports the N-H spread,
  the guards' stops and PT per frame (`prod-T333.md`); any stop goes to the owner.
- `prod-T333.md` (dt, H mass, limits), the dt-check Results, the ADR index and the status lines
  of 0018 and 0019 change with this ADR (diff first).
