# Request to neumann (alcl3-urea), 2026-12-23 — MLMD start boxes for r = 1.3 and 1.5

Outgoing request, draft. The owner runs it (owner, 2026-12-23: "Acho que as caixas já existem na
Neumann. Basta irmos lá, localizá-las e trazê-las pra cá"). Step 1 finds the boxes; step 2 brings
them. Needed by the r = 1.3 and 1.5 production at 333 K (`docs/experiments/prod-T333.md`,
`configs/mlmd/prod/series-T333.json`; budget approved by the owner on 2026-12-23).

## What is needed
- Start boxes for r = 1.5 and r = 1.3 (r = AlCl3:urea molar ratio): reag, ion and neut at each r.
  - ion: ionA at both r (owner, 2026-12-23: "ok, ionA para r1.3 e r1.5"). Agent's
    justification: every Al in an ion, so it is the start farthest from reag and neut; the same
    cation as the r = 1.0 ion start; warm300's seed-level RDF peak fails at 333 K fell on
    r15_ionB and r13_ionB, none on the ionA seeds (journal 2026-12-21, reported, not judged).
- Built with the v2 recipe (alcl3-urea `docs/mlmd-boxes.md`, commit `169885d` or later, as the
  r = 1.0 boxes of `docs/handoffs/2026-11-24-neumann-mlmd-boxes.md`). **Not** the v1 boxes
  (`08_mlmd_boxes`, built 2026-11-21: Cl...Cl at 2.19 Å, |F| max 9.64 eV/Å).

## What each box must satisfy (checked here on arrival)
- MANIFEST.csv (sha256 of each PDB) and contacts_check.txt, as in v2.
- Composition N_Al : N_urea = r, close to 1512 atoms (AlCl3 = 4 atoms, urea = 8):
  - r = 1.5: 162 AlCl3 + 108 urea = 1512 atoms exactly.
  - r = 1.3: no 1512-atom composition; 143 + 110 = 1452 or 156 + 120 = 1584 atoms.
- Cubic, the exact L written down (not only the rounded CRYST1), at the density of the AIMD seed
  box of that r (owner, 2026-12-23: NVT at the AIMD box density, as ADR-0019 for r = 1.0):
  r = 1.5 as 448 atoms in L = 20.550878 Å (1.5922 g/cm³); r = 1.3 as 396 atoms in
  L = 19.487537 Å (1.5711 g/cm³; source of this density: TODO(owner)).
- PDB as in v2: one residue per molecule, element in columns 77-78, whole molecules, no CONECT.

## What the starts are (census here of the AIMD seeds; to be confirmed by neumann)
The neumann criterion (`src/census.py`) on `data/w300pt-starts/<seed>.init.xyz`, the last frame
of each seed's GEO_OPT, gives (2026-12-23, agent):

| Seed | Species (count) | Al in cations / anions |
|---|---|---|
| r15_reag | Al2Cl6 5, Al2Cl6U 7, AlCl3U 5, urea 15, AlCl3 2, Al3–Al4 clusters 5 | 0 / 0 |
| r15_neut | AlCl3U 16, Al2Cl6U 10, Al3Cl9U 2, Al3Cl9U2 2 | 0 / 0 |
| r15_ionA | [AlCl2U2]⁺ 16, Al2Cl7⁻ 16 | 0.33 / 0.67 |
| r15_ionB | [Al2Cl5U2]⁺ 8, [AlCl2U2]⁺ 4, AlCl4⁻ 9, Al2Cl7⁻ 2, Al3Cl10⁻ 1, Al3Cl9U2 4 | 0.42 / 0.33 |
| r13_reag | Al2Cl6 7, Al2Cl6U 4, urea 19, a few ions (GEO_OPT reacted) | 0.10 / 0.18 |
| r13_neut | AlCl3U 17, Al2Cl6U 8, Al2Cl6U2 1, Al4Cl12U3 1 | 0 / 0 |
| r13_ionA | [AlCl2U2]⁺ 15, AlCl4⁻ 7, Al2Cl7⁻ 7, Al3Cl10⁻ 1 | 0.38 / 0.62 |
| r13_ionB | [Al2Cl5U2]⁺ 2, [AlCl2U2]⁺ 6, AlCl4⁻ 5, Al2Cl7⁻ 3, Al4–Al5 clusters 3, others | 0.49 / 0.28 |

Read as: neut = neutral adducts only (every urea on an Al, excess AlCl3 as Al2Cl6U), as the
r = 1.0 neutro; ionA = mononuclear [AlCl2(urea)2]⁺ with AlCl4⁻/Al2Cl7⁻, every Al in an ion;
ionB = also dinuclear [Al2Cl5(urea)2]⁺, AlCl4⁻ as the main anion, part of the Al neutral.
TODO(owner): neumann's own definitions of ionA, ionB and neut at r > 1, and the recipe of the neut
seed (the source of the Al2Cl6U geometry).

## Step 1 — locate (Mac, neumann VPN on; one ssh call)
```bash
ssh eudes@172.20.22.62 'cd /home/eudes/alcl3-urea && git log --oneline -3 -- docs/mlmd-boxes.md; grep -n -i -E "r ?= ?1\.[35]|r1\.[35]|ionA|ionB|neutro" docs/mlmd-boxes.md | head -30; find . -path ./.git -prune -o \( -iname "*mlmd-boxes*" -o -iname "r1.[35]_*.pdb" -o -iname "contacts_check*" \) -print 2>/dev/null | head -40'
```
Paste the output in the chat. The agent tells v1 from v2 and picks the files.

## Step 2 — bring (two hops, one VPN at a time)
1. neumann, if v2 boxes exist: one tarball per r, as for r = 1.0 (PDBs + MANIFEST.csv +
   contacts_check.txt), e.g. `mlmd-boxes-r1.5-v2.tar.gz`, and `sha256sum` of each tarball.
   If only v1 boxes or none exist: stop; the boxes are built on neumann with the v2 recipe
   (dataset and boxes are neumann's, CLAUDE.md), after the TODOs above.
2. Mac, neumann VPN: `scp eudes@172.20.22.62:<dir>/mlmd-boxes-r1.*-v2.tar.gz ~/Downloads/`
   and `shasum -a 256 ~/Downloads/mlmd-boxes-r1.*-v2.tar.gz` (same as on neumann).
3. Mac, SDumont VPN:
   `scp ~/Downloads/mlmd-boxes-r1.*-v2.tar.gz eudes.fileti3@login.sdumont.lncc.br:/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd-store/data/inbox/`
   and send the neumann sha256 in the chat.

## Back here
- sha256 of each tarball against neumann's; `data/inbox/` read-only, `SHA256SUMS` updated;
  extracted read-only under `data/boxes/mlmd-boxes-r1.5-v2/` and `.../mlmd-boxes-r1.3-v2/`;
  PDB sha256 against MANIFEST.csv; the delivery note in `docs/handoffs/`.
- Input check only (login node, no model): atoms, composition by census, L and density,
  minimum contacts. Then the experiment doc and pending claims, configs, `prep_mlmd.py`, and the
  owner's ok to submit (r = 1.5 reag first).
