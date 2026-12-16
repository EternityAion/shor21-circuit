#!/bin/bash
# S5 transport sweep (Dec 1). nice 19, 2 workers each. MODELED.
cd /workspace/eternity-qjr/research/shor21_2026-12-01/code
P=/workspace/qvenv/bin/python
for s in 0.0833333 0.125 0.25 0.3333333 0.5; do
  for b in 2 4; do echo "== A2 b$b s=$s $(date +%T)"; nice -n 19 $P s5_transport_sweep.py $b rp ws $s 1050 2; done
done
for s in 0.0833333 0.125 0.25; do
  for b in 2 4; do echo "== Gidney b$b s=$s $(date +%T)"; nice -n 19 $P s5_transport_sweep.py $b cx6 g $s 1050 2; done
done
echo ALLDONE $(date +%T)
