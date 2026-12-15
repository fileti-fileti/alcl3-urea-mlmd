# 0021. Model warm300 replaces run2r10m0
- Status: Accepted. Supersedes the model choice of [0015](0015-scope-sites-model-engine.md); the
  rest of 0015 stays. Follows [0020](0020-target-temperature-333K.md).
- Date: 2026-12-15. Decided by: owner (Eudes Fileti), proposed by the agent. Process: ADR-0013.

## Context
- ADR-0015 fixed run2r10m0 and requires a new ADR for any other model. ADR-0020 (target 333 K)
  planned this ADR for when the new model arrived.
- Davi delivered warm300 on 2026-12-15 (`docs/handoffs/2026-12-15-davi-model-warm300.md`):
  `data/models/t333_warm300_m0/alcl3_urea_t333_warm300_m0.model`, sha256
  `91d2214d50a4bb31a338b9e943aba5648044d5ceccecea6e79293f71313cce58`, equal to the card (checked
  2026-12-15).
- Card: warm start from run2r10m0, 300 epochs, 2019 frames: the 1353 of run2r10m0 plus 666
  PBE-D3(BJ) 1000 Ry labels from new 333 K AIMD of six seeds (r10, r13, r15 × neut, reag);
  `r10_fora` at 333 K (121 frames) held out. Energies and forces only, no stress; float64; one
  model, no committee.
- Held-out RMSE on the card (energy meV/atom / forces meV/Å), warm300 against run2r10m0:
  `r10_fora` at 333 K 0.519 / 26.7 against 0.606 / 34.2; run2r10m0's test frames 0.286 / 25.3
  against 0.530 / 32.2. The card itself says that average errors cannot show whether the proton
  transfer is right (its section 7).
- Against the proposals of ADR-0020, items 2 and 3:
  - warm start instead of retraining from scratch;
  - no active-learning walkers at 333 K;
  - no acceptance limits per category;
  - label ratio about 1097 / 501 / 421 frames at 333 / 400 / 450 K.
- Versions on the card are ASE 3.29.0, mace-torch 0.3.16 and torch 2.11.0. `mace0316_env` has
  the same three (site-packages, checked 2026-12-15).

## Decision
- The project's model becomes warm300 (path and sha256 above), used as is. Every new run checks
  this sha256 at start. Only the model bullet of ADR-0015 is superseded; scope, sites, engine
  and "no committee" stay.
- run2r10m0 stays in the exploration record. The 400 K pilot (reag, ion, neutro) keeps it.
  Runs with different models never share a claim (rule of ADR-0015, kept).
- Production at 333 K with warm300 starts only after claim ID-3 is read
  (`docs/experiments/warm300-pt-333K.md`). Any reading other than "consistent" goes to the owner
  (and Davi) before production.
- warm300 runs in float64, as on the card, until a float32 against float64 check on warm300
  passes with the owner's ok. The float32 ok of 2026-11-24 was for run2r10m0.
- NVT only (no stress): ADR-0019 is unchanged.

## Owner's approval and agent's justification
- Owner (2026-12-15, chat): "ok, aprovo a ADR-0021 e a regra de leitura".
- Still to record: TODO(owner): were the warm start and the missing 333 K active learning
  agreed with Davi (ADR-0020, items 2 and 3)?
- Agent's justification:
  - warm300 adds what ADR-0020 asked for: 333 K frames from the start types with free urea or
    neutral adducts. Its labels are at the reference level of the 1353 existing frames, so the
    training set stays consistent.
  - Its held-out errors drop at 333, 400 and 450 K. Errors cannot show whether the transfer is
    right, so production waits for ID-3.
  - Adopting it before the test lets the test run with the project's model under ADR-0015,
    rather than as an exception to it.
  - float64 is the card's tested route. The AIMD-size boxes of the test are cheap in float64.

## Consequences
- `docs/model.md`: the warm300 card goes on top, with run2r10m0 kept below as the earlier model
  (diff first). The model line in `CLAUDE.md` and the ADR index (0015: "model superseded by
  0021"; a row for 0021) change too, also diff first.
- New configs name `data/models/t333_warm300_m0/alcl3_urea_t333_warm300_m0.model` and its
  sha256. `src/mlmd.py` already checks whatever model the config names.
- Still open after warm300:
  - stress (no NPT);
  - a committee (none, so uncertainty shows only as instability or in comparisons with the
    AIMD);
  - whether PBE-D3(BJ) itself is right about the transfer (ID-2, hybrid check).
- If ID-3 reads "excess", the missing parts of ADR-0020 item 3 (active learning at 333 K,
  acceptance by category) become candidates for the next training round.
- Backup outside `/scratch`: the 6 MB model joins the pending backup task.
