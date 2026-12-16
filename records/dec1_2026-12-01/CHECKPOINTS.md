# Shor-21 checkpoints (brief t1142u). Times are ET (UTC-5).

Rules in force: simulation and research only; Shor-21 yields to the Wed Dec 2 IQM GHZ-14 run and the Thu Dec 3 IBM Mermin run. Pause windows: Wed Dec 2 from 10:00 AM ET until iqm/2026-12-02/ shows completion, halt, BLOCKED_no_chain.json or day_report.md; Thu Dec 3 from 10:45 AM ET until weekly/2026-12-03/ shows a completed status or day report. Heavy jobs run under nice -n 19 and are only started if they finish before the next pause.

| Date | Time ET | Item | Status | Outputs (sha256 in the Hashes section) |
|---|---|---|---|---|
| Tue Dec 1 | 10:06 AM | setup | Folder shor21_2026-12-01/ created. Clock checked; next pause Wed 10:00 AM | — |
| Tue Dec 1 | 10:07 AM | S4 | Launched the don't-care search (42-point spec, local don't-care 3-line resynthesis, deletion moves): 4 workers × 3 h, nice 19, ends about 1:08 PM | code/s4_dontcare_search.py, data/s4_dontcare_search_smoke.json |
| Tue Dec 1 | 10:08 AM | S1 | Launched an independent Qiskit qasm2 + Aer cross-check (200,000 shots, 1 thread, nice 19) | code/s1_qiskit_crosscheck.py |
| Tue Dec 1 | 10:13 AM | S3/S5 | Shots under the t1142u standard modeled (two runs, drift, t critical value) | code/s35_lab_standard_shots.py, data/s35_lab_standard_shots.json |
| Tue Dec 1 | 10:15 AM | S4 | Launched the one-clean-ancilla variant (Gidney's Stack Exchange remark): 2 workers × 3 h, nice 19, ends about 1:15 PM | code/s4_dontcare_search_anc.py, data/s4_dontcare_search_anc_smoke.json |
| Tue Dec 1 | 10:16 AM | S3 | Wrote the lab-standard addendum draft (decision rule, drift model, repeat, new GO/NO-GO proposal) | docs/S3_LAB_STANDARD_ADDENDUM_DRAFT.md |
| Tue Dec 1 | 10:17 AM | S7 | News scan done. No honest Shor-21; Section 2 trigger not met; new free OCI Helios beta route found (needs GO) | docs/S7_NEWS_SCAN_2026-12-01.md |
| Tue Dec 1 | 10:28 AM | S1 | Stopped my own 200,000-shot Aer run (per-shot simulation, ~3.3 h projected) and restarted it at 20,000 shots | code/s1_qiskit_crosscheck.py (edited SHOTS line) |
| Tue Dec 1 | 10:31 AM | S5 | Validated the sweep wrapper at s = 1/6: A2 lobe mass 0.1273 vs Nov 30 central 0.126 (difference 0.0013, within the ≤ 0.004 seed spread). Launched the transport sweep (A2: s = 1/12, 1/8, 1/4, 1/3, 1/2; Gidney: 1/12, 1/8, 1/4; 2 workers, nice 19) | code/s5_transport_sweep.py, code/run_s5_sweep.sh |
| Tue Dec 1 | 10:31 AM | S3/S5 | Wrote wording/threshold proposals under the new standard (no file edited) | docs/PROPOSED_EDITS_2026-12-01.md |
| Tue Dec 1 | 10:56 AM | S1 | Done. Qiskit's own parser and Aer reproduce Gidney's circuit independently: 369 ccx, 191 cx, 45 conditional phases, 10 measurements. TVD to the exact ideal distribution 0.0153 at 20,000 shots, against a sampling-only reference of 0.0184 ± 0.0017. Lobe mass 0.3161 vs ideal 0.3188 (SE 0.0033, 0.8σ below). Readout mapping: exp i is bit 9 − i (bit reversal), as in our Nov 30 build. A, MEASURED (simulation of the published file) | data/s1_qiskit_crosscheck.json, data/s1_qiskit_crosscheck.log |
| Tue Dec 1 | 10:53 AM | S5 | A2 sweep done (11 runs). 10:56 AM: interrupted session resumed; all my background jobs were still running | data/s5sweep_*_rp_ws_*.json/.npy, data/s5_sweep_runs.log |
| Tue Dec 1 | 10:56 AM | S5 | Shots vs transport scale for A2 under the new standard (two runs, 5σ each, B = 50, t, rho = 0.2). Fired shots for both runs: s = 1/12: 8,400; 1/8: 16,100; 1/6: 31,600; 1/4: 97,100; 1/3: 286,000; 1/2: 4.8 M. The proposed GO line (35,000) is crossed at s ≈ 0.17 and the NO-GO line (100,000) at s ≈ 0.25 (log-linear interpolation). The central assumption sits right at the GO line. MODELED | code/s5_sweep_shots.py, data/s5_sweep_shots.json |
