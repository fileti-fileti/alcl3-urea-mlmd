# Analysis plan: what the paper needs from the MLMD, and which regime gives it

Status: draft by the agent, 2026-12-17 (owner: "faz 1, depois 2"). Not approved: the open
questions at the end are the owner's, and regime B waits for ADR-0023 (Proposed).

Origin: the owner's request of 2026-12-16 before phase 1 ("antes de submeter precisamos avaliar
cuidadosamente quais sao as analises que pretenderemos fazer para o artigo"); the agent's table
and the two-regime plan in the journal of that day (Decisions); phase 1 of the 333 K production
(`results/prod-r10-t333-phase1-2026-12-17`, exploration only).

## Scope
- The stated question (`CLAUDE.md`, Project) is the Al speciation from opposite starts. The
  rows below that need regime B widen it to dynamics. TODO(owner): do dynamic properties enter
  the paper (question 1 below)?
- Every row uses warm300 (ADR-0021), NVT at 1.5398 g/cm³ (ADR-0019), 333 K (ADR-0020), and the
  neumann census radii (`CLAUDE.md`, Same model, same census).

## The two regimes
- **A, sampling** (ADR-0022, `docs/experiments/prod-T333.md`): H at the D mass, dt 1 fs,
  `massive_ou` τ 100 fs, frames every 50 fs. It gives equilibrium (configurational)
  properties: in classical MD the distribution of positions does not depend on the masses, and
  any canonical thermostat samples the same ensemble. Dynamics only qualitatively: the D mass
  slows motions of H alone by up to √2, and the per-degree-of-freedom friction (1/τ = 10 ps⁻¹)
  slows diffusive motion by an unmeasured amount (ADR-0018).
- **B, dynamics** (ADR-0023, proposed): the same three starts continued from the last
  regime-A frame with real masses, dt 0.5 fs and a weak global thermostat. Only if the paper
  needs dynamics.

## Property → needs → regime

| # | Property | What it needs | A | B | Status |
|---|---|---|---|---|---|
| 1 | Al speciation (census classes; primary x(AlCl4⁻)) | positions, 50 fs is enough; `extract_species.py` | yes (ID-1) | — | blocked: `extract_species.py` from neumann |
| 2 | Urea binding (free, Al–O, Al–N, Al–NO) and PT populations (ureate, uronium, tautomer) | positions; `src/urea_scan.py` | yes (populations) | — | phase 1 done (exploration). PT energetics rest on PBE-D3(BJ): ID-2 |
| 3 | RDFs and coordination numbers; model check against the AIMD | positions; `src/rdf_aimd_v1/rdf.py`, `src/rdf_compare.py`; AIMD references | yes | — | AIMD RDFs not on SDumont yet (`docs/rdf-references.md`) |
| 4 | S(q), X-ray or neutron weighted | partial g(r) or direct sum; q_min = 2π/L ≈ 0.21 Å⁻¹ | yes | — | TODO(owner): is there a measured S(q) to compare with? |
| 5 | Potential energy of the starts | thermo | reported only (not a free energy) | — | phase 1 done |
| 6 | Self-diffusion per species (MSD) | continuous positions every ≤ 100 fs; real masses; weak or no thermostat; runs long enough to reach the diffusive regime; the finite-size correction needs the viscosity (row 11) | qualitative | yes | TODO(owner) |
| 7 | Ionic conductivity | Nernst–Einstein from row 6 with species charges from the census (approximate), or Einstein–Helfand with per-frame charges | no | yes | TODO(owner) |
| 8 | Residence times, ligand exchange (Al–Cl, Al–O(urea)), PT rates | positions every ≤ 50 fs; real masses; PT rates also need ID-2 | qualitative | yes | TODO(owner) |
| 9 | Vibrational DOS, band positions to compare with Raman/IR | velocities (or positions) every ≤ 5 fs in short windows; real masses; weak or no thermostat. Intensities need DFT dipoles/polarisabilities on snapshots | no (D mass shifts H modes; the friction broadens every band) | yes, positions of bands only | TODO(owner). The driver writes no velocities: a code change with a test |
| 10 | ²⁷Al NMR shifts | DFT on snapshots; regime-A frames are enough | snapshots | — | DFT is outside this repo's scope: TODO(owner) who and where |
| 11 | Viscosity | stress tensor (Green–Kubo); warm300 has no trained stress (ADR-0019) | no | no | out unless a model with stress exists |
| 12 | Density | stress or NPT | no | no | fixed and extrapolated (ADR-0019) |

## Output each regime writes
- A: thermo every 10 fs; frames (positions, plain xyz) every 50 fs, ≈ 1.1 GB per ns per start
  (`prod-T333.md`). Enough for rows 1–5 and 10.
- B: the same frames every 50 fs (rows 6–8). Rows 9 only: short windows with frames or
  velocities every ≤ 5 fs, which needs a driver option (velocities in the xyz) and its test,
  diff first.
- MSD needs continuous coordinates: the driver wraps a structure when it loads it, not during
  a stage. Check before row 6: no jump larger than L/2 between consecutive frames of a stage,
  and unwrap across stage and segment boundaries.

## What phase 1 already says (exploration, not judged)
- ion and neut: all 126 ureas bound to Al through O and normal in every frame, no PT; E_pot
  equal in the second half (neut − ion −0.03 ± 0.16 eV per box).
- reag: E_pot 47.03 ± 0.95 (ion) and 47.06 ± 0.95 (neut) eV per box above them, second half,
  and still falling (−0.065 eV/ps over 100–200 ps), so its SE understates the error. Mean free ureas per 20 ps block 69.6 → 49.1, PT pairs 4.9 → 7.7, tautomers 0 → 2.
  The 400 K pilot reag (run2r10m0, 0.5 fs, real H) went from 80 to 36 free ureas in 200 ps.
- So the length of regime A is set by reag. It is unknown until τ comes from the census, and
  may be of the order of ns.
- Measured speed: 5.90–6.07 steps/s (1512 atoms, float64, one V100). At 106 UA/h: ≈ 4.9–5.0k
  UA per ns per start at 1 fs (A); ≈ 9.7–10.0k UA per ns per start at 0.5 fs (B).

## Open questions (owner)
1. Do dynamic properties enter the paper? Which of rows 6–9?
2. Experiments at 333 K to compare with: Raman, ²⁷Al NMR, conductivity, viscosity, S(q)? Is
   r = 1.0 liquid at room temperature?
3. UA budget: it sets the maximum length of ID-1 (regime A) and the length of B.
4. If ID-1 reads "inconclusive" (reag does not join ion and neut within the maximum length),
   does B still run, and from which starts?
5. Rows 9 (intensities) and 10: DFT on snapshots is outside this repo. Who runs it, and where?
6. Row 11: drop viscosity, or ask Davi about a model with stress?
