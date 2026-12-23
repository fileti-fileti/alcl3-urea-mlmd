#!/bin/bash
# Time windows of the 1512-atom ion RDF (r = 1.0, 333 K, warm300). Written 2026-12-23 by the agent
# (owner: "ok, registra a RDF e roda as janelas de tempo"), after results/rdf-r10-t333-1512-2026-12-23
# showed, against the AIMD r10_ion, Cl-H cn+ (z 2.79), O-H cn- and an Al-N shoulder near 4.3 A that
# the 432-atom warm300 replicas (5 ps from the AIMD start) do not show.
# Question: is the Cl-H excess present at the start of prod (from the start box) or does it grow
#   during the run?
# Windows (rdf.py v1, xyz mode, every 0.1 ps, 501 frames, 5 blocks of 10 ps each):
#   w000-050: prod.xyz steps 0..50000; w350-400: prod2.xyz steps 150000..200000;
#   w950-1000: prod2.xyz steps 750000..800000 (prod time = prod2 time + 200 ps).
# RULE, fixed before any output is read (2026-12-23): per window, rdf_compare.py against the AIMD
#   r10_ion (as in rdf-r10-t333-1512, rule A). Cl-H decides: "from the start" if w000-050 has
#   dcn(Cl-H) > 0 with z > 2; "grows" if w000-050 has z <= 2 and w950-1000 has dcn > 0 with z > 2;
#   otherwise "unclear". Al-N, O-H, Al-Al and the Al-N shoulder (figure) are reported, not judged.
# Clean shell:
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/rdf-r10-T333-1512-windows/run_windows.sh \
#       >> runs/rdf-r10-T333-1512-windows/run.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/rdf-r10-T333-1512-windows
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
B=$R/runs/rdf-r10-T333-1512        # select_frames.py, summarize.py (registered 2026-12-23)
WANT_RDF=7c710bba297009d50a4714a032a20b4d9c28e5eb4cc621b311cc11d6722767a1
cd $R || exit 5
RDF=$(sha256sum src/rdf_aimd_v1/rdf.py | cut -c1-64)
[ "$RDF" = "$WANT_RDF" ] || { echo "rdf.py differs from the owner's: refused"; exit 6; }
COMMIT=$(git rev-parse HEAD); git status --porcelain > $D/git_status.txt
[ -s $D/git_status.txt ] && { echo "dirty tree: refused (see git_status.txt)"; exit 7; }
d=$R/runs/prod-r10-T333-ion; L=29.729979
ref=$R/runs/rdf-w300-T333/aimd/r10_ion.T333.aimd.rdf.csv
mkdir -p $D/frames $D/mlmd $D/compare
echo "start $(date -Is) commit $COMMIT rdf $RDF select_frames $(sha256sum $B/select_frames.py | cut -c1-12) summarize $(sha256sum $B/summarize.py | cut -c1-12) plot $(sha256sum $D/plot_windows.py | cut -c1-12)"
echo -e "window\tsource\tsource_sha256\tframes_file\tframes_sha256" > $D/MANIFEST.tsv
while read w src first last; do
  f=$D/frames/ion-$w.xyz
  python3 -I $B/select_frames.py $d/$src $f $first $last 100
  echo -e "$w\t$d/$src\t$(sha256sum $d/$src | cut -c1-64)\t$f\t$(sha256sum $f | cut -c1-64)" >> $D/MANIFEST.tsv
  n=r10_ion.T333.mlmd-warm300-1512-$w
  $P -I src/rdf_aimd_v1/rdf.py xyz $f --box $L --name $n -o $D/mlmd > $D/mlmd/$n.log 2>&1 \
      || { echo "FAILED rdf $w"; continue; }
  $P -I src/rdf_compare.py $D/mlmd/$n.rdf.csv $ref --max-sigma 2 -o $D/compare/$w.json \
      > $D/compare/$w.txt 2>&1
done <<'EOF'
w000-050 prod.xyz 0 50000
w350-400 prod2.xyz 150000 200000
w950-1000 prod2.xyz 750000 800000
EOF
python3 -I $B/summarize.py $D/compare > $D/summary.txt 2>&1 || echo "FAILED summarize"
$P -I $D/plot_windows.py $D/fig-rdf-r10-ion-1512-windows.png $ref \
    $D/mlmd/r10_ion.T333.mlmd-warm300-1512-w{000-050,350-400,950-1000}.rdf.csv || echo "FAILED plot"
echo "end $(date -Is)"
