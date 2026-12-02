# Hybrid-functional check of the urea proton transfer (reading rule fixed 2026-12-02)

Status: reading rule fixed 2026-12-02 (owner's "ok" to the agent's proposal); request drafted
(`docs/handoffs/2026-12-02-request-neumann-hybrid-pt-check.md`). The DFT runs on neumann (DFT is out
of scope here, ADR-0015); the energies come back raw and are read here with the rule below.
Origin: ADR-0020, item 2.

## Question
On the same geometries, does a hybrid functional (PBE0-D3(BJ), 25 % exact exchange) give the same
urea proton-transfer energy as PBE-D3(BJ), the level of the AIMD and of the training labels?

## Design
- Events: five proton transfers from the N-H of an Al-bound urea (E5: a urea not bound to Al) to the O
  of another urea, in the AIMD of `dataset_AlCl3urea_AIMD` (prod_pos.xyz; 0-based frame and atom
  indices). Located by the agent on 2026-12-02 in Davi's read-only copy with scratch scripts (not
  registered); the table is the definition, and neumann checks the listed distances before running.

  | event | trajectory    | H   | donor N | acceptor O | before (H on N)  | after (H on O)   |
  |-------|---------------|-----|---------|------------|------------------|------------------|
  | E1    | T400/r10_reag | 252 | 248     | 419        | 144 (N-H 1.11 Å) | 148 (O-H 0.98 Å) |
  | E2    | T400/r10_reag | 350 | 345     | 219        | 124 (N-H 1.07 Å) | 128 (O-H 1.10 Å) |
  | E3    | T400/r15_reag | 228 | 224     | 219        | 191 (N-H 1.05 Å) | 195 (O-H 1.03 Å) |
  | E4    | T400/r13_reag | 211 | 205     | 263        | 185 (N-H 1.06 Å) | 188 (O-H 0.99 Å) |
  | E5    | T450/r10_reag | 222 | 217     | 259        | 763 (N-H 1.09 Å) | 767 (O-H 1.06 Å) |

  sha256 of prod_pos.xyz: T400/r10_reag `2082bb68…d0d7`, T400/r15_reag `a25859e5…8b97`,
  T400/r13_reag `d3f27191…b695`, T450/r10_reag `441770d0…2c6c` (full hashes in the request).
- Geometries: ten (five events, before and after). In each, only the transferring H moves, along the
  straight line from the point 1.00 Å from the donor N to the point 1.00 Å from the acceptor O on the
  N...O axis: 9 equally spaced points (0 = H on N, 8 = H on O). Periodic box as in the AIMD.
- Levels: PBE-D3(BJ) with the setup of the training labels (DZVP-MOLOPT-SR-GTH, GTH-PBE, 1000 Ry);
  PBE0-D3(BJ), same basis, ADMM allowed; a third hybrid with more exact exchange
  (TODO(owner): which one); optional DLPNO-CCSD(T) on a cluster around E1, points 0 and 8.
- Fair comparison: identical geometries, basis and box for every functional; each energy difference
  is taken within one functional at one geometry.

## Reading rule (fixed before the result; 2026-12-02)
- ΔE_PT(f, g) = E_f(point 8) − E_f(point 0) at geometry g, in eV (1 Ha = 27.211386 eV).
- ΔΔE(g) = ΔE_PT(PBE0-D3(BJ), g) − ΔE_PT(PBE-D3(BJ), g), for the ten geometries.
- Mean of ΔΔE and its standard error (sample standard deviation / √n); interval = mean ± 2 SE.
- Yes, PBE-D3(BJ) over-stabilises the transfer: mean ≥ +0.10 eV and the interval's lower end above
  +0.05 eV.
- No, consistent: |mean| ≤ 0.05 eV and the interval within [−0.10, +0.10] eV.
- Otherwise: inconclusive.
- Scale: 0.10 eV ≈ 3.5 kT at 333 K. The barrier (maximum along the scan) is reported, not judged. The
  third hybrid and the DLPNO-CCSD(T) points are reported, not judged.
- Missing data (added by the agent 2026-12-02; owner: "confirmo a regra de dados faltantes",
  2026-12-02, before any result): a geometry with an
  unconverged SCF at point 0 or 8 for either functional is dropped and reported; with fewer than 8 of
  the 10 geometries left, the result is inconclusive.
- Claim: `docs/claims.md` ID-2 (pending).

## How to run
- neumann (alcl3-urea): the request above. First one point per functional, then the owner's go
  (TODO(owner): cost limit).
- Here: the returned table enters `data/inbox/` with its sha256 and is registered as
  `results/hybrid-pt-check-<date>/`; a small tested script applies the rule (to write when the data
  arrive).

## Results
- Pending.
