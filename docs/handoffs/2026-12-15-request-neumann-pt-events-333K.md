# Request to neumann (alcl3-urea), 2026-12-15 — proton-transfer events of the seven 333 K AIMD

Outgoing request. The owner runs it on neumann himself (owner, 2026-12-15: "vou rodar os scripts
no neumann e te mando os JSONs"). It replaces bringing the seven `prod_pos.xyz` to SDumont. It
gives the AIMD reference a_s of claim ID-3 (`docs/experiments/warm300-pt-333K.md`) for the seeds
whose full trajectories exist only on neumann.

## What runs
- Two scripts from this repo, byte-identical (checked by sha256 before running):
  - `src/urea_scan.py` `345611aa6aa96d0672e78e60be23a71cd2c44d3a4b5c4e50b4235761428c7835`
    (commit `5881c32`), which needs numpy;
  - `src/pt_events.py` `8bebac151a5a6876e0cba4dcbafbd79af5d638facf1be8d94d2836aebf984b65`
    (written 2026-12-15), standard library only.
- Seeds: r10_reag, r10_neut, r10_fora, r13_reag, r13_neut, r15_reag, r15_neut, with their
  333 K `prod_pos.xyz` (1001 frames). Boxes: r10 19.581168 Å, r13 19.487537 Å, r15 20.550878 Å.
- Load: 7 × 1001 frames of 396–448 atoms, light (no job needed).

## Steps (one VPN at a time)
1. Mac, SDumont VPN on: copy the two scripts.
   `scp eudes.fileti3@login.sdumont.lncc.br:/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd/src/{urea_scan.py,pt_events.py} ~/Downloads/`
2. Mac, neumann VPN on: an empty work dir outside the alcl3-urea repo, then copy them there.
   `ssh eudes@172.20.22.62 'mkdir ~/w300pt-scan'`, then
   `scp ~/Downloads/{urea_scan.py,pt_events.py} eudes@172.20.22.62:~/w300pt-scan/`
3. neumann, in `~/w300pt-scan`: set the two paths in the first lines of the block below and
   run it.
   - `T333`: the dir holding `T333/<seed>/`. TODO(owner): its path.
   - `T400`: the dir holding `T400/<seed>/init.xyz` (`dataset_AlCl3urea_AIMD`). TODO(owner):
     its path.
   - The conda env `analysis` must have numpy (TODO(owner): not checked).
4. Mac, back to SDumont: copy the tarball to `data/inbox/` and send its sha256 in the chat.
   `scp eudes@172.20.22.62:~/w300pt-scan/w300pt-aimd333-events.tar.gz ~/Downloads/` (neumann
   VPN), then
   `scp ~/Downloads/w300pt-aimd333-events.tar.gz eudes.fileti3@login.sdumont.lncc.br:/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd-store/data/inbox/`
   (SDumont VPN).

```bash
T333=TODO      # dir holding T333/<seed>/prod_pos.xyz and init.xyz (333 K delivery)
T400=TODO      # dir holding T400/<seed>/init.xyz (dataset_AlCl3urea_AIMD)
set -euo pipefail
source /home/eudes/miniforge3/etc/profile.d/conda.sh && conda activate analysis
sha256sum -c - <<'EOF'
345611aa6aa96d0672e78e60be23a71cd2c44d3a4b5c4e50b4235761428c7835  urea_scan.py
8bebac151a5a6876e0cba4dcbafbd79af5d638facf1be8d94d2836aebf984b65  pt_events.py
EOF
mkdir out
for s in r10_reag r10_neut r10_fora r13_reag r13_neut r15_reag r15_neut; do
  case $s in r10*) L=19.581168;; r13*) L=19.487537;; r15*) L=20.550878;; esac
  python -I urea_scan.py "$T333/$s/prod_pos.xyz" --box $L \
      --csv out/aimd-T333-$s.prod.csv -o out/aimd-T333-$s.prod.json
  python -I pt_events.py events out/aimd-T333-$s.prod.csv --seed $s --kind aimd \
      -o out/aimd-T333-$s.events.json
  if cmp -s "$T333/$s/init.xyz" "$T400/$s/init.xyz"; then echo "$s init.xyz = T400"; \
      else echo "$s init.xyz DIFFERS from T400"; fi >> out/init_check.txt
done
sha256sum "$T333"/*/prod_pos.xyz "$T333"/*/init.xyz > out/inputs.sha256
sha256sum urea_scan.py pt_events.py > out/scripts.sha256
python -c "import sys, numpy; print(sys.version.split()[0], numpy.__version__)" > out/versions.txt
hostname >> out/versions.txt; date -Is >> out/versions.txt
tar czf w300pt-aimd333-events.tar.gz out && sha256sum w300pt-aimd333-events.tar.gz
cat out/init_check.txt
```

## Back here
- Check the tarball's sha256 against the owner's, extract it read-only under `data/`, and check
  `scripts.sha256` against the two hashes above and `init_check.txt` (7 × "= T400").
- Then the agent computes the eight existing seeds the same way here, from Davi's copy. Before
  any MLMD output, every a_s is fixed and recorded in the experiment doc.
