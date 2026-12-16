# Claims

A number that is not here is not stated. Status: final, provisional or pending; add
"negative" when the result went against the hypothesis. The rule is fixed before the
result and never changed afterwards; a changed rule makes a new claim.

```
### ID-n. <the claim, as a question or a statement> (status)
- Rule, fixed before the result: ...
- Numbers: copied from the registered files or from a report script run on them, never from memory
- Reading: what the rule says the numbers mean
- Limits: seeds, sizes, what was not tested
- Evidence: results/<name>/ and the command that prints the table
- Method: link to the doc section. Jobs: IDs. Cost: from the ledger
```

ID-1 is reserved for the pilot (`docs/experiments/pilot-r10-T400.md`).

### ID-2. Does PBE-D3(BJ) over-stabilise the urea proton transfer relative to PBE0-D3(BJ) on the same geometries? (pending)
- Rule, fixed before the result (2026-12-02, owner's "ok"): `docs/experiments/hybrid-pt-check.md`,
  Reading rule.
- Numbers: none yet.
- Reading: none yet.
- Limits: five events from four AIMD trajectories of reag starts at 400–450 K; geometries from
  PBE-D3(BJ) AIMD frames with only the transferring H moved; one hybrid judged (PBE0-D3(BJ)).
- Evidence: none yet (`results/hybrid-pt-check-<date>/` once registered).
- Method: `docs/experiments/hybrid-pt-check.md`. Jobs: on neumann. Cost: neumann's, not in this
  ledger.

### ID-3. Does warm300 show urea proton transfer at 333 K beyond what the PBE-D3(BJ) AIMD allows, from the same starts? (pending)
- Rule, fixed before the result (2026-12-15, owner's "ok"): `docs/experiments/warm300-pt-333K.md`,
  Reading rule.
- Numbers: none yet.
- Reading: none yet.
- Limits: 15 seeds at 333 K in AIMD-size boxes (396–448 atoms), 5 ps per trajectory, one AIMD and
  3 MLMD replicas per seed; in-distribution for most seeds; the reference is PBE-D3(BJ) (ID-2).
- Evidence: none yet (`results/warm300-pt-333K-<date>/` once registered); first batch scanned:
  `results/w300pt-mlmd333-b1-2026-12-16`.
- Method: `docs/experiments/warm300-pt-333K.md`. Jobs: 11788416–11788439 (first batch, 24
  replicas); 11788923–11788940 (second batch, 18 of 21 replicas, submitted 2026-12-16);
  r15_neut s1–s3 not yet submitted. Cost: from the ledger.
