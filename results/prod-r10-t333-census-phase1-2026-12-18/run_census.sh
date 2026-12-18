#!/bin/bash
# Phase-1 census of the 333 K production (r = 1.0; docs/experiments/prod-T333.md): species per
# frame with the neumann criterion (src/census.py on src/extract_species.py, verbatim) on the prod
# of the three starts (0-200 ps). Exploration only, never judged: it gives tau of x(AlCl4-) for the
# phase-2 numbers. Written 2026-12-18 by the agent (owner: "commita e roda o censo"), after
# runs/prod-r10-T333-analysis/run_scan.sh. reag has no DONE (phase 1b running): prod.done is
# required, not DONE. One BLAS thread (census.py sets it). Run in a clean shell (no $HOME profile):
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/prod-r10-T333-census/run_census.sh \
#       >> runs/prod-r10-T333-census/run.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u   # after /etc/profile, which reads unset variables
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/prod-r10-T333-census
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
WANT_ES=0dbd8f5edfc254325380457e3c309b8a0db7c53c3799d58e237d5cfbce590c3e   # neumann, 2026-12-18
cd $R || exit 5
ES=$(sha256sum src/extract_species.py | cut -c1-64); CEN=$(sha256sum src/census.py | cut -c1-64)
[ "$ES" = "$WANT_ES" ] || { echo "src/extract_species.py differs from neumann's: refused"; exit 6; }
COMMIT=$(git rev-parse HEAD); git status --porcelain > $D/git_status.txt
[ -s $D/git_status.txt ] && { echo "dirty tree: refused (see git_status.txt)"; exit 7; }
echo -e "run\tjob\tinput\tbox_A\tinput_sha256\trun_commit\tcommit\textract_species_sha256\tcensus_sha256" > $D/MANIFEST.tsv
echo "start $(date -Is) commit $COMMIT extract_species $ES census $CEN"
for s in reag ion neut; do
  run=prod-r10-T333-$s; d=$R/runs/$run; in=$d/prod.xyz
  [ -f $d/prod.done ] || { echo "FAILED $run: prod not done"; continue; }
  read box rc < <($P -I -c "import json,sys; j=json.load(open(sys.argv[1])); print(j['structure']['box_A'], j['provenance']['commit'])" $d/run.json)
  job=$(ls $d/slurm-$run-*.out | sed 's/.*-\([0-9]*\)\.out/\1/' | paste -sd,)
  echo -e "$run\t$job\t$in\t$box\t$(sha256sum $in | cut -c1-64)\t$rc\t$COMMIT\t$ES\t$CEN" >> $D/MANIFEST.tsv
  /usr/bin/time -f "cpu %U+%S s wall %e s" $P -I src/census.py $in --box $box -o $D/census-$s \
      > $D/census-$s.log 2>&1 || echo "FAILED $run census (see census-$s.log)"
  echo "done $run $(date +%T) $(tail -1 $D/census-$s.log)"
done
echo "end $(date -Is)"
