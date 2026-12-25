#!/bin/bash
# warm300 structure against the AIMD at 333 K, second batch: the 7 seeds whose AIMD arrived on
# 2026-12-23 (data/aimd-t333-v1). Same procedure as runs/rdf-w300-T333/run_rdf.sh (2026-12-21):
# g(r) and running cn of each warm300 replica of the ID-3 runs (runs/w300pt-<seed>-s1..s3: 5 ps
# NVT after 1 ps eq, dt 0.5 fs, real masses, float64, frames every 5 fs, the AIMD's start and box)
# against the PBE-D3(BJ) AIMD of the same seed (5 ps, 1001 frames), both with the owner's
# src/rdf_aimd_v1/rdf.py v1 (xyz mode). Replicas run in parallel (8 processes, 1 thread each).
# Written 2026-12-25 by the agent (owner: "ok, começa pelas RDFs das sementes contra a AIMD").
# RULE, fixed before any output is read (2026-12-25; the rule of 2026-12-21, for 7 seeds):
#   Per pair, replica and seed (src/rdf_compare.py landmarks on the AIMD curve): pass if
#   |dr_peak| <= 0.04 A and |dcn at the AIMD first minimum| <= 2 sigma (combined; upper-bound cn
#   error). g at the peak is reported, not judged. Pairs whose AIMD g never reaches 0.5: not judged.
#   A seed fails for a pair if >= 2 of 3 replicas fail on the same quantity with the same sign.
#   Reading 1 (these 7): a pair disagrees if the same quantity and sign fail in >= 4 of 7 seeds.
#   Reading 2 (all 15, with compare/ of 2026-12-21): the same, in >= 8 of 15 seeds.
#   Reading 3 (r10_fora alone, held out of warm300 at 333 K): agrees if no pair fails; fails listed.
#   Limits: the other 6 seeds gave their 333 K AIMD frames to training (consistency, not an
#   independent test); r10_fora at 400 and 450 K gave frames to run2r10m0, the warm start; 5 ps;
#   the cn error is an upper bound, so the cn test is lenient (the size of dcn is reported).
# Clean shell:
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/rdf-w300-T333-b2/run_rdf.sh \
#       >> runs/rdf-w300-T333-b2/run.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/rdf-w300-T333-b2
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
A=$R/data/aimd-t333-v1; OLD=$R/results/rdf-w300-t333-2026-12-21/compare
WANT_RDF=7c710bba297009d50a4714a032a20b4d9c28e5eb4cc621b311cc11d6722767a1
WANT_MODEL=91d2214d50a4bb31a338b9e943aba5648044d5ceccecea6e79293f71313cce58
cd $R || exit 5
RDF=$(sha256sum src/rdf_aimd_v1/rdf.py | cut -c1-64); CMP=$(sha256sum src/rdf_compare.py | cut -c1-64)
SUM=$(sha256sum $D/summarize.py | cut -c1-64)
[ "$RDF" = "$WANT_RDF" ] || { echo "rdf.py differs from the owner's: refused"; exit 6; }
COMMIT=$(git rev-parse HEAD); git status --porcelain > $D/git_status.txt
[ -s $D/git_status.txt ] && { echo "dirty tree: refused (see git_status.txt)"; exit 7; }
mkdir -p $D/aimd $D/mlmd $D/compare
echo -e "kind\tseed\treplica\tsource\tsource_sha256\tbox_A\tjob\tmodel_sha256" > $D/MANIFEST.tsv
echo "start $(date -Is) commit $COMMIT rdf $RDF rdf_compare $CMP summarize $SUM"
SEEDS="r10_fora r10_neut r10_reag r13_neut r13_reag r15_neut r15_reag"
: > $D/tasks.tsv
for s in $SEEDS; do
  t=$A/$s/prod_pos.xyz
  L=$(grep -m1 -i '^\s*ABC' $A/$s/prod.inp | awk '{print $3}')
  echo -e "aimd-xyz\t$s\t-\t$t\t$(sha256sum $t | cut -c1-64)\t$L\t-\t-" >> $D/MANIFEST.tsv
  echo -e "$t\t$L\t$s.T333.aimd\taimd" >> $D/tasks.tsv
  for k in 1 2 3; do
    run=w300pt-$(echo $s | sed 's/_/-T333-/')-s$k; d=$R/runs/$run
    [ -f $d/prod.done ] || { echo "FAILED $run: prod not done"; continue; }
    read Lm ms < <($P -I -c "import json,sys; j=json.load(open(sys.argv[1])); print(j['structure']['box_A'], j['model']['sha256'])" $d/run.json)
    [ "$ms" = "$WANT_MODEL" ] || { echo "FAILED $run: not warm300"; continue; }
    [ "$Lm" = "$L" ] || { echo "FAILED $run: box $Lm, AIMD $L"; continue; }
    job=$(ls $d/slurm-$run-*.out | sed 's/.*-\([0-9]*\)\.out/\1/' | paste -sd,)
    echo -e "mlmd\t$s\ts$k\t$d/prod.xyz\t$(sha256sum $d/prod.xyz | cut -c1-64)\t$Lm\t$job\t$ms" >> $D/MANIFEST.tsv
    echo -e "$d/prod.xyz\t$Lm\t$s.T333.mlmd-warm300-s$k\tmlmd" >> $D/tasks.tsv
  done
done
one() { IFS=$'\t' read -r t L n o <<< "$1"
  $P -I src/rdf_aimd_v1/rdf.py xyz $t --box $L --name $n -o $D/$o > $D/$o/$n.log 2>&1 \
    && echo "done $n" || echo "FAILED rdf $n"; }
export -f one; export P D
xargs -a $D/tasks.tsv -d '\n' -P 8 -I{} bash -c 'one "$1"' _ {}
for s in $SEEDS; do for k in 1 2 3; do
  $P -I src/rdf_compare.py $D/mlmd/$s.T333.mlmd-warm300-s$k.rdf.csv $D/aimd/$s.T333.aimd.rdf.csv \
     --max-sigma 2 -o $D/compare/$s-s$k.json > $D/compare/$s-s$k.txt 2>&1
  [ -s $D/compare/$s-s$k.json ] || echo "FAILED compare $s-s$k"
done; done
python3 -I $D/summarize.py $D/compare $OLD > $D/summary.txt 2>&1 || echo "FAILED summarize"
echo "end $(date -Is)"
