#!/bin/bash
# pt_events.py events on the registered per-frame CSVs of the eight existing 333 K AIMD
# (results/urea-scan-2026-11-28): the AIMD reference a_s of claim ID-3 for those seeds
# (docs/experiments/warm300-pt-333K.md). Written 2026-12-15 by the agent, before any MLMD output.
# Run: bash runs/w300pt-aimd333/run_events.sh > runs/w300pt-aimd333/run.log 2>&1
# Python: the login python3 (pt_events.py is standard library only).
# pt_events.py must have the hash sent to neumann (docs/handoffs/2026-12-15-request-neumann-pt-events-333K.md).
set -u
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/w300pt-aimd333; O=$D/out
S=results/urea-scan-2026-11-28
WANT=8bebac151a5a6876e0cba4dcbafbd79af5d638facf1be8d94d2836aebf984b65
cd $R || exit 5
mkdir -p $O
python3 scripts/register_result.py --check urea-scan-2026-11-28 || exit 7
CODE=$(sha256sum src/pt_events.py | cut -c1-64)
[ "$CODE" = "$WANT" ] || { echo "src/pt_events.py differs from the hash sent to neumann: refused"; exit 6; }
COMMIT=$(git rev-parse HEAD); git status --porcelain > $D/git_status.txt
echo "start $(date -Is) commit $COMMIT pt_events $CODE"
echo -e "seed\tinput_csv\tinput_csv_sha256\ttrajectory\ttrajectory_sha256_registered\ttrajectory_sha256_now\tcommit\tpt_events_sha256" > $D/MANIFEST.tsv
for s in r10_ion r10_mist r13_ionA r13_ionB r13_mist r15_ionA r15_ionB r15_mist; do
  in=$S/out/aimd-T333-$s.prod.csv
  row=$(awk -F'\t' -v n="aimd-T333-$s.prod" '$1==n' $S/MANIFEST.tsv)
  traj=$(echo "$row" | cut -f2); reg=$(echo "$row" | cut -f4)
  now=$(sha256sum "$traj" | cut -c1-64)
  [ "$now" = "$reg" ] || echo "WARNING $s: trajectory sha256 changed since registration"
  echo -e "$s\t$in\t$(sha256sum $in | cut -c1-64)\t$traj\t$reg\t$now\t$COMMIT\t$CODE" >> $D/MANIFEST.tsv
  python3 -I src/pt_events.py events $in --seed $s --kind aimd -o $O/aimd-T333-$s.events.json || echo "FAILED $s"
done
echo "end $(date -Is); outputs: $(ls $O/*.json | wc -l) json"
