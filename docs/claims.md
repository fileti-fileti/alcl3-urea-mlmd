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

### ID-3. Does warm300 show urea proton transfer at 333 K beyond what the PBE-D3(BJ) AIMD allows, from the same starts? (final, negative)
- Rule, fixed before the result (2026-12-15, owner's "ok"): `docs/experiments/warm300-pt-333K.md`,
  Reading rule.
- Numbers (`judge/judge.log`): 15 seeds in the test, 45 complete replicas, 0 stopped. a_s = 1
  for r10_fora, r10_reag, r13_reag and r15_reag, with 0, 2, 3 and 1 of 3 replicas with an event
  (m_s = 1, 3, 4, 2). The other 11 seeds: a_s = 0 and no replica with an event. T observed = 4;
  p_excess = 1; p_deficit = 0.09375.
- Reading: consistent. warm300 shows no urea proton transfer beyond the AIMD in this test (and
  no deficit at the 0.05 level). Read 2026-12-16, rule unchanged.
- Limits: 15 seeds at 333 K in AIMD-size boxes (396–448 atoms), 5 ps per trajectory, one AIMD and
  3 MLMD replicas per seed; in-distribution for most seeds; the reference is PBE-D3(BJ) (ID-2).
  One AIMD per seed: only an excess spread over several seeds can show. Run at 0.5 fs with real
  masses: it does not certify the production protocol of ADR-0022 (1 fs, D mass for H).
- Evidence: `results/w300pt-mlmd333-b2-2026-12-16/judge/` (`judge.log` is the table,
  `inputs.txt` the 60 event files); `results/w300pt-mlmd333-b1-2026-12-16`;
  `results/w300pt-aimd333-local-2026-12-15`; `results/w300pt-aimd333-neumann-2026-12-15`.
- Method: `docs/experiments/warm300-pt-333K.md`. Jobs: 11788416–11788439 (first batch, 24
  replicas); 11788923–11788940 and 11789585–11789587 (second batch, 21 replicas). Cost:
  first batch 440.8128 UA (ledger); second batch 396.8817 UA (sacct; ledger at end-session).
