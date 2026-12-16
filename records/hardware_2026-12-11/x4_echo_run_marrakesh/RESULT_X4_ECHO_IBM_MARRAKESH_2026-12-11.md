# RESULT: x4 then x16 echo test on ibm_marrakesh, plain, DD on and DD off (Fri Dec 11, 2026)
Run under PLAN v3 (research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11/PLAN_X4_ECHO_KINGSTON_MARRAKESH_2026-12-11_v3.md, sha256 59fba14f29a3ccdc80dbe4427a10be26e5a7a6c8a34db8856d0a6f5d0d0c1dbd), exactly as written. Authority: Sterling t1246u, 8:49 PM ET. No pre-submit model rerun. MEASURED, judged only against ibm_marrakesh's own sealed MODELED prediction X4_ECHO_PREDICTION_IBM_MARRAKESH_2026-12-11.md (sha256 f1b4e312517b97e2c9a520bcf9fc8b5bce85d7626824e5342f9b5822c955cbc0). Sealed bands are scenario-grid ranges, not confidence intervals.

## Run
- Guards: ALL GUARDS PASSED (guard_output_2026-12-11_205537ET.json, sha256 679247d7ec216ca11a607f7c7b83d58d29af66ccb941e08fab443959b11255cd): seals: plan v3, own prediction, Dec 4 prediction, v1, v2, ceilings.json, PLAN_SEAL_v3 entries; manifest + circuit file sha256; 84 circuits: 918 CZ each, 0 swaps, ISA on ibm_marrakesh; recompile seed 2026 level 2 = manifest; 6 pre-submit reads: timestamp seen, values equal; rule B pick unchanged; usage + floor; operational.
- Job dceajft97ukc738s9740: one SamplerV2 job, 84 circuits × 2,048 shots, runtime DD off, twirling off, max_execution_time 120 s, no mitigation, no Fire Opal. Submitted 2026-12-11 08:56:11 PM ET; IBM timestamps created 08:56:15 PM ET, running 08:56:16 PM ET, finished 08:57:36 PM ET; result back 2026-12-11 08:58:08 PM ET.
- Qubits (rule B on run-day calibration): 137, 145, 146, 147, 148, 149 (score 0.2152; mapping Dec 4 qubit→physical {'1': 145, '2': 146, '3': 147, '4': 148, '5': 149, '16': 137}). Plan-time preview was 91, 98, 109, 110, 111, 112.
- Calibration: 08:43:37 PM ET in all 6 reads before and all 6 after; qubit/edge values equal to the manifest in all 12 (post equal: [True, True, True, True, True, True]). Spans more than one calibration: False.
- IBM seconds: 64 billed (plan estimate about 62). Left 9,161 of 10,800 (1,639 used), read 2026-12-11 08:57:42 PM ET.

## Score (plan v3 section 4; raw counts, plug-in binomial SE; 95% = ±1.96 SE)
| | DD on | DD off |
|---|---|---|
| p̄_own (mean return) | 0.062105 | 0.060210 |
| SE, 95% CI | 0.000822, [0.060494, 0.063716] | 0.000807, [0.058629, 0.061791] |
| check (a) line 1/64 + 3 SE | 0.018091: passed | 0.018045: passed |
| p̄_other41 | 0.015696 | 0.016413 |
| Δ_sig, SE, z | 0.046409, 0.000837, 55.48: check (b) passed | 0.043797, 0.000822, 53.31: check (b) passed |
| signal | yes | yes |
| c = 1 / c = 0 subsets | 0.05592 / 0.06829 | 0.04290 / 0.07752 |
| per-input range | 0.0400 to 0.0947 | 0.0293 to 0.1294 |
| sealed band | 0.031 to 0.064 | 0.029 to 0.072 |
| **label** | **pass** | **pass** |

- DD on − DD off = +0.001895, SE 0.001152, 95% CI [-0.000362, +0.004152]. Sealed -0.007 to +0.01. **pass**.
- Bootstrap check (400, seed 42): SE 0.000823 / 0.000776 / 0.001140, agreeing with the formulas.
- **Whole test on ibm_marrakesh: pass.**

New rows only in milestones/results_table_2026-12-11_v22_PROPOSAL.md. No past row, label or ceilings.json changed. Nothing published. Files: sha256 in SHA256SUMS.txt.
