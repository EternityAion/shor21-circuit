# Plan v3: x4 then x16 echo test on ibm_kingston AND ibm_marrakesh (one job per machine)

Written Fri Dec 11, 2026. PLAN ONLY. Nothing has run and nothing is submitted until Sterling's own chat GO naming this plan (for example "GO plan v3", or one machine by name). Authority for writing it: Sterling t1244u.

Carries forward plan v2 (`PLAN_X4_ECHO_IBM_FEZ_2026-12-11_v2.md`, sha256 `178c5daad0a4b079fceccfad5f4cbc54501f115e11b29c38ca8054f5bcddfbf4`) unchanged except: two machines, and each machine is judged only against its own sealed prediction. v1, v2, `X4_ECHO_PREDICTION_2026-12-04.md` (`527a70b6…d770d`) and `ceilings.json` are not changed.

## 0. Sealed predictions this plan judges against

| machine | prediction file | sha256 | sealed |
|---|---|---|---|
| ibm_kingston | `X4_ECHO_PREDICTION_IBM_KINGSTON_2026-12-11.md` | `edc10c212a263e7a95a2bc3bb70474eb1b1554730aaee293bfc0b804905b22ea` | 2026-12-11 06:30:07 PM ET |
| ibm_marrakesh | `X4_ECHO_PREDICTION_IBM_MARRAKESH_2026-12-11.md` | `f1b4e312517b97e2c9a520bcf9fc8b5bce85d7626824e5342f9b5822c955cbc0` | 2026-12-11 06:30:07 PM ET |

Both made with the unchanged Stage B model and scenario grid (copy `echo_model_v3.py`; only calibration inputs changed; Dec 4 fez numbers reproduced exactly). Nothing from the Dec 11 ibm_fez result was used.

## 1. Compile, qubits, guards (per machine, identical to v2)
- Compile: qiskit 2.5.2, `transpile(core, coupling_map=<machine>, basis_gates=['cz','rz','sx','x'], optimization_level=2, seed_transpiler=2026)`.
- Dry run (read-only, `echo_dryrun_compile_v3_readonly_2026-12-11_182506ET.json`, sha256 `561f11b56965e4bd6e157dc533914cad992538a59f4a9205fafc4fc8b9433207`): on both machines **918 CZ** routed, SABRE [1, 2, 3, 4, 5, 16], CZ per edge {'1-2': 144, '2-3': 234, '3-4': 256, '3-16': 136, '4-5': 148}; all 84 circuits per machine exactly 918 CZ, 0 swaps, ISA check passed (failed checks: kingston 0, marrakesh 0). X per circuit DD on kingston [1132, 1137], marrakesh [1122, 1127]; DD off [70, 75]. Duration incl. measure kingston [88.864, 88.896] µs, marrakesh [93.62, 93.656] µs.
- **Qubit rule B (unchanged):** keep the routed circuit gate for gate, move its 6 qubits to the same T shape elsewhere on the chip. Eligible: all 6 operational, values present, T1 and T2 each ≥ half that machine's chip median at that read. Score = Π over 918 CZ (1 − CZ error) × Π over 6 measured qubits (1 − readout error); highest wins; tie: lower readout sum, then lowest sorted list. Code: `echo_lib_copy_from_x4_echo_run.py` (byte-identical to `weekly/2026-12-11/x4_echo_run/echo_lib.py`, sha256 `81f070dbe7f2614d406d190ba82184c1d5b5fefbf3ff0562aeff81ca348d8083`).
- **Today's preview** (applied again to run-day calibration; frozen in each run manifest):

| machine | pick | Rule B score | chip-median score | eligible / placements | read |
|---|---|---|---|---|---|
| ibm_kingston | [79, 91, 92, 93, 94, 95] | 0.2744 | 0.1947 | 36 / 264 | 2026-12-11 06:19:37 PM ET (cal 2026-12-11 04:07:50 PM ET) |
| ibm_marrakesh | [91, 98, 109, 110, 111, 112] | 0.2048 | 0.0758 | 42 / 264 | 2026-12-11 06:19:43 PM ET (cal 2026-12-11 04:39:26 PM ET) |

- Note: marrakesh's last_update_date read 4:39:26 PM ET at 6:19:43 PM ET and 6:18:38 PM ET at the 6:25:24 PM ET dry run (a new stamp, dated before the earlier read). The sealed prediction uses the 6:19:43 PM read. The dry-run pick and score were unchanged ([91, 98, 109, 110, 111, 112], 0.2048). The guards below stop on any change between the manifest and submit.
- **What the predictions assume:** chip-median rates for every qubit and edge. Rule B picks cleaner qubits, so it could raise the result. **Fixed line (from v2): a result above a band is reported as a miss above the prediction, with the qubit choice listed as a candidate reason.**
- DD setup: ALAP with the live machine target; DD on = XX (`PadDynamicalDecoupling`) in every idle window on the 6 qubits; DD off = plain delays. IBM runtime DD off, twirling off, no mitigation, **no Fire Opal twin**, plain runs only. **No pre-submit model rerun.**
- **Guards, applied to each machine (same as v2):**
  1. GO gate: no submit without Sterling's own chat GO naming this plan/machine. No routine or scheduler submits.
  2. STOP if this plan's seal, either prediction's sha256, v1, v2, the Dec 4 prediction, `ceilings.json` or any frozen circuit file changed.
  3. 6 calibration reads (~4 s apart) right before submit: STOP if the manifest's calibration timestamp is not seen, or if any read's CZ/readout values for the 6 qubits and 5 edges differ from the manifest.
  4. STOP if the Rule B pick at submit differs from the manifest.
  5. STOP if any circuit is not exactly 918 CZ, has a swap, or fails the ISA check.
  6. STOP if the usage read fails, if seconds left minus that job's estimate < 260 s, or if the machine is not operational.
  7. Submit lock: unknown submit outcome → STOP, never resubmit. One job per machine; max execution time 120 s per job.
  8. After each result: 6 more calibration reads; if before ≠ after, flag "spans more than one calibration".
  - Order: ibm_kingston job first, then ibm_marrakesh. **If any guard stops either run, everything stops (the second job is not started); I tell Sterling what it found and wait for his word** (standing rule, Dec 9).

## 2. Shots
**2,048 shots per circuit** (84 circuits per machine; 86,016 shots per DD arm; 172,032 per job). Change from the Dec 4 prediction's 1,000, accepted by Sterling t1237u. Binomial shot error at each machine's central DD on value; 95% = ±1.96 SE.

| machine | p (central DD on) | SE mean | 95% mean | SE Δ | 95% Δ | DD on width | DD off width | Δ width |
|---|---|---|---|---|---|---|---|---|
| ibm_kingston | 0.119 | 0.00111 | ±0.0022 | 0.00156 | ±0.0031 | 0.075 | 0.097 | 0.034 |
| ibm_marrakesh | 0.049 | 0.00073 | ±0.0014 | 0.00104 | ±0.0020 | 0.033 | 0.043 | 0.017 |

**The sealed ranges come from a scenario grid (CZ error 0.75×, 1×, 1.5× median; T2 or T2/2). They are model-parameter ranges, not confidence intervals.** Shot error covers shot noise only.

## 3. IBM seconds
- **Read live: 9,287 of 10,800 s left (1,513 used)**, 2026-12-11 06:31:16 PM ET. Source: `ibm_usage_readonly_2026-12-11_183116ET.json`. Same as the 6:19:36 PM ET read (`ibm_usage_readonly_2026-12-11_181936ET.json`).
- Grounding: today's ibm_fez echo job `dce7ft8m0k8s738m4b9g` billed 60 s for the same 84 × 2,048 shots (circuits 79.9 µs incl. measure). Scaling by the longer circuits here: kingston ≈ 62 s, marrakesh ≈ 62 s (about 60 s each; cap 120 s each).
- **Both jobs: ≈ 124 s used, ≈ 9,163 s left** (9,167 if each took exactly 60 s; 9,047 if both hit the 120 s cap). The 260 s floor is easily met before each job.

## 4. Decision lines (each machine judged ONLY against its own sealed prediction)
m = 42-input mean return for one DD arm; Δ = m(DD on) − m(DD off).

| machine | DD on pass | DD off pass | Δ pass | no-signal (a) line ≈ |
|---|---|---|---|---|
| ibm_kingston | 0.077 ≤ m ≤ 0.152 | 0.069 ≤ m ≤ 0.166 | -0.014 ≤ Δ ≤ +0.020 | 0.0169 |
| ibm_marrakesh | 0.031 ≤ m ≤ 0.064 | 0.029 ≤ m ≤ 0.072 | -0.007 ≤ Δ ≤ +0.010 | 0.0169 |

- **No signal (both checks from v2, in each arm of each machine, from the same raw counts):**
  - (a) p̄_own ≥ 1/64 + 3·SE(p̄_own), SE(p̄_own) = (1/42)√(Σ_i q_i(1−q_i)/N) (≈ 0.0169 at 2,048 shots).
  - (b) Δ_sig = p̄_own − p̄_other41 > 3·SE(Δ_sig), with p̄_other41 the mean rate of the other 41 valid input bitstrings, Var(Δ_i) = (1/N)[q_i(1−q_i) + r_i(1−r_i)/41² + 2·q_i·r_i/41], SE(Δ_sig) = (1/42)√(Σ_i Var(Δ_i)) (exact multinomial).
  - An arm has a signal only if both pass; otherwise it is labeled **no signal**. Δ is judged only if both arms have a signal. This changes only the no-signal label, not the pass and miss lines.
- **Pass:** inside that machine's own band. **Miss:** signal present but outside its band, low or high. **Above a band → miss above the prediction, with the qubit choice listed as a candidate reason.** Δ outside its band is a miss (above = a DD gain the model's idle noise leaves out).
- Labels go by the point value; if the 95% shot interval crosses a line, the report says "within shot noise of the line" and the label does not change. A machine passes only if DD on, DD off and Δ all pass; each part is reported on its own.
- **Where the sealed numbers sit:**
  - ibm_kingston: DD on central 0.119 (band 0.077–0.152) is 0.103 above the no-signal line; DD off central 0.105–0.130, low edge 0.069 is 0.052 above it; Δ band -0.014 to +0.020.
  - ibm_marrakesh: DD on central 0.049 (band 0.031–0.064) is 0.032 above the no-signal line; DD off central 0.043–0.054, low edge 0.029 is 0.012 above it; Δ band -0.007 to +0.010.
  - Again: scenario-grid ranges, not confidence intervals.
- Below the claim bar: numbers only, MODELED vs MEASURED tags, no "proven" or "record".

## 5. After Sterling's GO (none done)
1. Per machine: fresh calibration read, Rule B, build 84 circuits, freeze manifest (circuit sha256s, qubits, shots, calibration timestamp, this plan's seal and that machine's prediction sha256). No model rerun.
2. Guards (section 1). If one stops: stop everything, tell Sterling, wait.
3. One SamplerV2 job per machine, 84 circuits × 2,048 shots, order input by input, DD on then off for even inputs, off then on for odd.
4. Save raw counts (never overwritten, sha256), job id, IBM metrics, usage before/after, before/after calibration reads (run-day calibrations for both machines).
5. Score per section 4: means, SEs, ±1.96 SE, c-subsets, per-input values; check with 400 bootstrap resamples, seed 42.
6. Report the result as it came out, per machine: pass, miss, miss above the prediction, or no signal per part, both no-signal checks, IBM seconds used and left.
7. If a miss: Stage B section 9 items only as candidate reasons, not conclusions (idle decoherence; crosstalk/ZZ, leakage, coherent errors, measurement-induced dephasing, feed-forward latency, drift; one median per qubit/gate; Markovian depolarizing only; one SABRE seed at level 2) plus the qubit choice.
8. New rows only in a new proposal copy of the results table. No past row, label or `milestones/ceilings.json` change. Publish nothing. Stop and wait for Sterling.

## 6. Evidence (all in this folder unless a path is given; sha256 in `PLAN_SEAL_v3.sha256`)
- `ibm_usage_readonly_2026-12-11_183116ET.json`: `3151bc62902eac955a366c51810452ada23765997e1d6460c4439603e8e19aeb`
- `ibm_usage_readonly_2026-12-11_181936ET.json`: `9d6377beee20c5fabbc8c978f599898928adb6955f8897e0cb545a4ef7ee9459`
- `live_read_v3_readonly_2026-12-11_181936ET.json`: `d89a6b8f634a988640cd7104510c421ca52a8a6901654ca1dae713e08bf5b347`
- `kingston_properties_stageB_fields_readonly_2026-12-11_181936ET.json`: `a9631e3f24082fa4910fc0e972fa2fd54aa6c21d50944b04ea32c7ac53220a4c`
- `kingston_durations_readonly_2026-12-11_181936ET.json`: `afb2fdfb183162a662aee6aaef3b7ebe795ff0a532145d5372a694c9e6126c4b`
- `marrakesh_properties_stageB_fields_readonly_2026-12-11_181936ET.json`: `81f89f9b0b55a69d04b4e9b5fd218b45a0fede4316cbe0287f4def1671f86b23`
- `marrakesh_durations_readonly_2026-12-11_181936ET.json`: `5fa19591b9a3729a7d8556dda5e7875661d6709870d6202e3cab08724a586675`
- `echo_dryrun_compile_v3_readonly_2026-12-11_182506ET.json`: `561f11b56965e4bd6e157dc533914cad992538a59f4a9205fafc4fc8b9433207`
- `echo_model_v3.py`: `365c8514bad597e47a5e2a2210cc42260a60ee89ec44d1bad7ff2829d0bcdd36`
- `echo_model_v3.diff`: `0155a42aec0be65170e79e1bb6e453942b090389b5481ae22f896695334b1289`
- `echo_model_results_ibm_kingston_2026-12-11.json`: `484e005f541b890a8ade3a32cfb78b096eae584ecab0aef6012d831054626921`
- `echo_model_results_ibm_marrakesh_2026-12-11.json`: `53d34f8ffe7c7b4344d87892eca788524f3617985f204b6f6c5e8e45e19384aa`
- `sanity_repro_fez_dec4_echo_model_results.json`: `636b9fb098867367b963f98633abf9f6890e024956a7e8a486181802f7301475`
- `echo_lib_copy_from_x4_echo_run.py`: `81f070dbe7f2614d406d190ba82184c1d5b5fefbf3ff0562aeff81ca348d8083`
- `readonly_live_read_v3.py`: `93f201e2e619f020284e1854ed4ea7f5955ee27e6394044b30b58f8fe1e773c8`
- `readonly_echo_dryrun_v3.py`: `9408cc50a6d7b9c77b1e98de4f3a4f27ff0c688c72c93dd8aa885b10e62361ab`
- `X4_ECHO_PREDICTION_IBM_KINGSTON_2026-12-11.md`: `edc10c212a263e7a95a2bc3bb70474eb1b1554730aaee293bfc0b804905b22ea`
- `X4_ECHO_PREDICTION_IBM_MARRAKESH_2026-12-11.md`: `f1b4e312517b97e2c9a520bcf9fc8b5bce85d7626824e5342f9b5822c955cbc0`
- Note: `readonly_live_read_v3.py` contains one dead line (a conditional that always evaluates to None); it has no effect and the script is kept exactly as run.

## Fast read
1. **Qubits and rule:** Rule B (918 CZ × 6 readouts, T1/T2 ≥ half chip median), re-picked on run day. Preview kingston [79, 91, 92, 93, 94, 95] score 0.2744 (chip median 0.1947); marrakesh [91, 98, 109, 110, 111, 112] score 0.2048 (chip median 0.0758). Seed 2026, level 2, 918 CZ on both.
2. **Shots:** 2,048 × 84 circuits per machine, one job each.
3. **IBM seconds:** ≈ 124 s for both, ≈ 9,163 s left of 9,287 (read 2026-12-11 06:31:16 PM ET).
4. **Lines:** kingston pass DD on 0.077–0.152, DD off 0.069–0.166, Δ -0.014 to +0.020; marrakesh pass DD on 0.031–0.064, DD off 0.029–0.072, Δ -0.007 to +0.010; miss = signal but outside (above = miss above the prediction, qubit choice a candidate reason); no signal = fails check (a) ≈ 0.0169 or check (b) in that arm.
