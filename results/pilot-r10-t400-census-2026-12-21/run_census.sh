#!/bin/bash
# Census of the 400 K pilot (r = 1.0; run2r10m0, float32, dt 0.5 fs, real masses; prod 0-200 ps,
# frames every 10 fs): src/census.py on neumann's extract_species.py (verbatim). Exploration only,
# never judged (ADR-0020: run2r10m0 is an exploration model). It decides the sampling strategy
# (temperature series or not), not a claim. Written 2026-12-21 by the agent (owner: "sim, segue
# com o censo e as RDFs").
# RULE, fixed before any output is read (2026-12-21):
#   Question: do ion and neut change their speciation at 400 K within 200 ps?
#   Quantity: x(AlCl4-) per 20 ps block (2000 frames), src/autocorr.py block means.
#   "Exchange at 400 K" if, in ion or neut, |last block - first block| >= 2/126 (two Al; at 333 K
#   both stayed within one Al). The T series is viable at 400 K only if ion and neut move toward
#   each other; otherwise 400 K does not help and the alternative is enhanced sampling.
# Two pieces per start (--stop 10000 / --start 10000) to stay far from `ulimit -t 1800`; the
# species tables are joined (header once) before autocorr. One BLAS thread. Clean shell:
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/pilot-r10-T400-census/run_census.sh \
#       >> runs/pilot-r10-T400-census/run.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/pilot-r10-T400-census
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
WANT_ES=0dbd8f5edfc254325380457e3c309b8a0db7c53c3799d58e237d5cfbce590c3e   # neumann, 2026-12-18
cd $R || exit 5
ES=$(sha256sum src/extract_species.py | cut -c1-64); CEN=$(sha256sum src/census.py | cut -c1-64)
AC=$(sha256sum src/autocorr.py | cut -c1-64)
[ "$ES" = "$WANT_ES" ] || { echo "src/extract_species.py differs from neumann's: refused"; exit 6; }
COMMIT=$(git rev-parse HEAD); git status --porcelain > $D/git_status.txt
[ -s $D/git_status.txt ] && { echo "dirty tree: refused (see git_status.txt)"; exit 7; }
echo -e "run\tjob\tinput\tbox_A\tinput_sha256\trun_commit\tmodel_sha256\tcommit\textract_species_sha256\tcensus_sha256\tautocorr_sha256" > $D/MANIFEST.tsv
echo "start $(date -Is) commit $COMMIT extract_species $ES census $CEN autocorr $AC"
one() {
  local s=$1 run=pilot-r10-T400-$1; local d=$R/runs/$run; local in=$d/prod.xyz
  [ -f $d/prod.done ] || { echo "FAILED $run: prod not done"; return; }
  local box rc ms job
  read box rc ms < <($P -I -c "import json,sys; j=json.load(open(sys.argv[1])); print(j['structure']['box_A'], j['provenance']['commit'], j['model']['sha256'])" $d/run.json)
  job=$(ls $d/slurm-$run-*.out | sed 's/.*-\([0-9]*\)\.out/\1/' | paste -sd,)
  echo -e "$run\t$job\t$in\t$box\t$(sha256sum $in | cut -c1-64)\t$rc\t$ms\t$COMMIT\t$ES\t$CEN\t$AC" >> $D/MANIFEST.tsv
  /usr/bin/time -f "cpu %U+%S s wall %e s" $P -I src/census.py $in --box $box --stop 10000 \
      -o $D/census-$s.p1 > $D/census-$s.p1.log 2>&1 || { echo "FAILED $run piece 1"; return; }
  /usr/bin/time -f "cpu %U+%S s wall %e s" $P -I src/census.py $in --box $box --start 10000 \
      -o $D/census-$s.p2 > $D/census-$s.p2.log 2>&1 || { echo "FAILED $run piece 2"; return; }
  { cat $D/census-$s.p1.species.csv; tail -n +2 $D/census-$s.p2.species.csv; } > $D/census-$s.species.csv
  $P -I src/autocorr.py $D/census-$s.species.csv --species AlCl4_m --block-frames 2000 \
      -o $D/tau-$s.json || echo "FAILED tau $s"
  echo "done $run $(date +%T) | $(tail -1 $D/census-$s.p1.log) | $(tail -1 $D/census-$s.p2.log)"
}
for s in reag ion neut; do one $s & done
wait
echo "end $(date -Is)"
