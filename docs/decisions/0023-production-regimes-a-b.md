# 0023. Production in two regimes: A (sampling) until ID-1 is read, B (dynamics) after
- Status: Proposed
- Date: 2026-12-17. Decided by: pending (owner). Proposed by the agent. Process: ADR-0013.

## Context
- The production protocol (ADR-0022: H at the D mass, dt 1 fs, `massive_ou` τ 100 fs) samples
  the equilibrium the census needs, but gives dynamics only qualitatively (ADR-0018,
  ADR-0022 Consequences). The owner asked on 2026-12-16 to plan the paper's analyses first,
  and proposed running the dynamics protocol from the start.
- Agent's evidence against dynamics from the start (journal 2026-12-16): the 400 K pilot reag
  was still relaxing at 200 ps; a transient is no use for dynamics; a global thermostat cooled
  the N-H while a structure relaxed (ADR-0018). The owner then approved phase 1 as configured.
- Phase 1 at 333 K (`results/prod-r10-t333-phase1-2026-12-17`, exploration): ion and neut
  agree in E_pot and urea binding; reag sits ≈ 47 eV per box above them (second half) and is
  still falling at 200 ps. Speed 5.90–6.07 steps/s.
- `src/mlmd.py` applies `masses_amu` to every structure of a run, has `massive_ou`, `nvt`
  (Bussi CSVR, global) and `nve` stages, and draws Maxwell–Boltzmann velocities when the
  incoming structure has none. Frames are positions only.
- The analysis plan (`docs/analysis-plan.md`) maps each property to the regime that can give
  it.

## Decision (proposed)
- **Regime A**: each start (reag, ion, neut) runs one trajectory with the ADR-0022 protocol,
  phase 1 then phase 2 (`prod-T333.md`), until ID-1 is read ("yes", or "inconclusive" at the
  maximum length). ID-1 is read on regime-A phase-2 frames only.
- **Regime B**, only if the owner puts dynamic properties in the paper
  (`analysis-plan.md`, question 1):
  - New run dirs `runs/dyn-r10-T333-<start>` (masses are per run in the driver), each started
    from the last regime-A frame of its start: positions only, fresh Maxwell–Boltzmann
    velocities at 333 K with the real masses (no `masses_amu`).
  - Stages: `massive_ou` 333 K, τ 100 fs, dt 0.5 fs, 5 ps (brings H to 333 K at its real mass;
    the per-degree-of-freedom thermostat keeps the stiff modes at T, ADR-0018) → `nvt` (Bussi
    CSVR, global) 333 K, τ 1 ps, dt 0.5 fs, length from the budget. Thermo every 10 fs, frames
    every 50 fs.
  - dt 0.5 fs with real masses is the protocol of ADR-0018/0019 and the reference of the dt
    check (ou05). A weak global thermostat instead of NVE: it holds T over ns without
    changing the dynamics much when τ is long against the correlation times (Bussi, Donadio,
    Parrinello, J. Chem. Phys. 126, 014101, 2007).
  - Frames or velocities every ≤ 5 fs (vibrational spectra) are not part of this decision.
    They need a driver option with its test, and the owner's choice of row 9 of the analysis
    plan.
  - Which starts continue in B, and for how long: the owner's, from the budget and the
    properties chosen. Three starts give a spread for the error; one costs a third.
- A run of B that supports a claim gets its experiment doc and its reading rule before it
  runs (ADR-0013).

## Owner's explanation (verbatim) or approval, and agent's check
- Pending.
- Agent's check (2026-12-17): the B start is a converged A state, so the cooling of stiff modes
  that ADR-0018 saw under a global thermostat during relaxation should not recur. B reports
  the intact N-H spread per block (`src/bond_width.py`): a trend goes to the owner. B also
  reports E_pot and the census of its first ps against the last A window. Changing the masses
  leaves the classical equilibrium unchanged, so any shift is a fault.

## Consequences
- No driver change for B as decided here: configs under `configs/mlmd/dyn/`, prepared with
  `scripts/prep_mlmd.py`. A small helper writes the last regime-A frame as the B start (`.xyz`
  with the box), checked against the A trajectory.
- Cost at the phase-1 speed and 106 UA/h (ADR-0017): ≈ 9.7–10.0k UA per ns per start in B, against
  ≈ 4.9–5.0k in A. The budget (TODO(owner)) sets both lengths.
- Rows of the analysis plan that need B (diffusion, conductivity, residence times, PT rates,
  vibrational band positions) stay out of the paper if B does not run. Viscosity is out in
  both regimes (no trained stress, ADR-0019).
- `docs/glossary.md` (Regimes A / B) points to this ADR once it is accepted.
