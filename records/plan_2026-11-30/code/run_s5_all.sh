#!/bin/bash
cd /workspace/eternity-qjr/research/shor21_plan_2026-11-30/code
P=/workspace/qvenv/bin/python
for args in "2 cx6 g central" "2 rp ws central" "4 cx6 g central" "4 rp ws central" "2 cx6 nomult central" \
            "2 cx6 g no_memory" "2 rp ws no_memory" "2 cx6 g optimistic" "2 rp ws optimistic" "4 rp ws optimistic" \
            "2 rp ws central_coherent" "2 rp ws pessimistic" "2 cx6 g pessimistic" "4 cx6 g no_memory" "4 rp ws no_memory" "4 cx6 g optimistic"; do
  echo "== $args $(date +%T)"; $P s5_helios_noise.py $args 1050 | rg 'lobe_mass_noisy|P_no_error|seconds'
done
echo ALLDONE
