#!/bin/bash
# tau of x(AlCl4-) and its 20 ps block means, phase-1 census (prod 0-200 ps) of the three starts,
# with src/autocorr.py (estimator fixed in prod-T333.md, 2026-12-18, owner: "sim"). Exploration;
# reag's tau for the rule needs prod + prod1b (0-1000 ps): this one is not it. Written 2026-12-18
# by the agent. Clean shell:
#   env -i HOME=$HOME PATH=/usr/bin:/bin bash --noprofile --norc runs/prod-r10-T333-census/run_tau.sh \
#       >> runs/prod-r10-T333-census/run_tau.log 2>&1
source /etc/profile >/dev/null 2>&1; module load python/3.10.16_sequana; unset PYTHONPATH
set -u
R=/scratch/acmes/eudes.fileti3/projects/alcl3-urea-mlmd; D=$R/runs/prod-r10-T333-census
P=/scratch/acmes/eudes.fileti3/projects/shared/envs/mace0316_env/bin/python
cd $R || exit 5
[ -z "$(git status --porcelain)" ] || { echo "dirty tree: refused"; exit 7; }
echo "start $(date -Is) commit $(git rev-parse HEAD) autocorr $(sha256sum src/autocorr.py | cut -c1-64)"
for s in reag ion neut; do
  $P -I src/autocorr.py $D/census-$s.species.csv --species AlCl4_m --block-frames 400 \
      -o $D/tau-$s.json || echo "FAILED tau $s"
  echo "done $s $(sha256sum $D/census-$s.species.csv | cut -c1-64)"
done
echo "end $(date -Is)"
