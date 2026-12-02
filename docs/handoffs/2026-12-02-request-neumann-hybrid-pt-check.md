# Request to neumann (alcl3-urea), 2026-12-02 — hybrid-functional check of the urea proton transfer

Outgoing request, drafted by the agent and approved by the owner on 2026-12-02; the owner carries it
to neumann. Reading rule and pending claim: `docs/experiments/hybrid-pt-check.md`, `docs/claims.md`
ID-2. Kept verbatim below the line.

---

Request from alcl3-urea-mlmd (SDumont), 2026-12-02 — hybrid-functional check of the urea proton transfer

## Why
- ADR-0020, item 2. In every reag start at 400 and 450 K, the AIMD (PBE-D3(BJ)) and the MLMD trained on
  it show a proton moving from the N-H of an Al-bound urea to the O of a free urea (ureate + uronium),
  across a short N-H...O bond (N...O about 2.5 A). In r13_reag it happened during the 0 K GEO_OPT.
- GGA delocalisation error can over-stabilise such ion pairs (LeBlanc et al., Angew. Chem. Int. Ed. 57,
  14906 (2018), doi:10.1002/anie.201809381).
- Question: on the same geometries, do hybrid functionals give the same proton-transfer energy as
  PBE-D3(BJ)?

## Configurations (dataset_AlCl3urea_AIMD, prod_pos.xyz; 0-based frame index; 0-based atom index =
## line order after the two header lines)
| event | trajectory    | H   | donor N | acceptor O | frame before (H on N) | frame after (H on O) |
| E1    | T400/r10_reag | 252 | 248     | 419        | 144 (N-H 1.11 A)      | 148 (O-H 0.98 A)     |
| E2    | T400/r10_reag | 350 | 345     | 219        | 124 (N-H 1.07 A)      | 128 (O-H 1.10 A)     |
| E3    | T400/r15_reag | 228 | 224     | 219        | 191 (N-H 1.05 A)      | 195 (O-H 1.03 A)     |
| E4    | T400/r13_reag | 211 | 205     | 263        | 185 (N-H 1.06 A)      | 188 (O-H 0.99 A)     |
| E5    | T450/r10_reag | 222 | 217     | 259        | 763 (N-H 1.09 A)      | 767 (O-H 1.06 A)     |
sha256 of prod_pos.xyz (check against your originals):
  T400/r10_reag 2082bb68081d345f987bbcbaac5621834b2033ea89271769b43079eb9a38d0d7
  T400/r15_reag a25859e5f04f4db22965e80f2b52e4594330cc63fd1405e182e94d095fdc8b97
  T400/r13_reag d3f27191f652862273bf6c5a5639f8f25f50da95c35178b53b1cd151d7b8b695
  T450/r10_reag 441770d0019aa2ffdfe84fc97bf2d4f699f45f21fb50e57c8e225cb749c22c6c
Box: periodic cubic, r10 L = 19.581168 A, r13 L = 19.487537 A, r15 L = 20.550878 A.

## Scan
- Ten geometries (five events, before and after). In each, move only the transferring H along the
  straight line from the point 1.00 A from the donor N to the point 1.00 A from the acceptor O, both on
  the N...O axis. Use 9 equally spaced points (0 = H on N, 8 = H on O); every other atom stays fixed.
- 90 single points per functional.

## Levels
1. PBE-D3(BJ) with the setup of the training labels (DZVP-MOLOPT-SR-GTH, GTH-PBE, 1000 Ry; the owner's
   reference single-point input).
2. PBE0-D3(BJ) (25 % exact exchange), same basis; ADMM allowed (state the auxiliary basis).
3. A hybrid with more exact exchange that neumann can run: TODO(owner): which one, and with which
   dispersion correction.
Optional: DLPNO-CCSD(T) on a cluster cut around E1 (donor urea, its Al and their ligands, acceptor urea)
at points 0 and 8 only, if the software exists on neumann.

## Order and cost
- First run point 0 of E1 "before" with each functional. Report wall time and cores, then wait for the
  owner's go before the rest. TODO(owner): cost limit.

## Deliver
- A table: event, geometry (before/after), point 0-8, d(N-H), d(O-H), total energy per functional
  (Hartree, as printed), SCF converged (yes/no).
- The inputs, the CP2K version, the alcl3-urea commit used, a tarball with its sha256, a handoff note.
- Energies only, no analysis: the reading rule is fixed on our side before the numbers are read.

## Not in this request
- The 333 K AIMD (separate request of 2026-11-28); any change to the training labels.
