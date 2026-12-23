#!/bin/bash
# MSD per element in the regime-A trajectories of r = 1.0 at 333 K (warm300, 1512 atoms), to size a
# regime-B run (ADR-0023, proposed). Written 2026-12-23 by the agent (owner: "ok, cancela o prod3 e
# roda a MSD"). 0 UA (login node).
# Question: do Al, Cl and urea leave their cages within a few hundred ps in regime A?
# Data: ion prod 350-1000 ps (its production so far; the registered frames of rdf-r10-t333-1512,
#   every 0.5 ps, 1301 frames); reag prod 500-1000 ps (prod1b steps 300000..800000 every 500,
#   1001 frames; reag is still relaxing, so its MSD is not stationary). neut: prod2 running, left out.
# RULE, fixed before any output is read (2026-12-23): per element and start, beta = slope of
#   log MSD against log tau over the last decade, tau 15-150 ps (msd.py). beta >= 0.9: "diffusive
#   within 150 ps"; 0.5 <= beta < 0.9: "subdiffusive (cage escape under way)"; beta < 0.5: "caged".
#   MSD(150 ps) reported. Regime A slows motion (per-dof friction 10 ps^-1, H at the D mass), so
#   these MSDs are lower than regime B's would be: a planning estimate, never a transport number.
# Clean shell:
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/msd-r10-T333/run_msd.sh \
#       >> runs/msd-r10-T333/run.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/msd-r10-T333
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
SEL=$R/runs/rdf-r10-T333-1512/select_frames.py
ION=$R/runs/rdf-r10-T333-1512/frames/ion-prod-350-1000ps-every0.5ps.xyz
WANT_ION=40ddec536347797b10ddcafaaeaa675fa32f7513d17533ab6146b63ae2882d26   # SHA256SUMS_store.txt
L=29.729979
cd $R || exit 5
COMMIT=$(git rev-parse HEAD); git status --porcelain > $D/git_status.txt
[ -s $D/git_status.txt ] && { echo "dirty tree: refused (see git_status.txt)"; exit 7; }
[ "$(sha256sum $ION | cut -c1-64)" = "$WANT_ION" ] || { echo "ion frames changed: refused"; exit 6; }
mkdir -p $D/frames
echo "start $(date -Is) commit $COMMIT msd.py $(sha256sum $D/msd.py | cut -c1-12) plot $(sha256sum $D/plot_msd.py | cut -c1-12)"
REAG=$D/frames/reag-prod-500-1000ps-every0.5ps.xyz
python3 -I $SEL $R/runs/prod-r10-T333-reag/prod1b.xyz $REAG 300000 800000 500
echo -e "start\tframes\tsha256" > $D/MANIFEST.tsv
echo -e "ion\t$ION\t$WANT_ION" >> $D/MANIFEST.tsv
echo -e "reag\t$REAG\t$(sha256sum $REAG | cut -c1-64)" >> $D/MANIFEST.tsv
/usr/bin/time -f "cpu %U+%S s" $P -I $D/msd.py $ION $L 0.5 150 $D/msd-ion ion
/usr/bin/time -f "cpu %U+%S s" $P -I $D/msd.py $REAG $L 0.5 150 $D/msd-reag reag
$P -I $D/plot_msd.py $D/fig-msd-r10-T333.png $D/msd-ion.csv $D/msd-reag.csv || echo "FAILED plot"
echo "end $(date -Is)"
