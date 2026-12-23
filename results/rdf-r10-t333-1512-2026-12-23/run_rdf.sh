#!/bin/bash
# Structure of the 1512-atom MLMD (r = 1.0, ionic start, 333 K, warm300) against the AIMD.
# Written 2026-12-23 by the agent (owner: "ok, registra e começa a RDF"). Only the ion start has
# a 333 K AIMD reference on SDumont (r10_ion, the owner's table); neut and reag wait for theirs.
# Test: runs/prod-r10-T333-ion, its production so far (prod 350-1000 ps, t* = 350 ps by
#   eq_point.py): prod2 steps 150000..800000 every 500 (0.5 ps), 1301 frames, 5 blocks of 130 ps;
#   src/rdf_aimd_v1/rdf.py v1 (owner's, sha256 7c710bba...), xyz mode, same bins as the AIMD.
# RULE, fixed before any output is read (2026-12-23; rdf-aimd-v1 quantities, as on 2026-12-21):
#   (A) against the AIMD r10_ion at 333 K (432 atoms, 5 ps): per pair (src/rdf_compare.py,
#       landmarks on the AIMD curve) pass if |dr_peak| <= 0.04 A and |dcn at the AIMD first
#       minimum| <= 2 sigma. g at the peak is reported, not judged; pairs whose AIMD g never
#       reaches 0.5 are not judged. Reported per pair; no claim rests on it.
#   (B) against each of the 3 warm300 432-atom replicas of r10_ion (ID-3 runs, 5 ps each):
#       the same quantities, reported only (box size and sampling, same model).
#   Limits: r10_ion gave frames to training (consistency, not an independent test); the AIMD is
#   5 ps, the MLMD 650 ps; the MLMD has H at the D mass and the per-dof thermostat (classical
#   structure unchanged); 1512 against 432 atoms; one MLMD run.
# Clean shell:
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/rdf-r10-T333-1512/run_rdf.sh \
#       >> runs/rdf-r10-T333-1512/run.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/rdf-r10-T333-1512
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
W=$R/runs/rdf-w300-T333            # 2026-12-21 (results/rdf-w300-t333-2026-12-21)
WANT_RDF=7c710bba297009d50a4714a032a20b4d9c28e5eb4cc621b311cc11d6722767a1
WANT_MODEL=91d2214d50a4bb31a338b9e943aba5648044d5ceccecea6e79293f71313cce58
cd $R || exit 5
RDF=$(sha256sum src/rdf_aimd_v1/rdf.py | cut -c1-64); CMP=$(sha256sum src/rdf_compare.py | cut -c1-64)
[ "$RDF" = "$WANT_RDF" ] || { echo "rdf.py differs from the owner's: refused"; exit 6; }
COMMIT=$(git rev-parse HEAD); git status --porcelain > $D/git_status.txt
[ -s $D/git_status.txt ] && { echo "dirty tree: refused (see git_status.txt)"; exit 7; }
d=$R/runs/prod-r10-T333-ion
[ -f $d/prod2.done ] || { echo "ion prod2 not done: refused"; exit 8; }
read L ms < <($P -I -c "import json,sys; j=json.load(open(sys.argv[1])); print(j['structure']['box_A'], j['model']['sha256'])" $d/run.json)
[ "$ms" = "$WANT_MODEL" ] || { echo "not warm300: refused"; exit 9; }
mkdir -p $D/frames $D/mlmd $D/compare
echo "start $(date -Is) commit $COMMIT rdf $RDF rdf_compare $CMP"
f=$D/frames/ion-prod-350-1000ps-every0.5ps.xyz
python3 -I $D/select_frames.py $d/prod2.xyz $f 150000 800000 500
echo -e "kind\tname\tsource\tsource_sha256\tbox_A\tmodel_sha256" > $D/MANIFEST.tsv
echo -e "mlmd-src\tion prod2\t$d/prod2.xyz\t$(sha256sum $d/prod2.xyz | cut -c1-64)\t$L\t$ms" >> $D/MANIFEST.tsv
echo -e "mlmd-frames\tion 350-1000 ps\t$f\t$(sha256sum $f | cut -c1-64)\t$L\t$ms" >> $D/MANIFEST.tsv
n=r10_ion.T333.mlmd-warm300-1512-prod350-1000
/usr/bin/time -f "rdf cpu %U+%S s wall %e s maxrss %M kB" $P -I src/rdf_aimd_v1/rdf.py xyz $f \
    --box $L --name $n -o $D/mlmd > $D/mlmd/$n.log 2>&1 || { echo "FAILED rdf"; cat $D/mlmd/$n.log; exit 10; }
tail -2 $D/mlmd/$n.log
ref=$W/aimd/r10_ion.T333.aimd.rdf.csv
echo -e "aimd-ref\tr10_ion T333\t$ref\t$(sha256sum $ref | cut -c1-64)\t-\t-" >> $D/MANIFEST.tsv
$P -I src/rdf_compare.py $D/mlmd/$n.rdf.csv $ref --max-sigma 2 -o $D/compare/A-aimd.json \
    > $D/compare/A-aimd.txt 2>&1
for k in 1 2 3; do
  rk=$W/mlmd/r10_ion.T333.mlmd-warm300-s$k.rdf.csv
  echo -e "mlmd432-ref\tr10_ion s$k\t$rk\t$(sha256sum $rk | cut -c1-64)\t-\t-" >> $D/MANIFEST.tsv
  $P -I src/rdf_compare.py $D/mlmd/$n.rdf.csv $rk --max-sigma 2 -o $D/compare/B-432-s$k.json \
      > $D/compare/B-432-s$k.txt 2>&1
done
python3 -I $D/summarize.py $D/compare > $D/summary.txt 2>&1 || echo "FAILED summarize"
$P -I $D/plot_rdf.py $D/fig-rdf-r10-ion-1512-vs-aimd.png $ref $D/mlmd/$n.rdf.csv \
    $W/mlmd/r10_ion.T333.mlmd-warm300-s{1,2,3}.rdf.csv || echo "FAILED plot"
echo "end $(date -Is)"
