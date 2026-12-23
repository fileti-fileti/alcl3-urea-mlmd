#!/bin/bash
# Census of reag's phase 1b (prod1b, prod 200-1000 ps; exploration, never judged) and tau of
# x(AlCl4-) over reag's whole phase 1 (prod + prod1b, 0-1000 ps), the tau the rule asks for
# (prod-T333.md, Reading rule; estimator fixed 2026-12-18). Written 2026-12-21 by the agent (owner:
# "segue até o reag terminar e submete a fase 2"). prod1b frame 0 repeats prod's last frame (same
# step state, same E): pieces start at prod1b frame 1. In the joined table prod1b rows get
# frame + 4000 and time_fs + 200000 (autocorr.py needs consecutive frames, one time step); the
# rows themselves are copied unchanged. Two pieces (~8000 frames each), one BLAS thread. Clean shell:
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/prod-r10-T333-census/run_census_1b.sh \
#       >> runs/prod-r10-T333-census/run_1b.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/prod-r10-T333-census
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
WANT_ES=0dbd8f5edfc254325380457e3c309b8a0db7c53c3799d58e237d5cfbce590c3e   # neumann, 2026-12-18
d=$R/runs/prod-r10-T333-reag; in=$d/prod1b.xyz
cd $R || exit 5
ES=$(sha256sum src/extract_species.py | cut -c1-64); CEN=$(sha256sum src/census.py | cut -c1-64)
AC=$(sha256sum src/autocorr.py | cut -c1-64)
[ "$ES" = "$WANT_ES" ] || { echo "src/extract_species.py differs from neumann's: refused"; exit 6; }
COMMIT=$(git rev-parse HEAD); git status --porcelain > $D/git_status_1b.txt
[ -s $D/git_status_1b.txt ] && { echo "dirty tree: refused (see git_status_1b.txt)"; exit 7; }
[ -f $d/prod1b.done ] || { echo "prod1b not done: refused"; exit 8; }
box=$($P -I -c "import json,sys; print(json.load(open(sys.argv[1]))['structure']['box_A'])" $d/run.json)
echo -e "input\tbox_A\tinput_sha256\tcommit\textract_species_sha256\tcensus_sha256\tautocorr_sha256" > $D/MANIFEST_1b.tsv
echo -e "$in\t$box\t$(sha256sum $in | cut -c1-64)\t$COMMIT\t$ES\t$CEN\t$AC" >> $D/MANIFEST_1b.tsv
echo "start $(date -Is) commit $COMMIT"
/usr/bin/time -f "cpu %U+%S s wall %e s" $P -I src/census.py $in --box $box --start 1 --stop 8001 \
    -o $D/census-reag1b.p1 > $D/census-reag1b.p1.log 2>&1 &
/usr/bin/time -f "cpu %U+%S s wall %e s" $P -I src/census.py $in --box $box --start 8001 \
    -o $D/census-reag1b.p2 > $D/census-reag1b.p2.log 2>&1 &
wait
echo "pieces: $(tail -1 $D/census-reag1b.p1.log) | $(tail -1 $D/census-reag1b.p2.log)"
# prod rows unchanged; prod1b rows: frame + 4000, step + 200000, time_fs + 200000 (they follow
# the 4001 frames of prod, frames 0..4000)
{ cat $D/census-reag.species.csv
  tail -n +2 $D/census-reag1b.p1.species.csv; tail -n +2 $D/census-reag1b.p2.species.csv; } \
  | awk -F, -v OFS=, -v np=$(tail -n +2 $D/census-reag.species.csv | wc -l) '
      NR == 1 || NR - 1 <= np {print; next}
      {$1 = $1 + 4000; $2 = $2 + 200000; $3 = sprintf("%.3f", $3 + 200000); print}' \
  > $D/census-reag-0-1000.species.csv
$P -I src/autocorr.py $D/census-reag-0-1000.species.csv --species AlCl4_m --block-frames 400 \
    -o $D/tau-reag-0-1000.json || echo "FAILED tau"
echo "joined $(sha256sum $D/census-reag-0-1000.species.csv | cut -c1-64)"
echo "end $(date -Is)"
