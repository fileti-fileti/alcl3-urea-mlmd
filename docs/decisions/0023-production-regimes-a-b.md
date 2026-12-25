# 0023. Production samples equilibrium (regime A); dynamics (regime B) only if the results ask for it
- Status: Accepted
- Date: 2026-12-25 (first draft 2026-12-17). Decided by: owner (Eudes Fileti). Process: ADR-0013.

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

## Decision
- **Regime A**: every run of the series (r = 1.0, 1.3, 1.5 × reag, ion, neut) uses the ADR-0022
  protocol: equilibration to t*, then 2 ns of production (`prod-T333.md`, `prod-T333-r13-r15.md`).
  ID-1, ID-4 and ID-5 are read on these frames.
- **Regime B** is not planned and has no budget. It is reconsidered after those claims are read,
  if a result needs it, and only for the dynamic properties that converge most easily. Agent's
  order: vibrational band positions (tens of ps), then short-lived local events (H bonds); not
  diffusion, conductivity or ligand exchange, unless the liquid proves fast enough.
  Viscosity is out.
- If B is reopened, the owner approves properties, starts, length and cost first. Protocol to
  start from:
  - New run dirs `runs/dyn-r<NN>-T333-<start>` (masses are per run in the driver), each started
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
  - Vibrational spectra also need frames or velocities every ≤ 5 fs: a driver option with its
    test.
- A run of B that supports a claim gets its experiment doc and its reading rule before it
  runs (ADR-0013).

## Owner's explanation (verbatim) or approval, and agent's check
- Owner (2026-12-25): "Podemos deixar a dinamica condicionada aos resultados futuros. Se houver
  necessidade podemos re-avaliar a possibilidade de novos calculos para algumas propriedades
  dinamicas (aquelas de mais simples convergencia estatistica)." "Sim. viscosidade fora."
- Agent's justification (2026-12-25): in regime A at r = 1.0 every element but the Cl of ion has
  MSD β < 0.5 over 15–150 ps (`results/msd-r10-t333-2026-12-23`), so diffusion would need long
  runs at twice the cost of A. Waiting loses nothing: B starts from the last A frame with new
  velocities.
- Agent's check (2026-12-17): if the B start is a converged A state (the starts agree), then the
  cooling of stiff modes that ADR-0018 saw under a global thermostat during relaxation should not
  recur. B reports
  the intact N-H spread per block (`src/bond_width.py`): a trend goes to the owner. B also
  reports E_pot and the census of its first ps against the last A window. Changing the masses
  leaves the classical equilibrium unchanged, so any shift is a fault.

## Consequences
- If B runs: configs under `configs/mlmd/dyn/`, prepared with
  `scripts/prep_mlmd.py`. A small helper writes the last regime-A frame as the B start (`.xyz`
  with the box), checked against the A trajectory.
- Cost at the phase-1 speed and 106 UA/h (ADR-0017): ≈ 9.7–10.0k UA per ns per start in B, against
  ≈ 4.9–5.0k in A.
- Rows of the analysis plan that need B (diffusion, conductivity, residence times, PT rates,
  vibrational band positions) stay out of the paper unless B is reopened. Viscosity is out in
  both regimes (no trained stress, ADR-0019).
- `docs/glossary.md` (Regimes A / B) points to this ADR.
