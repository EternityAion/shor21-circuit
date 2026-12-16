# RESULT: x4 then x16 echo test on ibm_kingston, plain, DD on and DD off (Fri Dec 11, 2026)
Run under PLAN v3 (research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11/PLAN_X4_ECHO_KINGSTON_MARRAKESH_2026-12-11_v3.md, sha256 59fba14f29a3ccdc80dbe4427a10be26e5a7a6c8a34db8856d0a6f5d0d0c1dbd), exactly as written. Authority: Sterling t1246u, 8:49 PM ET. No pre-submit model rerun. MEASURED, judged only against ibm_kingston's own sealed MODELED prediction X4_ECHO_PREDICTION_IBM_KINGSTON_2026-12-11.md (sha256 edc10c212a263e7a95a2bc3bb70474eb1b1554730aaee293bfc0b804905b22ea). Sealed bands are scenario-grid ranges, not confidence intervals.

## Run
- Guards: ALL GUARDS PASSED (guard_output_2026-12-11_205208ET.json, sha256 8095706f8a0d532b3018426bdaf322be26ed75b02a36d4a0f1ef82eaffa10953): seals: plan v3, own prediction, Dec 4 prediction, v1, v2, ceilings.json, PLAN_SEAL_v3 entries; manifest + circuit file sha256; 84 circuits: 918 CZ each, 0 swaps, ISA on ibm_kingston; recompile seed 2026 level 2 = manifest; 6 pre-submit reads: timestamp seen, values equal; rule B pick unchanged; usage + floor; operational.
- Job dceahtfamn1s73ar8si0: one SamplerV2 job, 84 circuits × 2,048 shots, runtime DD off, twirling off, max_execution_time 120 s, no mitigation, no Fire Opal. Submitted 2026-12-11 08:52:50 PM ET; IBM timestamps created 08:52:53 PM ET, running 08:52:54 PM ET, finished 08:54:31 PM ET; result back 2026-12-11 08:55:03 PM ET.
- Qubits (rule B on run-day calibration): 79, 91, 92, 93, 94, 95 (score 0.2820; mapping Dec 4 qubit→physical {'1': 91, '2': 92, '3': 93, '4': 94, '5': 95, '16': 79}). Plan-time preview was 79, 91, 92, 93, 94, 95.
- Calibration: 07:52:25 PM ET in all 6 reads before and all 6 after; qubit/edge values equal to the manifest in all 12 (post equal: [True, True, True, True, True, True]). Spans more than one calibration: False.
- IBM seconds: 62 billed (plan estimate about 62). Left 9,225 of 10,800 (1,575 used), read 2026-12-11 08:54:37 PM ET.

## Score (plan v3 section 4; raw counts, plug-in binomial SE; 95% = ±1.96 SE)
| | DD on | DD off |
|---|---|---|
| p̄_own (mean return) | 0.067371 | 0.096098 |
| SE, 95% CI | 0.000854, [0.065697, 0.069045] | 0.000999, [0.094140, 0.098057] |
| check (a) line 1/64 + 3 SE | 0.018187: passed | 0.018622: passed |
| p̄_other41 | 0.015652 | 0.016031 |
| Δ_sig, SE, z | 0.051719, 0.000869, 59.50: check (b) passed | 0.080067, 0.001018, 78.68: check (b) passed |
| signal | yes | yes |
| c = 1 / c = 0 subsets | 0.06885 / 0.06589 | 0.07592 / 0.11628 |
| per-input range | 0.0522 to 0.0840 | 0.0571 to 0.1772 |
| sealed band | 0.077 to 0.152 | 0.069 to 0.166 |
| **label** | **miss below the prediction** | **pass** |

- DD on − DD off = -0.028727, SE 0.001314, 95% CI [-0.031304, -0.026151]. Sealed -0.014 to +0.02. **miss below the prediction**.
- Bootstrap check (400, seed 42): SE 0.000834 / 0.000934 / 0.001241, agreeing with the formulas.
- **Whole test on ibm_kingston: not a full pass.**

## Candidate reasons for the misses (only candidates, not conclusions)
Stage B report section 9: idle T1/T2 decoherence in the long routed circuits; crosstalk/ZZ, leakage, coherent errors, measurement-induced dephasing, feed-forward latency, drift; per-qubit and per-edge spread (one median for every qubit and gate); depolarizing, Markovian noise only; one SABRE seed (2026) at level 2. Plus the qubit choice: the prediction assumed median-quality qubits, and rule B picks cleaner ones.

New rows only in milestones/results_table_2026-12-11_v22_PROPOSAL.md. No past row, label or ceilings.json changed. Nothing published. Files: sha256 in SHA256SUMS.txt.
