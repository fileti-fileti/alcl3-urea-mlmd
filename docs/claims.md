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

### ID-1. At 333 K, with warm300 in 1512-atom boxes at r = 1.0, do the molecular, ionic and neutral starts reach the same Al speciation? (pending)
- Rule, fixed before the result (2026-12-22, owner's "ok, aprovo os três pontos" and "ok, aprovo
  o prod2 de 2050 ps, prod3 e opção 2"; no production census read): `docs/experiments/prod-T333.md`,
  Equilibration and production, and Reading rule. Production is 2 ns from t* (E_pot criterion,
  at least 200 ps, cap 2 ns; reag from max(t*, 1000 ps)). At check points every 250 ps of
  production, "yes" if x(AlCl4⁻) averaged over the trailing 250 ps differs by at most 2/126
  between every pair of starts at two consecutive check points; otherwise "inconclusive"; no "no".
- Numbers: none yet.
- Reading: none yet.
- Limits: one trajectory per start; NVT at a density extrapolated for r = 1.0 (ADR-0019); the
  per-degree-of-freedom thermostat slows the kinetics by an unmeasured amount (ADR-0018); H at
  the D mass (ADR-0022); no committee (ADR-0021). ID-1 was first reserved for the 400 K pilot,
  which stays exploration only (owner's ok of 2026-12-16).
- Evidence: none yet.
- Method: `docs/experiments/prod-T333.md`. Jobs: 11789650, 11789651, 11789652, 11791417,
  11792778, 11795106, 11795107, 11795738, and the extensions to come. Cost: from the ledger.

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
  first batch 440.8128 UA (ledger); second batch 396.8817 UA (ledger).

### ID-4. At 333 K, with warm300 in boxes of about 1512 atoms at r = 1.5, do the molecular, ionic (ionA) and neutral starts reach the same Al speciation? (pending)
- Rule, fixed before the result (2026-12-23, owner's "ok, aprovo y e 2/N_Al, adiciona as claims e
  commita"; no run): `docs/experiments/prod-T333-r13-r15.md`, Reading rule. Production is 2 ns
  from t* (E_pot criterion, at least 200 ps, cap 2 ns). At check points every 250 ps of
  production, "yes" if y (ion pairs per Al) averaged over the trailing 250 ps differs by at most
  2/N_Al between every pair of starts at two consecutive check points; otherwise "inconclusive";
  no "no".
- Numbers: none yet.
- Reading: none yet.
- Limits: as ID-1; NVT at the density of the r = 1.5 AIMD seed box.
- Evidence: none yet.
- Method: `docs/experiments/prod-T333-r13-r15.md`. Jobs: 11798228, 11798229,
  11798230, and the extensions to come. Cost: from the ledger.

### ID-5. At 333 K, with warm300 in boxes of about 1512 atoms at r = 1.3, do the molecular, ionic (ionA) and neutral starts reach the same Al speciation? (pending)
- Rule, fixed before the result (2026-12-23, owner's "ok, aprovo y e 2/N_Al, adiciona as claims e
  commita"; no run): `docs/experiments/prod-T333-r13-r15.md`, Reading rule. Production is 2 ns
  from t* (E_pot criterion, at least 200 ps, cap 2 ns). At check points every 250 ps of
  production, "yes" if y (ion pairs per Al) averaged over the trailing 250 ps differs by at most
  2/N_Al between every pair of starts at two consecutive check points; otherwise "inconclusive";
  no "no".
- Numbers: none yet.
- Reading: none yet.
- Limits: as ID-1; NVT at the density of the r = 1.3 AIMD seed box (1.5711 g/cm³; source:
  TODO(owner), `docs/model.md`).
- Evidence: none yet.
- Method: `docs/experiments/prod-T333-r13-r15.md`. Jobs: 11798231, 11798232,
  11798233, and the extensions to come. Cost: from the ledger.
