# x4 block echo test on IBM Heron (ibm_fez): MODELED prediction, DD on and off

Written Fri Dec 4, 2026, 2:15 PM ET, before any hardware run of this test. No hardware run has taken place, and none is authorized by this file.
Eternity Aion Quantum Lab (Sterling Delano, founder). MODELED: our simulation of a noise model built from IBM's published calibration. This is not a measurement.

## The test
- **Circuit per input:** prepare |c, v⟩ with X gates. Apply the RTOF ×4 block (`rtof_x4_block_decomposed.qasm`, sha `c69947d6…0f04`, 241 cx), a barrier, then the RTOF ×16 block (`rtof_x16_block_decomposed.qasm`, sha `10688da6…849a`, 241 cx; this is the exact inverse of ×4). Measure all 6 lines.
- **Inputs:** all 42 (c ∈ {0,1}, v = 0…20), the same 42 points as the package checks.
- **Ideal:** return probability 1 for each input (checked by statevector, all 42).
- **Statistic:** the mean over the 42 inputs of P(recorded 6-bit string = input). Raw counts: no readout mitigation, no post-selection. Subsets with c = 1 and c = 0 are also given. If every outcome were equally likely (no signal), the return probability would be 1/64 = 0.0156.

## Compilation (fixed)
- **Transpile:** qiskit 2.5.2 `transpile(basis_gates=['cz','rz','sx','x'], optimization_level=2, seed_transpiler=2026)` on the ibm_fez coupling map. The barrier between the halves stops the forward and inverse blocks cancelling.
- **Result:** 918 CZ, 1,920 sx, 70 x, 1,152 rz.
- **Layout:** SABRE chose ibm_fez physical qubits {1, 2, 3, 4, 5, 16}.
  - Initial layout, logical (val0..val4, ctrl) → physical: [5, 16, 2, 3, 1, 4].
  - Final layout: [4, 5, 2, 16, 1, 3].
- **Schedule:** ALAP with ibm_fez durations: CZ 68 ns, sx/x 24 ns, rz 0, dt 4 ns. Circuit duration 78.2 µs.
  - DD on: XX sequence (qiskit `PadDynamicalDecoupling`) in every idle window, which adds 1,062 X pulses.
  - DD off: plain delays.

## Noise model
- **Gates:** depolarizing p2 on each CZ, and p1 = 3.10e-4 on each sx and x (DD pulses included).
- **Readout:** asymmetric, p(1|0) = 7.81e-3 and p(0|1) = 1.465e-2.
- **Idle:** thermal relaxation on every delay, T1 = 147.5 µs and T2 = 100.8 µs.
- **Source:** all values are ibm_fez medians over 156 qubits / 352 edges from IBM's published calibration (last_update_date 2026-12-04 11:36:17 ET, read-only API fetch on Dec 4). Durations come from the ibm_fez Target, fetched 1:56 PM ET Dec 4. Files: `sources/heron_properties_fetched_2026-12-04.json` (sha `ac966b96…`) and `sources/fez_durations_fetched_2026-12-04.json` (sha `f950089b…`).
- **Scenario grid (fixed here):**
  - p2 ∈ {0.75, 1.0, 1.5} × the median CZ error 2.471e-3.
  - DD on uses T2 = the published T2.
  - DD off uses T2 = the published T2 (a Markovian model, where DD cannot help) and T2/2. The T2/2 case is OUR ASSUMPTION standing in for unrefocused low-frequency dephasing. IBM publishes an echo-type T2, not T2*.
- **Simulation:** Aer density matrix, exact (no trajectories), 42 inputs per scenario. Code `code/echo_model.py` sha `a50b2a08…d08a`; results `data/echo_model_results.json` sha `6ff6c57b…b39c`.

## Prediction (mean return probability over the 42 inputs)

| p2 (× median) | DD on (T2) | DD off (T2) | DD off (T2/2, assumption) |
|---|---|---|---|
| 0.75× (1.85e-3) | 0.082 | 0.092 | 0.072 |
| **1.0× (2.47e-3), central** | **0.062** | **0.069** | **0.055** |
| 1.5× (3.71e-3) | 0.038 | 0.042 | 0.036 |

- **Central prediction:**
  - DD on: 0.062, interval 0.038 to 0.082.
  - DD off: 0.055 to 0.069, interval 0.036 to 0.092.
  - The intervals span the scenario grid. They are model-parameter ranges, not statistical confidence intervals.
- **Subsets at the central p2:**
  - c = 1: DD on 0.059; DD off 0.058 (T2) or 0.046 (T2/2).
  - c = 0: DD on 0.064; DD off 0.079 or 0.064.
- **Spread across the 42 inputs (central):** DD on 0.057 to 0.069; DD off 0.048 to 0.105.
- **DD on minus DD off:** predicted between −0.010 and +0.010 at every p2 in the grid. In this Markovian model DD costs about 0.007 through the extra X-pulse errors and gains about 0.007 only if unrefocused dephasing halves T2.
- **What a hardware DD gain would mean:** a gain of more than about 0.01 on hardware would show idle noise this model leaves out (ZZ crosstalk, quasi-static detuning, TLS).
- **What falls outside the model:** a mean return outside 0.036 to 0.092 (either DD setting), compiled as above on median-quality qubits.
- **Shot noise:** at 1,000 shots per input (42,000 per DD setting), the shot-noise SE of the mean is about 0.0012.

## Caveats
- The hardware run would pick qubits by calibration on the day, not SABRE's {1, 2, 3, 4, 5, 16}. Rates and compilation on the day will differ, so recompile and rerun the model with that day's calibration and state both numbers.
- Not modeled: crosstalk/ZZ, leakage, coherent over-rotation, non-Markovian noise, measurement-induced effects, drift.
- Depolarizing p2 is applied per CZ with no extra relaxation during gates. IBM's RB-derived errors already include decoherence during gates.
- The 1.5× case roughly covers worse-than-median edges.
