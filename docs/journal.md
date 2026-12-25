# Journal

Append-only. Newest entry first, directly below the marker line.
Title: `## YYYY-MM-DD — <machine> — <short title>`.

```
## YYYY-MM-DD — <machine> — <short title>
- Goal: ...
- Done: ... (each item with its commit hash and job ID)
- Results: the conclusion and the few numbers that carry it, linked to the doc
- Decisions: ADRs added or changed (owner approval recorded there)
- Problems: what failed, with job IDs and error lines (root cause)
- Next: concrete steps
```

<!-- NEW ENTRIES BELOW -->
## 2026-12-25 — sdumont — Liu 2017, Malik 2020 and Sumarlan 2023 read: 333 K density and Raman references
- Note: second session of this day. 0 UA; no job submitted, no analysis of the runs.
- Goal: the start-session recap; the owner's questions (what an ADR is, why these papers, state of
  the RDFs); the papers of `docs/literature.md`, section 6.
- Done:
  - `1230cd6` (after the previous end-of-session commit): `docs/rdf-references.md` gives both smoothing
    widths for r10_fora; this closes the correction listed under Problems in the previous entry.
  - The owner copied four PDFs to `data/inbox/papers/`: Liu 2017, Malik 2020 and Sumarlan 2023 (JPCC
    127, 18891), read in full; Carrasco-Busturia 2021, read on 2026-11-28, not reread.
  - `f80ab60`: `docs/literature.md` (values, levels, "To obtain"), `docs/model.md` (r = 1.3 density
    TODO closed), `docs/analysis-plan.md` (one line).
  - Start checks: ion, neut and reag (r = 1.0) running, T, E_pot and checkpoints normal, no guard stop;
    backup covers every ended stage; 23 of 23 registered results pass their checksums.
  - Ledger: 0 rows added; 12 ended jobs outside the project skipped.
- Results (literature, a posteriori references; details and limits in `docs/literature.md`):
  - Density at 333 K (Liu 2017): r = 1.5 is the measured value; r = 1.0 is the line through the four
    measured points; the r = 1.3 box (1.5711 g/cm³) is 0.06 % below the measured 1.5721.
  - Speciation at 333 K exists: Raman Al2Cl7⁻ / AlCl4⁻ intensity ratio at r = 1.2–1.5 (Liu 2017). It
    gives the split between the anions, not y; no r = 1.0 point.
  - r = 1.0, 25 °C, ²⁷Al NMR (Malik 2020): x(AlCl4⁻) = 0.22, against 0.37 from Raman (Angell 2020).
    Malik's species at r = 1.1, 1.2 and 1.4 do not give back the nominal r: not used as a census.
- Decisions (owner, 2026-12-25):
  - The diff of the three docs ("ok, aplica o diff e commita").
  - The RDF of the 1512-atom neut run against the AIMD r10_neut, proposed by the agent: not run
    ("nao rode nada").
- Problems:
  - Two statements of the first sweep were wrong, corrected in `f80ab60`: "no speciation measured at
    333 K was found", and r = 1.0–1.6 for JPCC 127, 18891 (its urea liquid is r = 1.5 only).
  - neut's second segment (≈ 12-27 01:00) enters the queue behind the r = 1.3 jobs; with 4 running jobs
    per user on `sequana_gpu` it may wait until reag ends (≈ 12-28 17:00). ID-1 is not delayed: reag is
    the slowest start. No action proposed.
  - Still "TODO(owner)" for the r = 1.3 density: ID-5 (Limits) and `prod-T333-r13-r15.md`; and the
    Limits of `prod-T333.md` still wait for the r = 1.3 / 1.5 boxes, received 2026-12-23.
- Next: reag's t* at 1250 ps (from ≈ 12-25 08:00; owner's ok); the first start of an r = 1.3 / 1.5 job
  (est. 12-26 20:38); neut's second segment; the TODOs above.

## 2026-12-25 — sdumont — warm300 RDFs on the last seven seeds; ADR-0023 accepted; literature sweep
- Goal: the start-session recap; RDFs of the neut, reag and fora seeds against their AIMD; the
  owner's answers on ADR-0023 and the analysis plan; literature references. 0 UA.
- Done:
  - Start checks: reag `prod2` (11795738, started 12-24 20:38) and ion `prod3` (11797039, 12-25
    03:05): T and E_pot of step 0 equal the last row of the previous stage, no Maxwell–Boltzmann
    draw, no guard stop. The six r = 1.3 / 1.5 jobs still wait (Priority).
  - RDFs of r10_fora, r10_neut, r10_reag, r13_neut, r13_reag, r15_neut, r15_reag
    (`runs/rdf-w300-T333-b2`, `run_rdf.sh` + `summarize.py`, at `8b81f80`, clean tree): 7 AIMD and 21
    warm300 RDFs with the owner's `rdf.py`. Registered `results/rdf-w300-t333-b2-2026-12-25` (137
    files); `docs/rdf-references.md` updated (`ca5f40d`).
  - `docs/literature.md` (new), ADR-0023 rewritten and Accepted, `docs/analysis-plan.md` updated
    (`8bd533f`).
  - Ledger: 0 rows added; 12 ended jobs outside the project skipped.
- Results:
  - RDFs (rule of 2026-12-21, fixed in `run_rdf.sh` before the run): agreement for every pair in the 7
    seeds (≥ 4 of 7 to disagree) and in all 15 (≥ 8 of 15). r10_fora alone (held out at 333 K) fails
    on the peak position of Al-Al and Cl-H; both peaks are broad. After a 0.10 Å running mean the shifts
    are ≤ 0.02 Å, but after 0.20 Å they are up to 0.04 Å (Al-Al) and 0.06 Å (Cl-H): the smoothing
    does not settle it (diagnostic written after the reading; the fail stands). Closest to the limit:
    Al-Al shorter than the AIMD in 6 of 15 seeds. In the 7 seeds, the 5 replica fails on the
    coordination number are all in reag seeds.
  - Literature: Raman speciation at 25 °C (Angell 2020) gives x(AlCl4⁻) ≈ 0.37 at r = 1.0 and
    y ≈ 0.35 at r = 1.4 (computed here from their concentrations and densities; approximate).
    r = 1.0 is liquid at 25 °C. No S(q), diffusion data or machine-learned potential of AlCl3:urea found.
  - reag has not reached t* at any check point up to 1200 ps (ΔE −1.07 eV against 2 SE 0.67 eV); its
    E_pot is ≈ 28.5 eV per box above ion (50 ps means).
- Decisions (owner, 2026-12-25):
  - ADR-0023 accepted ("ok, aplica o diff e commita"): regime A as it runs; dynamics reconsidered
    only after the claims are read, for the properties that converge most easily; viscosity out.
  - Literature numbers are a posteriori references: no reading rule changed.
- Problems:
  - neut: the 4-day limit of 11795107 ends 12-27 01:05, about 2 h before the end of `prod2`. The second
    segment is a new job and waits in the queue; it also runs `prod3` (≈ 9 h in all).
  - The first start of the RDF script hung on an interactive `rm` before any calculation; stopped
    and rerun, nothing lost.
  - Publishers refused automated access (403): Malik 2020, Liu 2017 and others not read.
  - `docs/rdf-references.md` (`ca5f40d`) quotes only the 0.10 Å running mean for r10_fora, the more
    favourable width; correction proposed to the owner.
- Next: first start of an r = 1.3 / 1.5 job (est. 12-26 20:38); neut's second segment; reag's t*; the
  owner's PDFs, then `docs/literature.md`.

## 2026-12-23 — sdumont — r = 1.3 / 1.5 boxes received, checked; the six production runs submitted
- Goal: bring in the r = 1.3 / 1.5 v2 boxes and submit their production at 333 K.
- Done:
  - Boxes (`mlmd-boxes-r1.3-r1.5-v2`, copied by the owner): tarball sha256 equal to neumann's,
    8/8 PDB equal to MANIFEST.csv, extracted read-only in `data/boxes/`; inbox `SHA256SUMS` updated.
    Note: `docs/handoffs/2026-12-23-neumann-mlmd-boxes-r13-r15.md`.
  - Input check without model (`runs/box-check-r13-r15-2026-12-23/`): the six boxes pass.
  - `48fb0be`: handoff, experiment doc, box path and L in the six configs (owner: "ok, aplica os
    diffs, commita e roda o prep_mlmd.py"). Tests: 134 OK (MLMD venv); stdlib suite OK.
  - `prep_mlmd.py` of the six runs at `48fb0be`, 4-day segments, `prod` 2200 ps. Submitted (owner:
    "ok, troca a partição e submete os seis"): r15 reag 11798228, ion 11798229, neut 11798230;
    r13 reag 11798231, ion 11798232, neut 11798233.
  - r15 ion, r15 neut and r13 reag go to `sequana_gpu_long`: partition changed by hand in their
    `job.sbatch` and `run.json` (provenance) after `prep_mlmd.py`, before submission.
  - Ledger: 0 rows to add (no ended job).
- Results (input check, not a claim): census equal to neumann's; starting y 0 (reag, neut) at both r,
  ionA 0.3333 (r = 1.5) and 0.3846 (r = 1.3).
- Decisions (owner's ok of the diffs): L from neumann's MANIFEST.csv, 30.8263 Å (r = 1.5) and
  30.0491 Å (r = 1.3); at r = 1.3 this is 0.0011 Å below the scaled AIMD seed box. `misto` not used.
- Problems: none. The model has not run on these boxes yet: the first segment is the test.
- Next: check the start of the first new job (model sha256, min, eq, T, E_pot, guards); then as in
  the status block. Slurm's start estimate for all pending jobs is 12-25 01:32 (22:20 today).

## 2026-12-23 — sdumont — session close: the r = 1.3 / 1.5 boxes have not arrived
- Goal: close the session of the entry below.
- Done:
  - `829986f`: that entry and the status block, pushed.
  - Ledger: 0 rows to add (no ended job). Tests: 134 OK.
- Results: none.
- Decisions: none.
- Problems: the owner took the tarball copied today for the MLMD boxes. `aimd-t333-v1` holds only the
  AIMD (396–448 atoms at r = 1.3 / 1.5, reag and neut); the only boxes under `data/` are r = 1.0.
- Next: the owner runs the locate command on neumann (Step 1 of
  `docs/handoffs/2026-12-23-request-neumann-boxes-r13-r15.md`, plus `ls -l data/outbox`); the rest
  as in the entry below.

## 2026-12-23 — sdumont — neut t* and prod3; 333 K AIMD received; y script and r = 1.3 / 1.5 configs
- Note: covers the work after the 09:58 end-of-session commit. The part of 13:12–13:47 is
  written from its commit, file times and `run.json`; that chat is not readable here.
- Goal: t* of neut and its `prod3`; prepare r = 1.3 / 1.5 while the boxes are awaited.
- Done:
  - `4c248c1`: handoff of the 333 K AIMD of seven seeds (`aimd-t333-v1`, 94/94 sha256 OK;
    `docs/handoffs/2026-12-23-neumann-aimd-t333.md`).
  - neut: `prod3` of 150 ps added to `run.json` at 13:17 (owner: "ok, aplica o diff no run.json
    do neut"), while 11795107 runs `prod2`; its next segment reads it. Previous version kept as
    `run.json.pre-prod3`.
  - `e4c8be0`: `scripts/ion_pairs.py` (y) with 8 tests; six r = 1.3 / 1.5 configs (`prod`
    2200 ps), box path and L still TODO(owner). Full test suite OK.
  - Pushed `17c25fd..e4c8be0`.
  - Backup: rsync of the store to `$HOME/backup/alcl3-urea-mlmd-store/` (152 files): sha256 equal
    for 150; the other two are neut's `prod2.thermo.csv` and `prod2.xyz` (being written), exact
    prefixes of the live files. Files not copied this time were not re-checked.
  - Backup: stale `prod-r10-T333-ion/DONE` deleted (owner: "ok, apaga o DONE"), identical to
    `DONE.pre-prod3`; restored, it would have made `src/mlmd.py` exit at once.
- Results (E_pot only, health): neut t* = 400 ps (ΔE +0.119 eV against 2 SE 0.392 eV; not reached
  at 200–350 ps), so production is 400–2400 ps.
- Decisions: none new.
- Problems: start estimate of 11795738 (reag) and 11797039 (ion) moved from 12-24 10:15 to
  12-25 01:32 (Priority).
- Next: the neumann box check (owner); start check of reag `prod2` and ion `prod3`; reag's t*;
  backup rsync at the end of each stage.

## 2026-12-23 — sdumont — ion prod3 resubmitted; store backup; r = 1.3 / 1.5 doc, ID-4 and ID-5 pending
- Note: covers two sessions of this day. The first (04:40–06:11) ended without `/end-session`;
  its part is written from its commits, the run dirs and `sacct`.
- Goal: the 12-22 Next (ion `prod3`, push); backup outside `/scratch` (deadline 2026-12-23);
  prepare the r = 1.3 / 1.5 runs.
- Done (first session, 04:40–06:11):
  - `a709b48`: journal of 2026-12-22, reag phase-1b census registered, ledger (11792778, 11795106).
  - 11795106 (ion `prod2`) COMPLETED 0:0 at 04:19, `prod2.done`.
  - Registered (exploration, reported, not judged): census of ion's `prod2`
    (`results/prod-r10-t333-census-ion-prod2-2026-12-23`, `5f180cb`); r = 1.0 figures
    (`results/prod-r10-t333-figs-2026-12-23`, `7e0f6d9`); RDF of the 1512-atom ion run against the
    AIMD (`results/rdf-r10-t333-1512-2026-12-23`, `5b89849`); RDF time windows and MSD
    (`results/rdf-r10-t333-1512-windows-2026-12-23`, `results/msd-r10-t333-2026-12-23`, `90a23c1`).
  - `$HOME/backup/alcl3-urea-mlmd/setup-check/` (04:34): copy of `r10_neut.T400.init.xyz`.
  - ion `prod3` (1350 ps) appended at 04:41 (`run.json`, commit `a709b48`; owner: "ok, commita e
    prepara o prod3 do ion"), submitted as 11796883 at 04:52, cancelled before start at 06:05;
    `run.json` restored, the prod3 version kept as `run.json.prod3-cancelled`.
- Done (second session):
  - Pushed `6a29883`..`90a23c1` (`da27e3f..90a23c1`).
  - Backup of the whole store to `$HOME/backup/alcl3-urea-mlmd-store/` (owner: "ok, copia tudo pro
    $HOME e confere os checksums"): rsync 08:47–08:50, 2358 files; sha256 per file on both sides:
    2356 identical, the 2 others neut's `prod2.thermo.csv` and `prod2.xyz` (being written).
    `cmp`: the 04:34 setup-check copy equals the store's.
  - ion `prod3` resubmitted (owner: "ok, ressubmete o prod3 do ion"): 11797039 at 08:53, commit
    `90a23c1`, clean tree. `DONE` renamed `DONE.pre-prod3` (with `DONE` present `src/mlmd.py`
    exits at once, "all stages already done"); previous `run.json` kept as `run.json.pre-prod3`;
    the extension cites 11796883.
  - Census (neumann criterion) of the ten r13 / r15 AIMD seeds (`data/w300pt-starts/`), at
    `90a23c1`: `runs/seed-census-r13-r15-2026-12-23` (`seed_census.sh`, `y_seeds.py`,
    `y_seeds.txt`, `inputs.sha256`); not registered.
  - `bc2d4dd`: `docs/experiments/prod-T333-r13-r15.md`; ID-4 (r = 1.5) and ID-5 (r = 1.3) pending
    in `docs/claims.md`; `docs/handoffs/2026-12-23-request-neumann-boxes-r13-r15.md`;
    `prod-T333.md` and `series-T333.json` (budget, ionA, density, backup).
  - Ledger: 11796883 (CANCELLED, 0 UA). Glossary: ionA / ionB, t*, y.
- Results (exploration, never judged):
  - First session (commit messages): RDF of ion 350–1000 ps against AIMD r10_ion, 7 of 10 pairs
    pass (Al-Al r+, Cl-H cn+, O-H cn-); the Cl-H excess grows (z 1.38 at 0–50 ps, 2.57 at
    950–1000 ps); MSD β over 15–150 ps < 0.5 for every element of ion and reag except ion Cl (0.504).
  - Seed census (`y_seeds.txt`): y = 0.333 (r15_ionA), 0.385 (r13_ionA), 0.250 (r15_ionB), 0.256
    (r13_ionB), 0 (r15_reag, r15_neut, r13_neut), 0.051 (r13_reag); x(AlCl4⁻) = 0 in r15_reag,
    r15_neut and r15_ionA. Charge from the formula matched the census name suffix for every fragment.
  - Slurm limits (`sacctmgr`): `sequana_gpu` 4 running / 24 submitted per user (account acmes),
    `sequana_gpu_long` 3 / 18.
- Decisions (owner, 2026-12-23):
  - "Orçamento aprovado" (≥ 65k UA for the six r = 1.3 / 1.5 runs, ≥ 92k for the series).
  - ionA at r = 1.3 and 1.5 ("ok, ionA para r1.3 e r1.5"). Agent's justification: every Al in an
    ion, the start farthest from reag and neut; the cation of the r = 1.0 ion start; warm300's
    seed-level RDF peak fails at 333 K fell on r15_ionB and r13_ionB, none on ionA.
  - NVT at the density of the AIMD seed box of each r (agent's proposal, as ADR-0019; accepted);
    the r = 1.3 density source stays a TODO for the paper.
  - Backup location `$HOME/backup/alcl3-urea-mlmd-store/`.
  - Reading rule of ID-4 / ID-5 ("ok, aprovo y e 2/N_Al, adiciona as claims e commita"): y = ion
    pairs per Al, tolerance 2/N_Al, otherwise as ID-1; first stage `prod` 2200 ps. Agent's
    justification: x(AlCl4⁻) is 0 in all three r = 1.5 starts; y keeps ID-1's meaning and
    resolution and does not depend on the AlCl4⁻ / Al2Cl7⁻ split.
- Problems:
  - The first session ended without `/end-session`: no journal or status; the reason for
    cancelling 11796883 is not recorded. Its `DONE` was still present, so it would have exited
    without running.
  - `module` is not defined in the agent's shell: venv commands run in a clean shell
    (`env -i ... bash --noprofile --norc`, `source /etc/profile`), as `run_census_1b.sh`.
  - The `/start-session` report flagged the setup-check file as unbacked; it had been copied at
    04:34.
- Next: t* of neut from its `prod2` thermo and its `prod3` in `run.json` before the second
  segment (≈ 12-27 01:00); reag `prod2` (11795738) and ion `prod3` (11797039), start est.
  12-24 10:15; the neumann box check (owner); boxes in, then configs and the owner's ok to submit;
  rsync of the backup at the end of each stage.

## 2026-12-22 — sdumont — reag phase-1b census; t* + 2 ns protocol and 2-Al rule; ID-1 pending
- Note: written 2026-12-23 by the agent; the session of 2026-12-22 ended without
  `/end-session`. Sources: commit `6a29883`, `docs/experiments/prod-T333.md` and
  `docs/claims.md` as committed there, the run dirs and `sacct`. That chat is not readable
  here: the owner's words only as those files quote them.
- Goal: the 12-21 Next: census of reag's phase 1b and reag's `prod2`; the phase-2 numbers and
  the pending ID-1 before any phase-2 output is read.
- Done:
  - 11792778 (reag phase 1b, chain 1) COMPLETED 0:0 on 2026-12-21 20:40, `prod1b.done`.
  - Census of `prod1b.xyz` (owner: "ok, roda o censo e submete o prod2 do reag"):
    `runs/prod-r10-T333-census/run_census_1b.sh` at `da27e3f`, clean tree, 04:21–04:29; two
    pieces of 8000 frames (CPU 413 s and 432 s); joined table 0–1000 ps, 20001 frames, sha256
    `31618280…`. Registered 2026-12-23 as `results/prod-r10-t333-census-phase1b-2026-12-22`
    (12 files; the three species tables stay in the store, sha256 in `SHA256SUMS_store_1b.txt`).
  - reag `prod2` submitted 04:22 (11795738, `da27e3f`) as 800 ps, as ion and neut; set to
    2050 ps in its `run.json` at 04:55, before it started (`provenance.extensions`; copy
    `run.json.prod2-800`). neut's `prod2` (11795107, still PENDING) set to 2050 ps the same way.
    ion's `prod2` stays 800 ps (11795106, running since 2026-12-21 15:56).
  - t* of ion and reag with `scripts/eq_point.py`:
    `runs/prod-r10-T333-analysis/eq-{ion,reag}-2026-12-22.json`.
  - `6a29883` (05:13): `prod-T333.md` revised (Decisions); ID-1 pending in `docs/claims.md`;
    `scripts/eq_point.py`, `scripts/mlmd_status.py` and their tests; plan
    `configs/mlmd/prod/series-T333.json`; `/start-session` prints the MLMDs table. Not pushed.
- Results (exploration, never judged):
  - reag x(AlCl4⁻) per 20 ps block over 0–1000 ps (`tau-reag-0-1000.json`): 0.027 first;
    0.095–0.098 over 300–580 ps; 0.108–0.118 over 580–920 ps; 0.125–0.127 over 920–980 ps;
    0.119 last. τ 141.2 ps, N/τ 7.1 (reliable: false), the time of a drift.
  - t* (E_pot only): ion 350 ps (ΔE −0.18 eV against 2 SE 0.37 eV; data to 483 ps); reag not
    reached up to 1000 ps (ΔE −0.47 eV against 2 SE 0.33 eV at 1000 ps); neut not reached at
    200 ps, its only check point then (`prod-T333.md`).
- Decisions (owner, 2026-12-22, before any production census was read; recorded in
  `prod-T333.md` and ID-1):
  - "ok, aprovo os três pontos"; "ok, aprovo o prod2 de 2050 ps, prod3 e opção 2". Content:
    equilibration ≥ 200 ps ended at t* by E_pot (cap 2 ns), then 2 ns of production per run
    (reag r = 1.0 from max(t*, 1000 ps)); stages appended only up to the earliest possible end
    of production; convergence |x̄_i − x̄_j| ≤ 2/126 over the trailing 250 ps at check points
    every 250 ps, "yes" at two consecutive ones, else "inconclusive", no "no". The τ-based
    error is dropped (phase 1 gave no usable τ).
  - Agent's justification on record: t* from E_pot only, so production never starts by looking
    at x(AlCl4⁻); 2 Al is the resolution of the 400 K pilot census.
  - MLMDs table (`scripts/mlmd_status.py`) at every `/start-session` (owner).
- Problems:
  - No `/end-session`: no journal, status block, ledger or push on 2026-12-22. The census
    registration that `prod-T333.md` puts "at the end of the session" and the ledger row of
    11792778 were done on 2026-12-23.
  - The 2050 ps extensions in both `run.json` cite commit `da27e3f`; the doc text they cite
    entered git at `6a29883`, 18 min later.
  - Cost: the revised plan needs ≥ 94k UA more for the series (`prod-T333.md`), against
    ≈ 39k + 4k in the 12-21 status block; the budget is not approved.
- Next: ion `prod3` (1350 ps) when 11795106 ends, with the owner's ok to submit; t* of neut and
  reag from their `prod2` thermo, then their extensions; push `6a29883`.

## 2026-12-21 — sdumont — warm300 RDFs agree with the AIMD; 400 K pilot census; r = 1.0 phase 2 queued
- Goal: the start-session recap; the owner's questions (what is ready, what is missing to settle
  the model and run the series); warm300 RDFs against the AIMD at 333 K and the census of the
  400 K pilot (both 0 UA); fix ID-1's maximum length; queue phase 2.
- Done:
  - Start: in sync with `origin/main` (`474a553`), no pull. Job 11791417 (reag phase 1b) started
    2026-12-18 05:49, reached its budget at step 502150/800000 (rc 3) and resubmitted itself as
    11792778 (chain 1), which waited until 2026-12-21 05:59 and resumed at step 502150 with no
    Maxwell–Boltzmann draw. At 15:17: step 690190, 5.76 steps/s.
  - warm300 RDFs against the AIMD (`runs/rdf-w300-T333`, `run_rdf.sh` + `summarize.py`, commit
    `474a553`, clean shell, clean tree): the 8 seeds whose 333 K AIMD is readable here (Davi's
    area, read-only). The owner's 4 AIMD tables copied as received (r10_ion, r10_mist, r13_ionA,
    r13_mist); 4 computed with `rdf.py` (xyz mode) on Davi's joined `prod_pos.xyz` (r13_ionB,
    r15_ionA, r15_ionB, r15_mist; 1001 frames, steps 0..10000 each); 24 warm300 replicas (the
    ID-3 runs). Registered `results/rdf-w300-t333-2026-12-21` (146 files).
  - Census of the 400 K pilot (`runs/pilot-r10-T400-census`, `run_census.sh`, commit `474a553`):
    3 starts × 20001 frames, two pieces each, in parallel on the login node, CPU 503–587 s per
    piece. Registered `results/pilot-r10-t400-census-2026-12-21` (26 files; the species tables
    stay in the store, sha256 in `SHA256SUMS_store.txt`).
  - `prod-T333.md`: maximum length (phase 2 of 800 ps) and 4-day segments (`484a681`).
  - Phase 2 of ion and neut (r = 1.0), the in-place extension of phase 1b: stage `prod2`
    (800 ps, as `prod`) appended to `run.json` with `provenance.extensions` (commit `484a681`, the
    owner's words, `slurm_time` 4-00:00:00, `budget_s` 345000); `job.sbatch` `-t 4-00:00:00`,
    `--budget-s 345000` (copies `*.pre-prod2`); `DONE` removed. `src/mlmd.py` and
    `scripts/prep_mlmd.py` unchanged since `557833e`; `load_config` OK (prod2 800 ps). Submitted
    11795106 (ion) and 11795107 (neut): PENDING (Priority).
  - `runs/prod-r10-T333-census/run_census_1b.sh` written (census of `prod1b.xyz` from frame 1,
    since its frame 0 repeats prod's last frame; joined with prod's table, prod1b rows renumbered;
    τ of reag over 0–1000 ps). Dry run on 20 prod1b frames: 4021 consecutive frames, 0.05 ps.
    Not run: prod1b not done.
  - Ledger: 1 row added (11791417, 2528.3650 UA); 1 ended job outside the project skipped.
  - Glossary: Phase 2 (production).
- Results:
  - RDFs (rule fixed in `run_rdf.sh` before the run: the owner's rdf-aimd-v1 rule, |Δr_peak| ≤
    0.04 Å and |Δcn| at the AIMD first minimum ≤ 2σ per pair and replica; a pair disagrees if it
    fails on the same quantity and sign in ≥ 2 of 3 replicas in ≥ 4 of 8 seeds): `summary.txt`
    reads "agreement for every pair". No cn fail in the 24 comparisons. Seed-level peak-position
    fails: Al–Al r− in r10_mist, r13_mist, r15_ionB and r+ in r10_ion; Cl–H r+ in r10_mist and
    r13_ionB. Reported, not judged (from `compare/*.json`): N–H peak height −9.9 % to +9.3 % of
    the AIMD's; replicas of one seed spread as much. Limits: 7 of 8 seeds gave frames to
    training (consistency; r10_mist is the independent one); 5 ps; the neut, reag and fora
    seeds (AIMD on neumann) not compared.
  - 400 K pilot census (run2r10m0, exploration; rule fixed in `run_census.sh` before the run):
    x(AlCl4⁻) per 20 ps block, first → last: ion 0.498 → 0.500, neut 0.000 in every block, reag
    0.036 → 0.111. Reading: ion and neut do not change by 2 Al (2/126) at 400 K either, so a
    temperature series is not viable at 400 K. τ (`tau-*.json`): ion 2.63 ps (N/τ 76.1), neut
    none, reag 29.04 ps (N/τ 6.9).
- Decisions (owner, 2026-12-21):
  - warm300 in float64 is the final model ("vamos bater o martelo"); the float32 check is
    dropped. Agent's justification: the two comparisons possible here agree (ID-3, RDFs).
  - No sampling-strategy ADR and no enhanced sampling: the direct production series goes on
    ("não, vamos bater o martelo e seguir para a série"). Agent's assessment, on record: ID-1
    will likely read "inconclusive" at the maximum length (ion and neut show no Al–Cl change in
    200 ps at 333 K and at 400 K).
  - Series: r = 1.0, 1.3, 1.5 × reag / ion / neut, 9 runs. r = 1.1, 1.2, 1.4 (owner's memory of
    18 runs; not found on SDumont) only if needed later.
  - Maximum length: phase 2 of 800 ps for every start ("ok, fixa 1 ns"; "ok, aplica com reag em
    1,8 ns"). Agent's justification: the rule judges phase-2 frames only and reag's phase 1 is
    0–1000 ps, so 1 ns in total would leave reag with no phase 2 and ID-1 "inconclusive" by
    construction.
  - Segments as long as the partition allows: `sequana_gpu`, 4-00:00:00 (association MaxWall,
    `sacctmgr`, 2026-12-21). Reason: 11792778 waited ≈ 48 h between two 24 h segments.
  - Engine stays ASE (owner's question; LAMMPS bench 2026-11-25: 1.85 against 6.13 steps/s in
    float64 on the 1512-atom box).
  - Inputs and submission instead of an incremental-census tool ("em vez de escrever
    ferramentas, vamos preparar os inputs e submete-los"). ion and neut phase 2 queued before τ
    and W are fixed: the hard rule fixes the rule before the output is analysed; τ and W come
    from phase-1 numbers only, and no phase-2 output is read before they are fixed.
  - Job order (agent's proposal, no objection): r = 1.0 phase 2; then r = 1.5 before r = 1.3
    (measured density, 1512 atoms exact); reag first within a ratio; overflow to
    `sequana_gpu_long`.
  - Registration of both results: owner "Register both".
- Problems:
  - The owner's empirical-first protocol (2026-12-18) asks the agent to propose at
    /start-session an ADR aligning stricter project rules (ADR-0013, `prod-T333.md`); the agent
    did not, and raised it only later in the chat. Not written yet.
  - `ps -u $USER` fails in the agent's shell (`$USER` unset; `ps -U`: "user name does not
    exist"); `pgrep` and `/proc/<pid>/stat` used instead.
  - Purge: `data/setup-check/r10_neut.T400.init.xyz` (mtime 2026-10-24) reaches 60 days on
    2026-12-23; no backup yet. Later extensions also need each run dir's checkpoint to survive.
- Next:
  - Agent: at the end of 11792778: check the end (rc 0, `DONE`, `prod1b.done`), run
    `run_census_1b.sh`, prepare reag's `prod2` (as ion and neut) and submit it (owner: "segue até
    o reag terminar e submete a fase 2"); propose τ, block length and W and the pending ID-1
    (owner's ok) before any phase-2 output is read.
  - Owner: backup location (before 2026-12-23); r = 1.3 / 1.5 boxes from neumann (ionA or
    ionB?) and the r = 1.3 density source; the UA budget.

## 2026-12-18 — sdumont — neumann census in src; phase-1 census: ion and neut do not exchange Cl
- Goal: the start-session recap; port `extract_species.py` (arrived this session), run the
  phase-1 census and get τ for the phase-2 numbers.
- Done:
  - Start: in sync with `origin/main` (`65bbcb6`), no pull. Job 11791417 PENDING (Priority) all
    session; the Slurm start estimate moved from 2026-12-19 00:10 to 00:34. Run dir untouched.
  - Handoff `~/handoff-extract-species` (owner, `scp` from the Mac; `sha256sum -c` OK there):
    copied read-only to `data/inbox/handoff-extract-species/` (34 files OK);
    `docs/handoffs/2026-12-18-neumann-extract-species.md`. The received script, run verbatim
    with L = 19.581168 / 19.487537 Å, reproduces both neumann censuses and every species file
    byte for byte (ASE 3.29.0 here, 3.28.0 there).
  - `src/extract_species.py` (verbatim, sha256 `0dbd8f5e…`), `src/census.py` (per frame; neumann
    names plus dH and n_al per fragment; Lattice checked against `--box`; one BLAS thread),
    `tests/test_census.py`, 6 tests (`ad4c900`). Full suite: 114 OK (venv); 114 OK, 34 skipped
    (system `python3`).
  - `src/autocorr.py` and `tests/test_autocorr.py`, 4 tests (AR(1), φ = 0.9: τ 19) (`8cf29a5`).
    τ estimator in `prod-T333.md`, Reading rule (`60595fb`).
  - Phase-1 census (prod 0–200 ps, three starts) in `runs/prod-r10-T333-census/`
    (`run_census.sh` at `ad4c900`, `run_tau.sh` at `60595fb`, clean shell, clean tree). Input
    sha256 equal to the phase-1 MANIFEST. CPU per start 212 / 194 / 196 s (reag / ion / neut,
    login node). Registered `results/prod-r10-t333-census-phase1-2026-12-18` (20 files);
    `census-reag.species.csv` (3.2 MB, over the 1 MiB limit) stays in the store, its sha256
    `17d7dba0…` is in the registered `run_tau.log`.
  - Ledger: 0 rows added; 0 ended jobs outside the project skipped.
  - Glossary: dH (census), _ODD (census name), τ (census).
- Results (exploration, never judged; `results/prod-r10-t333-census-phase1-2026-12-18`):
  - `extract_species.py` does not classify ureate or uronium: such fragments get `_ODD` and a
    charge that ignores the H. The r13_reag AIMD start already holds one pair (a ureate N-bound
    to Al, Al–N 1.85 Å, and a uronium).
  - x(AlCl4⁻) in 20 ps blocks, first → last: ion 0.499 → 0.500; neut 0.000 in all blocks;
    reag 0.027 → 0.065, rising (last three blocks 0.063, 0.065, 0.065).
  - ion: 63 AlCl4⁻ in 3939 of 4001 frames (62 in 57, 61 in 5), the other Al in [AlCl2U2]⁺.
    neut: no AlCl4⁻ in any frame; AlCl3U holds 125.9 Al on average (0–20 and 180–200 ps).
    reag, mean Al per species, 0–20 → 180–200 ps: Al2Cl6 15.1 → 1.8, AlCl3U 17.9 → 27.3,
    AlCl4⁻ 3.5 → 8.2, Al2Cl7⁻ 2.8 → 12.4, plus several ureate-bearing (dH −1) fragments.
  - τ of x(AlCl4⁻): ion 1.86 ps (N/τ 108; it measures the 62 frames of blips, not Cl
    exchange); neut none (constant series); reag 28.1 ps, N/τ 7.1, unreliable (a trend).
  - So phase 1 cannot give the τ the rule asks for (the largest over the three starts), and ion
    and neut show no Al–Cl exchange in 200 ps. Agent's assessment: phase 2 with the current
    protocol would likely spend ≈ 5k UA per ns per start toward "inconclusive".
- Decisions:
  - Port (owner: "ok"): verbatim copy plus `census.py` with dH; no ADR, the criterion stays
    neumann's. The agent also added `n_al` (fractions of Al; a free Cl⁻ is `AlCl_m` with
    n_Al = 0) and one BLAS thread (same output, 4× less CPU); both reported to the owner.
  - τ estimator (owner: "sim", before any τ was computed): τ = 1 + 2Σρ, Sokal's automatic
    window c = 5, reliable if N/τ ≥ 50. Agent's justification: fixed before the curves are
    seen, so it cannot be chosen for a small τ; emcee's convention, twice Sokal's τ_int (the
    conservative one), flagged to the owner. Written into `prod-T333.md` (owner: "aplica").
  - Commits and the census run: owner "commita e roda o censo"; registration: owner "registra".
  - Agent's recommendation, no answer yet: do not fix the phase-2 numbers or extend ion and
    neut; keep 11791417 queued (reag is the only start that moves); decide the speciation
    sampling strategy in an ADR.
- Problems:
  - Default BLAS threads spin on the login node: 17 s CPU at import and 0.22 s CPU per frame,
    against 0.056 s with one thread (`ulimit -t 1800`). Fixed in `census.py`.
  - The rule's τ has no value when a start's series is constant (neut). Found before any
    phase-2 number was fixed; ID-1 is not in `docs/claims.md` yet.
  - Purge: `data/setup-check/r10_neut.T400.init.xyz` (mtime 2026-10-24) reaches 60 days on
    2026-12-23, if the rule counts mtime. No backup yet.
- Next:
  - Owner: the recommendation (ADR on the speciation sampling strategy?); the backup location
    (before 2026-12-23); ADR-0023 and `analysis-plan.md` questions; the UA budget.
  - Agent: job 11791417: start (no Maxwell–Boltzmann draw), chaining, end; then ledger and the
    phase-1b reading, with the census of `prod1b.xyz` (≈ 16000 frames, two `--start/--stop`
    pieces) and reag's τ over 0–1000 ps.
  - Agent: phase-1 RDFs with `src/rdf_aimd_v1/rdf.py` (reported, not judged).

## 2026-12-17 — sdumont — reag phase 1b submitted (prod 200–1000 ps, exploration)
- Goal: the start-session recap; the owner's question before 36 h offline: which simulations
  can be queued now.
- Done:
  - Start: 2 commits ahead of `origin/main` (`6b48b69`, `8566f0c`), no pull. Pushed this
    session with the phase-1b doc (`cd55fa4..736250d`).
  - Assessment (chat): only the reag extension can be queued. Phase 2 (ID-1) needs τ from the
    census, and `extract_species.py` is not in `data/inbox/`. Regime B needs ADR-0023 and a
    converged A state. r = 1.3 / 1.5 have no boxes. The float32 check is out (owner).
  - Checks before the extension: `src/mlmd.py` and `scripts/prep_mlmd.py` unchanged since the
    run commit `557833e`. `prod.final.traj`: 1512 atoms, L = 29.729979 Å, PBC, momenta present
    (T_kin 330.94 K), H mass 2.014102, equal to the last `prod.xyz` frame within 5e-9 Å.
    `tests/test_mlmd.py`: 14 OK (venv, clean shell), incl. `test_extend_after_done_equals_planned`.
  - `prod-T333.md` Phases: phase 1b (`736250d`).
  - `runs/prod-r10-T333-reag/run.json`: stage `prod1b` appended (`massive_ou`, 333 K, dt 1 fs,
    800 ps, τ 100 fs, thermo / 10 fs, frames / 50 fs) and `provenance.extensions` (commit
    `736250d`, the owner's answer); `DONE` removed (the pilot's extension procedure).
    `load_config` OK (prod1b 800000 steps), model sha256 OK, `state.json` with no stage in
    progress.
  - Job 11791417 (reag phase 1b) submitted from the run dir: PENDING (Priority) at the end of
    the session.
  - Ledger: 0 rows added; 0 ended jobs outside the project skipped.
  - Glossary: Phase 1b (production).
- Results: none (no job ended).
- Decisions (owner, 2026-12-17):
  - Phase 1b of reag only (800 ps, ≈ 37.6 h, ≈ 4.0k UA), exploration, never judged: "aprovo a
    fase 1B." Agent's justification: reag was still relaxing at 200 ps (E_pot ≈ 47 eV per box
    above ion and neut, −0.065 eV/ps), so it needs this burn-in whatever the rule says; ion and
    neut (flat, in agreement) wait; frames run before the rule is fixed never enter ID-1
    (ADR-0013).
  - Mechanism: the pilot's in-place extension (same run dir; velocities and RNG state kept),
    not the new run dir with seed 101 the agent first proposed. Stage `prod1b`, because `prod2`
    is reserved for phase 2. For the rule, reag's phase 1 is prod + prod1b (0–1000 ps), fixed
    before any census. Owner: "pode aplicar e submeter."
  - The agent advised against fixing the rule now with a guessed τ: an underestimated SE could
    give a false "yes".
- Problems:
  - The previous end-of-session (`8566f0c`) was not pushed: the clone was 2 commits ahead at
    start. Root cause: unknown; that entry does not record the push.
    - Next time: after the push, `session_facts.py` must show `vs origin/main: in sync`.
  - `rm runs/prod-r10-T333-reag/DONE` hung: `rm` is `rm -i` in the login shell, so it waited for
    input in the background. The agent stopped its own task and used `command rm -f` on that
    file only; nothing else was deleted.
    - Next time: `command rm` in agent commands.
- Next:
  - Owner (back in ~36 h): `extract_species.py` (sha256); ADR-0023 and `analysis-plan.md`
    questions 1–6; the UA budget; the backup location.
  - Agent: job 11791417: `mlmd.log` shows `prod1b: massive_ou stage` without a Maxwell–Boltzmann
    draw; segments chain on exit 3; no STOPPED. At its end: ledger, then the phase-1b reading
    (thermo, `urea_scan.py`, `bond_width.py`; exploration). `run_scan.sh` reads `prod.xyz` only
    and requires `DONE`: prod1b needs its own script.
  - Agent: phase-1 RDFs with `src/rdf_aimd_v1/rdf.py` (reported, not judged).

## 2026-12-17 — sdumont — production phase 1 read; analysis plan and ADR-0023 drafted
- Goal: the Now tasks: phase-1 speed, the phase-1 reading (thermo, guards, N-H spread, PT per
  frame) and its registration; the analysis plan and the ADR for regimes A / B.
- Done:
  - Start: in sync with `origin/main` at `cd55fa4`, no pull.
  - Phase 1 (jobs 11789650 reag, 11789651 ion, 11789652 neut): COMPLETED 0:0, ended 2026-12-17
    00:47–01:03, one segment each, every stage done, no guard stop, 4001 prod frames each.
  - Thermo: `runs/prod-r10-T333-analysis/phase1_thermo.py` (stdlib, after the pilot's
    `energy.py`). Checked with awk: the reag 180–200 ps E_pot block (−312954.91 eV, 2001 rows),
    the neut conserved slope (+0.0074 eV/ps) and the reag E_pot slope over 100–200 ps
    (−0.0651 eV/ps) equal the script's.
  - N-H spread and PT per frame: `runs/prod-r10-T333-analysis/run_scan.sh` (clean shell;
    `bond_width.py` d5c91687… and `urea_scan.py` 345611aa… enforced; 10 blocks of 20 ps) at
    `cd55fa4`, clean tree; 5 min on the login node.
  - Registered `results/prod-r10-t333-phase1-2026-12-17` (36 files, `--check` OK).
  - `docs/analysis-plan.md` (draft) and ADR-0023 (Proposed); `prod-T333.md` Results and the ADR
    index: `6b48b69`.
  - Ledger: 3 rows added (1041.1850 + 1013.7133 + 1023.9600 UA). Skipped: 1 ended job outside
    the project (11789710 `dc1-b1-windows`, work dir in `pb-mace-store`).
  - Glossary: Analysis plan.
- Results (exploration, never judged; `prod-T333.md` Results):
  - Speed 5.90 / 6.07 / 6.01 steps/s (reag / ion / neut): 9.41 / 9.15 / 9.25 h per 200 ps of
    prod (estimate ≈ 9.5 h).
  - T 333.16 / 332.72 / 333.24 K; conserved drift +0.0086 / +0.0080 / +0.0049 meV/atom/ps.
  - ion and neut: no PT frame; all 126 ureas O-bound and normal; neut − ion E_pot −0.03 ± 0.16
    eV per box over 100–200 ps; intact N-H std 0.0272–0.0276 Å, flat.
  - reag: E_pot 47.03 ± 0.95 (vs ion) and 47.06 ± 0.95 (vs neut) eV per box higher, still
    falling (−0.065 eV/ps). PT in all 4001 frames. Per 20 ps block, first → last: free ureas
    69.6 → 49.1, pairs 4.9 → 7.7, tautomers 0 → 2.0. Intact N-H std 0.0303 → 0.0294 Å.
  - For context, the 400 K pilot reag (`results/urea-scan-2026-11-28`, run2r10m0, 0.5 fs, real
    H): free ureas 80 → 36 in 200 ps; a tautomer in 12734 of 20001 frames (at most 1). So
    tautomers in reag are not specific to the 1 fs / D-mass protocol.
  - Cost per ns per start at the phase-1 speed and 106 UA/h: ≈ 4.9–5.0k UA at 1 fs (A),
    ≈ 9.7–10.0k UA at 0.5 fs (B).
- Decisions (owner, 2026-12-17):
  - Phase-1 reading: "comece a leitura".
  - Register, then the plan and the ADR, then record: "faz 1, depois 2. E entao registra."
  - Commit and the two diffs (`prod-T333.md` Results, ADR index): "commita. e aplicas os
    diffs."
  - The agent's small choices, reported in chat:
    - `bond_width.py` and `urea_scan.py` use 10 blocks of 20 ps; the pilot used 5 of 40 ps.
      The per-frame CSV allows any blocking.
    - Pressure is not read (warm300 has no trained stress).
    - `pt_events.py` is not run (production does not use the 5 fs event rule).
  - ADR-0023 (regimes A / B): Proposed; the owner's ok is pending.
- Problems:
  - In chat the agent said the reag tautomer was "estável a partir de ~40 ps". The per-frame
    counts show gaps until 123.25 ps: at least one tautomer in 333 of 400 frames of the
    40–60 ps block, and in 394–400 of each later block. Corrected before the docs.
    - Root cause: persistence read from block means, as with the ou10 tautomer on 2026-12-16.
    - Next time: check the per-frame series before saying when a state starts or holds.
  - In the drafts, "47.1 ± 1.0" rounded two differences (47.03 and 47.06 ± 0.95) into one.
    Corrected before they were shown.
- Next:
  - Owner: the ADR-0023 answer; `analysis-plan.md` questions 1–6; `extract_species.py`; the
    UA budget; the backup location (3 × 217 MB of phase-1 frames only on `/scratch`).
  - Agent: `extract_species.py` into `src/` with its test. Then the phase-1 census, τ, the
    phase-2 numbers and the pending ID-1, the owner's ok, and the request to extend.
  - Agent: phase-1 RDFs with `src/rdf_aimd_v1/rdf.py` (reported, not judged).

## 2026-12-16 — sdumont — dt check and ID-3 read; ADR-0022; production phase 1 submitted
- Goal:
  - Sync, then the Now tasks: r15_neut s1–s3, the dt-check rule, the ID-3 second batch and its
    reading.
  - Production configs and phase 1 at 333 K.
- Done:
  - Push of the 6 commits the previous end of session had left unpushed (`c58db35..d287017`),
    owner's ok.
  - ID-3 r15_neut s1–s3 submitted from the dirs prepared at `833692b` (tree clean at `d287017`):
    jobs 11789585–11789587, COMPLETED 0:0.
  - dt check (jobs 11788904–11788909, all COMPLETED 0:0, 283.4911 UA in the ledger):
    - Read with `runs/dtcheck-r15-T333-analysis/dtcheck_read.py` (stdlib, written after the runs;
      checked on a synthetic case: slope 2.0, std 1.0), `bond_width.py` (M3) and `urea_scan.py` +
      `pt_events.py events` on the six prods.
    - Registered `results/dtcheck-r15-t333-2026-12-16` (30 files). ADR-0022, the dt-check Results
      and the dt lines of `prod-T333.md`: `859fd7d`.
  - ID-3 second batch (21 replicas, jobs 11788923–11788940 and 11789585–11789587, 396.8817 UA in
    the ledger):
    - Scan with `runs/w300pt-mlmd-scan-b2/run_scan.sh` (copy of the first-batch script, output dir
      only) at `859fd7d`, clean tree; 21 of 21 complete.
    - `pt_events.py judge` on 60 event files. Registered `results/w300pt-mlmd333-b2-2026-12-16`
      (112 files, judge included). Claim ID-3, the ID-3 doc and the ID-3 gate of `prod-T333.md`:
      `826ee55`.
  - Production:
    - Configs `configs/mlmd/prod/prod-r10-T333-{reag,ion,neut}.json` (`557833e`). Checked with
      `load_config`, the model sha256, 1512 atoms, `pbc`, and 504 H at 2.014101778 amu.
    - Run dirs prepared at `557833e`; their structure sha256 match the box manifests.
    - Phase 1 submitted: 11789650 (reag), 11789651 (ion), 11789652 (neut). At the end of the
      session all three had started (15:13:46: model sha256 checked, `masses_amu` applied, min
      stage).
  - Ledger: 27 rows added (3 ended jobs outside the project skipped).
  - Glossary: regimes A / B.
- Results:
  - dt check (a test, no claim):
    - Reference check pass; M1 6 of 6; M2 pass (nve05 −0.0010, nve10 −0.0035, nve10d −0.0031
      meV/atom/ps).
    - M3 inconclusive for both candidates (cut 0.03): 10 R = 1.0166 ± 0.0078 (|R − 1| + 2·SE
      0.0323); 10d R = 1.0157 ± 0.0085 (0.0326).
    - Reported: ou10 had 1859 PT frames and 3450 tautomer frames (ou05 234 and 0; ou10d 181 and
      0). Thermostatted drift 0.0031, 0.0240 and 0.0099 meV/atom/ps (ou05, ou10, ou10d).
  - ID-3: consistent. T = 4, p_excess = 1, p_deficit = 0.09375; 15 seeds, 0 stopped replicas.
    Claim final, negative.
- Decisions (owner, 2026-12-16):
  - Push and r15_neut: "ok, pode dar push e submeter os 3 r15_neut".
  - Production dt (dt check inconclusive):
    - First "opcao 2. 1fs H real.".
    - After the PT part, on the agent's recommendation: "troca para 1 fs com massa D".
    - ADR-0022 and the doc diffs: "ok, pode aplicar e commitar".
  - ID-3 reading, the label "final, negative" and the diffs: "ok, pode aplicar e commitar".
  - Phase-1 cost (≈ 3.0k UA) and configs: "ok, aprovo o custo da fase 1, pode escrever os
    configs".
  - Configs (eq without frames, as the doc's table) and run dirs: "ok, pode commitar e preparar
    os run dirs".
  - Analyses before production: the owner asked to plan the paper's analyses first ("antes de
    submeter precisamos avaliar cuidadosamente quais sao as analises que pretenderemos fazer
    para o artigo").
    - The agent's table: the production protocol (D mass, `massive_ou` τ 100 fs) supports
      structure, speciation, PT populations and energies, and dynamics only qualitatively.
    - Viscosity is out (no trained stress). IR/Raman intensities and NMR shifts would need DFT
      on snapshots.
  - Owner's proposal to run the dynamics protocol from the start ("se vamos ter que fazer a
    dinamica da mesma forma, pq já nao partir direto pra ela").
    - The agent's evidence: at 400 K the pilot reag was still falling at 200 ps and sat 33 eV per
      box above ion and neut. The transient is useless for dynamics. A global thermostat cooled
      the N-H during relaxation (ADR-0018).
    - The agent's proposal: one trajectory per start in two regimes. A runs as configured until
      ID-1 converges; then B uses real masses, 0.5 fs and a weak thermostat.
    - Owner: "ok, pode submeter os 3 jobs da fase 1". The agent reads this as accepting regime A
      now, with regime B to be decided after phase 1.
- Problems:
  - The agent presented the dt options before running the reported PT part of the dt check.
    - The owner first chose 1 fs with real H. The PT part then showed a tautomer only in ou10,
      and the choice changed.
    - Root cause: the agent stopped at M1–M3. Next time: finish every reported item before a
      decision is asked.
  - In chat the agent said the ou10 tautomer lasted "from 1.7 ps to the end". It first appears at
    1.7 ps and is in every frame from 4 ps on. Corrected before the docs.
  - `rm` and `cp` are aliased to `-i` in this shell.
    - The first `cp` of five docs overwrote nothing: the prompt was answered "no", with no error.
    - Fix: `command cp` / `command rm`, then `cmp` after copying.
  - `register_result.py` refuses upper-case names (`dtcheck-r15-t333-2026-12-16`).
  - `pt_events.py events` needs `--replica` for `--kind mlmd`; the first call failed.
  - `RUNS=$(…)` inside an `&&` chain took the exit status of the last loop test, so the chain
    stopped. The scan ran on the second try.
  - A read-only check (the judge table rebuilt from the registered copies through `sed` + `xargs`)
    was denied by the permission check. It was not attempted another way.
  - The previous status block still had both batches in the queue, and the previous end-of-session
    push had not run (6 commits ahead).
- Next:
  - Phase 1 (11789650–11789652): the real speed from the first `mlmd.log` lines. At the end:
    thermo, N-H spread, guards and PT per frame.
  - `docs/analysis-plan.md` and the ADR for regimes A / B (protocol and output of B), before
    phase 2.
  - `extract_species.py` into `src/` with its test, before the phase-1 reading.
  - Owner: `extract_species.py`; 333 K experiments; dynamics in the paper; UA budget; backup
    location.

## 2026-12-16 — sdumont — ID-3 second batch and dt check submitted; production doc approved
- Goal:
  - T333 start check of the 7 new seeds, then the ID-3 second batch.
  - The owner's dt ≥ 1 fs request (dt check).
  - The production doc at 333 K.
- Done:
  - T333 = T400 start check (owner, on neumann): every input of the 7 new seeds reads
    `COORD_FILE_NAME init.xyz`. The sha256 of the 7 T333 `init.xyz` equal the T400 table of
    the handoff and `data/w300pt-starts/SHA256SUMS` (7 of 7). Recorded in the ID-3 doc and the
    handoff (`6bf49a4`).
  - Code, with tests (`cbdef99`):
    - `src/mlmd.py`: optional `masses_amu`, applied to every structure the driver loads.
    - `src/bond_width.py`: intact-pair std and mean, plus `beyond_cut`.
    - Tests: `test_mlmd` 14 OK and `test_bond_width` 3 OK in the MLMD venv; stdlib suite 108
      OK.
  - dt check:
    - Doc `docs/experiments/dt-check-r15reag-T333.md`, reading rule fixed before any run
      (`cbdef99`).
    - 6 configs (`833692b`). 6 jobs submitted at `833692b`: 11788904–11788909.
  - ID-3 second batch:
    - Prepared at `6bf49a4`, deleted, and prepared again at `833692b` so that the recorded
      commit is the driver the jobs run.
    - 18 jobs submitted: 11788923–11788940.
    - r15_neut s1–s3 not submitted (limit of 24 submitted jobs).
  - Production doc `docs/experiments/prod-T333.md`: draft `ca6ac3a`, approval recorded in
    `a9a90ff`.
  - Ledger: 0 rows added (3 ended jobs outside the project skipped).
  - Glossary: D mass, dt check, intact pairs, production phases, x(AlCl4⁻).
- Results: none (no experiment ended this session).
- Decisions (owner, 2026-12-16):
  - ID-3 at once: "nao", the owner asked for a single job first. The agent noted that the
    driver check and the 24 first-batch replicas had already validated the 0.5 fs protocol.
  - Time step: "as simulacoes MLMD devem ser feitas em 1ft de time step ou maior".
    - ID-3 stays at 0.5 fs: "mantenha ID-3 a 0.5ft.".
    - dt check with a 1 fs heavy-H variant: "Escreve doc tod teste de dt."; "inclua a opcao/teste a
      1fs com H pesado.".
    - The dt-check rule (3 % cut, no claim), the two diffs with commit and the recreation of
      the 21 ID-3 run dirs: "ok".
    - Submit the 6 dt-check jobs: "ok, pode submeter os 6 jobs do teste de dt".
  - Stop adding tests and focus on production trajectories: "Nao , vamos parar com tanto
    testes!". The M2 script for the dt check was not written ahead of the data.
  - Submit 18 of the ID-3 second batch: "ok, pode submeter os 18 do ID-3".
  - Production doc: "ok, aprovo o desenho e a regra do doc da produção". That is: direct at
    333 K; three starts; phase 1 of 200 ps; pairwise agreement within 2 SE with SE ≤ 0.02 at two
    consecutive check points. The agent reads ID-1's reuse as included.
  - Owner's question on proton transfer, answered from the record (ADR-0020, ADR-0021, card):
    - PT was studied as a question of model validity.
    - 787 frames of the 333 K AIMD were labelled; 666 of them are in warm300's training, with
      up to 20 per reag run at PT events.
    - There were no rare-event trajectories and no 333 K active learning.
- Problems:
  - The agent told the owner that "54 run dirs" ran at dt ≤ 0.5 fs. The right count is 34
    (55 `run.json`, of which 21 had not run). Corrected in chat; the doc says 34.
  - The first comparison against the handoff table gave "DIFF" for all 7 seeds. Root cause:
    the agent's grep missed the indented table lines. Parsed again: 7 of 7 equal.
  - The first preparation loop wrote to an unset `$TMPDIR`. The redirection failed and
    `prep_mlmd.py` never ran (still 24 dirs). Fix: the session scratchpad.
  - `python -I -m unittest tests.test_mlmd` gave import errors, because `-I` drops the cwd
    from `sys.path`. Fix: `-m unittest discover -s tests -p <file>`.
  - The 21 ID-3 run dirs prepared at `6bf49a4` held only `run.json` and `job.sbatch` and were
    never submitted.
    - They were deleted with `rm` + `rmdir`, under the owner's ok to "recriar".
    - That goes against the glossary convention: a superseded run is moved to
      `runs/_superseded/<run>-<commit>-<reason>`, never deleted.
    - Nothing was lost: they can be rebuilt from the committed configs at `6bf49a4`.
    - Next time: move them to `_superseded`.
- Next:
  - dt check (jobs 11788904–11788909): apply its rule (M1–M3). If 1 fs passes, propose the
    ADR for the production dt.
  - ID-3:
    - Ask to submit r15_neut s1–s3 once the queue has room.
    - Then run `urea_scan.py` + `pt_events.py events` on the 21, as for the first batch, and
      register.
    - Then `pt_events.py judge` on the 15 seeds and the reading. Add to the limits that ID-3
      ran at 0.5 fs and does not certify 1 fs.
  - Production: after both gates, write the configs `prod-r10-T333-{reag,ion,neut}` and submit
    phase 1 (ask first; ≈ 3.0–5.9k UA).
  - Owner: `extract_species.py` (blocks the phase-1 reading); production budget in UA; backup
    location.

## 2026-12-16 — sdumont — ID-3 first batch scanned (no event); pilot energy readout
- Goal: check and scan the 24 ID-3 replicas of the first batch; neutro energy against reag and
  ion (400 K pilot, exploration); `docs/model.md` density note.
- Done:
  - First batch, jobs 11788416–11788439: all COMPLETED 0:0, ended 2026-12-15 21:36–23:44; every
    `mlmd.log` ends "all stages done"; 1001 prod frames each.
  - `urea_scan.py` + `pt_events.py events` on the 24 prods (`runs/w300pt-mlmd-scan/run_scan.sh`,
    2026-12-16, commit `6d1d290`, clean tree). The script refuses any `urea_scan.py` other than
    `345611aa…7835` (the AIMD scan of 2026-11-28) and any `pt_events.py` other than
    `8bebac15…4b65` (sent to neumann). Registered as `results/w300pt-mlmd333-b1-2026-12-16`
    (124 files).
  - Ledger: 24 rows added (3 ended jobs of `pb-mace-store` skipped); `cost_ledger.py sum`: 440.8128
    UA over the 24 jobs.
  - Pilot energy (`runs/pilot-r10-T400-energy/energy.py`, stdlib): registered as
    `results/pilot-r10-t400-energy-2026-12-16`. The script checks that the three runs share
    model sha256 (run2r10m0), float32, L = 29.729979 Å, stages and composition (1512 atoms,
    126 AlCl3 units).
  - `docs/model.md`, Limits: origin of the 333 K density per r (r = 1.0 extrapolated, r = 1.5
    measured, r = 1.3 source TODO).
  - `docs/claims.md` ID-3: jobs and first-batch evidence; experiment doc: first-batch results.
- Results:
  - ID-3 first batch (reported, not judged): every replica of the 8 existing seeds has 0
    events, 0 frames with a ureate or uronium, 0 tautomer frames and 0 flickers, so m_s = 0 for
    all 8 (a_s = 0 for all 8). Cost 18.4 UA per replica on average (estimate was ~25).
  - Pilot 400 K (exploration, no claim), E_pot over prod 100–200 ps, mean ± SE of 5 blocks of
    20 ps (10 blocks of 10 ps):
    - reag −312953.34 ± 0.57 (0.39) eV; ion −312986.52 ± 0.09 (0.12) eV; neut −312987.05 ±
      0.21 (0.15) eV. T 399.50, 400.21, 400.21 K; p 3897, 4119, 4190 bar.
    - neut − ion −0.53 ± 0.24 eV/box (−0.35 ± 0.16 meV/atom); neut − reag −33.71 ± 0.60 eV/box
      (−22.30 ± 0.40 meV/atom); ion − reag −33.18 ± 0.58 eV/box.
    - reag still falling: 20-ps block means from −312921.38 (0–20 ps) to −312954.77 eV
      (180–200 ps), −0.60 eV over the last two blocks; its SE understates the error. From 40 ps
      on, the 20-ps block means of ion span 0.62 eV and those of neut 1.83 eV.
    - Potential energy only (not free energy); equal energy does not mean equal speciation.
- Decisions (owner, 2026-12-16):
  - Scan the first batch: "ok, pode rodar o urea_scan e pt_events".
  - Register (name `w300pt-mlmd333-b1-2026-12-16`, proposed by the agent) and charge the
    ledger: "ok, pode registrar e lançar no ledger".
  - Neutro energy first: "Começa com o item 4"; register it: "ok, pode registrar o item 4".
  - `docs/model.md`: "pode corrigir o model.md, mostra o diff", then "ok, pode aplicar no
    model.md".
- Problems:
  - First run of the scan over 23 replicas: every replica failed, no output. Root cause: `ls`
    is aliased to `ls --color=auto -hF` in the agent's shell, so the run names carried a
    trailing `/` and the output paths were invalid. The 24 bad `MANIFEST.tsv` rows were removed;
    the failed attempt stays in `run.log`. Fix: strip a trailing `/` in the script; use
    `command ls`.
  - `mv` is aliased to `mv -i`: a `mv` waited on a prompt and the agent stopped its own task
    after 600 s. Fix: `command mv -f` on the agent's own files.
- Next:
  - Owner: on neumann, the `COORD_FILE_NAME` grep + `sha256sum` of the 7 T333 starts in
    `/home/eudes/alcl3-urea/runs/aimd-t333-v1/<seed>/` (command in chat 2026-12-16; path from
    the delivery's `export/*.EXPORT.json`).
  - If they equal the T400 starts: prepare and submit the 21 replicas (ask first), then
    `pt_events.py judge` on the 15 seeds and the ID-3 reading.

## 2026-12-15 — sdumont — ID-3: AIMD reference complete, driver check passed, 24 replicas submitted
- Goal: receive the neumann events of the 7 new 333 K seeds; write the ID-3 configs; check the
  driver; submit the first replicas.
- Done:
  - Neumann delivery `w300pt-aimd-t333-v1.tar.gz`: sha256 `dc1de4cc…4470` equals the sender's.
    - It has its line in `data/inbox/SHA256SUMS`, is extracted read-only to
      `data/w300pt-aimd-t333-v1/`, and is registered as
      `results/w300pt-aimd333-neumann-2026-12-15` (47 files).
    - Handoff: `docs/handoffs/2026-12-15-neumann-pt-events-333K.md` (`62fc4ce`).
  - Starts: 15 `init.xyz` copied read-only to `data/w300pt-starts/` (`SHA256SUMS`). For the 8
    existing seeds, the T333 start equals the T400 one.
  - Configs: 46 in `configs/mlmd/w300pt/` (45 replicas plus the driver check), validated by
    `src/mlmd.py` `load_config` (`62fc4ce`).
  - Driver check: job 11788398 (`sequana_gpu_dev`, commit `62fc4ce`), COMPLETED 0:0, 13:57
    wall, 24.6450 UA in the ledger (`a3c649b`).
  - First batch: 24 replicas of the 8 existing seeds, prepared at `a3c649b` and submitted as
    jobs 11788416–11788439 (`sequana_gpu`, 30 min). At the end of the session 1 was running
    and 23 pending.
- Results:
  - ID-3 AIMD reference, fixed before any MLMD output: a_s = 1 for r10_reag, r10_fora, r13_reag
    and r15_reag; a_s = 0 for the other 11 seeds (`docs/experiments/warm300-pt-333K.md`).
    - `pt_events.py`, rerun here, reproduces the 11 delivered events files.
    - The 4 legacy seeds delivered twice give scan CSVs identical frame by frame to those from
      Davi's copy, although their joined trajectories differ by sha256.
  - Driver check (a test, not in ID-3): warm300 loads and runs.
    - 19.7 steps/s for 432 atoms in float64.
    - T 331.8 ± 11.9 K over the second half of prod; conserved-quantity drift −0.0118 eV over
      5 ps.
    - 2:53 of fixed cost before the driver starts.
    - `urea_scan` + `pt_events` read its 1001 prod frames as complete.
- Decisions (owner, 2026-12-15):
  - Write the configs and prepare the check: "pode escrever as configs e preparar o job de
    checagem".
  - Submit the check: "continuemos", given in reply to the agent's question whether to submit
    it.
  - One job per replica, first batch of 24 (recorded in the experiment doc): "ok, pode
    preparar e submeter os 24 jobs".
- Problems:
  - The delivery differs from the request: no `init_check.txt`, `inputs.sha256` or
    `versions.txt`, and 4 legacy seeds came on top. The T333 = T400 start check of the 7 new
    seeds is still open.
  - The README reports that AIMD transfer counts of the new seeds (frame pool, 2026-12-03) were
    known before the ID-3 rule. Those are reference counts, not MLMD outcomes; recorded in the
    experiment doc.
  - The Claude Code session dropped once during the driver check, and its background wait
    died with it.
    - A second VS Code extension host started at about 21:17. The cause was not established:
      SSH or VPN drop, or a window reload.
    - The login-node CPU limit is 1800 s, soft and hard alike.
    - Advice given: `ServerAliveInterval` in the Mac's ssh config, and `caffeinate` on the Mac.
  - `ps -u`/`-U` fails on sdumont17 ("user name does not exist"); `/proc` works.
- Next:
  - The 24 jobs: exit codes, 1001 frames each, `urea_scan` + `pt_events events`, register,
    ledger.
  - The owner's start check (sha256 of the 7 T333 `init.xyz` on neumann), then prepare and
    submit the 21 replicas (ask first).
  - Then run `pt_events.py judge` on the 15 seeds and read ID-3 by the fixed rule.

## 2026-12-15 — sdumont — warm300 arrives: ADR-0021, claim ID-3 rule fixed, neutro scanned
- Goal: close the neutro run; receive Davi's new model; check the start boxes; fix the rule of
  the 333 K proton-transfer test.
- Done (all in the end-of-session commit; no job submitted):
  - Neutro job 11761928: COMPLETED 0:0, ended 2026-12-03 07:36:09 on sdumont8083, all stages
    done (prod 200 ps, step 400000).
    - Ledger: 1450.0211 UA. The 400 K pilot is 4277.2766 UA over 11760903, 11760904 and
      11761928.
  - Urea scan of the neutro eq and prod: `results/urea-scan-neut-2026-12-15` (10 files).
  - warm300 received from Davi, `alcl3_t333_warm300_model_2026-12-15.zip` (sha256
    `10aafd9b…7d13`):
    - its line in `data/inbox/SHA256SUMS`;
    - extracted read-only to `data/models/t333_warm300_m0/`, byte-identical to the zip;
    - model `91d2214d…ce58`, equal to the card;
    - handoff with the card verbatim: `docs/handoffs/2026-12-15-davi-model-warm300.md`.
    - This closes the Now task "item 2 of ADR-0020". The 333 K AIMD requested on 2026-11-28 were
      run (card), but no neumann handoff for them reached this repo.
  - ADR-0021: warm300 replaces run2r10m0. The model choice of 0015 is superseded, and the index,
    `docs/model.md` and the CLAUDE.md model lines are updated.
  - `docs/experiments/warm300-pt-333K.md`, with claim ID-3 pending.
  - `src/pt_events.py` (events, plus the ID-3 reading rule; stdlib only) with 19 tests
    (`tests/test_pt_events.py`). Suite: 106 tests OK, 27 skipped without numpy.
  - a_s of the 8 existing 333 K seeds: `results/w300pt-aimd333-local-2026-12-15` (12 files).
  - Request so the owner runs the events of the 7 new seeds on neumann:
    `docs/handoffs/2026-12-15-request-neumann-pt-events-333K.md`. Scripts are pinned by sha256:
    urea_scan `345611aa…`, pt_events `8bebac15…`.
  - Boxes:
    - SDumont has only r = 1.0: reagentes, ionico, neutro (v2; tarballs and PDBs match their
      sha256).
    - No 1512-atom box for r = 1.3 or 1.5 here or in any handoff.
    - neumann cannot be reached from SDumont; the owner has the command to check it.
- Results (exploration, no claim):
  - Neutro: no frame with a transfer in eq (41 frames) or prod (20001 frames). No tautomer,
    ureate or uronium at any time; all 126 ureas O-bound at the end.
    - At most 3 free ureas; at least one in 2783 of the 20001 prod frames.
    - Mean free ureas per 40 ps block: 0.13–0.19.
  - The 8 existing 333 K AIMD have no PT frame, so a_s = 0 for all. Davi's 8 run2r10m0 MLMD at
    333 K have no frame with a transfer either (`results/urea-scan-2026-11-28`).
- Decisions (owner, 2026-12-15):
  - Register, extract and write the handoff: "pode registrar, extrair e criar o handoff".
  - ADR-0021 and the ID-3 rule: "ok, aprovo a ADR-0021 e a regra de leitura". Design items 1–5
    (thermostat exception included) were asked together and are read as approved.
  - `docs/model.md` and CLAUDE.md: "ok, pode aplicar no model.md e no CLAUDE.md".
  - The owner runs the event scripts on neumann himself: "vou rodar os scripts no neumann e te
    mando os JSONs".
- Problems:
  - The first neutro scan exited 1 with an empty log. Cause: `set -u` came before
    `source /etc/profile`, which reads unset variables. Moved after the module load, then rerun.
  - Both analyses ran on a dirty tree (session docs and the untracked `src/pt_events.py`). The
    code is pinned by sha256 in each MANIFEST, with git status saved, not by commit.
  - The card says the owner found "spurious" transfer in 333 K MLMD of run2r10m0. No such run
    exists in this repo, and Davi's 8 show none (open item).
  - The first zip the owner named (`alcl3_mlmd_rdf_run2round10model0_2026-11-19.zip`) was
    run2r10m0 itself; resolved.
  - The committee question (m1/m2 of run2r10m0) left the status block: warm300 is a single
    model.
  - CLAUDE.md is over its ~160-line guideline.
- Next:
  - The neumann tarball: check it, register it, then a_s of the 7 new seeds.
  - ID-3 configs and a driver check on one AIMD box; propose the job packing (ask first).
  - Neutro energy against reag and ion.

## 2026-12-02 — sdumont — Neutro running; hybrid proton-transfer check: rule fixed, request saved
- Goal: check the neutro MLMD; prepare the hybrid-functional check of ADR-0020 item 2.
- Done:
  - Neutro job 11761928 started 2026-12-02 17:55:23 on sdumont8083, 4.4 days after submission
    (2026-11-28 07:39:52). `mlmd.log`: model sha256 checked; FIRE 891 steps, converged; `eq` done
    at 18:18:00; prod running (15.39 ps at 19:19).
  - Urea scan (`src/urea_scan.py`, outputs in the scratchpad, not registered) of the neutro `eq`
    (41 frames) and of its prod up to 6.7 ps (668 frames).
  - Five proton-transfer events located in Davi's AIMD copy with scratch scripts (not
    registered): `docs/experiments/hybrid-pt-check.md`, pending claim ID-2 in `docs/claims.md`
    (`efffafd`); missing-data rule confirmed (`2ad118e`); request
    `docs/handoffs/2026-12-02-request-neumann-hybrid-pt-check.md`.
- Results (exploration, no claim):
  - Neutro `eq`, 1–2 ps: T 402.2 ± 7.5 K (383–421 K), pressure 7.43 ± 0.91 kbar (readout only;
    reag 6.4, ion 5.9 kbar at the same stage); no STOPPED.
  - Neutro urea scan: no frame with a transfer in `eq` or in the first 6.7 ps of prod; all 126
    ureas O-bound at the end of both; up to 3 free ureas at some prod frames.
  - The AIMD transfers cross short N-H...O bonds (N...O about 2.5 Å; N-H ≈ O-H ≈ 1.3 Å at the
    crossing). Later the proton moves on between urea O atoms (H350 of T400 r10_reag on O219 at
    frame 500, on O275 at frame 1000; 3.7–6.1 Å from its donor N by frames 500–1000).
- Decisions (owner, 2026-12-02):
  - ID-2 reading rule as proposed ("ok, pode criar o experiment doc e salvar o pedido").
  - Missing-data rule ("confirmo a regra de dados faltantes").
- Problems:
  - The neutro waited 4.4 days in the queue; it started about 2.4 days after the Slurm estimate
    (2026-11-30 09:14).
  - Nine ended and one pending job outside the project (`pb-mace-store`, the owner's other
    project): not in this ledger.
- Next: neutro end (about 2026-12-03 07:30): registered urea scan, ledger, energy against reag and
  ion; the owner sends the two requests to neumann and answers their open items.

## 2026-11-29 — sdumont — Neutro job still queued; partition check
- Goal: check the neutro MLMD.
- Done: queue and partition check; no code or run change.
- Results:
  - Job 11761928 PENDING (Priority) since 2026-11-28 07:39; no output yet. Slurm start
    estimate 2026-11-30 09:13:55 at 05:56 (it was 2026-11-29 13:45 on 2026-11-28), N/A at 06:00.
  - sequana_gpu: 83 nodes; 62 allocated, 4 mixed, 1 idle, 16 drained or down; 144 jobs
    pending, 102 of them with a higher priority than ours (15366: QOS 13500, fairshare 1004,
    age 662, partition 200); 12 running, several of 4–16 whole nodes.
  - Partitions: sequana_gpu_long has the same 83 nodes and the same priority tier (20), so no
    gain; sequana_gpu_dev has tier 40 but a 20 min limit; CPU partitions would run MACE far
    slower (not benchmarked). sequana_gpu is the right partition; the request (1 GPU, 6 CPUs,
    32 GB) is already minimal.
- Decisions: none. Agent's recommendation: wait. The option of cancelling and resubmitting
  with a 16 h limit (easier backfill, loses the queue age) is pending with the owner.
- Problems: a crowded GPU partition with 16 nodes drained or down.
- Next: neutro start checks when it runs; the owner's pending items.

## 2026-11-28 — sdumont — Neutral start submitted; urea scan; target temperature 333 K (ADR-0020)
- Goal: take in the neutral box, make the urea count a tested tool, trace the proton transfer
  through the training data, settle the temperature.
- Done:
  - Neutral box from neumann (`docs/handoffs/2026-11-28-neumann-neutro-box.md`): tarball sha256
    `6a919bab…` checked on the owner's Mac and here, PDB `1a2291b7…` = MANIFEST = handoff;
    extracted read-only to `data/boxes/mlmd-boxes-r1.0-neutro-v2/`; inbox `SHA256SUMS` line.
  - Config `pilot-r10-T400-nvt-neut.json` (seed 3), pilot doc for three starts, CLAUDE.md boxes
    line (`984537c`); `runs/pilot-r10-T400-neut` prepared at `984537c`; job 11761928
    submitted (PENDING at the end of the session).
  - `src/urea_scan.py` + 5 tests (`5881c32`); 87 tests OK with the login python3 and the venv.
  - Scan of 125 trajectories (pilot, superseded, setup check, Davi's AIMD copy, Davi's MLMD)
    and of the 44 available start structures of the 15 AIMD compositions:
    `results/urea-scan-2026-11-28` (344 files, `--check` OK).
  - m0 against the DFT labels of the 138 round-10 validation frames:
    `results/valid-reactive-check-2026-11-28` (7 files, `--check` OK).
  - ADR-0020; request for the 333 K AIMD (`docs/handoffs/2026-11-28-request-neumann-aimd-333K.md`).
- Results (exploration, no claim):
  - Neutral box: census 126 × AlCl3(ur); neumann contacts PASS; min distance 1.018 Å (N-H);
    CPU single point (float64) E/atom −206.9495 eV, max |F| 2.71 eV/Å (reagentes −206.8460,
    4.05; ionico −206.9075, 3.02).
  - Urea scan: no trajectory with at most one free urea has a transfer; every reag start at
    400 and 450 K has one (AIMD, Davi's MLMD, our MLMD); r10_fora has 10–11 free ureas but a
    transfer in 2 AIMD frames only: free urea is necessary, not sufficient. Pilot reag prod:
    19 776 of 20 001 frames, up to 6 ureates and 6 uroniums, free ureas 80 → 36; ion: none.
  - Start structures: only r13_reag has a transfer, born at step 201 of its GEO_OPT (99 of 300
    frames) and kept in its AIMD start; all others clean. Our reag `eq`: transient transfers
    from frame 11 (4 of 41 frames); prod frame 0 clean.
  - AIMD design (dataset report 2.4): 333 K only ion/ionA/ionB/mist (8 runs), 400 K all 15,
    450 K reag/neut/fora (7); same `init.xyz` per seed at every temperature. Train + valid
    frames 431 / 501 / 421 (333 / 400 / 450 K); with ≥ 2 free ureas 0 / 163 / 320; with
    transfer 0 / 132 / 168. Active learning: 1 walker per (T, r), 20 ps, started "from any
    speciation there", 12 labels per system and round, 10 rounds (`configs/al/alcl3_al.yaml`).
  - m0 on validation frames (no transfer / transfer): |ΔE| 0.30 / 0.38 meV/atom; force RMSE
    (RMS over frames) 32.4 / 42.6 meV/Å; H on N 24.1 / 31.1; H on O 80.2 meV/Å (27 frames,
    28–225). No 333 K frame with a transfer.
  - 333 K in Carrasco-Busturia 2021 is the temperature of the density used (Liu 2017); their
    runs are at 300 K.
- Decisions (owner, 2026-11-28; verbatim in the docs named):
  - Neutral start as third start (pilot doc); submit it ("ok, submete o neutro").
  - Urea scan into `src/` and run ("segue com a copia e com o scan"); register both analyses
    and rerun the start-structure check with a manifest.
  - ADR-0020: target 333 K; seven AIMD at 333 K on neumann with PBE-D3 and r13_reag as it is;
    hybrid check in parallel; 333 K weight on the training side; m0 for exploration only.
  - 450 K ionic seeds: optional, later (owner's "ok" read as approval of the recommendation).
- Problems:
  - `~/.bashrc` (lines 97–102) puts `mace_env/lib` first in `LD_LIBRARY_PATH`: on the login
    node the module python loads the conda libpython and torch fails ("failed to parse
    CPython sys.version"). Jobs are not affected (`--export=NONE`, no `$HOME`). Workaround:
    `env -i HOME=<empty> bash -l` + `module load`. The file is the owner's; not changed.
  - `01_geo/r15_ionB` has no packed `init.xyz` (manifest row marked MISSING); the r10_reag
    GEO_OPT stopped at 300 steps without "OPTIMIZATION COMPLETED".
  - Liu et al. 2017 not found online: its temperature range is unknown.
  - The session ran about two hours of decisions before this log.
- Next: neutro job (start checks; at the end, urea scan of its prod and ledger); the owner sends
  the 333 K AIMD request; item 2 choices, then the request to Davi.

## 2026-11-28 — sdumont — Carrasco-Busturia 2021 read; neutral start box requested
- Goal: read the AIMD paper the owner supplied and follow up on a neutral start for the pilot.
- Done:
  - Read Carrasco-Busturia et al., ChemSusChem 14, 2034–2041 (2021), doi:10.1002/cssc.202100163
    (PDF from the owner, not stored in the repo).
  - Densities of the AIMD boxes from the composition and L in Davi's AIMD `manifest.csv`.
  - Mean potential energy of the two phase-1 runs from `prod.thermo.csv` (store only).
  - Searched for a 1512-atom neutral box (repo, store, legacy `alcl3_urea_data`, Davi's
    `data/`): none. Only the 432-atom AIMD seed r10_neut exists
    (`data/setup-check/r10_neut.T400.init.xyz`, legacy `01_geo/r10_neut`).
  - Census (scratch script, neumann criterion) of that seed: 33 × AlCl3(ur) + 1 × Al3Cl9(ur)3;
    AIMD T400 r10_neut frame 1000: 36 × AlCl3(ur). The script gave 63 + 63 on the v2 ionico box.
  - Drafted the box request for neumann (chat): `r1.0_neutro.pdb`, 126 × [AlCl3(urea)],
    1512 atoms, L = 29.729979 Å, the v2 recipe (Packmol, contacts check, MANIFEST with sha256).
- Results:
  - Paper: VASP, PBE + vdW-DF (Langreth–Lundqvist), 400 eV, Γ, NVT Nosé–Hoover, dt 1 fs;
    168–224 atoms; 1.5:1 and 1:1; 1000 K, then 300 K; 120–161 ps.
    - No mention of protons, N-H or HCl; the final speciation (Table 2) lists only species with
      intact urea. The 1:1 reactants approach was dropped ("all three random seeds
      investigated yielded chemically unstable species", not described); several 1.5:1
      reactant seeds were dropped for "chemically unstable chloroaluminate clusters".
    - Census criterion identical to ours (radii, Cl only to Al); code
      github.com/DavidCdeB/ChemReact.
    - 1.5398 g/cm³ for 1:1 is an extrapolation of the 1.2–1.5:1 densities of Liu et al.,
      J. Mol. Liq. 247, 57 (2017); 1.5921 g/cm³ for 1.5:1 is measured (333 K).
    - 1:1: neutral [AlCl3(ur)] (P4) below ionic [AlCl2(ur)2]+ + [AlCl4]- (P5), 0.311 against
      0.338 eV per urea (their Eq. 10); neither reacts in about 120 ps.
    - Two reactant starts (R1, R2, 1.5:1) ended at different compositions with flat last
      20 ps; the authors say convergence needs "well beyond nanoseconds".
  - AIMD box densities: r10 1.5399 (the extrapolation), r15 1.5922 (Liu, measured), r13
    1.5711 g/cm³ (source not checked).
  - Phase 1, mean potential energy reag − ion: +34.12 eV (100–150 ps), +32.25 eV
    (150–200 ps) = 255.9 meV per urea, 21.33 meV/atom; reag still falling (−1.84 eV between
    the blocks), ion flat. Model test energy error: 0.55 meV/atom (`docs/model.md`).
- Decisions:
  - Owner 2026-11-28: "vamos tentar 2", a neutral [AlCl3(urea)] start for the pilot. The owner
    expected a box ("Acho que já temos a caixa 1.1"); only the 432-atom seed exists. The agent
    recommended a 1512-atom box from neumann with the v2 recipe, rather than the 432-atom seed
    (other size) or a 2×2×2 replica (3456 atoms). Owner's answer pending, as is whether the
    neutral start is a third start or replaces one.
- Problems:
  - The scratch scripts of the previous session were in sdumont17's `/tmp`; this session ran
    on sdumont18, where they are not visible (the scratchpad is node-local).
  - 1.5398 g/cm³ is an extrapolation, not a measurement; ADR-0019 and the neumann handoff call
    it "experimental".
- Next: the owner takes the box request to neumann; when the box arrives: inbox + sha256, a
  line in the pilot doc, config `pilot-r10-T400-nvt-neut.json` (seed 3), `prep_mlmd.py`, ask
  before submitting; note the density origin in `docs/model.md` (diff first).

## 2026-11-28 — sdumont — Pilot phase 1 done; urea proton transfer in the reag start, also in the AIMD
- Goal: check the phase-1 rerun, the N-H spread, and the cause of the broken N-H pairs.
- Done:
  - Phase-1 rerun jobs 11760903 (reag) and 11760904 (ion): COMPLETED, exit 0, DONE, no
    STOPPED, model sha256 checked at start, one 24 h segment each (elapsed 13:31:06 and
    13:09:14). Ledger 1432.9433 + 1394.3122 UA.
  - Registered `results/pilot-r10-t400-phase1-{reag,ion}` (6 and 5 files, `--check` OK).
    `prod.thermo.csv` (2.7 MB, over 1 MiB) stays in the store.
  - `src/bond_width.py` on the reag `prod.xyz` (`prod.bond_width.json`, registered).
  - Proton-transfer diagnosis with scratch scripts, not in the repo, so the numbers below are
    not registered. Data: our prod runs, the first phase 1, the setup check, and Davi's area
    (read-only): the AIMD copy `data/raw/alcl3_urea/dataset_AlCl3urea_AIMD/`, his 30 MLMD
    `runs/rdf/alcl3_urea/run2r10m0/`, and the round-10 `train.xyz` / `valid.xyz`.
  - Our model is Davi's `runs/al/alcl3_al/run2/round_010/train/member_0/m0_stagetwo.model`
    (sha256 starts `ff0e4578c01c`). Committee siblings `m1_stagetwo` (`980e067d8e27…`) and
    `m2_stagetwo` (`133f7c53c1bb…`): prefixes only, full hashes not recorded.
  - Literature search; sources below.
- Results (exploration, not judged):
  - Temperature, second half: `eq` 399.1 ± 7.2 K (reag), 403.8 ± 7.8 K (ion); prod
    399.5 ± 8.3 K (reag), 400.1 ± 8.3 K (ion, up to 191 ps). 8.58 and 8.76 steps/s.
  - N-H spread, reag prod: `bond_width.py` std 0.38–0.56 Å per 40 ps block. This is not a
    temperature: the frame-0 pairs break when H moves. Intact pairs: 0.030–0.031 Å (frames
    0–20000, every 5000), as in the thermostat check (0.0285, 0.0298 Å).
  - Urea proton transfer (glossary). Reag prod: from frame 4 (40 fs), in 19 776 of 20 001
    frames, up to 6 pairs; 4 ureates and 4 uroniums from 50 ps on, none reverses. Ion prod:
    0 of 20 001 frames. First phase 1, reag: 7 pairs, already at the prod start; ion: 0.
    Setup check (r10_neut, 5 ps): 0.
  - Mechanism, last frames: every 3-H urea bonds Al through N and O, and every 5-H urea is
    free. The same holds in AIMD T400 r10_reag (frame 1000). Free ureas: reag 80/126 at the
    prod start and 32 (+4 uronium) at 200 ps; ion 0/126 (all O-bound at 200 ps).
  - AIMD, 30 runs: transfer in all six `reag` starts (T400/T450 × r10/r13/r15, up to 3
    pairs) and in 2 frames of T400 r10_fora; none in ion, neut or mist. Free ureas in the
    AIMD: reag 21/36, fora 10–11, ion and neut 0.
  - Davi's MLMD (30 runs, 5 ps): transfer in 10 of the 60 eq/prod files, all `reag`.
    Committee `sigma_max` in the reag runs is the same with and without O-H frames
    (T400 r10_reag median 0.0149 and 0.0148 eV/Å); medians of the reag runs 0.0128–0.0189 eV/Å,
    against 0.0067 (T400 r10_neut) and 0.0065 (T400 r10_ion).
  - Training data (round 10, member 0), DFT-labelled frames with these species: 235 MLMD and
    35 AIMD-reag frames in train, 23 and 7 in valid.
  - Literature: nothing found that reports or excludes proton transfer in AlCl3:urea. The one
    AIMD of the system, Carrasco-Busturia et al., ChemSusChem 14, 2034 (2021),
    doi:10.1002/cssc.202100163, was read as an abstract only (cluster exchange, AlCl4-; no
    protons in the abstract). Precedents: Brønsted acidity induced by Lewis-acid coordination
    (Dalton Trans. 2017, c7dt00777a); urea's most basic site is O; PBE-D3 spurious proton
    transfer in acid–base co-crystals (LeBlanc et al., Angew. Chem. 2018,
    doi:10.1002/anie.201809381).
- Decisions:
  - Owner 2026-11-28: census on the neumann trajectories and DFT single points on hold
    ("esqueça 1 e 3 por enquanto"); focus on the comparison with Davi's runs and on the
    literature.
  - Owner's idea, to drop these events from the dataset and retrain: the agent advised
    against. The events are not rare; the MD still visits those configurations, so the model
    would extrapolate there; the AIMD comparison would break; dropping data for its outcome
    is selection bias; training is out of scope (ADR-0015). Alternative: test the transfer
    with a hybrid functional, then Δ-learning or fine-tuning if needed. Owner: no decision yet.
  - Register the phase-1 small files now (owner: "Registrar agora").
- Problems:
  - `bond_width.py` assumes the frame-0 bonds stay intact; with proton transfer its std is
    not a thermometer. Fix proposed (pairs beyond the cut reported apart, std of intact
    pairs), not applied.
  - The Slurm start estimate (2026-11-28 07:35) was about 26 h late: the jobs started
    2026-11-27 05:07 and 10:15. The end estimate in the 2026-11-27 entry is wrong.
  - Scratch scripts and their outputs live only in the scratchpad.
  - The proposed committee check (m1/m2 on our frames) conflicts with ADR-0015 ("No
    committee: member 0 only"); it needs a new ADR and the owner's ok. Reading the
    `sigma_max` Davi logged is not a use of the committee here.
  - Fetches refused (ChemRxiv, Wiley, Southampton eprints: 403; PubMed: cookies).
  - Free urea differs between the starts after 200 ps (reag 32, ion 0): the urea binding has
    not converged, and the phase-2 reading rule must count free urea, ureate and uronium.
- Next: urea scan into `src/` with a test (diff first); committee check once a new ADR
  allows it; the owner reads the Carrasco-Busturia full text; decision on the
  dataset idea; reading rule for phase 2.

## 2026-11-27 — sdumont — First phase 1 superseded (NPT expanded the boxes), ADR-0019 NVT, rerun submitted
- Goal: read the first pilot phase 1 and continue the pilot.
- Done:
  - First phase 1, jobs 11759186 (reag) and 11759187 (ion): COMPLETED, exit 0, all stages
    done, no STOPPED. Ledger 1646.5333 + 1624.3028 UA (`45ca01d`).
  - ADR-0019 (NVT at 1.5398 g/cm³, no NPT) supersedes ADR-0016 and the NPT stage of
    ADR-0018. Configs `pilot-r10-T400-nvt-{reag,ion}.json`; the first phase-1 run dirs
    moved to `runs/_superseded/` (`45ca01d`).
  - Phase-1 rerun prepared at `45ca01d` and submitted 2026-11-27 03:48: jobs 11760903
    (reag), 11760904 (ion), PENDING (Priority), Slurm start estimate 2026-11-28 07:35.
    Run records checked this session: commit, config, box (`MANIFEST.csv`) and model sha256
    match; stages min / eq / prod, all at L = 29.729979 Å.
  - This log: the 03:47 session ended without `/end-session`.
- Results:
  - First phase 1 (exploration, not judged; pilot doc, First phase 1): `eq` pressure at
    1.5398 g/cm³ 6.4 ± 1.1 kbar (reag), 5.9 ± 1.2 kbar (ion); the NPT took the boxes to
    1.0869 g/cm³ (reag, still falling) and 1.2365 g/cm³ (ion), mean of the last 25 ps. Two
    volumes, two states: the pilot question is ill-posed on these runs (ADR-0019).
  - Rerun length estimate: ≈ 13.8–14.0 h per start, one 24 h segment, no resubmission.
    Rate from the first phase-1 `eq` stage at the same density: 8000 steps in 969 s (reag)
    and 984 s (ion), 8.26 and 8.13 steps/s. End ≈ 2026-11-28 21:30 if the start estimate
    holds.
- Decisions:
  - ADR-0019 (owner, 2026-11-27: "ok, vamos seguir sua recomendacao").
  - Rerun submission: the owner's ok was given in the 03:47 session; its wording was not
    recorded. Owner in this session: "submetemos nova rodada de jobs ... Estao submetidos".
- Problems:
  - The 03:47 session ended without `/end-session`: `45ca01d` unpushed, no journal entry,
    status block and pilot doc stale ("Rerun: not yet submitted"). Fixed by this log.
  - First phase-1 dirs moved to `runs/_superseded/pilot-r10-T400-{reag,ion}/` without the
    `-<commit>-<reason>` suffix of the glossary convention; left as is (ADR-0019 and the
    pilot doc cite these paths).
  - `bond_width.py` not run on the first phase-1 frames (superseded); it moves to the rerun.
- Next: when the rerun starts, the model sha256 line in `mlmd.log`; then the `eq` end
  (temperature, no STOPPED), production, `bond_width.py` on the prod frames, ledger at the
  end; then the reading rule for phase 2.

## 2026-11-25 — sdumont — Setup accepted, LAMMPS no, ADR-0018, pilot phase 1 submitted
- Goal: close the setup and thermostat checks, decide the engine, start the pilot.
- Done:
  - Thermostat check D (job 11758822) entered in the ledger (41.9583 UA) and its doc.
  - Setup-check repeat on run A (RDF `r10_neut.T400.mlmd-setupcheck-v2`); `f7051c5`.
  - LAMMPS benchmark: model converted with `mace_env` (sha256 f64 `2eb828f8…`, f32
    `22728c15…`); login-node CPU single point equal to ASE within 1.5e-12 eV/atom;
    `src/lammps_bench.py` (+3 tests), `src/lammps_bench.sbatch`, doc with its rule
    (`f7051c5`). Job 11759180 failed (all `lmp` rc 127: `libcudart.so.11.0` not found);
    fixed in `f78bc43` (CUDA 11 runtime path, recorded in `sdumont.yaml`); job 11759182
    COMPLETED. Ledger 4.6522 + 20.1694 UA.
  - `0577a54`: ADR-0018 and configs `pilot-r10-T400-ou-{reag,ion}.json`; the Bussi runs
    prepared at `3540181` moved to `runs/_superseded/`; pilot phase 1 submitted: jobs
    11759186 (reag), 11759187 (ion), running since about 05:59.
  - 82 tests OK with the venv.
- Results:
  - Setup check v2: **FAIL** by its rule (N-H passes; Al-Al and Cl-H peak positions, C-O
    4.10 errors, mean T 405.07 K fail); accepted by the owner.
  - LAMMPS benchmark: **no** (`runs/lammps-bench/report.json`): 1.848 / 2.042 steps/s in
    f64 / f32 against ASE 6.130 / 8.934; energies and forces match (1.7e-12 eV/atom,
    8.5e-11 eV/Å).
- Decisions (owner, 2026-11-25):
  - Run A as the setup-check repeat ("segue"); setup accepted despite its fail ("Aceita
    já"), recorded in the setup-check doc with the agent's justification.
  - LAMMPS benchmark with the 2× limit ("OK"), and its rerun after the library fix ("ok").
  - Engine stays ASE; thermostat `massive_ou` for equilibration and production (ADR-0018:
    "sigamos então com ASE e vamos submeter os dois inícios").
  - GROMACS NNPot (owner's collaborator): the agent read the nightly docs (2027.0-dev):
    full-system NN and pair lists exist, no MACE wrapper, the 2027 I/O format breaks older
    exports, not built on SDumont; evaluated in parallel for production once the
    collaborator sends numbers and the wrapper.
- Problems:
  - Job 11759180: compute nodes do not read `$HOME`, hence not the profile that adds the
    CUDA 11 runtime used by the own LAMMPS build.
  - Results of the three checks not registered: the owner has not named the globs.
- Next: check the pilot's `eq` end (log, temperature, no STOPPED), then NPT volume and
  production; N-H spread on phase-1 frames; register the checks once the globs are named.

## 2026-11-24 — sdumont — Setup-check fail diagnosed; thermostat check inconclusive (A holds)
- Goal: find the cause of the setup-check fail before the pilot.
- Done:
  - Push of `252340d`, `3540181`, `f669c2c` (the previous session's push had not run).
  - Diagnosis, read-only (session scratchpad scripts; Davi's run dir read, not changed):
    same `init.xyz` potential energy in both runs (−89435.083640 vs −89435.083638 eV);
    model N-H curvature 40.5–41.9 eV/Å² in four frames, expected spread at 400 K
    0.0289–0.0294 Å; Davi's driver (`aimd_replay.py`, `f2b50475cb51`) uses the same
    `ase.md.bussi.Bussi` + `FixCom` in production; AIMD N-H peak 111.2 between Davi's MLMD
    104.8 and ours 118.7 (owner's ok to read Davi's AIMD RDF copy).
  - `9e87a3f`: stage kinds `massive_ou` and `nve` in `src/mlmd.py` (+3 tests),
    `src/bond_width.py` (+2 tests), thermostat check doc with its rule and 4 configs;
    79 tests OK with the venv.
  - Thermostat check jobs 11758819 (A, Bussi), 11758820 (B, NVE), 11758821 (C, massive_ou):
    COMPLETED 0:0, 871–903 s; ledger 25.6461 + 26.5000 + 26.5883 UA. Job 11758822 (D,
    Bussi at 0.25 fs) running at the end of the session.
- Results: thermostat check **inconclusive** by its fixed rule: A holds (last-ps N-H spread
  0.0280 Å ≥ 0.0275), B 0.0304, C 0.0293; all starts 0.0296 Å
  (`docs/experiments/thermostat-check-r10neut-T400.md`). Davi's cooling is not reproduced;
  with his equilibration, our global-Bussi production keeps the expected spread.
- Decisions (owner, 2026-11-24, "ok para tudo"): push; thermostat check A–D with the two new
  stage kinds; reading Davi's AIMD RDF copy.
- Problems:
  - In this interactive shell `LD_LIBRARY_PATH` starts with `mace_env/lib` (from the profile)
    and `module load` is unavailable, so the venv's python loaded conda's libpython and
    `import mace` failed (pandas/platform). Fix used: `env -i HOME=$HOME USER=$USER TERM=dumb
    bash -l -c "module purge; module load python/3.10.16_sequana; ..."`. Jobs are not
    affected (`--export=NONE`, `module purge`).
  - Writes to the session scratchpad fail from that clean login shell; outputs went to the
    run dirs.
  - A's N-H spread dips to 0.0265 Å in block 3 and returns: 1 ps block values fluctuate more
    than the rule's threshold assumed. B (NVE) heats to 467.84 K mean as the start relaxes:
    a weaker control than planned.
- Next: owner's ok on run A as the setup-check repeat (RDF + `rdf_compare.py`, the
  setup-check rule); D's numbers; the pilot's equilibration thermostat (proposal:
  `massive_ou` for the ramp); register both checks' outputs.

## 2026-11-24 — sdumont — Smoke passes, setup check fails, pilot phase 1 prepared
- Goal: read the smoke + bench; run the setup check; set up the pilot's first 200 ps.
- Done:
  - Smoke + bench job 11758464 (`sequana_gpu_dev`, sdumont8090, 368 s, COMPLETED 0:0):
    all 5 checks true; driver rc 3 then 0; GPU peak 4.72 GB (float64) and 2.38 GB
    (float32); NVT 6.13 / 8.93 steps/s (float64 / float32) = 0.265 / 0.386 ns/day at
    0.5 fs; NPT 3.19 / 4.66 steps/s; float32 − float64: ΔE −0.80 / −0.78 meV/atom
    (reagentes / ionico), max |ΔF| 1.4e-4 eV/Å. Ledger: 10.8356 UA.
  - `252340d`: `scripts/prep_mlmd.py` accepts upper case in run names (`T400`, the
    CLAUDE.md convention); test `test_run_name`.
  - Setup check job 11758552 (`sequana_gpu`, sdumont8053, 14 min 05 s, COMPLETED 0:0) from
    `runs/setup-r10neut-T400/` at `252340d`; RDF (`rdf.py`, sha256 `7c710bba…`) and
    `rdf_compare.py` run. Ledger: 24.8806 UA.
  - `3540181`: pilot phase 1 (configs `configs/mlmd/pilot-r10-T400-{reag,ion}.json`, doc
    updated, ADR-0016 barostat accepted), test `test_extend_after_done_equals_planned`;
    74 tests OK with the venv. `runs/pilot-r10-T400-{reag,ion}/` prepared at `3540181`,
    not submitted.
- Results: setup check **FAIL** by its fixed rule
  (`docs/experiments/setup-check-r10neut-T400.md`): N-H g at the peak +13.9 on 104.8
  (8.1 errors), Cl-H peak −0.06 Å, production mean T 394.69 K (rule: 400 ± 5 K); the other
  8 pairs pass.
- Decisions (owner, 2026-11-24, "ok"):
  - Pilot in two phases: phase 1 = 200 ps of production, exploration, never judged; it
    sizes the reading rule; phase 2 = the extension, judged; rule and pending claim ID-1
    fixed between the phases. Owner asked for 200 ps first ("não faça um teste inicial com
    1ns ... 200ps"), generous frames and a possible extension; agent's justification:
    deciding the use of data after seeing them breaks ADR-0013.
  - Pilot dtype float32: max |ΔF| about 200× below the model's test force error
    (31.7 meV/Å), 1.46× faster. Both starts. Frames every 10 fs in production.
  - Ramp and minimiser values of the pilot draft; Berendsen parameters of ADR-0016
    (status line updated).
  - Run-name fix in `prep_mlmd.py`.
- Problems:
  - Setup check fails. Agent's hypothesis: the N-H stretches are still cold after a 1 ps
    global-Bussi equilibration (N-H bond-length std 0.0248 → 0.0254 Å across the five 1 ps
    production blocks); Davi equilibrated with a massive CSVR. Not tested. The pilot's
    pre-production also uses global thermostats (Bussi ramp, Berendsen NPT).
  - `python3` on PATH is `mace_env`'s: stdlib scripts are called with `/usr/bin/python3`
    (3.6.8). This session's first `session_facts.py` and `cost_ledger.py` calls ran under
    `mace_env` (stdlib only; output unaffected).
  - `cp` is `cp -i` in this shell: a non-interactive `cp` over an existing file does
    nothing; use `/bin/cp -f`.
- Next: owner decides the fix for the setup check (proposal: per-atom Langevin
  equilibration, setup check v2); then pilot phase 1 (re-prep if the protocol changes).

## 2026-11-24 — sdumont — Env 0.3.16 ready, ledger in UA, smoke job submitted
- Goal: finish the env with mace-torch 0.3.16; UA conversion in `cost_ledger.py`; GPU
  smoke + benchmark on the 1512-atom box.
- Done:
  - Env build job 11758427 (`sequana_cpu`) COMPLETED in 6 min 15 s: "lock: identical";
    torch 2.11.0+cu126 | mace-torch 0.3.16 | ase 3.29.0 | numpy 2.2.6 | cuda build 12.6.
    Tests with the venv: 70 OK, then 72 OK after this session's changes.
  - `92f72b7`: `cost_ledger.py` unit UA (ADR-0017), `sdumont.yaml` `cost.unit: UA`, two
    new tests. Dry run on job 11613155 (another project, 1 GPU, 12 cores): 5.1333 UA
    (165 s × 112 / 3600). Job 11758427 recorded: 0.4167 UA.
  - `92f72b7`: `src/smoke_bench.py` writes `report.json` after each of its 7 stages with
    the elapsed time and the GPU peak memory of the stage. CPU check with LJ in place of
    MACE (harness in the session scratchpad, not in git): 7 stages written, only the seed
    check failed (expected with LJ). The check found a `numpy.bool_` in a check result that
    broke `json.dumps`; fixed with `bool()`.
  - `runs/smoke-driver/` prepared at `92f72b7`. Smoke + bench job 11758464 submitted from
    `runs/smoke-bench/` with `--exclude=sdumont8042` on the command line; running on
    sdumont8090 since 11:58:32 at the end of the session.
- Results: none (the smoke is a test; its report is read next session).
- Decisions:
  - ADR-0017 (owner, 2026-11-24, "Ok para A e B. Prossiga."): SDumont cost in UA =
    ElapsedRaw × (AllocCPUS + 100 × GPUs) / 3600; GPU jobs count cores + GPUs (upper bound).
  - Smoke-bench report per stage with GPU peak memory (same answer). Owner: at 1512 atoms
    both GPU memory and the 20 min wall time of `sequana_gpu_dev` are at risk.
  - Davi's setup-check box has 432 atoms (`data/setup-check/`), not ~500: ours is 3.5×
    larger. The setup check stays on his box by design (RDF comparison); the pilot is sized
    by our 1512-atom benchmark, not by his 15.33 steps/s.
- Problems:
  - Ledger row of 11758413 stays `unknown`: written before ADR-0017; the ledger is
    append-only.
  - `src/smoke_bench.sbatch` lacks `--exclude=sdumont8042` (the node is in
    `sequana_gpu_dev`); given on the command line this time, the file is unchanged.
  - Davi's `docs/hpc-guide.md` not found under
    `/scratch/acmes/davi.fileti/mlff-efficiency-studies/docs/`; wanted for the UA rule of
    GPU jobs (TODO(owner) in ADR-0017).
  - At submission, `sequana_gpu_dev` had 14 nodes draining and 4 drained (sinfo); cause
    unknown.
- Next: read job 11758464 (`runs/smoke-bench/report.json` and its Slurm output: checks,
  steps/s, ns/day, GPU peak memory, driver rc 3 then 0), `cost_ledger.py add`; then the
  setup check (owner's ok given).

## 2026-11-24 — sdumont — MLMD driver, env rebuild, Davi's area, tests ready
- Goal: env with mace-torch 0.3.16; ASE MLMD driver with checkpoints and self-resubmitting
  jobs; smoke/benchmark and setup check ready to submit; Slurm/GPU survey.
- Done:
  - `b0d96ee`: env recipe (Davi's lock: torch 2.11.0+cu126, mace-torch 0.3.16, ase 3.29.0),
    `python.module` in the machine config, purge and UA facts.
  - Env build job 11758413 (`sequana_cpu_dev`) TIMEOUT at 20 min; partial venv removed;
    rebuild job 11758427 on `sequana_cpu`, 2 h limit.
  - `src/mlmd.py` (stages minimise / nvt Bussi with ramp / npt_berendsen with mean-volume
    rescale; checkpoint + resume; 0.6 Å and non-finite stop), `scripts/prep_mlmd.py` (run dir,
    provenance, 24 h self-resubmitting job), `src/smoke_bench.py` + `.sbatch`,
    `src/rdf_compare.py`; tests for each (70 tests pass with the `mace_env` python, ASE 3.28,
    after fixing one wrong test expectation). Restart test: a run interrupted after every
    chunk ends identical to the uninterrupted one.
  - From Davi's area (owner's ok): `src/rdf_aimd_v1/rdf.py` (sha256 `7c710bba…`, equal to
    the card) and the exact start of his T400 r10_neut MLMD (`data/setup-check/`, sha256
    `2fe053fe…` = his DONE.json).
  - Configs `smoke-driver`, `setup-r10neut-T400`; `docs/experiments/setup-check-r10neut-T400.md`
    (rule fixed before the run) and `pilot-r10-T400.md` (draft, rule pending).
  - Old tree `alcl3_urea_mlip/` deleted (owner's ok; every file had a checked copy).
  - Job 11623564 (`pbA2_rep5`, another project, held since 2026-10-24) cancelled at the
    owner's request.
- Results: Davi's HPC guide (his code snapshot `2ea4809ba93a`, `docs/hpc-guide.md`): GPU
  nodes V100-SXM2-32GB, driver 560.35.03; on compute nodes `/prj` is a link to `/scratch`;
  `/scratch` deletes files unmodified for 60 days; UA = 1 per core-hour, 100 per GPU-hour;
  compute nodes cannot install from PyPI; SDumont2nd is not open to standard projects;
  module `lammps/10Set25_oneapi-2022_cuda12.6` has ML-MACE with libtorch 2.11. Davi's T400
  r10_neut MLMD (job 11750922): 15.33 steps/s, 0.217 h. The 20 AIMD RDFs are also in his
  area (`docs/rdf-references.md`).
- Decisions (owner, 2026-11-24, "OK. pra tudo"): env path, smoke job, NPT values of
  ADR-0016, Slurm scheme (1 V100, `-c 6`, 24 h self-resubmitting segments), reading Davi's
  area, deleting `alcl3_urea_mlip/`. Agent, for a test: the setup-check rule (4 combined
  errors, peak shift ≤ 0.04 Å, T 400 ± 5 K).
- Problems:
  - Env build 11758413: TIMEOUT on `sequana_cpu_dev`, stalled on the large NVIDIA wheels;
    Davi's identical build took 5.5 min (2026-10-20). Slow Lustre I/O suspected, not verified.
  - `/end-session` was not available: this Claude Code session started in `$HOME`, so the
    repo's skills, CLAUDE.md and `.claude/settings.json` were not loaded. End of session done
    by hand, following `.claude/skills/end-session/SKILL.md`.
- Next: open the next session in the repo dir; when 11758427 ends: tests with the venv,
  `prep_mlmd.py configs/mlmd/smoke-driver.json --name smoke-driver`, submit the smoke job;
  then the setup check; owner: the pilot's reading rule.

## 2026-11-24 — sdumont — Project start
- Goal: create the MLMD project on SDumont around Davi's model; record the model, the
  reference RDFs and the neumann handoff on the start boxes; tidy the old tree.
- Interview summary (owner, 2026-11-24): MLMD of AlCl3:urea with the ready model, no
  training; dataset and labels are the owner's (neumann), training was Davi's (SDumont);
  MLMD in the owner's SDumont account. Pilot: r = 1.0, 400 K, two opposite starts, NPT
  relaxation then NVT; ASE now, maybe LAMMPS later; no committee. AIMD RDFs: the owner sends
  a directory with all of them when asked.
- Done: repo `alcl3-urea-mlmd` and store `alcl3-urea-mlmd-store` created; machinery copied
  from the lab-template layer on SDumont (mentions of other projects removed); model and
  archive copied to `data/` (sha256 = card); Davi's 30 MLMD RDFs registered as
  `results/legacy-mlmd-rdf-run2r10m0` (61 files, `--check` OK); 20 card figures in
  `data/models/run2r10m0/plots/` (sha256 equal to source); empty folders of
  `alcl3_urea_mlip` removed. Boxes `mlmd-boxes-r1.0-v2.tar.gz` (scp by the owner) copied to
  `data/inbox/` (sha256 = handoff) and extracted to `data/boxes/` (both PDBs = MANIFEST,
  contacts PASS, 1512 atoms each). First commit and push.
- Results: the model loads and evaluates in `mace_env` (mace-torch 0.3.15, torch 2.2.0)
  on CPU (`docs/model.md`); agreement with Davi's numbers not checked. The RDF CSVs in the
  delivery are MLMD, not AIMD (`docs/rdf-references.md`). Slurm survey (facts in
  `configs/machines/sdumont.yaml`): all GPUs V100; assoc limits 4 running jobs on
  `sequana_gpu` (4 days), 3 on `_long` (31 days), 1 on `_dev` (20 min); the owner's 1-GPU
  jobs of November started with a median wait of 0 min (sacct). Login driver 560.35.03
  (CUDA 12.6); torch 2.11.0+cu126 and mace-torch 0.3.16 are downloadable.
- Decisions: ADR-0015 (separate repo, fixed model, no committee, ASE, mace-torch 0.3.16),
  ADR-0016 (short NPT relaxation of 50 ps then NVT; density not a gate; barostat values
  proposed).
- Problems: `ssh -T github-alcl3-urea-mlmd` failed ("Could not resolve hostname"): no
  `Host` block for the alias in `~/.ssh/config`; fixed by the owner.
- Next: env 0.3.16; smoke + benchmark job; MLMD driver; setup check; pilot doc.
