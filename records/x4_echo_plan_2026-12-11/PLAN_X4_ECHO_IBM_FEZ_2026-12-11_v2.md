# PLAN ONLY: x4 then x16 echo test on ibm_fez, plain, DD on and DD off (v2, Fri Dec 11, 2026)
Authority for v2: Sterling t1237u, Fri Dec 11 2026, 4:59 PM ET ("Two additions, then re-seal as v2 before any run").

## Changes from v1
v1: `research/shor21_2026-12-01/x4_echo_plan_2026-12-11/PLAN_X4_ECHO_IBM_FEZ_2026-12-11.md`, sha256 3c3b1825ce7dd61eb4db7d3553ab4beb077d677a224cc9136ea2ca9ed47c34d5, sealed 1:01:01 PM ET Dec 11. v1 is kept unchanged. No earlier v2 had been started.
1. **Qubits:** added what qubits and error rates the sealed prediction assumed (section 1), the note that rule B could raise the result, and the new pre-registered line: a result above a band is reported as a miss above the prediction, with the qubit choice listed as a candidate reason (sections 4 and 5). Rule B itself is unchanged.
2. **No-signal:** added a second check from the same raw counts (section 4). Signal needs both checks in each arm. Only the no-signal label changes; the pass and miss lines are unchanged.
3. **Accepted choices:** recorded Sterling's acceptance (t1237u) of the half-median T1/T2 cutoff, 2,048 shots per circuit (a change from the prediction's 1,000), and the 120 s job time cap (section 2 and section 3).
4. **Day-of model rerun from v1 withdrawn:** v1 section 1 and section 5 step 1 said the model would be rerun with the run-day values before submit. Sterling t1237u says do not model anything new, so v2 does not plan that rerun.
5. The fast-read lines are updated.
Everything else is as in v1, including all numbers.
Eternity Aion Quantum Lab (Sterling Delano, founder). Authority for the plan itself: Sterling's Friday prompt (t1234u, repeated in t1235u/t1236u "Last prompt only").
**NOT RUN. No quantum job was submitted on any platform. No IBM seconds were spent. Nothing was bought or published.** Only read-only IBM reads were made (usage, status, properties, target) and a local compile. v1 was the first echo-test plan; v2 replaces it as the plan to run from, and v1 stays on file unchanged. No figures from the two set-aside Fire Opal requests are used. No Fire Opal twin.

Folder: `research/shor21_2026-12-01/x4_echo_plan_2026-12-11/` (all files below are in it unless a path is given).

## 0. What is judged, and against what
- Sealed prediction, unchanged: `research/shor21_2026-12-01/stage_b_2026-12-04/X4_ECHO_PREDICTION_2026-12-04.md`, sha256 527a70b60537ade7fd0431c5f03b9d7b0e85942cb93574ed244e4fcbd04d770d (re-verified Dec 11, 12:58 PM ET; written Dec 4, 2:15 PM ET, before any hardware run).
- Test: per input |c,v⟩ (c ∈ {0,1}, v = 0…20, all 42), RTOF ×4 block, barrier, RTOF ×16 block (its exact inverse), measure all 6 lines. Ideal return probability 1.
- Statistic (as sealed): mean over the 42 inputs of P(recorded 6-bit string = input), from raw counts, no readout mitigation, no post-selection. c = 1 and c = 0 subsets reported too (not judged).
- Stage B (noise model) is finished and is not rerun.

## 1. Qubits, compile, calibration check
**Compile (fixed, same as the prediction):** qiskit 2.5.2, `transpile(core, coupling_map=ibm_fez, basis_gates=['cz','rz','sx','x'], optimization_level=2, seed_transpiler=2026)`.
- Dry run today on the live ibm_fez coupling map (identical to the Dec 4 map): **918 CZ, 1,920 sx, 70 x, 1,152 rz: matches the 918 CZ the prediction assumed.** SABRE layout again {1, 2, 3, 4, 5, 16}, initial [5, 16, 2, 3, 1, 4], final [4, 5, 2, 16, 1, 3] (same as sealed).
- CZ per edge in that routed circuit: 1-2: 144, 2-3: 234, 3-4: 256, 3-16: 136, 4-5: 148 (sum 918). The 6 qubits form a T (a 5-qubit line with one branch).
- All 84 dry-run circuits (42 inputs × DD on/off) have **exactly 918 CZ each**; input prep adds only X gates. All are native to ibm_fez (ISA check passed).
- Source: `echo_dryrun_compile_readonly_2026-12-11_125836ET.json`.

**Qubit rule (fixed now, before any run): rule B applied to the whole circuit.**
- The compiled circuit is kept gate for gate; only its 6 physical qubits are moved to another place on the chip with the same T shape, so every CZ stays on a real coupler and the count stays 918.
- Eligible placement: all 6 qubits operational, all values present, and T1 and T2 of each qubit at least half the ibm_fez median at that read (the circuit is about 80 µs long).
- **Score = product over all 918 CZ of (1 − CZ error of its edge) × product over the 6 measured qubits of (1 − readout error). Highest score wins.** Tie: lower readout-error sum, then the lowest sorted qubit list.
- Code: `readonly_echo_dryrun.py` (section 4).
- **Dry-run preview only** (calibration last updated Dec 11, 10:56:32 AM ET, read 12:58:36 PM ET): 264 placements, 62 eligible. Pick: **{101, 116, 120, 121, 122, 123}** (Dec 4 qubit 1→123, 2→122, 3→121, 4→116, 5→101, 16→120), score 0.1458. Runner-up: same qubits with the line reversed, 0.1427. SABRE's {1, 2, 3, 4, 5, 16} scores 0.1257 (4th).
  - Edges used: 122-123 CZ 0.00242, 121-122 0.00237, 116-121 0.00149, 120-121 0.00208, 101-116 0.00184.
  - Readout: 123 0.0056, 122 0.0057, 121 0.0073, 116 0.0177, 101 0.0330, 120 0.0156.
- **Run day:** the same rule is applied to that day's calibration and the pick is frozen in the run manifest. The qubits may differ from today's preview.

**What the sealed prediction assumed about qubits and error rates (new in v2):**
- Routing layout: SABRE chose ibm_fez physical qubits **{1, 2, 3, 4, 5, 16}**, initial [5, 16, 2, 3, 1, 4], final [4, 5, 2, 16, 1, 3] (`X4_ECHO_PREDICTION_2026-12-04.md`, "Compilation (fixed)").
- Error rates: every one of those 6 qubits and every edge got the **same chip-wide ibm_fez median** values, not those qubits' own values (prediction, "Noise model"):
  - CZ: depolarizing p2 = 0.75×, 1.0×, 1.5× the median CZ error 2.471e-3, on each CZ;
  - single-qubit: p1 = 3.10e-4 on each sx and x (DD pulses included);
  - readout: asymmetric, p(1|0) = 7.81e-3 and p(0|1) = 1.465e-2;
  - idle: T1 = 147.5 µs, T2 = 100.8 µs (DD off also T2/2).
  - Source given there: `stage_b_2026-12-04/sources/heron_properties_fetched_2026-12-04.json` (sha `ac966b96…`), calibration 11:36:17 AM ET Dec 4. Stage B report section 4 gives the same medians (p1 3.1045e-4, p(1|0) 7.8125e-3, p(0|1) 1.46484e-2, CZ median 2.471e-3). Stage B report section 9 lists "one median p1 and readout for every qubit, and one p2 for every gate".
- The prediction itself says: "What falls outside the model: a mean return outside 0.036 to 0.092 (either DD setting), compiled as above on median-quality qubits." Its caveat says the hardware run "would pick qubits by calibration on the day, not SABRE's {1, 2, 3, 4, 5, 16}."
- **So:** the prediction assumed median-quality qubits, and rule B picks the cleanest placement by CZ and readout error. **Rule B could raise the measured return probability relative to the prediction.** Today's preview shows the direction for the edges: all 5 picked edges have CZ error below the 2.481e-3 median (0.00149 to 0.00242). Readout is mixed: 123, 122 and 121 are below the 0.0109 median, and 116, 120 and 101 are above it (up to 0.0330) (`ibm_fez_properties_target_readonly_2026-12-11_125836ET.json`).
- **New line, fixed now:** a result above a band is reported as a miss above the prediction, with the qubit choice listed as a candidate reason.
- The prediction is not changed, and nothing new is modeled.

**Prediction caveat, not carried out in v2:** the sealed file says "recompile and rerun the model with that day's calibration and state both numbers." v1 planned that rerun before submit. Sterling t1237u (4:59 PM ET) says do not model anything new, so **v2 plans no model rerun**. The run-day calibration values for the picked qubits are saved with the result for the record, but not modeled. **Pass or miss is decided only by the sealed prediction.**

**DD setup (matches Stage B):** ALAP schedule with the live ibm_fez target (CZ 68 ns, sx/x 24 ns, dt 4 ns, measure 1.66 µs).
- DD on: XX sequence (qiskit `PadDynamicalDecoupling`) in every idle window on the 6 qubits. Dry run: 1,132 to 1,137 X per circuit (1,062 DD pulses + 70 compiled + 0 to 5 prep).
- DD off: plain delays (`PadDelay`), 70 to 75 X.
- Duration 79.85 to 79.87 µs including the final 1.66 µs measure (sealed: 78.2 µs before measure).
- IBM's own runtime DD is off and twirling is off, so the circuits run as built. No mitigation, no Fire Opal.

**Calibration check and guards as they now stand** (from `weekly/2026-12-07/ghz20_run.py`, hardened Dec 7 after the timestamp flap; the run script copies them):
1. GO gate: nothing submits without Sterling's own chat GO naming this run (for example "GO x4 echo test on ibm_fez"). No routine or scheduler may submit.
2. STOP if the plan seal or the prediction file sha256 changed, or any frozen circuit file's sha256 changed.
3. **6 calibration reads, about 4 s apart, right before submit. STOP if the manifest's calibration timestamp is not seen in any of the 6, or if any read's values for the 6 qubits and 5 edges (CZ and readout errors) differ from the manifest.**
4. STOP if the rule's pick at submit differs from the manifest.
5. STOP if any circuit is not exactly 918 CZ, has a swap, or fails the ISA check.
6. STOP if the usage read fails, or if seconds left minus the estimate is below the 260 s floor. STOP if ibm_fez is not operational.
7. Submit lock: if a submit outcome is unknown, STOP and never resubmit. One job only.
8. After the result: 6 more calibration reads, newest timestamp = "after". If before and after differ, the result is flagged "spans more than one calibration". Any repeat needs Sterling's word.
- **Standing rule (Sterling, Dec 9): if one of the guards stops a run, stop, tell Sterling what it found, and wait for his word before changing it or going on.**

## 2. Shots
**2,048 shots per circuit** (84 circuits, 172,032 shots; 86,016 per DD setting). **Accepted by Sterling, t1237u, 4:59 PM ET Dec 11. Recorded as a change from the prediction's 1,000 shots** ("Shot noise: at 1,000 shots per input (42,000 per DD setting)..."). The half-median T1/T2 eligibility cutoff in section 1 is also accepted (t1237u). The prediction noted 1,000 shots; 2,048 puts the DD on minus DD off shot error at about a quarter of the ±0.010 band, for about 30 more seconds. Shot errors are binomial, at p = 0.062; ±1.96 SE gives 95%.

| quantity | 1 SE | 95% (±1.96 SE) | sealed range | its width |
|---|---|---|---|---|
| one input | 0.0053 | ±0.0104 | (not judged per input) | n/a |
| 42-input mean, DD on | 0.00082 | ±0.0016 | 0.038 to 0.082 | 0.044 |
| 42-input mean, DD off | 0.00082 | ±0.0016 | 0.036 to 0.092 | 0.056 |
| DD on minus DD off | 0.00116 | ±0.0023 | −0.010 to +0.010 | 0.020 |

- For comparison, at 1,024 shots: mean ±0.0023 and difference ±0.0032. At 4,096 shots: ±0.0011 and ±0.0016.
- **The sealed ranges come from a scenario grid (CZ error 0.75×, 1×, 1.5× median; T2 or T2/2). They are model-parameter ranges, not confidence intervals.** The shot error covers only shot noise, not drift.

## 3. IBM seconds
- **Read live: 9,347 of 10,800 s left (1,453 used)**, Fri Dec 11, 12:58:36 PM ET. Source: `ibm_usage_readonly_2026-12-11_125836ET.json`. Unchanged since GHZ-20 run 2 on Dec 7.
- Billing measured on ibm_fez, six jobs (fit 2.0 s per job + 261 µs per shot):
  - Dec 3 identity, 20,000 shots, 7 s;
  - Dec 3 Mermin-3, 32,768 shots, 11 s;
  - Dec 3 Mermin-5, 131,072 shots, 36 s (`weekly/2026-12-03/records/`);
  - Dec 7 GHZ-19, 347,680 shots, 93 s (`weekly/2026-12-07/state_run1.json`, submitted 3:35 PM ET);
  - Dec 7 GHZ-20 runs 1 and 2, 364,064 shots, 97 s each (`weekly/2026-12-07/ghz20_job_record_plain_2026-12-07_run1.json` and `_run2.json`, 6:16 and 6:21 PM ET).
- Those circuits were only a few µs long. The echo circuit adds about 80 µs per shot. Estimate: **about 61 s** if that time adds fully (47 s if it does not).
- **Left after the run: about 9,286 s** (9,286 to 9,300). The 260 s floor is easily met. As a cap, the job's max execution time is set to 120 s (**accepted by Sterling, t1237u**).

## 4. Decision lines (fixed before the run)
m = 42-input mean return probability for one DD setting; SE_m is its binomial shot SE from the data. Δ = m(DD on) − m(DD off).
- **No-signal, check (a), uniform scrambling (as v1):** m < 1/64 + 3·SE_m (about **0.0169** at 2,048 shots; 1/64 = 0.0156).
- **No-signal, check (b), other valid inputs (new in v2), from the same raw counts.** 1/64 assumes the noise scrambles all six bits evenly, but readout and decay push results toward 0, and our inputs hold more 0s than 1s.
  - S = the 42 valid input bitstrings { v + 32c : c ∈ {0,1}, v = 0…20 }. N = 2048.
  - c_{i,j} = shots of input circuit i whose recorded 6-bit string equals j, using the same bit order and the same compiled-circuit bit mapping as the return probability (the mapping is written into the run manifest).
  - Per input circuit i: p̂_own(i) = c_{i,i}/N = q_i. p̂_other41(i) = (1/41) Σ_{j∈S, j≠i} c_{i,j}/N, and r_i = Σ_{j∈S, j≠i} c_{i,j}/N = 41·p̂_other41(i).
  - Per arm (DD on, DD off), over the 42 inputs: p̄_own = (1/42) Σ_i p̂_own(i) (= m), p̄_other41 = (1/42) Σ_i p̂_other41(i), Δ_sig = p̄_own − p̄_other41.
  - Shot-noise variance on circuit i, multinomial over disjoint counts: Var(Δ_i) = (1/N) [ q_i(1−q_i) + r_i(1−r_i)/41² + 2·q_i·r_i/41 ].
  - Per arm: SE(Δ_sig) = (1/42) √( Σ_{i∈S} Var(Δ_i) ).
  - Check (a), written out the same way: SE(p̄_own) = (1/42) √( Σ_{i∈S} q_i(1−q_i)/N ), with plug-in q_i from the data.
  - **Signal:** an arm has a signal only if both checks pass in that arm: (a) p̄_own ≥ 1/64 + 3·SE(p̄_own), and (b) Δ_sig > 3·SE(Δ_sig). Otherwise that arm is labeled **no signal**. Δ is judged only if both arms have a signal.
  - **This changes only the no-signal label, not the pass and miss lines.**
- **Pass:** DD on: 0.038 ≤ m ≤ 0.082. DD off: 0.036 ≤ m ≤ 0.092. Δ: −0.010 ≤ Δ ≤ +0.010.
- **Miss:** signal present (both no-signal checks passed in that arm) but outside its sealed range, low or high.
- **Above a band (new in v2):** DD on m > 0.082, or DD off m > 0.092, with signal present, is reported as a **miss above the prediction**, with the qubit choice listed as a candidate reason. Δ above +0.010 or below −0.010 is a miss. Above +0.010 means a DD gain the model's idle noise leaves out.
- Labels go by the point value. If its 95% shot interval crosses a line, the report says "within shot noise of the line", and the label does not change.
- Whole test: pass only if all three (DD on, DD off, Δ) pass. Each part is reported on its own.
- **Where the sealed numbers sit:**
  - DD on central 0.062 is 0.024 above its low edge, 0.020 below its high edge, and about 0.045 (about 55 shot SEs) above the no-signal line 0.0169.
  - DD off central 0.055 to 0.069 is inside 0.036 to 0.092. Its low edge 0.036 is about 0.019 above the no-signal line.
  - Sealed Δ: −0.010 to +0.010. Central pairs give 0.062 − 0.069 = −0.007 and 0.062 − 0.055 = +0.007.
  - Again: these are scenario-grid ranges, not confidence intervals.
- Below the claim bar: numbers only, MODELED vs MEASURED tags, no "proven" or "record". This test checks the model; it makes no claim.

## 5. After Sterling's GO (none done)
1. Prepare: fresh calibration read, apply the qubit rule, and build the 84 circuits (no model rerun; see section 1). Freeze the manifest: circuit sha256s, qubits, shots, calibration timestamp, this plan's seal sha256 and the prediction sha256.
2. Run the guards in section 1. If one stops: stop, tell Sterling, wait.
3. Submit **one** SamplerV2 job on ibm_fez with all 84 circuits, 2,048 shots each. Order: input by input, DD on then off for even inputs, off then on for odd inputs, so slow drift hits both settings alike.
4. Save the raw counts (never overwritten, with sha256), the job id, IBM metrics, usage before and after, and the before and after calibration reads.
5. Score exactly as section 4: means, SEs, ±1.96 SE, c-subsets and per-input values. Check with 400 bootstrap resamples, seed 42.
6. Report to Sterling first, the result as it came out: pass, miss, miss above the prediction, or no signal per part, with both no-signal checks, IBM seconds used and left.
7. If it misses, Stage B section 9 items are listed **only as candidate reasons, not conclusions**:
   - idle decoherence in the long routed circuits;
   - crosstalk/ZZ, leakage, coherent errors, measurement-induced dephasing, feed-forward latency, drift;
   - per-qubit and per-edge spread (one median for every qubit and gate);
   - depolarizing, Markovian noise only;
   - one SABRE seed (2026) at optimization level 2;
   - the qubit choice: the prediction assumed median-quality qubits, and rule B picks cleaner ones (new in v2; listed for any miss, and always for a miss above a band).
8. New rows go only in a new proposal copy of the results table. No past row, label or `milestones/ceilings.json` changes. Publish nothing. Then stop and wait for Sterling.

## 6. Evidence (read-only, Dec 11, 2026; sha256 in PLAN_SEAL.sha256)
- `ibm_usage_readonly_2026-12-11_125836ET.json`: usage and status, read 12:58:36 PM ET.
- `ibm_fez_properties_target_readonly_2026-12-11_125836ET.json`: all 156 qubits and edges, durations, rep delay 250 µs; calibration last update 10:56:32 AM ET.
- `echo_dryrun_compile_readonly_2026-12-11_125836ET.json`: compile, CZ counts for all 84 circuits, qubit-rule candidates. NOT FROZEN; not a run manifest.
- `readonly_echo_dryrun.py`: the script that made all three. It creates no job.

## Fast read
- **Qubits and rule:** rule B over the whole circuit, (1 − CZ error) per CZ × (1 − readout error) per qubit, T1/T2 at least half the median (accepted). The prediction assumed median-quality qubits; an above-band result is a miss above the prediction, qubit choice listed as a candidate reason. Today's preview is {101, 116, 120, 121, 122, 123}; it is re-picked by the same rule on run day. Seed 2026, level 2, 918 CZ (matches).
- **Shots:** 2,048 per circuit × 84 (accepted; changed from the prediction's 1,000). Mean ±0.0016 and Δ ±0.0023 (95%), against widths 0.044, 0.056 and 0.020.
- **IBM seconds:** about 61 used (47 to 61), about 9,286 left of 9,347 (read 12:58:36 PM ET, Dec 11). Job time cap 120 s (accepted).
- **Lines:** pass = DD on 0.038 to 0.082, DD off 0.036 to 0.092, Δ −0.010 to +0.010. Miss = outside these with signal; above a band = miss above the prediction, qubit choice listed as a candidate reason. No-signal = either check fails in that arm: (a) mean below 1/64 + 3 SE (about 0.0169), or (b) own-input rate not more than 3 SE above the mean rate of the other 41 inputs' bitstrings.
