# Shor-21 Stage B: pre-registration (MODELED work), Fri Dec 4, 2026, written 1:58 PM ET

Written before any noisy simulation was run. Only noiseless checks, gate counts after transpiling, and timing probes (which print no statistic) were run before this file was hashed.
Owner: Eternity Aion Quantum Lab (Sterling Delano, founder). Simulation only. Our own box, free compute. No hardware, no cloud simulators, no quantum credits.

## Input
- `sources/shor21_rtof_full_decomposed.qasm`: a copy of `qasm/shor21_rtof_full_decomposed.qasm` from package v1.1 (`rtof_full_2026-12-03/package_v1.1_2026-12-04/eternity_shor21_rtof_package_v1.1_2026-12-04/`). sha256 `64096bb56bc5d6a1784e6566300d193ef9c062fd3864507b25a1ddb17a962f99`, which matches MANIFEST.sha256. It has 2,171 cx, 10 mid-circuit measurements, and 45 classically controlled phases.
- Variants built by `code/build_circuits.py`, stored in `data/qasm_variants/`:
  - `base2_mcm` (the file as it is): sha `64096bb5…`, 2,171 two-qubit gates.
  - `base2_deferred`: the 45 feed-forward phases become `cp`, and all measurements move to the end. sha `3fa8e607…`, 2,216 two-qubit gates.
  - `base4_mcm` and `base4_deferred`: the matched base-4 control (S3 control (ii)). Same blocks with the ×4 and ×16 slots swapped, and first xor 1^4. sha `02fb4e06…` / `19e7b460…`, 2,171 and 2,216 two-qubit gates.
- Both versions are simulated: 2,171 with mid-circuit measurement, and 2,216 with deferred measurement.

## Noise model (gate-level, Markovian, depolarizing)
- **Two-qubit:** depolarizing p2 ∈ {1e-2, 3e-3, 1e-3, 3e-4, 1e-4} after every two-qubit gate (qiskit `depolarizing_error(p2, 2)`: ρ → (1−p2)ρ + p2·I/4 on the pair). This is swept, not taken from published data.
- **Single-qubit:** depolarizing p1 = 3.104542e-4 after every `sx` and `x`. `rz` is virtual and error-free (IBM convention). p1 is the median `sx` error over 156 qubits of ibm_fez, from IBM's published calibration with last_update_date 2026-12-04 11:36:17 ET, read through the IBM Quantum Platform backend-properties API (read-only, no jobs) at 1:41 PM ET Dec 4. File: `sources/heron_properties_fetched_2026-12-04.json`, sha `ac966b96…`.
- **Readout:** asymmetric classical flip on every recorded bit, p(1|0) = 7.8125e-3 and p(0|1) = 1.46484e-2 (ibm_fez medians, same source). In the mid-circuit version a flipped bit also drives the feed-forward phases.
- **Not modeled (caveats):** idle T1/T2 decoherence, measurement-induced dephasing and feed-forward latency, crosstalk, leakage, coherent errors, drift.
- **Cross-check:** ibm_kingston and ibm_marrakesh medians from the same fetch are reported for context but not used.

## Layouts
1. **All-to-all:** the circuit is translated to {cx, rz, sx, x} with `optimization_level=0`, so the two-qubit count stays at exactly 2,171 (mid-circuit) or 2,216 (deferred, with each `cp` as one two-qubit gate carrying p2).
2. **IBM Heron after routing:**
   - Coupling map: ibm_fez (156 qubits, heavy-hex, 352 directed edges, from the same fetch).
   - `qiskit.transpile(basis_gates=['cz','rz','sx','x'], optimization_level=2 (the qiskit default), seed_transpiler=2026)`.
   - The mid-circuit version is routed as its pre-IQFT part. Its IQFT needs no two-qubit gates, only `h`, which is 1 `sx`, plus virtual feed-forward phases. The deferred version is routed as the whole circuit.
   - The two-qubit count p2 applies to is the CZ count after routing. Counts at optimization levels 0 to 3 are reported for information.
   - Physical qubits not touched are dropped before simulation.

## Simulation method
- **Method:** noisy state-vector trajectories with qiskit-aer 0.17.2 (`method='statevector'`), up to 15 active qubits. A density matrix at 15 qubits needs 2^30 complex entries (17 GB, more than this box's RAM), so it was ruled out.
- **Per trajectory:** the state vector at the end is saved, and the exact reduced density matrix of the 10 exponent qubits is formed. The average over trajectories estimates the noisy ρ_exp.
- **Mid-circuit version:** the semiclassical IQFT is applied to ρ_exp as an exact channel, branching on every recorded bit. This includes: the `h` pulse error p1, the measurement, the readout flip feeding into later phases, and error-free virtual phases.
- **Deferred, all-to-all:** the exact channel uses `h` with p1 and `cp` with p2, then the readout channel.
- **Deferred, Heron:** the routed full circuit is simulated, then the readout channel is applied to the measured qubits.
- **Trajectories:** N = 2,000 per point, as 20 batches of 100, with seeds 10,000·point + batch. Each trajectory gives a full output distribution, not one shot.
- **Uncertainty:**
  - Every statistic is computed per batch. The reported value is the mean over the 20 batches, and the SE is the standard deviation of the 20 batch values divided by √20.
  - The interval for shots-needed is the 2.5–97.5 percentile of a bootstrap over batches (2,000 resamples, seed 42).
- **Validation (a second simulator):** at all-to-all p2 = 1e-3, base 2, mid-circuit, Aer's own mid-circuit measurement plus `if` with native readout error is run directly on the full circuit for 3,000 shots, one shot per trajectory, and compared with our pipeline (difference / combined SE reported).
- **Noiseless check:** the pipeline at p = 0 must reproduce the exact ideal distribution (S3 `ideal(2)`, `ideal(4)`) to TV < 1e-9. The bit-order mapping of y is fixed by this check.

## Test statistics (as in S3; outcome y = 0 … 1,023)
1. **P(r=6), the chance one run recovers period 6:** P(some continued-fraction convergent of y/1024 with denominator < 21 has denominator exactly 6). This is the S3 strict definition. Ideal 0.331; uniform-random 0.078 (to be printed from code).
2. **Lobe mass L:** the probability that y is in the 14 pre-registered bins (168–174 and 850–856). Ideal 0.31884; uniform 14/1024.
3. **Shots for a 5σ period-6 signal**, one-sided z = 5 at 90% power:
   - (a) One-sample, L vs the uniform baseline 14/1024 (S3 rule 1), using n = [(5√(p0(1−p0)) + 1.2816√(p1(1−p1)))/(p1−p0)]².
   - (b) Per arm, L(base 2) vs L(matched base-4 control) at the same noise point and layout, equal allocation, two-proportion form (S3 rule 3, the "above noise" test). Total fired shots = 2 × per-arm for (b).
   - If p1 ≤ p0, or the excess is within 2 SE of zero, the shots figure is reported as "not resolvable at N = 2,000".
4. Also reported: P(r=6) excess over uniform and over the base-4 control.

## Reporting rules
Our numbers are MODELED. Source labels (A/B/C) are for outside data only. No "pass" or "fail"; numbers only. Negative results are reported plainly. Nothing goes on any page without Sterling's GO.

## x4 block echo-test prediction
This goes in a separate dated file, `X4_ECHO_PREDICTION_2026-12-04.md`, hashed before any hardware run. It is written after this pre-registration, using the same p1, readout and ibm_fez data plus T1/T2 and durations.
