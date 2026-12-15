#!/bin/bash
# urea_scan.py over the neutro pilot run (eq and prod); written 2026-12-15 by the agent, after the
# precedent runs/urea-scan/run_scan.sh (results/urea-scan-2026-11-28).
# Run in a clean shell (no $HOME profile):
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/urea-scan-neut/run_scan.sh \
#       > runs/urea-scan-neut/run.log 2>&1
# The tree may hold uncommitted docs; src/urea_scan.py itself must be unmodified (its sha256 is
# recorded) and git status is saved next to the outputs.
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u   # after /etc/profile, which reads unset variables
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/urea-scan-neut; O=$D/out
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
cd $R || exit 5
mkdir -p $O
git status --porcelain > $D/git_status.txt
grep -q "src/urea_scan.py" $D/git_status.txt && { echo "src/urea_scan.py modified: refused"; exit 6; }
COMMIT=$(git rev-parse HEAD); CODE=$(sha256sum src/urea_scan.py | cut -c1-64)
echo -e "name\tinput\tbox_A\tinput_sha256\tcommit\turea_scan_sha256" > $D/MANIFEST.tsv
one() {  # name input box
  echo -e "$1\t$2\t$3\t$(sha256sum "$2" | cut -c1-64)\t$COMMIT\t$CODE" >> $D/MANIFEST.tsv
  $P -I src/urea_scan.py "$2" --box "$3" --csv $O/$1.csv -o $O/$1.json > $O/$1.log 2>&1 || echo "FAILED $1 (see out/$1.log)"
}
echo "start $(date -Is) commit $COMMIT urea_scan $CODE"
one pilot-r10-T400-neut.eq runs/pilot-r10-T400-neut/eq.xyz 29.729979 &
one pilot-r10-T400-neut.prod runs/pilot-r10-T400-neut/prod.xyz 29.729979
wait
echo "end $(date -Is); outputs: $(ls $O/*.json | wc -l) json"
