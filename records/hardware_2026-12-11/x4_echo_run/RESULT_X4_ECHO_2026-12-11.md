# RESULT: x4 then x16 echo test on ibm_fez, plain, DD on and DD off (Fri Dec 11, 2026)
Run under PLAN v2 (research/shor21_2026-12-01/x4_echo_plan_2026-12-11/PLAN_X4_ECHO_IBM_FEZ_2026-12-11_v2.md, sha256 178c5daad0a4b079fceccfad5f4cbc54501f115e11b29c38ca8054f5bcddfbf4), exactly as written. Authority: Sterling t1238u, 5:20 PM ET. Pre-submit model rerun dropped. MEASURED, judged against the MODELED prediction X4_ECHO_PREDICTION_2026-12-04.md (sha256 527a70b6…d770d). Not externally validated. Nothing published.

## Run
- Guards: all passed (guard_output_*.json). Seals; manifest and circuit sha256; 84 circuits with 918 CZ each, 0 swaps, native; recompile = manifest; 6 pre-submit reads 5:23:20–5:23:42 PM ET all show calibration 4:07:18 PM ET with values equal to the manifest; rule B pick unchanged; 9,347 s left (floor met); ibm_fez operational.
- Job dce7ft8m0k8s738m4b9g: one SamplerV2 job, 84 circuits × 2,048 shots, runtime DD off, twirling off, max_execution_time 120 s, no mitigation, no Fire Opal. Created 5:23:49 PM, running 5:23:51 PM, finished 5:25:06 PM ET.
- Qubits (rule B, unchanged from the preview): 101, 116, 120, 121, 122, 123 (Dec 4 qubit 1→123, 2→122, 3→121, 4→116, 5→101, 16→120).
- Calibration: 4:07:18 PM ET in all 6 reads before and all 6 after; qubit/edge values equal in all 12. One calibration.
- IBM seconds: 60 billed (plan estimate about 61). Left 9,287 of 10,800 (1,513 used), read 5:25:11 PM ET.

## Score (plan v2 section 4; raw counts, plug-in binomial SE; 95% = ±1.96 SE)
| | DD on | DD off |
|---|---|---|
| p̄_own (mean return) | 0.026948 | 0.038295 |
| SE, 95% CI | 0.000552, [0.025867, 0.028030] | 0.000651, [0.037020, 0.039570] |
| check (a) line 1/64 + 3 SE | 0.017280: passed | 0.017577: passed |
| p̄_other41 | 0.015456 | 0.016570 |
| Δ_sig, SE, z | 0.011492, 0.000562, 20.46: check (b) passed | 0.021726, 0.000663, 32.77: check (b) passed |
| signal | yes | yes |
| c = 1 / c = 0 subsets | 0.02281 / 0.03109 | 0.02572 / 0.05087 |
| per-input range | 0.0151 to 0.0420 | 0.0127 to 0.1006 |
| sealed band | 0.038 to 0.082 | 0.036 to 0.092 |
| **label** | **miss below the prediction** | **pass** |

- DD on − DD off = −0.011347, SE 0.000853, 95% CI [−0.013019, −0.009675]. Sealed −0.010 to +0.010. **Miss below the prediction**; within shot noise of the line (−0.010 is inside the 95% interval).
- Bootstrap check (400, seed 42): SE 0.000558 / 0.000640 / 0.000831, agreeing with the formulas.
- **Whole test: not a full pass** (DD on miss below, DD off pass, difference miss below).
- Sealed bands are scenario-grid ranges, not confidence intervals. The shot error covers shot noise only.

## Candidate reasons for the misses (only candidates, not conclusions)
Stage B report section 9: idle T1/T2 decoherence in the long routed circuits; crosstalk/ZZ, leakage, coherent errors, measurement-induced dephasing, feed-forward latency, drift; per-qubit and per-edge spread (one median for every qubit and gate); depolarizing, Markovian noise only; one SABRE seed (2026) at optimization level 2. Plan v2 addition: the qubit choice (the prediction assumed median-quality qubits).

## Files (sha256 in SHA256SUMS.txt)
echo_lib.py, prepare.py, run.py, score.py, calibration_prepare_*.json, manifest_frozen_*.json, circuits_84_*.qpy, guard_output_*.json, calibration_pre_submit_*.json, raw_counts_84.json, calibration_post_result_*.json, job_record.json, state.json, score.json, run.log, run_stdout.txt. New results row only in milestones/results_table_2026-12-11_v21_PROPOSAL.md.
