#!/bin/bash
# warm300 structure against the AIMD at 333 K: g(r) and running cn of each warm300 replica of the
# ID-3 runs (runs/w300pt-<seed>-s1..s3: 5 ps NVT after 1 ps eq, dt 0.5 fs, real masses, float64,
# frames every 5 fs, the AIMD's start and box) against the PBE-D3(BJ) AIMD of the same seed
# (5 ps, 1001 frames). 8 seeds whose AIMD is readable on SDumont (Davi's area, read-only).
# Same script for both sides: src/rdf_aimd_v1/rdf.py v1 (owner's; sha256 7c710bba...).
# Written 2026-12-21 by the agent (owner: "sim, segue com o censo e as RDFs").
# RULE, fixed before any output is read (2026-12-21; owner's rdf-aimd-v1 rule, docs/rdf-references.md):
#   Per pair, replica and seed (src/rdf_compare.py landmarks on the AIMD curve): pass if
#   |dr_peak| <= 0.04 A (two bins; rdf.py gives no error for a position) and
#   |dcn at the AIMD first minimum| <= 2 sigma (combined; rdf_compare's upper-bound cn error).
#   g at the peak is reported, not judged. Pairs whose AIMD g never reaches 0.5: not judged.
#   Reading: warm300 disagrees with the AIMD structure for a pair if that pair fails on the same
#   quantity (r or cn) with the same sign in >= 2 of 3 replicas, in >= 4 of the 8 seeds.
#   Otherwise: agreement. r10_mist (in neither model's training) is also shown apart.
#   Limits: 7 of 8 seeds gave frames to training (consistency, not an independent test); 5 ps.
# AIMD references: the owner's 4 (r10_ion, r10_mist, r13_ionA, r13_mist; neumann, aimd mode)
# copied as received; the other 4 computed here (xyz mode on Davi's joined prod_pos.xyz).
# Clean shell:
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/rdf-w300-T333/run_rdf.sh \
#       >> runs/rdf-w300-T333/run.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/rdf-w300-T333
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
A=/scratch/acmes/davi.fileti/mlff-efficiency-studies/data/raw/alcl3_urea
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
SEEDS="r10_ion r10_mist r13_ionA r13_ionB r13_mist r15_ionA r15_ionB r15_mist"
for s in $SEEDS; do
  ref=$A/rdf-aimd-v1/$s.T333.aimd.rdf
  if [ -f $ref.csv ]; then
    cp -p $ref.csv $ref.json $D/aimd/ && cmp -s $ref.csv $D/aimd/$s.T333.aimd.rdf.csv \
      || { echo "FAILED copy $s"; continue; }
    echo -e "aimd-ref\t$s\t-\t$ref.csv\t$(sha256sum $ref.csv | cut -c1-64)\t-\t-\t-" >> $D/MANIFEST.tsv
  else
    t=$A/dataset_AlCl3urea_AIMD/T333/$s/prod_pos.xyz
    L=$(grep -m1 -i '^\s*ABC' $A/dataset_AlCl3urea_AIMD/T333/$s/prod.inp | awk '{print $3}')
    echo -e "aimd-xyz\t$s\t-\t$t\t$(sha256sum $t | cut -c1-64)\t$L\t-\t-" >> $D/MANIFEST.tsv
    $P -I src/rdf_aimd_v1/rdf.py xyz $t --box $L --name $s.T333.aimd -o $D/aimd \
        > $D/aimd/$s.log 2>&1 || { echo "FAILED aimd $s"; continue; }
  fi
  for k in 1 2 3; do
    run=w300pt-$(echo $s | sed 's/_/-T333-/')-s$k; d=$R/runs/$run
    [ -f $d/prod.done ] || { echo "FAILED $run: prod not done"; continue; }
    read L ms < <($P -I -c "import json,sys; j=json.load(open(sys.argv[1])); print(j['structure']['box_A'], j['model']['sha256'])" $d/run.json)
    [ "$ms" = "$WANT_MODEL" ] || { echo "FAILED $run: not warm300"; continue; }
    job=$(ls $d/slurm-$run-*.out | sed 's/.*-\([0-9]*\)\.out/\1/' | paste -sd,)
    echo -e "mlmd\t$s\ts$k\t$d/prod.xyz\t$(sha256sum $d/prod.xyz | cut -c1-64)\t$L\t$job\t$ms" >> $D/MANIFEST.tsv
    n=$s.T333.mlmd-warm300-s$k
    $P -I src/rdf_aimd_v1/rdf.py xyz $d/prod.xyz --box $L --name $n -o $D/mlmd \
        > $D/mlmd/$n.log 2>&1 || { echo "FAILED mlmd $n"; continue; }
    $P -I src/rdf_compare.py $D/mlmd/$n.rdf.csv $D/aimd/$s.T333.aimd.rdf.csv --max-sigma 2 \
        -o $D/compare/$s-s$k.json > $D/compare/$s-s$k.txt 2>&1
    echo "done $n $(date +%T)"
  done
done
python3 -I $D/summarize.py $D/compare > $D/summary.txt 2>&1 || echo "FAILED summarize"
echo "end $(date -Is)"
