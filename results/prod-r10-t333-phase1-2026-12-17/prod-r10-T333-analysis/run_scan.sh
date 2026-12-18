#!/bin/bash
# Phase 1 of the 333 K production (r = 1.0; docs/experiments/prod-T333.md): N-H spread
# (src/bond_width.py, intact pairs) and protonation/Al binding per frame (src/urea_scan.py) on the
# prod of the three starts. Exploration only, never judged. Written 2026-12-17 by the agent
# (owner: "comece a leitura"), after runs/w300pt-mlmd-scan-b2/run_scan.sh. Both tools are the
# hashes of the dt check (bond_width) and of the AIMD scan of 2026-11-28 (urea_scan): enforced.
# 10 blocks = 20 ps each, as phase1_thermo.py. Run in a clean shell (no $HOME profile):
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/prod-r10-T333-analysis/run_scan.sh \
#       >> runs/prod-r10-T333-analysis/run.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u   # after /etc/profile, which reads unset variables
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/prod-r10-T333-analysis
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
WANT_BW=d5c91687e98aa7dc9d23851f8e4fb04a40aa0e7b13a6ce82cba3bb177aed53f7     # dt check 2026-12-16
WANT_SCAN=345611aa6aa96d0672e78e60be23a71cd2c44d3a4b5c4e50b4235761428c7835   # AIMD scan 2026-11-28
cd $R || exit 5
BW=$(sha256sum src/bond_width.py | cut -c1-64); SCAN=$(sha256sum src/urea_scan.py | cut -c1-64)
[ "$BW" = "$WANT_BW" ] || { echo "src/bond_width.py differs from the dt check: refused"; exit 6; }
[ "$SCAN" = "$WANT_SCAN" ] || { echo "src/urea_scan.py differs from the AIMD scan: refused"; exit 6; }
COMMIT=$(git rev-parse HEAD); git status --porcelain > $D/git_status.txt
echo -e "run\tjob\tinput\tbox_A\tinput_sha256\trun_commit\tcommit\tbond_width_sha256\turea_scan_sha256" > $D/MANIFEST.tsv
echo "start $(date -Is) commit $COMMIT bond_width $BW urea_scan $SCAN"
for s in reag ion neut; do
  run=prod-r10-T333-$s; d=$R/runs/$run; in=$d/prod.xyz
  [ -f $d/DONE ] && [ -f $d/prod.done ] || { echo "FAILED $run: not done"; continue; }
  read box rc < <($P -I -c "import json,sys; j=json.load(open(sys.argv[1])); print(j['structure']['box_A'], j['provenance']['commit'])" $d/run.json)
  job=$(ls $d/slurm-$run-*.out | sed 's/.*-\([0-9]*\)\.out/\1/' | paste -sd,)
  echo -e "$run\t$job\t$in\t$box\t$(sha256sum $in | cut -c1-64)\t$rc\t$COMMIT\t$BW\t$SCAN" >> $D/MANIFEST.tsv
  $P -I src/bond_width.py $in --box $box --blocks 10 -o $D/nh-$s.bond_width.json > $D/nh-$s.log 2>&1 \
    || echo "FAILED $run bond_width (see nh-$s.log)"
  $P -I src/urea_scan.py $in --box $box --blocks 10 --csv $D/pt-$s.per_frame.csv -o $D/pt-$s.urea_scan.json \
      > $D/pt-$s.log 2>&1 || echo "FAILED $run urea_scan (see pt-$s.log)"
  echo "done $run $(date +%T)"
done
echo "end $(date -Is)"
