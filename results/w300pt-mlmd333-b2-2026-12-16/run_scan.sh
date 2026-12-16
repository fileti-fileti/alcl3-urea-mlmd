#!/bin/bash
# Second-batch copy of runs/w300pt-mlmd-scan/run_scan.sh, 2026-12-16: only the output dir differs.
# urea_scan.py + pt_events.py events on the prod of the ID-3 MLMD replicas (warm300, 333 K;
# docs/experiments/warm300-pt-333K.md). Written 2026-12-16 by the agent (owner's ok: "ok, pode
# rodar o urea_scan e pt_events"), after runs/urea-scan-neut/run_scan.sh and
# runs/w300pt-aimd333/run_events.sh. Same code as the AIMD reference: both hashes are enforced.
# Run in a clean shell (no $HOME profile), with the run names as arguments:
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/w300pt-mlmd-scan-b2/run_scan.sh \
#       w300pt-r10-T333-ion-s1 ... >> runs/w300pt-mlmd-scan-b2/run.log 2>&1
# Box and seed come from each run's run.json; the replica index from the run name (-s<k>).
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u   # after /etc/profile, which reads unset variables
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/w300pt-mlmd-scan-b2; O=$D/out
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
WANT_SCAN=345611aa6aa96d0672e78e60be23a71cd2c44d3a4b5c4e50b4235761428c7835   # AIMD scan 2026-11-28
WANT_PT=8bebac151a5a6876e0cba4dcbafbd79af5d638facf1be8d94d2836aebf984b65     # sent to neumann
cd $R || exit 5
mkdir -p $O
SCAN=$(sha256sum src/urea_scan.py | cut -c1-64); PT=$(sha256sum src/pt_events.py | cut -c1-64)
[ "$SCAN" = "$WANT_SCAN" ] || { echo "src/urea_scan.py differs from the AIMD scan: refused"; exit 6; }
[ "$PT" = "$WANT_PT" ] || { echo "src/pt_events.py differs from the hash sent to neumann: refused"; exit 6; }
COMMIT=$(git rev-parse HEAD); git status --porcelain > $D/git_status.txt
[ -f $D/MANIFEST.tsv ] || echo -e "run\tseed\treplica\tinput\tbox_A\tinput_sha256\trun_commit\tcommit\turea_scan_sha256\tpt_events_sha256" > $D/MANIFEST.tsv
echo "start $(date -Is) commit $COMMIT urea_scan $SCAN pt_events $PT"
for run in "$@"; do
  run=${run%/}; d=$R/runs/$run; in=$d/prod.xyz
  [ -f $d/DONE ] && [ -f $d/prod.done ] || { echo "FAILED $run: not done"; continue; }
  read seed box rc < <($P -I -c "import json,os,sys; j=json.load(open(sys.argv[1])); s=j['structure']; print(os.path.basename(s['path']).split('.')[0], s['box_A'], j['provenance']['commit'])" $d/run.json)
  k=${run##*-s}
  [ "$run" = "w300pt-${seed%%_*}-T333-${seed#*_}-s$k" ] || { echo "FAILED $run: seed $seed does not match the name"; continue; }
  echo -e "$run\t$seed\t$k\t$in\t$box\t$(sha256sum $in | cut -c1-64)\t$rc\t$COMMIT\t$SCAN\t$PT" >> $D/MANIFEST.tsv
  $P -I src/urea_scan.py $in --box $box --csv $O/$run.prod.csv -o $O/$run.prod.json > $O/$run.scan.log 2>&1 \
    || { echo "FAILED $run urea_scan (see out/$run.scan.log)"; continue; }
  $P -I src/pt_events.py events $O/$run.prod.csv --seed $seed --kind mlmd --replica $k \
      -o $O/$run.events.json > $O/$run.events.log 2>&1 \
    || echo "FAILED $run pt_events (see out/$run.events.log)"
  echo "done $run $(date +%T)"
done
echo "end $(date -Is); outputs: $(ls $O/*.events.json 2>/dev/null | wc -l) events json"
