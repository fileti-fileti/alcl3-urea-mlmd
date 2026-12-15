# Handoff from Davi (SDumont), 2026-12-15 — model warm300 for 333 K

Received 2026-12-15: zip copied by the owner from the Mac to `data/inbox/`. The agent's notes are
above the line; the package's two text files are kept verbatim below it. Nothing here is a
decision.

## What arrived
- `data/inbox/alcl3_t333_warm300_model_2026-12-15.zip`, sha256
  `10aafd9b01d14354ad55fe84d0130a46cfd36adeae70fc13485a23536e707d13` (computed here 2026-12-15;
  line in `data/inbox/SHA256SUMS`). The card gives no hash for the zip.
  TODO(owner): sha256 on the Mac, and Davi's.
- Contents: `modelo/alcl3_urea_t333_warm300_m0.model`, `LEIA-ME.md`, `CONTEXT_FOR_AI.md`.
- Extracted read-only, paths flattened as for run2r10m0, to `data/models/t333_warm300_m0/`; each
  file byte-identical to the zip (`cmp`); checksums in `data/models/t333_warm300_m0/SHA256SUMS`.
- Model sha256 `91d2214d50a4bb31a338b9e943aba5648044d5ceccecea6e79293f71313cce58`, equal to the
  card (checked 2026-12-15).

## Status in this repo
- Not adopted: ADR-0015 still fixes run2r10m0. Adoption needs its own ADR (foreseen by
  ADR-0020); until then no run uses warm300.
- ADR-0020 item 2 choices (proposals of 2026-11-28) against the package:
  - Label ratio 333 : 400 : 450 (proposal 2 : 1 : 1): 1097 / 501 / 421 frames (431 + 666 at
    333 K; agent's sum from the card and the counts in ADR-0020).
  - Frames per 333 K AIMD (proposal ~20): 101 per `neut` run, 121 per `reag` run.
  - Loss weights (proposal: no weight per temperature): none per temperature; energy 1 /
    forces 100, energy 1000 from epoch 255.
  - Retrain from scratch (proposal) or fine-tune: warm start from run2r10m0, 300 epochs.
    TODO(owner): agreed with Davi? (to record the decision)
  - Acceptance limits per category at 333 K: none given.
  - Item 3 (active-learning walkers at 333 K from every start type; acceptance by category,
    reactive frames included): not done; AIMD frames only, test sets without a reactive category.
- Open:
  - TODO(owner): where did the 333 K MLMD of run2r10m0 that showed the transfer judged spurious
    run? This repo has no 333 K MLMD of its own (pilot at 400 K only). Davi's eight run2r10m0
    MLMD at 333 K (ion, ionA, ionB, mist seeds) have no frame with a transfer, nor do their AIMD
    (`results/urea-scan-2026-11-28`, exploration).
  - Section 8 below: the 333 K AIMD itself has ureas with 3 or 5 H in the `reag` runs and in
    `r10_fora`. Whether the transfer is an artefact of PBE-D3(BJ) is claim ID-2 (pending); the
    warm300 test compares the MLMD and AIMD counts per run over the same simulated time.
  - TODO(owner): who labelled the 787 frames; the neumann handoff of the 333 K AIMD (manifest,
    sha256, alcl3-urea commit), answering `docs/handoffs/2026-11-28-request-neumann-aimd-333K.md`.
  - The pilot's float32 (owner's ok 2026-11-24) rests on the run2r10m0 smoke-bench; warm300 needs
    its own float32 vs float64 check, or runs in float64.
  - Versions in the card (ASE 3.29.0, mace-torch 0.3.16, torch 2.11.0): all three equal
    `mace0316_env` (site-packages, checked 2026-12-15).

---

## LEIA-ME.md (verbatim)

# Modelo MACE para 333 K (warm300), 15/12/2026

Dados e modelo inéditos: não compartilhe fora do projeto.

- `modelo/alcl3_urea_t333_warm300_m0.model`: um modelo MACE
  (sha256 `91d2214d50a4bb31a338b9e943aba5648044d5ceccecea6e79293f71313cce58`).
- Treino: partiu do modelo anterior (run2, rodada 10, membro 0) e treinou 300 épocas com os
  1 353 frames dele mais os seus 666 frames a 333 K (single points CP2K com o seu input de
  referência, 1000 Ry).
- Teste (RMSE, energia meV/átomo / força meV/Å), novo × anterior:
  - seus 121 frames de `r10_fora` (fora do treino): 0,519 / 26,7 × 0,606 / 34,2
  - os 120 frames de teste de antes: 0,286 / 25,3 × 0,530 / 32,2
- O teste é seu: na sua MLMD a 333 K, a transferência de próton espúria ainda aparece?
- Uso: igual ao modelo anterior (ASE, `MACECalculator(..., default_dtype="float64")`, caixa e
  `pbc` definidas, NVT; sem tensões no treino, NPT não foi treinado).
- `CONTEXT_FOR_AI.md`: o contexto completo, em inglês, para um assistente de IA.

## CONTEXT_FOR_AI.md (verbatim)

# Context for an AI assistant: MACE model `warm300` for AlCl3:urea at 333 K

You are helping Eudes, the chemist who owns this data and ran the AIMD, use a machine-learned
interatomic potential. He may write in Portuguese: answer in his language. The data and the
model are **unpublished: do not share them outside the project.** Package date: 2026-12-15.

## 1. What this package is for
- An earlier model (called **run2, round 10, member 0**) ran MLMD of the AlCl3:urea electrolyte.
  At **333 K**, Eudes found proton transfer in those MLMD runs that he judged spurious: a urea
  molecule ending up with 3 or 5 H instead of 4.
- He then sent 787 frames from new AIMD at 333 K. They were labelled with DFT (CP2K single
  points) and the model was retrained on them: this is **warm300**.
- **The test is his**: run MLMD at 333 K with warm300 and judge whether the spurious proton
  transfer is gone. The modelling side reports his verdict; it does not judge it.

## 2. Files
- `modelo/alcl3_urea_t333_warm300_m0.model`: the MACE model (PyTorch file, ~6 MB),
  sha256 `91d2214d50a4bb31a338b9e943aba5648044d5ceccecea6e79293f71313cce58`.
- `LEIA-ME.md`: a short note for Eudes, in Portuguese.
- This file.

## 3. How to use the model (tested versions)
Python, ASE 3.29.0, mace-torch 0.3.16, torch 2.11.0 (the model was trained and checked with
these; other versions are untested).
```bash
pip install mace-torch==0.3.16    # pulls torch and ase
```
```python
from ase.io import read
from mace.calculators import MACECalculator

atoms = read("init.xyz")                       # symbols and positions in Angstrom
atoms.set_cell([L, L, L]); atoms.pbc = True    # cubic box, L in Angstrom (ABC of his prod.inp)
atoms.calc = MACECalculator(model_paths="modelo/alcl3_urea_t333_warm300_m0.model",
                            device="cuda", default_dtype="float64")   # or device="cpu" (slow)
e = atoms.get_potential_energy()   # eV
f = atoms.get_forces()             # eV/Angstrom
```
- Units: eV, Angstrom, eV/Angstrom. Elements: Al, C, Cl, H, N, O. Systems of 396–448 atoms.
- **Always set the cell and `pbc=True`.** His AIMD xyz files do not carry the box; without it
  the model treats the system as a cluster in vacuum and the results are meaningless.
- **NVT only.** No stress was trained (no stress labels), so pressure and NPT are not valid.
- Checked before sending: loading this exact file as above (on CPU) and scoring two of the
  held-out `r10_fora` frames gives the same errors as the GPU evaluation, to every digit printed.
- Speed: the earlier model, same architecture, ran 15–17 MD steps/s on one V100 GPU for
  400–450 atoms in float64.

How the earlier MLMD was run, to mirror his AIMD (his `equil.inp` and `prod.inp`): initial
Maxwell–Boltzmann velocities at the target temperature, zero total momentum; equilibration
2 000 steps of 0.5 fs with a massive CSVR thermostat (10 fs); production 10 000 steps of 0.5 fs
(5 ps) with a global CSVR (Bussi) thermostat (100 fs); one frame every 10 steps. Molecular
dynamics in ASE, the model giving the forces.

## 4. The system and the labels
- AlCl3:urea electrolyte (aluminium batteries). Compositions `r10`, `r13`, `r15` = AlCl3:urea
  molar ratio 1.0, 1.3, 1.5. Run names (`fora`, `ion`, `ionA`, `ionB`, `mist`, `neut`, `reag`)
  are Eudes's own labels for his starting configurations. Temperatures 333, 400, 450 K.
- His AIMD: CP2K, PBE with D3(BJ), DZVP-MOLOPT-SR-GTH, GTH-PBE pseudopotentials, 350 Ry, NVT,
  0.5 fs.
- **Training labels**: CP2K single points of energy and forces with his reference input at a
  higher cutoff (CUTOFF 1000 / REL_CUTOFF 60 Ry; CP2K 2024.3). The model reproduces these
  1000 Ry single points, not the 350 Ry AIMD energies: do not compare absolute energies with
  the AIMD's.

## 5. The model
- Architecture: MACE, started from the foundation model MACE-MP-0 small
  (`2023-12-10-mace-128-L0_energy_epoch-249.model`), cutoff r_max 6 Angstrom, float64.
- **Starting point**: the earlier model (run2, round 10, member 0), itself a fine-tune of
  MACE-MP-0 small, all weights trained. warm300 continues from it (a warm start).
- **Training set**: 2 019 labelled frames (1 813 for training, 206 for validation, drawn from
  them):
  - 1 353 frames of the earlier model: 273 AIMD frames from 27 of his 30 AIMD trajectories,
    plus 1 080 MLMD frames chosen by active learning over 10 rounds (333/400/450 K x r10/r13/r15);
  - 666 new frames at 333 K from his new AIMD: `r10_neut`, `r13_neut`, `r15_neut` (101 each)
    and `r10_reag`, `r13_reag`, `r15_reag` (121 each). Each run gave one frame every 50 fs plus
    up to 20 frames he picked at proton-transfer events, so the training data now contains
    real proton-transfer configurations from his AIMD.
- **Recipe**: 300 epochs; learning rate 2e-4; batch size 2; loss weights energy 1, forces 100;
  from epoch 255 (the last 15 %) a second stage with energy weight 1000 (forces 100); EMA of
  the weights (decay 0.99). One model, no committee.
- Cost: 16.8 GPU-hours on one V100.

## 6. Accuracy (held-out frames, never used in training)
RMSE against the 1000 Ry DFT labels; energy in meV/atom, forces in meV/Angstrom.

| Test frames | n | warm300 (E / F) | earlier model (E / F) |
|---|---|---|---|
| `r10_fora` at 333 K, held out by Eudes | 121 | 0.519 / 26.7 | 0.606 / 34.2 |
| the earlier model's test frames | 120 | 0.286 / 25.3 | 0.530 / 32.2 |
| of which `T333_r10_mist` | 40 | 0.290 / 20.9 | 0.373 / 26.9 |
| of which `T400_r13_ionB` | 40 | 0.228 / 27.3 | 0.297 / 34.4 |
| of which `T450_r15_neut` | 40 | 0.332 / 27.1 | 0.786 / 34.8 |

Training curve (validation force RMSE): 35.6 before training, 27.5 at epoch 254, 27.1 at the
end (epoch 299); it fell only 0.14 over the last 15 epochs, so training had nearly levelled off.

## 7. What these numbers do and do not say
- warm300 is more accurate than the earlier model at all three temperatures, not only at 333 K.
- The starting point, the training length (300 vs 135 epochs) and the data all changed at
  once: a better result means the new model works better, not that the 333 K frames alone
  fixed it.
- **Average errors cannot show whether proton transfer is right.** Averaged over ~400 atoms,
  the few transferring protons barely move the RMSE. Only the MLMD itself answers it: how many
  urea molecules have 3 or 5 H at 333 K, compared with his AIMD.
- The model has no temperature input: temperature enters only through the MD. Spurious
  proton transfer at 333 K would mean the model's energy barrier along that path is too low,
  or the products too stable.
- One model: there is no committee disagreement to flag uncertain configurations.

## 8. Comparing MLMD with his AIMD at 333 K
His AIMD at 333 K has proton transfer too, in the `reag` runs. In the frame package, among each
run's 101 evenly spaced frames, the frames with a urea at 3 or 5 H were: `r13_reag` 101,
`r10_reag` 41, `r15_reag` 34, `r10_fora` 5, the three `neut` runs 0. A fair comparison counts
the same way in MLMD and AIMD, per run, over the **same simulated time**: his AIMD production
lasts 5 ps, and a longer MLMD can show rare events that 5 ps never reached.

## 9. What would help next
- His verdict: does warm300's 333 K MLMD still show proton transfer that the AIMD does not?
- If it does: the script he uses to count the ureas with 3 or 5 H (his bond-graph rule), and
  how he ran the MLMD (which runs, length, thermostat), so the count can be reproduced on the
  modelling side.
