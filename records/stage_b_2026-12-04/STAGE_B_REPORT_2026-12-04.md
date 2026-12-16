# Shor-21 Stage B report: noise model of the 2,171-gate RTOF circuit (MODELED)

Fri Dec 4, 2026, written about 11:15 PM ET. Eternity Aion Quantum Lab (Sterling Delano, founder). Task QQ-56.

All numbers here are MODELED: our own simulation of a noise model, on our own box, with free compute only. No hardware run, no cloud simulator, no quantum credits. This is not externally validated or replicated. Nothing here goes on any page without Sterling's GO.

## 1. What was pre-registered, and the record

| File | sha256 | Written (ET) |
|---|---|---|
| `STAGE_B_PREREG_2026-12-04.md` | `c02b9cb9b4c48e27dd45d7cab8d5586b7585fb2cf4f0be79f595a4c478ae2baa` | 1:58 PM, before any noisy run |
| `X4_ECHO_PREDICTION_2026-12-04.md` | `527a70b60537ade7fd0431c5f03b9d7b0e85942cb93574ed244e4fcbd04d770d` | 2:15 PM, before any hardware run |
| `STAGE_B_PREREG_AMENDMENT_1_2026-12-04.md` (seed fix) | `bb7b65d78af67e17f13715cc3545ca43a4b9b08a85cda7e03b9c5f233c7548a3` | about 4:04 PM (header says 4:40; see erratum) |
| `STAGE_B_ERRATUM_1_2026-12-04.md` | `a813897738a4cea1f8e24bf487a0ef8765952feceeef158a853d12a114da11d1` | about 4:07 PM |

All four hashes were re-checked tonight against their `.sha256` files and match. None of the four files was edited.

## 2. Test statistic and method (as pre-registered)

- **Outcome:** the 10-bit exponent reading y = 0 … 1,023.
- **P(r=6), the chance one run recovers period 6:** the probability that some continued-fraction convergent of y/1024 with denominator < 21 has denominator exactly 6. Ideal 0.3307; uniform random 0.0781.
- **Lobe mass L:** the probability that y falls in the 14 pre-registered bins (168–174 and 850–856). Ideal 0.31884; uniform 14/1024 = 0.01367.
- **Shots for a 5σ period-6 signal** (one-sided z = 5, 90% power), both computed on L:
    - (a) one-sample, L against the uniform 14/1024;
    - (b) per arm, L(base 2) against L(matched base-4 control) at the same point, equal allocation. This is the "above noise" test. Total fired shots = 2 × per arm.
    - If the excess is not more than 2 SE above zero, the figure is reported as "not resolvable at N = 2,000".
- **Method:** noisy state-vector trajectories (qiskit-aer 0.17.2, qiskit 2.5.2). A density matrix at 15 qubits needs about 17 GB, more than this box has, so it was ruled out. Each trajectory's final state gives the exact reduced density matrix of the 10 exponent qubits; the IQFT and readout are then applied as exact channels (Section 3).
- **Trajectories:** 2,000 per point, as 20 batches of 100, seeds 10,000·point + 100·batch (amendment 1). Every one of the 30 runs has 2,000 distinct per-shot seeds.
- **Uncertainty:** each statistic is computed per batch; the value is the mean of the 20 batch values and the SE is their standard deviation / √20. Shot-count intervals are the 2.5–97.5 percentiles of a 2,000-resample bootstrap over batches (seed 42). The SEs are trajectory (sampling) uncertainty only; they do not cover model error.

## 3. Versions simulated, and what each layout used

| Layout | Version | Two-qubit gates p2 is applied to | How it was run |
|---|---|---|---|
| All-to-all | mid-circuit measurement | 2,171 cx | pre-IQFT part at `optimization_level=0` (exactly 2,171 cx); semiclassical IQFT as an exact channel, with `h` error p1, measurement, and readout flips feeding the later phases |
| All-to-all | deferred measurement | 2,216 (2,171 cx + 45 `cp`, each `cp` one gate with p2) | same 2,000 pre-IQFT trajectories as the row above; full quantum IQFT as an exact channel, then readout |
| Heron routed | mid-circuit measurement | **4,345 CZ** | pre-IQFT part routed on ibm_fez; the IQFT has no two-qubit gates and runs as the exact channel |
| Heron routed | deferred measurement | **4,636 CZ** (base-4 control: 4,655) | whole deferred circuit routed and simulated, then readout |

- **Both versions were simulated in both layouts:** 2,171 assumes mid-circuit measurement, and 2,216 is the deferred version without it.
- **Heron routing:** ibm_fez coupling map (156 qubits, 352 directed edges), `transpile(basis_gates=['cz','rz','sx','x'], optimization_level=2, seed_transpiler=2026)`. The routed circuits touch 15 physical qubits. Mid-circuit: 4,345 CZ, 9,127 sx, 285 x. Deferred: 4,636 CZ, 9,794 sx, 295 x. Routing multiplies the two-qubit count by 2.0× (mid-circuit) and 2.1× (deferred).
- **Heron CZ count at other optimization levels** (information only): mid-circuit 7,259 / 4,999 / 4,345 / 4,304 at levels 0 / 1 / 2 / 3; deferred 7,619 / 5,227 / 4,636 / 4,561. (In `gate_counts_by_opt_level.json` the all-to-all deferred figure is 2,261 because there each `cp` is written as 2 cx; the simulation counts each `cp` as one two-qubit gate, giving 2,216.)
- **Base-4 control:** the same blocks with the ×4 and ×16 slots swapped. All-to-all 2,171 / 2,216; Heron 4,345 (mid-circuit) and 4,655 (deferred). On Heron deferred the control has 19 more CZ than base 2, so it is not perfectly matched there.
- **Noiseless check:** at zero noise the pipeline reproduces the ideal distributions to TV ≈ 4×10⁻¹⁴ (`data/noiseless_check.json`).

## 4. Error rates: source and date

| Rate | Value | Source | Date |
|---|---|---|---|
| Two-qubit p2 | 1e-2, 3e-3, 1e-3, 3e-4, 1e-4 | swept by design, not from data; depolarizing after every two-qubit gate | — |
| Single-qubit p1 | 3.1045e-4 (depolarizing after each sx and x; rz error-free) | median `sx` error over 156 qubits of ibm_fez, IBM's published backend calibration, read through the IBM Quantum Platform backend-properties API (read-only, no jobs) | calibration `last_update_date` 2026-12-04 11:36:17 ET; fetched 2026-12-04 1:38:45 PM ET |
| Readout p(1\|0) | 7.8125e-3 | ibm_fez median `prob_meas1_prep0`, same source | same |
| Readout p(0\|1) | 1.46484e-2 | ibm_fez median `prob_meas0_prep1`, same source | same |
| For context only (not used) | ibm_fez median CZ error 2.471e-3; ibm_kingston 1.886e-3; ibm_marrakesh 2.401e-3 | same fetch; kingston calibration 12:26:26 PM ET, marrakesh 1:09:07 PM ET | 2026-12-04 |

File: `sources/heron_properties_fetched_2026-12-04.json`, sha256 `ac966b968bfa2dcbda1a01524c62e6c41e0cda2dfb1b7806f27eb9cf137eff40`. Note: the pre-registration says the fetch was at 1:41 PM ET; the file itself records 1:38:45 PM ET. The values are the same either way.

## 5. Second-simulator comparison (pre-registered, amendment 1)

At all-to-all, p2 = 1e-3, base 2, mid-circuit: our v2 pipeline (2,000 trajectories) against Aer's own native mid-circuit measurement with `if` and readout error on the full circuit (3,000 single shots per seed). Seed 778 is left out because it duplicated seed 777 (amendment 1).

| Run | L ± SE | P(r=6) ± SE | L difference / combined SE | P(r=6) difference / combined SE |
|---|---|---|---|---|
| Pipeline v2 | 0.09910 ± 0.00218 | 0.1727 ± 0.0023 | — | — |
| Native, seed 777 | 0.09933 ± 0.00546 | 0.1743 ± 0.0069 | −0.00023 / 0.00588 (z = −0.04) | −0.0017 / 0.0073 (z = −0.23) |
| Native, seed 914253 | 0.10133 ± 0.00551 | 0.1703 ± 0.0069 | −0.00223 / 0.00592 (z = −0.38) | +0.0023 / 0.0073 (z = +0.32) |
| Native, pooled (6,000) | 0.10032 ± 0.00388 | 0.1723 ± 0.0049 | −0.00122 / 0.00445 (z = −0.27) | +0.0004 / 0.0054 (z = +0.07) |

All differences are within 0.4 combined SE. Caveat: both sides use qiskit-aer, in two different modes (our trajectory-plus-exact-channel pipeline against Aer's native mid-circuit run). This checks our IQFT channel, bit mapping and readout handling; it is not an independent code base.

## 6. Results

**Table 1. Chance one run recovers period 6, and shots for a 5σ period-6 signal (MODELED; ideal P(r=6) = 0.3307, uniform 0.0781)**

| Layout | Version | 2q gates | p2 | Traj. | P(r=6) one run ± SE | vs uniform 0.0781 | Shots 5σ (a) vs uniform [95%] | Shots 5σ (b) per arm vs base-4 [95%] |
|---|---|---|---|---|---|---|---|---|
| All-to-all | mid-circ. | 2,171 | 0.01 | 2,000 | 0.0737 ± 0.0003 | -0.0045 | not resolvable at N = 2,000 | 1,575,491 [941,120–3,075,968] |
| All-to-all | mid-circ. | 2,171 | 0.003 | 2,000 | 0.0971 ± 0.0011 | +0.0190 | 2,977 [2,481–3,590] | 9,319 [7,165–12,761] |
| All-to-all | mid-circ. | 2,171 | 0.001 | 2,000 | 0.1727 ± 0.0023 | +0.0945 | 127 [118–138] | 670 [609–746] |
| All-to-all | mid-circ. | 2,171 | 0.0003 | 2,000 | 0.2444 ± 0.0028 | +0.1663 | 39 [37–41] | 248 [234–263] |
| All-to-all | mid-circ. | 2,171 | 0.0001 | 2,000 | 0.2733 ± 0.0022 | +0.1952 | 27 [26–28] | 175 [168–182] |
| All-to-all | deferred | 2,216 | 0.01 | 2,000 | 0.0743 ± 0.0002 | -0.0039 | not resolvable at N = 2,000 | 2,243,354 [1,363,327–4,379,705] |
| All-to-all | deferred | 2,216 | 0.003 | 2,000 | 0.0955 ± 0.0010 | +0.0174 | 3,449 [2,859–4,243] | 10,707 [8,302–14,450] |
| All-to-all | deferred | 2,216 | 0.001 | 2,000 | 0.1698 ± 0.0023 | +0.0917 | 133 [122–145] | 702 [635–782] |
| All-to-all | deferred | 2,216 | 0.0003 | 2,000 | 0.2424 ± 0.0028 | +0.1643 | 39 [37–42] | 251 [237–266] |
| All-to-all | deferred | 2,216 | 0.0001 | 2,000 | 0.2721 ± 0.0022 | +0.1939 | 27 [26–28] | 175 [169–183] |
| Heron routed | mid-circ. | 4,345 | 0.01 | 2,000 | 0.0776 ± 0.0002 | -0.0006 | not resolvable at N = 2,000 | not resolvable at N = 2,000 |
| Heron routed | mid-circ. | 4,345 | 0.003 | 2,000 | 0.0740 ± 0.0005 | -0.0041 | not resolvable at N = 2,000 | 270,278 [175,269–486,133] |
| Heron routed | mid-circ. | 4,345 | 0.001 | 2,000 | 0.0966 ± 0.0015 | +0.0185 | 3,188 [2,636–3,934] | 7,796 [6,293–9,906] |
| Heron routed | mid-circ. | 4,345 | 0.0003 | 2,000 | 0.1359 ± 0.0024 | +0.0578 | 326 [287–372] | 1,481 [1,271–1,743] |
| Heron routed | mid-circ. | 4,345 | 0.0001 | 2,000 | 0.1588 ± 0.0019 | +0.0806 | 174 [157–192] | 904 [796–1,032] |
| Heron routed | deferred | 4,636 | 0.01 | 2,000 | 0.0778 ± 0.0003 | -0.0003 | not resolvable at N = 2,000 | not resolvable at N = 2,000 |
| Heron routed | deferred | 4,636 | 0.003 | 2,000 | 0.0742 ± 0.0005 | -0.0039 | not resolvable at N = 2,000 | 608,720 [387,092–1,143,588] |
| Heron routed | deferred | 4,636 | 0.001 | 2,000 | 0.0922 ± 0.0016 | +0.0141 | 5,423 [4,059–7,453] | 17,536 [12,145–27,447] |
| Heron routed | deferred | 4,636 | 0.0003 | 2,000 | 0.1304 ± 0.0020 | +0.0522 | 396 [347–457] | 2,033 [1,717–2,472] |
| Heron routed | deferred | 4,636 | 0.0001 | 2,000 | 0.1497 ± 0.0028 | +0.0716 | 204 [181–232] | 1,031 [896–1,195] |

**Table 2. Lobe mass L and the base-4 control (MODELED; 2,000 trajectories per cell)**

| Layout | Version | p2 | L base 2 ± SE | L base-4 control ± SE | P(r=6) base-4 control ± SE | L − 14/1024 | L(base 2) − L(base 4) ± SE |
|---|---|---|---|---|---|---|---|
| All-to-all | mid-circ. | 0.01 | 0.01253 ± 0.00007 | 0.01175 ± 0.00010 | 0.0684 ± 0.0004 | -0.00114 | +0.00078 ± 0.00012 |
| All-to-all | mid-circ. | 0.003 | 0.02820 ± 0.00079 | 0.01485 ± 0.00063 | 0.0527 ± 0.0012 | +0.01453 | +0.01335 ± 0.00101 |
| All-to-all | mid-circ. | 0.001 | 0.09910 ± 0.00218 | 0.01856 ± 0.00114 | 0.0355 ± 0.0013 | +0.08543 | +0.08054 ± 0.00246 |
| All-to-all | mid-circ. | 0.0003 | 0.18701 ± 0.00325 | 0.01737 ± 0.00112 | 0.0248 ± 0.0014 | +0.17333 | +0.16963 ± 0.00343 |
| All-to-all | mid-circ. | 0.0001 | 0.23050 ± 0.00293 | 0.01321 ± 0.00093 | 0.0175 ± 0.0010 | +0.21683 | +0.21729 ± 0.00307 |
| All-to-all | deferred | 0.01 | 0.01269 ± 0.00006 | 0.01203 ± 0.00008 | 0.0699 ± 0.0003 | -0.00098 | +0.00066 ± 0.00010 |
| All-to-all | deferred | 0.003 | 0.02710 ± 0.00073 | 0.01481 ± 0.00057 | 0.0541 ± 0.0011 | +0.01343 | +0.01229 ± 0.00093 |
| All-to-all | deferred | 0.001 | 0.09680 ± 0.00212 | 0.01879 ± 0.00111 | 0.0364 ± 0.0013 | +0.08313 | +0.07801 ± 0.00239 |
| All-to-all | deferred | 0.0003 | 0.18566 ± 0.00323 | 0.01760 ± 0.00110 | 0.0248 ± 0.0014 | +0.17199 | +0.16806 ± 0.00341 |
| All-to-all | deferred | 0.0001 | 0.23011 ± 0.00293 | 0.01333 ± 0.00093 | 0.0171 ± 0.0009 | +0.21644 | +0.21679 ± 0.00308 |
| Heron routed | mid-circ. | 0.01 | 0.01354 ± 0.00005 | 0.01349 ± 0.00007 | 0.0772 ± 0.0004 | -0.00013 | +0.00006 ± 0.00009 |
| Heron routed | mid-circ. | 0.003 | 0.01300 ± 0.00017 | 0.01114 ± 0.00017 | 0.0639 ± 0.0006 | -0.00067 | +0.00187 ± 0.00024 |
| Heron routed | mid-circ. | 0.001 | 0.02768 ± 0.00080 | 0.01341 ± 0.00045 | 0.0491 ± 0.0008 | +0.01401 | +0.01427 ± 0.00092 |
| Heron routed | mid-circ. | 0.0003 | 0.06311 ± 0.00190 | 0.01772 ± 0.00110 | 0.0427 ± 0.0018 | +0.04944 | +0.04539 ± 0.00220 |
| Heron routed | mid-circ. | 0.0001 | 0.08486 ± 0.00220 | 0.01935 ± 0.00127 | 0.0389 ± 0.0017 | +0.07119 | +0.06551 ± 0.00254 |
| Heron routed | deferred | 0.01 | 0.01358 ± 0.00006 | 0.01363 ± 0.00006 | 0.0780 ± 0.0003 | -0.00009 | -0.00005 ± 0.00008 |
| Heron routed | deferred | 0.003 | 0.01300 ± 0.00012 | 0.01175 ± 0.00012 | 0.0680 ± 0.0005 | -0.00067 | +0.00126 ± 0.00017 |
| Heron routed | deferred | 0.001 | 0.02423 ± 0.00089 | 0.01494 ± 0.00058 | 0.0584 ± 0.0013 | +0.01056 | +0.00929 ± 0.00107 |
| Heron routed | deferred | 0.0003 | 0.05790 ± 0.00180 | 0.01986 ± 0.00089 | 0.0480 ± 0.0017 | +0.04423 | +0.03805 ± 0.00201 |
| Heron routed | deferred | 0.0001 | 0.07844 ± 0.00248 | 0.01901 ± 0.00094 | 0.0407 ± 0.0015 | +0.06477 | +0.05943 ± 0.00265 |

Shots columns: (a) one-sample, L against uniform; (b) per arm, L(base 2) against L(base 4); total fired for (b) is twice the per-arm figure. Intervals are bootstrap 95% over batches.

### What the numbers say, in plain words

- **All-to-all:** at p2 = 1e-2 the chance one run recovers period 6 is 0.074, below the uniform-random 0.078, and the lobe is not above uniform. From 3e-3 down it rises: 0.097, 0.173, 0.244, 0.273 at 3e-3, 1e-3, 3e-4, 1e-4 (mid-circuit). At 1e-4 it is still below the ideal 0.331.
- **Heron routed:** routing doubles the two-qubit count. At p2 = 1e-2 and 3e-3 the chance one run recovers period 6 is 0.074–0.078, at or below uniform, and the lobe is not above uniform. That is a negative result at those two points. At 1e-3 it is 0.097 (mid-circuit) and 0.092 (deferred); at 1e-4 it is 0.159 and 0.150.
- **Today's ibm_fez median CZ error (2.47e-3, context only)** sits between the 3e-3 and 1e-3 grid points. We did not simulate at that value and give no number for it.
- **Mid-circuit against deferred:** deferred is lower everywhere the signal is resolvable, by 0.001–0.003 all-to-all and 0.004–0.009 on Heron. On Heron the deferred version has 291 more CZ.
- **Shots:** where both tests resolve, test (b) against the base-4 control needs about 2.4–6.5× more shots per arm than test (a) against uniform.

### Caveat on test (b) at the noisiest points

At all-to-all 1e-2, Heron mid-circuit 3e-3 and Heron deferred 3e-3, test (b) gives a shots figure (1.58 M, 270 k and 609 k per arm), but at the same points test (a) shows the base-2 lobe at or below uniform (Table 2). There the base-4 control's lobe is lower than uniform (0.0111–0.0118), so the base-2 minus base-4 gap there does not come from a period-6 signal above uniform. Those three test (b) figures are reported because the pre-registered rule produces them; they should not be read as a period-6 signal.


## 7. Deviations and corrections

- **Seed overlap (amendment 1).** The pre-registered seeds 10,000·point + batch re-used 99 of every 100 trajectories between batches, because Aer seeds shot i of a run with seed + i. Each v1 point had about 119 distinct trajectories, not 2,000, and its SEs were too small. It was found when the pre-registered second-simulator check disagreed (v1 lobe 0.0837 ± 0.0007 against native 0.0993 ± 0.0055). Seeds changed to 10,000·point + 100·batch; nothing else changed. The v1 outputs were moved, not deleted, to `data/runs_v1_SUPERSEDED_seed_overlap/` and are not used anywhere in this report.
- **Erratum 1.** The amendment header says "written 4:40 PM ET"; it was written at about 4:04 PM ET (file time 16:04:07 ET), just before the v2 sweep started. The erratum file corrects only that time stamp. (Small note: the erratum's own header says 4:08 PM; its file time is 16:07 ET.)
- **Fetch time.** The pre-registration says 1:41 PM ET for the calibration fetch; the source file records 1:38:45 PM ET (Section 4).
- **Analysis outputs.** Intermediate outputs written at 4:16 and 4:35 PM, before the sweep finished, were renamed (not deleted) to `data/second_sim_comparison_v2_run1_2026-12-04_1616.json`, `data/stage_b_results_PARTIAL_11rows_2026-12-04_1635.json` and `data/stage_b_results_table_PARTIAL_11rows_2026-12-04_1635.md`. The comparison re-run tonight gives the same result as the 4:16 PM run. All results above are from the complete 30/30 sweep, analysed tonight at about 11:07 PM ET.

## 8. x4 block echo test: prediction on record

- File `X4_ECHO_PREDICTION_2026-12-04.md`, sha256 `527a70b60537ade7fd0431c5f03b9d7b0e85942cb93574ed244e4fcbd04d770d`, written 2:15 PM ET Dec 4, before any hardware run. Unchanged.
- The test is ×4 then ×16 (its inverse) on ibm_fez, 918 CZ after routing, over all 42 inputs. The statistic is the mean return probability from raw counts (no signal: 1/64 = 0.0156).
- **Central prediction:** DD on 0.062 (range 0.038–0.082); DD off 0.055–0.069 (range 0.036–0.092). DD on minus DD off is between −0.010 and +0.010. The ranges come from the scenario grid; they are not confidence intervals.
- The prediction used exact density matrices, so the seed overlap did not affect it. No hardware run has taken place, and none is authorized.

## 9. What the model leaves out

- Idle T1/T2 decoherence during the Stage B circuits. The routed Heron circuits are long, and idle error would lower these numbers further on hardware.
- Crosstalk/ZZ, leakage, coherent errors, measurement-induced dephasing, feed-forward latency, and drift.
- Per-qubit and per-edge spread: one median p1 and readout for every qubit, and one p2 for every gate.
- Depolarizing, Markovian noise only.
- The Heron numbers are for one SABRE seed (2026) at optimization level 2.

## 10. Status

MODELED. Our own simulation on our own box; not externally validated and not independently replicated. Nothing was run on hardware. No page is changed; that waits for Sterling's GO.

## 11. Files

- Code: `code/run_sweep_v2.py`, `code/stage_b_lib.py`, `code/common.py`, `code/analyze.py`, `code/compare_second_sim_v2.py`, `code/report_tables.py`, `report_build/make_tables.py`.
- Data: `data/runs_v2/` (30 files), `data/stage_b_results.json`, `data/stage_b_results_table.md`, `data/stage_b_report_tables.md`, `data/second_sim_comparison_v2.json`, `data/validation_aer_native.json`, `data/validation_aer_native_seed914253.json`, `data/gate_counts_by_opt_level.json`, `data/noiseless_check.json`, `data/run_sweep_v2.log`.
- Hashes: `SHA256SUMS` in this folder covers this report, the record files, the sources, the code and the data above.
