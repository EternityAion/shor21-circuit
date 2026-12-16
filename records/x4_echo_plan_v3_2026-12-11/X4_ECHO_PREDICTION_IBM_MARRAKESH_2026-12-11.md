# x4 block echo test on IBM Heron (ibm_marrakesh): MODELED prediction, DD on and off

Written Fri Dec 11, 2026, before any hardware run of this test on ibm_marrakesh. No hardware run has taken place on ibm_marrakesh, and none is authorized by this file. Authority: Sterling t1244u.
Eternity Aion Quantum Lab (Sterling Delano, founder). MODELED: our simulation of a noise model built from IBM's published calibration. This is not a measurement.

## What is the same as X4_ECHO_PREDICTION_2026-12-04.md and what changed
- Model: the exact Stage B script `stage_b_2026-12-04/code/echo_model.py` (sha256 `a50b2a087ab92fdc667255f06e43761d7f36ef0c01b6d3e34245a28ba910d08a`), copied to `echo_model_v3.py` (sha256 `365c8514bad597e47a5e2a2210cc42260a60ee89ec44d1bad7ff2829d0bcdd36`). The only edits (`echo_model_v3.diff`, sha256 `0155a42aec0be65170e79e1bb6e453942b090389b5481ae22f896695334b1289`): calibration file, machine name and output path come from the command line; the output file is never overwritten. Same circuits, compile, schedule, noise channels, scenario grid and statistic.
- Sanity check: the copy, run on the Dec 4 ibm_fez inputs, reproduces all 9 scenarios × 42 inputs of `stage_b_2026-12-04/data/echo_model_results.json` exactly (max difference 0). File `sanity_repro_fez_dec4_echo_model_results.json` (sha256 `636b9fb098867367b963f98633abf9f6890e024956a7e8a486181802f7301475`).
- Changed: only ibm_marrakesh's calibration inputs (same fields, same fetch code as `fetch_heron_props.py` and `fetch_fez_durations.py`) and its coupling map, which is the same 176-edge list as the Dec 4 ibm_fez map (identical: True).
- Nothing from the Dec 11 ibm_fez hardware result is used. No tuning, no new assumptions.

## The test (unchanged)
- Per input: prepare |c, v⟩ with X gates; RTOF ×4 block (`rtof_x4_block_decomposed.qasm`), barrier, RTOF ×16 block (exact inverse); measure all 6 lines. All 42 inputs (c ∈ {0,1}, v = 0…20). Ideal return probability 1 (statevector check: True).
- Statistic: mean over the 42 inputs of P(recorded 6-bit string = input), raw counts, no readout mitigation, no post-selection. No signal (uniform) = 1/64 = 0.0156.

## Compilation (fixed)
- qiskit 2.5.2 `transpile(basis_gates=['cz','rz','sx','x'], optimization_level=2, seed_transpiler=2026)` on the ibm_marrakesh coupling map. Result: 918 CZ, 1920 sx, 70 x, 1152 rz: **918 CZ, same as Dec 4**.
- SABRE layout [1, 2, 3, 4, 5, 16], initial [5, 16, 2, 3, 1, 4], final [4, 5, 2, 16, 1, 3] (same as Dec 4).
- Schedule: ALAP with ibm_marrakesh median durations: CZ 68 ns, sx/x 36 ns, rz 0, dt 4 ns. Circuit duration 91.0 µs before measure. DD on: XX (`PadDynamicalDecoupling`) in every idle window (1125 X in the modeled circuit); DD off: plain delays.

## Noise model inputs (chip medians over 156 qubits / 352 directed CZ entries, as on Dec 4)

| field | value | Dec 4 ibm_fez |
|---|---|---|
| median CZ error (p2 at 1.0×) | 2.6811e-03 | 2.471e-3 |
| median sx error (p1 on sx and x) | 3.7753e-04 | 3.10e-4 |
| readout p(1|0) | 1.4526e-02 | 7.81e-3 |
| readout p(0|1) | 2.4658e-02 | 1.465e-2 |
| T1 | 161.5 µs | 147.5 µs |
| T2 (DD off also T2/2) | 93.3 µs | 100.8 µs |
| durations CZ / sx,x / measure | 68 / 36 / 2684 ns | 68 / 24 / 1660 ns |

- Source: `marrakesh_properties_stageB_fields_readonly_2026-12-11_181936ET.json` (sha256 `81f89f9b0b55a69d04b4e9b5fd218b45a0fede4316cbe0287f4def1671f86b23`) and `marrakesh_durations_readonly_2026-12-11_181936ET.json` (sha256 `5fa19591b9a3729a7d8556dda5e7875661d6709870d6202e3cab08724a586675`), read 2026-12-11 06:19:43 PM ET, calibration last_update 2026-12-11 04:39:26 PM ET. Full read: `live_read_v3_readonly_2026-12-11_181936ET.json`.
- Scenario grid (same as Dec 4): p2 ∈ {0.75, 1.0, 1.5} × median CZ error; DD on uses T2; DD off uses T2 and T2/2 (T2/2 is OUR ASSUMPTION standing in for unrefocused low-frequency dephasing).
- Simulation: Aer density matrix, exact, 42 inputs per scenario. Results `echo_model_results_ibm_marrakesh_2026-12-11.json` (sha256 `53d34f8ffe7c7b4344d87892eca788524f3617985f204b6f6c5e8e45e19384aa`), log `echo_model_marrakesh.log`.

## Prediction (mean return probability over the 42 inputs)

| p2 (× median) | DD on (T2) | DD off (T2) | DD off (T2/2, assumption) |
|---|---|---|---|
| 0.75× (2.011e-03) | 0.064 | 0.072 | 0.055 |
| **1.0× (2.681e-03), central** | **0.049** | **0.054** | **0.043** |
| 1.5× (4.022e-03) | 0.031 | 0.034 | 0.029 |

- **Central prediction:**
  - DD on: 0.049, range 0.031 to 0.064.
  - DD off: 0.043 to 0.054, range 0.029 to 0.072.
  - DD on minus DD off: between -0.007 and +0.010 across the grid (at each p2, DD on minus DD off at T2 and at T2/2: -0.0073, +0.0095, -0.0051, +0.0059, -0.0027, +0.0022).
  - **These ranges span the scenario grid. They are model-parameter ranges, not statistical confidence intervals.** Rounded to 0.001 as on Dec 4; unrounded: DD on 0.03130 to 0.06420, DD off 0.02915 to 0.07152, difference -0.00732 to +0.00953.
- Subsets at central p2: c = 1: DD on 0.046; DD off 0.045 (T2) or 0.035 (T2/2). c = 0: DD on 0.051; DD off 0.063 or 0.050.
- Spread across the 42 inputs (central): DD on 0.044 to 0.056; DD off 0.029 to 0.085.
- What falls outside the model: a mean return outside 0.029 to 0.072 (either DD setting), compiled as above on median-quality qubits.

## Caveats (same as Dec 4)
- The model gives every qubit and edge the same chip-median values. The run places the circuit by Rule B on ibm_marrakesh's cleanest qubits (today's preview [91, 98, 109, 110, 111, 112], score 0.2048 vs 0.0758 at chip medians), so the qubit choice could raise the result. Per plan v3, a result above a band is a miss above the prediction, with the qubit choice as a candidate reason.
- Not modeled: crosstalk/ZZ, leakage, coherent over-rotation, non-Markovian noise, measurement-induced effects, drift. Depolarizing p2 per CZ, no extra relaxation during gates.
- No pre-submit model rerun is planned (as in plan v2). This file does not change after sealing.
