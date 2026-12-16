# Shor-21 status, Thursday Dec 3 2026: machine-by-machine section

Prepared Wed Dec 2 2026 (ET). Everything below is **MODELED** (compile + published or read-only calibration rates). Nothing was submitted, no session was started, no credits were spent. Numbers only; no pass labels.

## Circuit and method

- **Circuit:** the A1 conditional ×4 mod 21 block, read from `research/shor21_2026-12-01/data/s4_dontcare_search_run1.json` (sha256 `0fd74ae8…09c7`, checked in code). 6 qubits (v0–v4 on lines 0–4, control on line 5); 41 Toffoli + 19 CNOT + 8 X = 265 CNOT at 6 per Toffoli (confirmed by an opt-0 transpile). The exact build was found; nothing was substituted.
- **Fit:** the block needs 6 qubits, so it fits every machine here, Callisto (13) included. The full Shor-21 circuit needs 15 qubits, so it does **not** fit Callisto (13), Tuna-9 (9) or AQT IBEX Q1 (12).
- **Compile:** Qiskit 2.5.2 `transpile(optimization_level=3)` against a noise-aware Target for each machine, seeds 1–8. The best seed is the lowest (2q count, 2q depth, depth). Every compiled circuit was checked on all 42 inputs without noise (0 wrong outputs everywhere).
- **Success:** two MODELED numbers, both averaged over the 42 inputs.
    - **ESP** = product of gate, readout and idle fidelities (idle from T1/T2, counted from each qubit's first operation).
    - **DM** = Qiskit Aer density-matrix P(correct 6-bit output): depolarizing gate errors, thermal relaxation in idle gaps, readout confusion. "DM no-idle" turns idle decoherence off.
    - The random-guess floor is 1/64 = 0.0156.
- **Job size:** 42 circuits × 1,000 shots = 42,000 shots.

## Ranked table (by DM success, MODELED)

| # | Machine | Qubits used / device | 2q count | Depth (2q depth) | Best seed | DM success (no-idle) | ESP | Cost, 42 × 1,000 shots | Left after |
|---|---|---|---|---|---|---|---|---|---|
| 1 | IonQ Forte (published) | 6 / 36 | 224 | 551 (191) | 1 | 0.282 (0.356) | 0.2584 | 2,058 Spark (42 tasks; 2,017 if one task) | -2,060.0 Spark (25 − GHZ-11 repeat 27 = −2 before this) |
| 2 | IBM Nighthawk r1 ibm_miami (FakeMiami Apr 17 snapshot) | 6 / 120 | 418 | 1191 (363) | 3 | 0.282 (0.379) | 0.2158 | ≈14.1 IBM s if it were reachable | not in our account |
| 3 | IBM Nighthawk r2 ibm_phoenix (published medians, Sep 3) | 6 / 120 | 418 | 1194 (363) | 3 | 0.227 (0.352) | 0.1498 | ≈13.0 IBM s if it were reachable | not in our account |
| 4 | IBM Heron r2 ibm_kingston (live Dec 2) | 6 / 156 | 481 | 1350 (407) | 5 | 0.209 (0.432) | 0.1192 | ≈13.0 IBM s (plan as ≤30 s) | 9,538–9,608 s of 9,688 (after Thu Mermin 67–120 s); GHZ-11 not on IBM |
| 5 | IBM Heron r2 ibm_fez (live Dec 2) | 6 / 156 | 481 | 1349 (407) | 5 | 0.203 (0.327) | 0.1340 | ≈12.8 IBM s (plan as ≤30 s) | 9,538–9,608 s of 9,688 (after Thu Mermin 67–120 s); GHZ-11 not on IBM |
| 6 | IBM Heron r2 ibm_marrakesh (live Dec 2) | 6 / 156 | 481 | 1339 (407) | 5 | 0.104 (0.329) | 0.0755 | ≈13.1 IBM s (plan as ≤30 s) | 9,538–9,608 s of 9,688 (after Thu Mermin 67–120 s); GHZ-11 not on IBM |
| 7 | IQM Emerald (Crystal 54, live Dec 2) | 6 / 54 | 418 | 924 (360) | 1 | 0.059 (0.272) | 0.0097 | 15.4–24.8 IQM credits (30.9 with ×1.25 cap rule) | balance 140.7–150.1 of 165.5; Dec cap room -1.4–10.3 of 29.5; GHZ-11 not on IQM |
| 8 | IQM Garnet (Crystal 20, live Dec 2) | 6 / 20 | 416 | 904 (355) | 4 | 0.041 (0.154) | 0.0034 | 10.3–16.5 IQM credits (20.6 with ×1.25 cap rule) | balance 149.0–155.2 of 165.5; Dec cap room 8.9–16.7 of 29.5; GHZ-11 not on IQM |
| 9 | AQT IBEX Q1 (published) | 6 / 12 | 224 | 551 (191) | 1 | 0.040 (0.063) | 0.0173 | 630 Spark (42 tasks; 593 if one task) | -632.0 Spark (25 − GHZ-11 repeat 27 = −2 before this) |
| 10 | Quantum Inspire Tuna-17 (published BEST-qubit values) | 6 / 17 | 415 | 848 (362) | 5 | 0.025 (0.046) | 0.0022 | 0 (free; terms, check c) | n/a |
| 11 | Quantum Inspire Tuna-9 (published averages) | 6 / 9 | 414 | 826 (352) | 4 | 0.019 (0.024) | 5.85e-04 | 0 (free; terms, check c) | n/a |
| 12 | IQM Star 24, best "hold" variant (hold_lazy_control) | 6 / 24 | 741 (265 CZ + 476 MOVE) | 806 (741) | all identical | 0.018 (0.020) | 4.99e-07 | 6.2–8.3 IQM credits (10.3 with ×1.25 cap rule) | balance 157.2–159.3 of 165.5; Dec cap room 19.2–21.8 of 29.5; GHZ-11 not on IQM |
| 13 | IQM Star 24 (sirius), plain MOVE mapping | 6 / 24 | 739 (265 CZ + 474 MOVE) | 803 (739) | all identical | 0.018 (0.018) | 1.60e-07 | 6.2–8.3 IQM credits (10.3 with ×1.25 cap rule) | balance 157.2–159.3 of 165.5; Dec cap room 19.2–21.8 of 29.5; GHZ-11 not on IQM |
| 14 | Rigetti Cepheus-1-108Q (published medians) | 6 / 108 | 414 | 886 (352) | 4 | 0.017 (0.018) | 3.36e-06 | 42 Spark (42 tasks; 11 if one task) | -44.0 Spark (25 − GHZ-11 repeat 27 = −2 before this) |

**Not ranked (no success estimate possible):**

| Machine | 2q count | Depth (2q depth) | Cost, 42 × 1,000 shots | Why not ranked |
|---|---|---|---|---|
| IBM Heron ibm_fez via Q-CTRL Fire Opal (error-suppressed) | — | — | ≈15.3 IBM s (×1.188 MEASURED Fire Opal overhead) | Counts and success NOT modeled: Fire Opal compiles and suppresses errors server-side; there is no published error model to apply locally. Our only Fire Opal data are GHZ fidelity gains (GHZ-16 0.6046 -> 0.6382, GHZ-18 0.5742 -> 0.5900, ibm_fez), which do not transfer to this arithmetic block. Sterling holds Fire Opal runs unless they serve a planned test. Fire Opal lists ibm_fez/kingston/marrakesh as supported (Q-CTRL docs). |
| IBM Heron ibm_kingston via Q-CTRL Fire Opal (error-suppressed) | — | — | ≈15.5 IBM s (×1.188 MEASURED Fire Opal overhead) | Counts and success NOT modeled: Fire Opal compiles and suppresses errors server-side; there is no published error model to apply locally. Our only Fire Opal data are GHZ fidelity gains (GHZ-16 0.6046 -> 0.6382, GHZ-18 0.5742 -> 0.5900, ibm_fez), which do not transfer to this arithmetic block. Sterling holds Fire Opal runs unless they serve a planned test. Fire Opal lists ibm_fez/kingston/marrakesh as supported (Q-CTRL docs). |
| IBM Heron ibm_marrakesh via Q-CTRL Fire Opal (error-suppressed) | — | — | ≈15.6 IBM s (×1.188 MEASURED Fire Opal overhead) | Counts and success NOT modeled: Fire Opal compiles and suppresses errors server-side; there is no published error model to apply locally. Our only Fire Opal data are GHZ fidelity gains (GHZ-16 0.6046 -> 0.6382, GHZ-18 0.5742 -> 0.5900, ibm_fez), which do not transfer to this arithmetic block. Sterling holds Fire Opal runs unless they serve a planned test. Fire Opal lists ibm_fez/kingston/marrakesh as supported (Q-CTRL docs). |
| IBM Nighthawk via Fire Opal (error-suppressed) | — | — | n/a (not reachable) | Not runnable on our plan today; not modeled. Fire Opal supports ibm_miami/ibm_phoenix (Q-CTRL, Sep 2026) but our IBM account does not list Nighthawk. |
| C12 Callisto emulator (13 qubits, all-to-all, iSWAP) | 448 | 1099 (382) | 0 (free emulator; 5 batches of ≤10) | Emulator: simulated section only. Block (6 qubits) fits 13; the full 15-qubit Shor-21 circuit does not. C12 web builder (signed-in session by Sterling, as for jobs 9/10). |

**Access notes for ranked rows:**

- IonQ Forte (published): Through Open Quantum (Spark, Public Compute only). Spark only runs on Public Compute ("anonymized runs help advance the industry"): Sterling to review before any original-research GO.
- IBM Nighthawk r1 ibm_miami (FakeMiami Apr 17 snapshot): NOT in our IBM account (check b: only ibm_fez, ibm_kingston, ibm_marrakesh are listed). Not runnable on our plan today.
- IBM Heron r2 ibm_kingston (live Dec 2): In our IBM account (Open Plan). Raw (no error suppression).
- IQM Emerald (Crystal 54, live Dec 2): Reached by our Resonance token (check a). Lab rule: no Emerald on the direct account (register, Nov 30).
- IQM Garnet (Crystal 20, live Dec 2): Reached by our Resonance token (check a). Allowed (Garnet, on-demand). December cap 40 applies.
- Quantum Inspire Tuna-17 (published BEST-qubit values): Quantum Inspire (no account in use for research). Lab rule: textbook circuits only on QI (clause 14 licence). Non-commercial terms: check (c).
- IQM Star 24, best "hold" variant (hold_lazy_control): Reached by our Resonance token as alias "sirius" (24 qubits, 16 calibrated, resonator COMPR1); IQM labels Sirius as "Star 24". Lab rule: no Sirius on the direct account (register, Nov 30). Star 24 is listed as beta.

## IQM Star 24: holding a qubit in the resonator

- IQM's own router (`transpile_to_IQM`, MOVE routing) maps the block with 265 CZ + 474 MOVE = 739 two-qubit operations, depth 803 (2q depth 739). All 8 seeds gave the same counts. MOVE is counted as a two-qubit operation in the 2q total and in the ESP and DM estimates.
- Requested initial layout (top 6 by CZ × √MOVE × PRX × readout score): QB1, QB3, QB9, QB20, QB11, QB8. The fictional (no-MOVE-routing) circuit, and every hold variant, kept that layout. IQM's MOVE router did not: the compiled plain circuit runs on QB15, QB17, QB19, QB20, QB21, QB23 (taken from the measure map). That is why the plain row has a higher mean 2q error (0.0110) than hold_lazy_control (0.0086), even with two fewer MOVEs.
- The control (logical 5) maps to QB8 on the requested layout. The busiest qubit by CZ count is QB20 (logical 3), **not** the control.

| Variant | CZ | MOVE | 2q total | Depth (2q depth) | ESP | DM success (no-idle) |
|---|---|---|---|---|---|---|
| plain | 265 | 474 | 739 | 803 (739) | 1.60e-07 | 0.018 (0.018) |
| hold lazy control | 265 | 476 | 741 | 806 (741) | 4.99e-07 | 0.018 (0.020) |
| hold strict control | 265 | 770 | 1035 | 1070 (1035) | 9.84e-08 | — (—) |
| hold lazy busiest | 265 | 484 | 749 | 820 (749) | 4.90e-07 | — (—) |
| hold strict busiest | 265 | 534 | 799 | 864 (799) | 3.77e-07 | — (—) |

- **Result:** no hold variant lowers the two-qubit count or depth. The best is `hold_lazy_control` at 741 two-qubit operations (+2 vs plain). This is a negative result. The plain mapping already uses fewer than 2 MOVEs per CZ (474/265), so the router is already reusing a qubit that sits in the resonator; forcing a hold only adds MOVEs.
- Both Star 24 DM means sit just above the random-guess floor (1/64 = 0.0156): plain 0.0177, hold_lazy_control 0.0182. The hold row's small DM edge comes from the better top-6 qubits, not from a lower gate count.
- "Lazy" means the held qubit enters COMPR1 at its first CZ and stays until its own 1q gate or readout, or a CZ that doesn't involve it. "Strict" also puts it back after every foreign CZ.
- Caveats: no decoherence applied while a state sits in COMPR1 (resonator T1/T2 not in the quality-metric set): optimistic for the hold variants. per-MOVE error = 1 - sqrt(F_irb.move, n_interleaved_gates=2), i.e. the IRB figure is read as a MOVE pair (in+out); MODELED interpretation.

## Three read-only checks

**(a) Does the Resonance plan reach Star 24?** Yes, as far as access goes.

- A read-only GET with our token (GSM `[removed]` v1) lists `emerald`, `garnet` and `sirius`, plus their `:mock` versions.
- `sirius` has 24 qubits (16 calibrated today) and the resonator COMPR1. IQM's resource calculator (iqmacademy, read Dec 2) labels Sirius as "Star 24". The Resonance page lists IQM Star 24 as beta.
- Not tested: whether a job would be accepted or billed. Our lab rule still says no Sirius on the direct account.

**(b) Is Nighthawk in our IBM account?** No.

- `QiskitRuntimeService.backends()` (read-only, Dec 2 ~7:12 PM ET) lists only ibm_fez, ibm_kingston and ibm_marrakesh, all Heron r2, 156 qubits.
- Usage at 7:21 PM ET: 9,688 s left of 10,800, one instance, open plan, free pricing.
- So both Nighthawk rows are modeled from a public snapshot and published medians and can't be run on our plan.

**(c) What do Quantum Inspire's non-commercial terms say?** Quotes are from QI General Conditions of Use, version 6 Feb 2025, https://www.quantum-inspire.com/terms-and-conditions/ (fetched Dec 2 2026, `sources/qi_terms_text_2026-12-02.txt`).

> "QI is solely intended for non-commercial use. Commercial users are requested to contact [support address omitted]…"

> "…solely used for non-profit purposes and/or scientific research. If you are a commercial user or have the intent to use the output of the system for later commercial purposes, you are NOT entitled to free use… Commercial use is: any use by organizations outside of QuTech (TU Delft) and TNO for own commercial purposes, contract research for third parties etc. It shall be solely up to QuTech (TU Delft) to decide what qualifies as commercial use. Commercial use must be notified to QI and requires prior written permission…"

> Uploaded content is "(unconditionally) open to be used by QuTech… free irrevocable license… disseminate… open source", and stays accessible after account termination.

Open questions, not interpreted here:

- Does research by a startup count as "own commercial purposes"? The terms leave that solely to QuTech.
- Would the Shor-21 block count as "intent to use the output… for later commercial purposes"?
- Is a written-permission route available, and on what terms?
- The licence over uploaded circuits matters for any original circuit; our lab rule allows textbook circuits only on QI.

## Rate sources (each tagged with its date)

| Machine | Source and date |
|---|---|
| ibm_heron_live | IBM backend.properties() via saved Open Plan account, read-only, Wed Dec 2 2026 ~7:12 PM ET (ibm_fez last_update 7:01 PM ET, ibm_kingston 6:42 PM ET, ibm_marrakesh 6:58 PM ET). data/ibm_backends_readonly_2026-12-02.json |
| nighthawk_r1_fake_miami | qiskit-ibm-runtime 0.49.0 FakeMiami calibration snapshot props_miami.json, last_update 2026-04-17 04:46:55 ET (IBM, Apache-2.0). Nighthawk r1, 120 qubits, square lattice. |
| nighthawk_r2_phoenix | arXiv:2611.14114 Table 1 (medians from ibm_phoenix calibration at test date 2026-09-03): 1Q 0.022%, 2Q 0.203%, RO 0.73%, gate 40/68 ns, T1/T2 176/140 us. Topology taken from FakeMiami (same 120-qubit Nighthawk square lattice, 218 couplers; r2 coupler set not separately published to us). |
| iqm_live | IQM Resonance quality-metric sets + calibration-set gate durations, read-only GET with GSM secret [removed] v1, Wed Dec 2 2026 7:13-7:20 PM ET. Garnet cal set 5c36e696 (created Dec 1 9:47 PM ET), Emerald 8c215443 (Dec 2 12:15 AM ET), Sirius/Star 24 04dcb330 (Dec 2 12:48 AM ET). data/iqm_backends_readonly_2026-12-02.json, data/iqm_gate_durations_readonly_2026-12-02.json |
| ionq_forte | IonQ Forte product page https://www.ionq.com/quantum-systems/forte (read Dec 2 2026): 1Q RB error 0.02%, 2Q DRB error 0.4%, SPAM 0.5%, T1 10-100 s, T2 ~1 s, 36 qubits all-to-all. Gate durations 135 us / 600 us from Microsoft Learn IonQ provider page (https://learn.microsoft.com/en-us/azure/quantum/provider-ionq, read Dec 2 2026; table not tied to a named system). |
| aqt_ibex_q1 | AQT IBEX Q1 product page https://www.aqt.eu/products/ibex-q1/ (read Dec 2 2026): avg 1Q error 3.4e-4, avg 2Q error 1.3e-2 (min 0.9%, max 1.8%), 12 qubits all-to-all, basis RZ,R,RXX, max 2000 gates/circuit (text also says up to 1000). Readout 0.22%, T1 1 s, T2 163 ms, gate 45/335 us from arXiv:2611.14114 Table 1 (test date 2026-07-27). |
| rigetti_cepheus_108 | arXiv:2611.14114 Table 1 (Cepheus-1-108Q medians, test date 2026-07-11): 1Q 0.263%, 2Q 1.312%, RO 3.10%, gate 40/60 ns (vendor doc), T1/T2 25/9 us; <k>=3.61. Topology: 3x4 array of 3x3 chiplets = 9x12 square lattice (AWS Braket blog Jun 1 2026; 195 edges gives <k>=3.61, matching the paper). AWS blog: median 2Q fidelity 99.1% at launch (Apr 2026). Native CZ, RX, RZ. |
| qi_tuna9 | Topology: Quantum Inspire public API GET https://api.quantum-inspire.com/backend_types (read Dec 2 2026 7:16 PM ET; message: Q8 affected by a TLS). Rates: OpenSuperQPlus demonstrator page (https://opensuperqplus.eu/quantum-demonstrators, read Dec 2 2026; undated averages): 1Q RB 99.80%, CZ native avg 99.10% (2Q Clifford RB 97%), readout 1%, T1 27 us, T2 36 us, 20/60 ns gates. |
| qi_tuna17 | Topology: Quantum Inspire public API backend_types (Dec 2 2026). Rates: OpenSuperQPlus page, marked "(best)" for CZ 99.5%, readout 1%, T1 33 us, T2 26 us (median NOT published); 1Q RB 99.80% avg; 20/60 ns gates. Optimistic by construction. |
| callisto | C12 Callisto docs https://c12qe.github.io/c12-callisto-clients/2.%20Using_the_C12_emulator.html (read Dec 2 2026): 13 qubits, all-to-all, basis rx/ry/rz + iswap (and squared_iswap), max 10 circuits per batch. Error rates are a proprietary noise model; the fidelity table on that page is an image, not text. No rate used. |

**Cost inputs:**

- **IBM:** usage() read-only, Wed Dec 2 2026 7:21 PM ET (data/ibm_usage_readonly_2026-12-02.json); 180-min grant, ends Oct 25 2027 9:54 AM ET. Seconds MODELED from the MEASURED Nov 28 ibm_fez GHZ-18 job (88 s for 331,296 shots), plus 42,000 × compiled circuit time. Thursday Mermin package: estimate 67 s, cap 120 s.
- **Fire Opal:** ×1.17–1.19 on IBM seconds (MEASURED: GHZ-16 95/80 s, GHZ-18 103/88 s). Trial ends Sun Dec 13 2026.
- **IQM:** balance 165.5 credits read 2026-12-02T10:32:00-05:00 (browser read of resonance.iqm.tech/account/credits after the GHZ-14 phase job (iqm/2026-12-02/balance_check_ghz_14_phases.json); the API does not return a balance). December ledger 10.5 of the 40 cap.
    - Low estimate: the MEASURED Garnet billing of 15 s for 30,720 shots on Dec 2.
    - High estimate: IQM's academy resource calculator (Garnet 0.5, Emerald 0.75, Sirius 0.3 credits/s).
    - The lab applies ×1.25 per job against the cap.
- **Open Quantum:** Spark 25.0 read 2026-12-02T11:25:50-05:00 (openquantum/spark_balance_log.jsonl (last GET-only read)). GHZ-11 repeat needs 27 (routine_changes/2026-12-01/spark_expiry_and_proposal.md: Design B, 27 one-circuit 55-shot jobs at the verified 1 Spark/job (AQT IBEX Q1 via Open Quantum, Public/Standard)).
    - Public Compute prices from openquantum.com/pricing (read Dec 2), per task + per shot: IonQ Forte $0.18 + $0.048; AQT $0.18 + $0.0141; Rigetti Cepheus-1-108Q $0.18 + $0.000255.
    - 1 Spark ≈ $1, rounded up per job, is MODELED from two MEASURED charges. A quote is needed.

## Gaps and negative results

- Callisto: no published error rates (proprietary noise model; the fidelity table is an image), so only counts are given. It is an emulator, so any result belongs in a simulated section.
- Fire Opal (Heron and Nighthawk): success not modeled. Its compiler and suppression run server-side, and our GHZ gains don't transfer. Labelled error-suppressed; Sterling holds Fire Opal runs unless they serve a planned test.
- Nighthawk: not in our IBM account. r2 uses ibm_phoenix medians on the r1 (Miami) coupling map, an assumption. r1 uses an Apr 17 2026 snapshot.
- Tuna-17: only "best" CZ/readout/T1/T2 are published, so its row is optimistic by construction. Tuna-9 rates are undated averages, and QI flags Q8 with a spurious TLS.
- IonQ Forte: gate durations (135/600 µs) come from a Microsoft Learn table not tied to a named system. T1 uses the low end (10 s) of the 10–100 s range.
- AQT IBEX Q1: the compiled block has 992 gates (682 R + 224 RXX + 86 RZ). The vendor page says max 2,000 gates per circuit in one place and "up to 1,000" in another. With up to 6 input X gates the block reaches ~998, right at the lower limit. Needs a check with AQT before any run.
- IQM: idle uses Ramsey T2 (T2*), which makes the IQM rows pessimistic. Garnet QB12 had no metrics and got a 0.5 placeholder (layout avoids it). Star 24: resonator idle not modeled, and the MOVE IRB figure is read as a MOVE pair (MODELED interpretation).
- Rigetti Cepheus-108Q: DM success is at the random-guess floor (0.0167 vs 0.0156).
- Star 24 hold test: no reduction (negative). The busiest qubit isn't the control.
- Open Quantum: every OQ machine is unaffordable on the free Spark. 25 − GHZ-11 repeat (27) is already −2 before this block. The Spark/$ conversion is MODELED.
- Emerald and Star 24: reachable but excluded by the lab rule (no Emerald, no Sirius on the direct account).

## Files

All under `research/shor21_2026-12-01/machines_2026-12-02/`; sha256 for every file is in `MANIFEST.sha256`. Scripts are in `code/` and numbers in `data/` (`machines_all_numbers_2026-12-02.json`). Fetched sources are in `sources/`. Nothing was uploaded to Drive.
