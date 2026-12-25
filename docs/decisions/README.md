# Decisions (ADRs)

Never edit an accepted ADR; write a new one that supersedes it and link both ways.
Status: Proposed → Accepted → "Superseded by NNNN".
Decisions need the owner's "ok" or "approved" plus the agent's justification; no
teach-back (ADR-0013, superseding that part of ADR-0001).

ADRs 0001–0014 are the lab-template's infrastructure decisions as used on SDumont, copied
on 2026-11-24 with mentions of other projects removed (owner, 2026-11-24). 0015 onward:
this project.

| ADR | Title | Status |
|---|---|---|
| [0001](0001-conventions.md) | Repo conventions and decision process | Accepted; decision process and rule 1 superseded by 0013 |
| [0002](0002-repositories.md) | Template repo plus one repo per project | Accepted |
| [0003](0003-sync-mac-hub.md) | Sync through the Mac hub with bare repos | Superseded by 0012 |
| [0004](0004-locations-and-storage.md) | Repo locations and large-storage symlinks | Accepted (neumann); bare repos and SDumont superseded by 0012 |
| [0005](0005-cost-and-ask-first.md) | Cost accounting and ask-first limits | Accepted (partial); SDumont cost unit superseded by 0017 |
| [0006](0006-language.md) | Language of docs and chat | Accepted |
| [0007](0007-python-environments.md) | Python environments recorded per machine | Accepted |
| [0008](0008-legacy-results.md) | Legacy work stays in place; registered as legacy-* | Accepted |
| [0009](0009-cost-ledger-per-machine.md) | One cost ledger file per machine | Accepted |
| [0010](0010-ledger-attribution-and-shared-extension-list.md) | Ledger attribution by WorkDir; shared blocked-extension list | Accepted |
| [0011](0011-workflow-and-tasks.md) | Session and task workflow; tasks live in the status block | Accepted |
| [0012](0012-github-origin-and-sdumont-locations.md) | GitHub as origin; SDumont locations | Accepted; SDumont clone location superseded by 0014 |
| [0013](0013-lighter-decision-process.md) | Lighter decision process: the owner's ok replaces the teach-back | Accepted |
| [0014](0014-sdumont-clone-in-scratch.md) | SDumont clone in /scratch | Accepted |
| [0015](0015-scope-sites-model-engine.md) | Scope, sites, fixed model and MLMD engine | Accepted; model superseded by 0021 |
| [0016](0016-npt-pressure-relaxation.md) | Short NPT to relax the start-box pressure with a stress-free model | Superseded by 0019 |
| [0017](0017-sdumont-cost-unit-ua.md) | SDumont cost unit: UA from sacct | Accepted |
| [0018](0018-per-dof-thermostat.md) | One thermostat per degree of freedom (massive_ou) for MLMD | Accepted; NPT stage superseded by 0019, production dt by 0022 |
| [0019](0019-nvt-at-training-density.md) | NVT at the training density for both starts; no NPT stage | Accepted; production dt superseded by 0022 |
| [0020](0020-target-temperature-333K.md) | Target temperature 333 K; training to cover it with priority | Accepted |
| [0021](0021-model-warm300.md) | Model warm300 replaces run2r10m0 | Accepted |
| [0022](0022-dt-1fs-deuterium-mass.md) | Production time step 1 fs, with the deuterium mass for H | Accepted |
| [0023](0023-production-regimes-a-b.md) | Production samples equilibrium (regime A); dynamics (regime B) only if the results ask for it | Accepted |

## Template

```
# NNNN. <title>
- Status: Proposed | Accepted | Superseded by [NNNN](...)
- Date: YYYY-MM-DD. Decided by: <who>

## Context
## Decision
## Owner's explanation (verbatim) or approval, and agent's check
## Consequences
```
