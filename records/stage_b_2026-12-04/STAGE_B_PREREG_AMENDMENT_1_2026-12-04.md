# Stage B pre-registration, amendment 1 (seed scheme). Fri Dec 4, 2026, written 4:40 PM ET

The original pre-registration, `STAGE_B_PREREG_2026-12-04.md` (sha256 c02b9cb9b4c48e27dd45d7cab8d5586b7585fb2cf4f0be79f595a4c478ae2baa), is unchanged. This file records one deviation from it and the reason.

## What was wrong
- The pre-registered seeds were "10,000·point + batch" for 20 batches of 100 shots. Aer gives shot i of a run the seed seed_simulator + i.
- Test record: `data/diag_seed_overlap.json`. Shot k+1 of seed 20000 is identical to shot k of seed 20001.
- Effect: consecutive batch seeds re-used 99 of 100 trajectories. Each point therefore had about 119 distinct trajectories, not 2,000, and the batch standard errors were too small.
- How it was found: the pre-registered second-simulator check failed to agree. At all-to-all p2 = 1e-3, base 2, mid-circuit, Aer's native mid-circuit run gave a lobe of 0.0993 ± 0.0055 (seed 777) and 0.1013 ± 0.0055 (seed 914253; the seed-778 run duplicated seed 777 for the same reason). The v1 pipeline gave 0.0837 ± 0.0007, a 2.85σ gap from one run alone.
- Fresh pipeline runs of 400 trajectories with non-overlapping seeds gave 0.1023 (1 thread) and 0.1022 (3 threads). Those agree with the native runs.
- The v1 outputs were moved, not deleted, to `data/runs_v1_SUPERSEDED_seed_overlap/` and are not reported as results.

## Change
- Seeds are now 10,000·point + 100·batch. Each batch's per-shot seeds are disjoint, and all 2,000 per-shot seeds within a point are distinct and do not overlap other points.
- Everything else in the pre-registration is unchanged: statistic, bins, noise model, layouts, N = 2,000 as 20×100, the uncertainty method and the shot formulas.
- The second-simulator comparison will use the v2 point at all-to-all p2 = 1e-3, base 2, mid-circuit, against the two independent native runs (seeds 777 and 914253).
- The x4 echo prediction (`X4_ECHO_PREDICTION_2026-12-04.md`, sha 527a70b6…) used exact density matrices, not trajectories, so it is unaffected.
