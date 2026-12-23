#!/bin/bash
# Exploration figures of the r = 1.0 production at 333 K (make_figs.py; reported, never judged).
# Written 2026-12-23 by the agent (owner: "ok, registra e faz as figuras"). t* of each run first
# (scripts/eq_point.py on its thermo files, in stage order; neut's prod2 is still running, so its
# file is read as it stands). Clean shell, one BLAS thread:
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/prod-r10-T333-figs/run_figs.sh \
#       >> runs/prod-r10-T333-figs/run.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; F=$R/runs/prod-r10-T333-figs
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
cd $R || exit 5
COMMIT=$(git rev-parse HEAD); git status --porcelain > $F/git_status.txt
[ -s $F/git_status.txt ] && { echo "dirty tree: refused (see git_status.txt)"; exit 7; }
echo "start $(date -Is) commit $COMMIT make_figs.py $(sha256sum $F/make_figs.py | cut -c1-64)"
for s in reag ion neut; do
  d=$R/runs/prod-r10-T333-$s
  case $s in reag) st="prod prod1b" ;; *) st="prod prod2" ;; esac
  files=""; for x in $st; do files="$files $d/$x.thermo.csv"; done
  $P -I scripts/eq_point.py $files -o $F/eq-$s.json | tail -1 | sed "s/^/$s: /"
done
$P -I $F/make_figs.py $F || { echo "FAILED make_figs"; exit 9; }
echo "end $(date -Is)"
