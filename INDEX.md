# Eternity Lab Shor-21 package v1.2.0 (Dec 16, 2026): index

This index lists every result in the Shor-21 work from Nov 30 to Dec 15, 2026, in order. For each one it gives the date, where it ran, the result as recorded, its label, and the package files that hold it, with sha256 hashes. All paths are relative to this package folder.

Labels: **HARDWARE** means the result was measured on a real quantum processor. Only three results carry this label: the Dec 11 echo tests on ibm_fez, ibm_kingston and ibm_marrakesh (items 58, 60 and 61). **MODELED** means simulation, compilation or modeling on an ordinary computer. **none** means the item has no result of its own (a review, a plan, a read-only check or a record of other items).

Times are US Eastern (ET).

## Package layout

- `README.md`: what the package is, what was found and what was not done.
- `INDEX.md`: this file.
- `SEALS_NOTE.md`: sealed hash files that name files not shipped, and why; the IQM Star 24 file change.
- `verify_echo_numbers.py` and `verify_echo_numbers_output.txt`: recomputes every echo-test number from the raw counts.
- `v1.1.0/`: the 24 files of the public v1.1.0 package (DOI 10.5281/zenodo.24829919), unchanged.
- `records/`: the dated working records (code, data, logs, plans, sealed predictions and results), grouped by date and stage.
- `MANIFEST.sha256`: sha256 of every file in the package except itself.

## Results, in order

### 1. S1: rebuild of Gidney's factor21.qasm gate by gate, and exact state-vector run of all 15 qubits

- Date: Mon Nov 30 (S1; no time recorded)
- Where it ran: local computer, own numpy/Qiskit code (simulator)
- Label: MODELED
- Result as recorded: recorded as: 191 CX + 369 Toffoli = 2,405 entangling gates at 6 per Toffoli, 15 qubits, nine blocks of 41 Toffolis; each x4 block correct on all 21 inputs with control 0 and 1; output distribution matches ideal Shor, TVD 2.5e-14; x2 block correct only for input 1 (allowed first-multiplication shortcut); verdict 'reproduced exactly, not approximated'
- Files:
  - `records/plan_2026-11-30/data/s1_gidney_rebuild.json` sha256 `ad3a0982ddf19b8675321db0bb513971751d271f0106c499cd731e44d70f0823`
  - `records/plan_2026-11-30/SHOR21_PLAN_REVIEW.md` public copy sha256 `92a84f492909a20d6337a08651cabdbe731446c9c1315a58ade132c26945c6ad` (original sha256 `55cef3d4c14247e2afa05014712cc9187bd3e40764cb100034d1c30bccd03a45`)
- In the public v1.1.0 package (Dec 4): PARTLY: Gidney's source file (sha 1349167d…) and the 2,405 count are in the package, but this result file is not

### 2. Noisy Aer run of Gidney's factor-21 circuit under simple depolarizing noise, 4,000 shots per setting; 'success' = a convergent denominator r with 2^r = 1 mod 21

- Date: Mon Nov 30 (folder dated 2026-11-30; no time recorded)
- Where it ran: local Qiskit Aer (simulator)
- Label: MODELED
- Result as recorded: success as-is / bit-reversed: ideal 0.326 / 0.3205; 2q error 1e-4: 0.29475 / 0.28325; 3e-4: 0.25 / 0.2265; 7.9e-4: 0.1525 / 0.142; 1e-3: 0.14025 / 0.1245; 2.0e-3 no routing: 0.0845 / 0.07525; 6.7e-3 no routing: 0.0825 / 0.07; uniform baseline 0.072265625
- Files:
  - `records/noisy_sim_2026-11-30/shor21_sim_results.json` sha256 `1f571d92765286d038f2b99a716b5a67deb81a457bddfcdf2d6f2bfa36da2f2e`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 3. S3: reproduction of the statistics in the brief (lobe mass, random baseline, controls, factors found, order recovery)

- Date: Mon Nov 30 (S3)
- Where it ran: local computer (exact computation)
- Label: MODELED
- Result as recorded: reproduced: ideal lobe mass 0.31884, random 0.013672, base-4 control 0.0000167, control (i) 0; factors found random vs perfect 74.9% vs 57.8%; order recovery 14.5% vs 33.1% with a definitional flag (counts r = 6, 12 or 18; exact r = 6 gives 7.8% vs 33.1%; 'last convergent only' variant 31.3% vs 49.6%)
- Files:
  - `records/plan_2026-11-30/data/s3_stats_reproduction.json` sha256 `cc91df2d4744ac98738ac0f00f6ea0cd204c4bfe1ac139ee79aa3f204d6bc7a9`
  - `records/plan_2026-11-30/data/s3_postprocessing_reproduction.json` sha256 `d67788b16f2eb65d36de1f98cdcf33bb3769617d73b642e1a85a193c8661e299`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 4. S4: bounded search for a controlled x4 mod 21 block with fewer than 41 Toffolis (7 workers x 600 s, about 2.86 million rewrite iterations, every iteration verified on all 42 cases)

- Date: Mon Nov 30 (S4)
- Where it ran: local computer (simulator, classical search)
- Label: MODELED
- Result as recorded: negative on the main target: best 41 Toffoli + 19 CNOT + 8 X from a start of 41/21/8 on all 7 workers ('we did not beat 41 Toffolis'); whole circuit 2,387 in Gidney's convention vs 2,405 (18 fewer, 0.7%)
- Files:
  - `records/plan_2026-11-30/data/s4_window_search.json` sha256 `5379c08ca39036fecf68364fdc18dfa41e990bb794f131e0cb0eb1f212f8ce3c`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 5. S4: join test between x4 and x16 blocks, with the constant-swap test (x4 then x4, x16 then x16)

- Date: Mon Nov 30 (S4)
- Where it ran: local computer (simulator)
- Label: MODELED
- Result as recorded: x4 then x16 saves 1 Toffoli (2 CNOT); x16 then x4 saves 1 Toffoli (5 CNOT); swap tests x4/x4 and x16/x16 save 0 Toffolis; the join savings fail the Section 1 test, are 'banned' and were not used
- Files:
  - `records/plan_2026-11-30/data/s4_joins.json` sha256 `2238c0d967a2841589fc16a73ea86ff208b8b5c833c13927bcf4aad6108525d1`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 6. S4: textbook modular multiplier (Cuccaro adders) built and verified as a size comparison

- Date: Mon Nov 30 (S4)
- Where it ran: local computer (simulator)
- Label: MODELED
- Result as recorded: 625 Toffoli + 1,374 CNOT + 80 X per block with 15 clean ancillas, verified on all 21 inputs x control 0/1; 5,625 Toffolis over 9 blocks
- Files:
  - `records/plan_2026-11-30/data/s4_textbook_multiplier.json` sha256 `c76e4caf20db8f187947b9e8d8f64956a43055aa22c134854cf33316c5e0be4f`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 7. S4: Helios-native compilation of the 41/19 block (A1 to A2), unitary simulation including phases on the 42 cases

- Date: Mon Nov 30 (S4)
- Where it ran: local computer (simulator)
- Label: MODELED
- Result as recorded: A2 whole circuit 1,910 native two-qubit gates vs 2,405 (173 CNOT + 54 relative-phase Toffolis x 3 + 315 exact Toffolis x 5); exact including phases; the review says this is a compilation choice, 'not a new circuit result'
- Files:
  - `records/plan_2026-11-30/data/s4_native_compile.json` sha256 `6eddff8e029861b5b0c74e7bbaf08c532978ec077059b10f7924d3eb2a5d7dc0`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 8. S5: reproduction of Sterling's first-pass shot formula (error per gate 7.9e-4, 1.0e-3, 1.5e-3; 2,405 and 1,800 and 1,910 gates)

- Date: Mon Nov 30 (S5)
- Where it ran: local computer (model)
- Label: MODELED
- Result as recorded: reproduced: 2,405 gates vs random 375 / 922 / 8,665 shots (brief ~380 / ~920 / ~8,700); vs matched base-4 control 1,185 / 2,488 / 18,361; difference flagged: the pass rule needs the matched control, which roughly triples the shots
- Files:
  - `records/plan_2026-11-30/data/s5_shots.json` sha256 `8bb480d8af539722dd216c1d81ca2a3ddda8cfa590fe9b4072b3c85e3a4731a6`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 9. S5: Helios-like noise-model runs (15-qubit state-vector trajectories, 1,050 per point; scenarios s = 0, 1/20, central 1/6, pessimistic 1; coherent-ZZ case; seed repeat)

- Date: Mon Nov 30 (S5)
- Where it ran: local computer (noise model, simulator)
- Label: MODELED
- Result as recorded: central s = 1/6: A2 lobe 0.126 (base 2) / 0.026 (base 4), 551 kept shots per arm, 12,321 fired; Gidney 696 kept, 28,146 fired; A2 with coherent ZZ 22,507 fired; pessimistic s = 1 unheralded: no signal (lobe 0.0137 = random); seed repeat moved lobe masses by at most 0.004
- Files:
  - `records/plan_2026-11-30/data/s5_b2_rp_ws_central.json` sha256 `92940b73bb257b7c0132b3d68dfc963a85957eccac0b7faef137c1f7ae25e821`
  - `records/plan_2026-11-30/data/s5_runs.log` sha256 `b50927adb656b37382c3800cace1aa1e4ca7c87ad2849ac9bc0ea1892a2b214b`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 10. Transpile-only routing probe of Gidney's circuit and of the 6-qubit x4 block onto IBM ibm_fez (FakeFez snapshot) and IQM Garnet topology

- Date: Mon Nov 30 (S5/S6)
- Where it ran: local Qiskit transpiler (no job, FakeFez snapshot)
- Label: MODELED
- Result as recorded: full circuit on ibm_fez heavy-hex: 4,592 CZ, depth 12,600, gate-only F about 3.07e-5 at CZ error 2.26e-3 (needs more than 10^9 shots); Garnet topology 4,102 CZ; x4 block on ibm_fez 478 CZ, depth 1,363, gate-only bound 0.339; record's call: 'IBM with routing: out of reach (confirmed)'
- Files:
  - `records/plan_2026-11-30/data/s5_routing.json` sha256 `e88499924d3418c99451eb938ef33b3c70e42763c3101a679bc4ec885217875e`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 11. S7: scan of outside reports (Oct 21 to Nov 30) for an honest Shor-21 result

- Date: Mon Nov 30 (S7)
- Where it ran: public web reading
- Label: none (no result of its own)
- Result as recorded: no honest Shor-21 claim since Oct 21; Section 2 trigger not met; one correction (Li et al. is published in Science, Sep 17, 2026); a Zenodo preprint (Oct 28) ran an honest x16 mod 21 block on ibm_kingston and claims no factoring
- Files:
  - `records/plan_2026-11-30/SHOR21_PLAN_REVIEW.md` public copy sha256 `92a84f492909a20d6337a08651cabdbe731446c9c1315a58ade132c26945c6ad` (original sha256 `55cef3d4c14247e2afa05014712cc9187bd3e40764cb100034d1c30bccd03a45`)
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 12. S1: independent Qiskit 2.5.2 + Aer 0.17.2 cross-check of Gidney's published factor21.qasm (20,000 shots, seed 20261201)

- Date: Tue Dec 1, 10:08 AM start, done 10:56 AM
- Where it ran: local Qiskit Aer (simulator)
- Label: MODELED
- Result as recorded: 369 ccx, 191 cx, 45 conditional phases, 10 measurements; TVD to ideal 0.0153 at 20,000 shots vs sampling-only reference 0.0184 ± 0.0017; lobe mass 0.3161 vs ideal 0.3188 (SE 0.0033, 0.8σ below); readout is bit reversal
- Files:
  - `records/dec1_2026-12-01/data/s1_qiskit_crosscheck.json` sha256 `899d08be38a1e137fb82ee346ff9062b5d6c8eaec56044cb378188eb676bbe39`
- In the public v1.1.0 package (Dec 4): PARTLY: the package reruns its own checks on the same Gidney file, but this cross-check result is not in it

### 13. S1: first Aer cross-check at 200,000 shots

- Date: Tue Dec 1, started 10:08 AM, stopped 10:28 AM
- Where it ran: local Qiskit Aer (simulator)
- Label: MODELED
- Result as recorded: ABANDONED by us at 10:28 AM (per-shot simulation, about 3.3 h projected); restarted at 20,000 shots (previous item); no result recorded for the 200,000-shot run
- Files:
  - `records/dec1_2026-12-01/CHECKPOINTS.md` sha256 `a2959b2b95717a9a5f9cb97e19842c4a709160d01b2c9b2134eedb5088f8079d`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 14. S3/S5: shots needed under the Dec 1 lab standard (two runs, drift, Student t, B = 50, rho = 0.2)

- Date: Tue Dec 1, 10:13 AM
- Where it ran: local computer (model)
- Label: MODELED
- Result as recorded: central A2 about 32,000 fired shots (B = 50) or about 60,000 (B = 20); proposed GO line 35,000 fired and NO-GO 100,000 or s of 1/3 or more (proposed only, not registered)
- Files:
  - `records/dec1_2026-12-01/data/s35_lab_standard_shots.json` sha256 `e0413f2062dcac7a18dbcd56138dc72af3294fb339d24d4f810ea74169a5db68`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 15. S4: 20-second smoke runs of the don't-care search and of the one-clean-ancilla search

- Date: Tue Dec 1, about 10:07 AM
- Where it ran: local computer (simulator, classical search)
- Label: MODELED
- Result as recorded: 41 ccx + 19 cx, same as Nov 30 A1; no Toffoli reduction
- Files:
  - `records/dec1_2026-12-01/data/s4_dontcare_search_smoke.json` sha256 `81f56796b2917b46c2fe423aea3cf1ef51b031c9cc1986b4cd690d4cf37d0e5c`
  - `records/dec1_2026-12-01/data/s4_dontcare_search_anc_smoke.json` sha256 `186eb8057d876e6ef40c8f7da7d1cba3b78b1703325b9b001dab9a0c0c8af064`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 16. S4: full don't-care search for a controlled x4 mod 21 block (4 workers x 10,800 s, nice 19), verified on the 42-point spec

- Date: Tue Dec 1, 10:40:53 AM start per CHECKPOINT_1149ET (CHECKPOINTS.md table says 10:07 AM); finished by 1:30 PM per the watch log
- Where it ran: local computer (simulator, classical search)
- Label: MODELED
- Result as recorded: best 41 Toffoli + 19 CNOT + 8 X from 1,892,124 iterations; no controlled x4 mod 21 below 41 Toffolis found (negative result stands); control-0 identity on all 32 codes; reverse is x16 on 0 to 20
- Files:
  - `v1.1.0/sources/s4_dontcare_search_run1.json` sha256 `0fd74ae8fbbd88b981df155eab92ee145431cdf17641174cd60947db6d6709c7`
  - `records/dec1_2026-12-01/data/s4_search_extract.json` sha256 `fef1e52a99bb2651820c38357f8fe8bf345adf8048efdf1f4e73cfe94763efe9`
- In the public v1.1.0 package (Dec 4): YES, byte-identical to public file sources/s4_dontcare_search_run1.json

### 17. S4: one-clean-ancilla variant of the search (2 workers x 10,800 s)

- Date: Tue Dec 1, 10:48:33 AM start per CHECKPOINT_1149ET (table says 10:15 AM); finished by 1:30 PM
- Where it ran: local computer (simulator, classical search)
- Label: MODELED
- Result as recorded: best 41 Toffoli + 19 CNOT + 8 X from 906,198 iterations; the ancilla was never used ('ancilla_used: false'); no improvement
- Files:
  - `records/dec1_2026-12-01/data/s4_dontcare_search_anc_run1.json` sha256 `f7d253f6b19ffe1cc6d955acd48328386a20e01c490935b46c9815e6de85f61b`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 18. S5: wrapper check at s = 1/6, then transport-scale sweep for A2 (s = 1/12, 1/8, 1/6, 1/4, 1/3, 1/2, 11 runs)

- Date: Tue Dec 1, 10:31 AM to 10:56 AM
- Where it ran: local computer (noise model, simulator)
- Label: MODELED
- Result as recorded: wrapper check: A2 lobe mass 0.1273 vs Nov 30 central 0.126 (difference 0.0013, within the 0.004 seed spread); A2 5σ fired shots (two runs): s = 1/12 8,401; 1/8 16,073; 1/6 31,565; 1/4 97,129; 1/3 285,926; 1/2 4,834,909
- Files:
  - `records/dec1_2026-12-01/data/s5_sweep_shots.json` sha256 `09ca791b3f152619f6794bc79c8e7eb1a781aa85564d46fbc1fc72009d6c902a`
  - `records/dec1_2026-12-01/data/s5_sweep_runs.log` sha256 `33189163d01430a3a393afaa03e7a516b081a26940dc43e0f88dcdd48844ad4f`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 19. S5: transport-scale sweep for Gidney's circuit (s = 1/12, 1/8, 1/4, base 2 and base 4)

- Date: Tue Dec 1, 11:04 AM to 12:01:49 PM (ALLDONE)
- Where it ran: local computer (noise model, simulator)
- Label: MODELED
- Result as recorded: Gidney fired shots: 20,234 at s = 0.0833; 38,742 at 0.125; 73,733 at 1/6 (Nov 30 fill); 359,721 at 0.25; log-linear crossings: proposed GO line 35,000 at s about 0.118, NO-GO 100,000 at s about 0.183 (A2: about 0.174 and 0.252); Gidney less tolerant of transport than A2
- Files:
  - `records/dec1_2026-12-01/docs/S5_SWEEP_RESULTS_2026-12-01.md` sha256 `cf0c2c256a62758c2918fe99572f720b9d2dfd64df8d3a75100d0a65321910fb`
  - `records/dec1_2026-12-01/data/s5sweep_b4_cx6_g_s0.2500.json` sha256 `e999c2133e2fe80f66af4b25d71837acaf0cc5caa35286161a840dc0a00702f3`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 20. S5: dated re-run of the shots-versus-s curve (new output files; earlier files left unchanged)

- Date: Tue Dec 1, 12:38 PM
- Where it ran: local computer (model)
- Label: MODELED
- Result as recorded: numbers match the 12:02 PM write; exact interpolants A2 GO s = 0.174356, NO-GO s = 0.252247; Gidney GO s = 0.118479, NO-GO s = 0.182716
- Files:
  - `records/dec1_2026-12-01/data/s5_sweep_shots_rerun_2026-12-01.json` sha256 `3eb8f83411d259948a38cbd66fc7ddffa107fcb7eab8c3386ebb27b70285201d`
  - `records/dec1_2026-12-01/docs/S5_RESULTS_NOTE_2026-12-01.md` sha256 `5d73c78614635cbe992e8d254a91c1f2dd57063f5c8dfb8a358217189c82d7f7`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 21. S7: second news scan for an honest Shor-21 result

- Date: Tue Dec 1, 10:17 AM
- Where it ran: public web reading
- Label: none (no result of its own)
- Result as recorded: no honest Shor-21; Section 2 trigger not met (Quantinuum Q3 release: no cloud logical-qubit service with the needed depth); a free OCI Helios beta route noted, application needs Sterling's GO (not applied)
- Files:
  - `records/dec1_2026-12-01/docs/S7_NEWS_SCAN_2026-12-01.md` sha256 `7d98ba38ca37c95f01498c67092bcb020253dcae9c214f6ca6164eabcf95d05d`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 22. Independent re-verification of A1 against Gidney's x4 block (own QASM parser, bit-level check on all 64 inputs, 15-qubit Qiskit state vector)

- Date: Wed Dec 2, 11:28 AM
- Where it ran: local computer (simulator)
- Label: MODELED
- Result as recorded: A1 and Gidney's block give identical outputs on all 64 six-bit inputs; both full circuits reproduce ideal Shor, TVD 2.5e-14, lobe mass 0.318838; Gidney compiled like A2: 1,928 native 2Q gates vs A2 1,910 (0.9% more); 15 qubits, 173 CNOT, 369 Toffoli, 2,387 vs 2,405
- Files:
  - `records/dec2_item4/item4_2026-12-02/data/a_verify_independent.json` sha256 `0f77e84ce9a12751109c015556378e30908b23a8e6e77853fb6f0b95449428cf`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 23. Gate-merge searches inside the x4 block: fan-out merges and multi-control resynthesis (two seeds, 90 s per target, about 295,000 trials)

- Date: Wed Dec 2, 11:29 to 11:38 AM
- Where it ran: local computer (simulator, classical search)
- Label: MODELED
- Result as recorded: negative: 0 fan-out merges (41 Toffolis use 11 control pairs); multi-control resynthesis gives 38 to 39 gates but with 3 to 5 controls, 1,128 to 1,134 CNOTs vs 265; merges across a x4/x16 join are far worse than two separate blocks (115, 118, 102, 111 gates vs about 76)
- Files:
  - `records/dec2_item4/item4_2026-12-02/data/b_merges_seed11.json` sha256 `e21d57efd2e3083112613a350dae2fbe2f9f0395e79715f54d0ce210addec379`
  - `records/dec2_item4/item4_2026-12-02/data/b_merges_seed12.json` sha256 `a62df9e627fd4b8a7f12666aa7dbc40f36f8e5f193f70280d758edf45e74b5ce`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 24. Qiskit decomposition cost of multi-control NOT gates (2 to 5 controls)

- Date: Wed Dec 2, 11:30 AM
- Where it ran: local Qiskit (no job)
- Label: MODELED
- Result as recorded: 6, 14, 36 and 84 CNOTs for 2, 3, 4 and 5 controls
- Files:
  - `records/dec2_item4/item4_2026-12-02/data/c_mcx_costs.json` sha256 `dc3e59df529a835d6a358d56a0533c9480a77638ae44bbc1340636f23979f95f`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 25. Helios central-model runs of Gidney's block in the same compile as A2, and the shot and signal model

- Date: Wed Dec 2, 11:31 to 11:33 AM
- Where it ran: local computer (noise model, simulator)
- Label: MODELED
- Result as recorded: A2 (1,910 native 2Q) fired 32,076 at s = 1/6 and 20,110 at s = 1/7; Gidney same compile (1,928) 29,330 and 19,129; the difference sits inside the model's seed noise; the review's conclusion: 'Gidney's circuit is not worse'
- Files:
  - `records/dec2_item4/item4_2026-12-02/data/d_shots_and_signal.json` sha256 `da99179124893764f65c59b684e519ee802e60422a18369a20cbf31790291d09`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 26. Flower-gate model: native multi-qubit gate on neutral atoms (Evered CCZ 97.9%), and a check of AQT's native gate set

- Date: Wed Dec 2, 11:33 AM
- Where it ran: local computer (model) and vendor-spec reading
- Label: MODELED
- Result as recorded: negative: a native CCZ flower raises gate-only success about 26x but still leaves the Shor-21 signal undetectable (about 2e8 kept shots per arm); AQT IBEX Q1 offers only RZ, R, RXX, has 12 qubits, and Shor-21 needs 15
- Files:
  - `records/dec2_item4/item4_2026-12-02/data/d_shots_and_signal.json` sha256 `da99179124893764f65c59b684e519ee802e60422a18369a20cbf31790291d09`
  - `records/dec2_item4/SHOR21_THURSDAY_STATUS_ITEM4_v2_2026-12-02.md` public copy sha256 `2fc868f7088e6bda1cb6e7b653233748a7acab93bb6ff68429865fbb12356420` (original sha256 `be1f023af9d35c59d5b856225c7dd1cf78fff723cac61e568cfd5f05a641ca66`)
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 27. Quote check for s = 1/7 (Helios arXiv:2511.05465 v1 PDF and Helios user guide fetched, quotes located)

- Date: Wed Dec 2, about 11:58 AM
- Where it ran: public web reading
- Label: none (no result of its own)
- Result as recorded: both quotes exist; neither says one sequential 2Q step costs 1/7 of a depth-1 transport; that mapping is ours, 's = 1/7 is a better-matched assumption than 1/6, not a published figure'
- Files:
  - `records/dec2_item4/SHOR21_THURSDAY_STATUS_ITEM4_v2_2026-12-02.md` public copy sha256 `2fc868f7088e6bda1cb6e7b653233748a7acab93bb6ff68429865fbb12356420` (original sha256 `be1f023af9d35c59d5b856225c7dd1cf78fff723cac61e568cfd5f05a641ca66`)
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 28. Full-unitary checks of A1 and its compiles (Qiskit Operator, exact 64x64)

- Date: Wed Dec 2, about 12:00 PM
- Where it ran: local computer (simulator)
- Label: MODELED
- Result as recorded: all pass: A1 vs Gidney block max abs difference 0.0 (identical); A1 on the 42 states amplitude loss 0.0, phase deviation 0.0; A2 compile equivalent to A1 up to a global phase (max diff 3.1e-14); reverse(A1) implements x16; ancilla line of the one-ancilla result never used
- Files:
  - `records/dec2_item4/item4_followup_2026-12-02/data/e_full_unitary_check.json` sha256 `ac3849461dd30ba2a8205a4b89548d4d219696ee10cb4d0f6785f7df064b2016`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 29. Error-source breakdown of the Helios shot need (one source switched off at a time, 1,050 trajectories per point)

- Date: Wed Dec 2, 12:00 to 12:35 PM
- Where it ran: local computer (noise model, simulator)
- Label: MODELED
- Result as recorded: leakage is the largest single source (83% to 87% of the fired need); two-qubit depolarizing 63% to 69%; transport dephasing 32% to 49%; single-qubit, readout and drift each at most about 7% and inside Monte Carlo noise; at s = 1/7 need is about 19,000 to 20,000 fired shots vs 29,000 to 32,000 at s = 1/6
- Files:
  - `records/dec2_item4/item4_followup_2026-12-02/data/f_error_breakdown.json` sha256 `640c2f3816048bbdbc6eb9fe016064ea738e1300fbd1f03d324e37e1555cb538`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 30. Seed replicate of the full model (Monte Carlo noise check)

- Date: Wed Dec 2, 12:35 to 12:45 PM
- Where it ran: local computer (noise model, simulator)
- Label: MODELED
- Result as recorded: full-model replicate A2 31,241 / 22,739 and Gidney 31,012 / 19,278 (s = 1/6 / 1/7) vs 32,076 / 20,110 and 29,330 / 19,129; spread up to about 13%, so any share below about 15% is inside the noise
- Files:
  - `records/dec2_item4/item4_followup_2026-12-02/data/f2_seed_replicate.json` sha256 `066654d926d28f39adc1fd6e33c5e4421060402ae625e53a04c9ef00ea819592`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 31. Machine-by-machine compile and model of the 6-qubit A1 block on 14 machines (Qiskit transpile level 3, seeds 1-8, every compile checked on all 42 inputs; ESP and Aer density-matrix success, 42 x 1,000 shots)

- Date: Wed Dec 2 (prepared; labelled Thursday Dec 3 section)
- Where it ran: local computer (compile, density-matrix simulator, read-only calibrations)
- Label: MODELED
- Result as recorded: DM success (no-idle in brackets) vs random floor 0.0156: IonQ Forte 0.282 (0.356); IBM Nighthawk r1 0.282 (0.379); Nighthawk r2 0.227 (0.352); ibm_kingston 0.209 (0.432); ibm_fez 0.203 (0.327); ibm_marrakesh 0.104 (0.329); IQM Emerald 0.059 (0.272); Garnet 0.041 (0.154); AQT IBEX Q1 0.040 (0.063); Tuna-17 0.025 (0.046); Tuna-9 0.019 (0.024); Star 24 0.018 (0.020); Rigetti Cepheus 0.017 (0.018); 0 wrong outputs in every noiseless compile check; Fire Opal rows not modeled; full 15-qubit circuit does not fit Callisto (13), Tuna-9 (9) or IBEX Q1 (12); nothing submitted
- Files:
  - `records/machines_2026-12-02/SECTION_machines.md` public copy sha256 `8dc0da5f965b9a1b8da4f162ea66188a9073da83652d73796a345e84069d89e9` (original sha256 `946afb8ec641470b5e713869fa0225a2e7398ba6cea2e4ff5b096838e554459f`). Quantum Inspire support address replaced with "[support address omitted]".
  - `records/machines_2026-12-02/data/machines_all_numbers_2026-12-02.json` public copy sha256 `5a39863d7176646bd2790ca68880233fbe68dac197c1b54f27d3d86090e8dfac` (original sha256 `fe0db426e637cee3218fef7c589c7384cd6ebee7222f7df24dd6239f78a10165`)
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 32. IQM Star 24: holding a qubit in the resonator (plain MOVE routing and four 'hold' variants)

- Date: Wed Dec 2 (prepared)
- Where it ran: local computer (compile, density-matrix simulator)
- Label: MODELED
- Result as recorded: negative: no hold variant lowers the two-qubit count or depth; plain 739 two-qubit operations (265 CZ + 474 MOVE), best hold variant 741; DM success 0.018 and 0.018 (both just above the 0.0156 floor)
- Files:
  - `records/machines_2026-12-02/data/m_results_iqm_star24.json` sha256 `6ab9915d3471b34c94f5b91b9047e4b087d4d8017ad6ce8835f50e27a7985f7f`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 33. Read-only vendor reads for the machine study (IBM backend list, IBM usage, IQM backends, IQM gate durations; no jobs)

- Date: Wed Dec 2, 7:12 PM (IBM backends) and 7:21 PM (IBM usage) ET; IQM reads dates in their files
- Where it ran: IBM and IQM account APIs, read-only
- Label: none (no result of its own)
- Result as recorded: IBM account lists only ibm_fez, ibm_kingston and ibm_marrakesh (no Nighthawk); IBM seconds left 9,688 of 10,800 (1,112 used); IQM token reaches Emerald, Garnet and Star 24 (alias 'sirius')
- Files:
  - `records/machines_2026-12-02/data/ibm_backends_readonly_2026-12-02.json` public copy sha256 `e4a2eda5f229b1f968952c3c0997656e1fc61b8d8caa7eca6ab541806acfd2e9` (original sha256 `839795ed8242896101cdc2d14f3622777b3d98b3098a2e872157e9ded06ef8e7`)
  - `records/machines_2026-12-02/data/ibm_usage_readonly_2026-12-02.json` public copy sha256 `b0bf2f2f69081480ec71b7b2a64d52aba01a1134dc1f4b4321f9856a9fc9e176` (original sha256 `489e826fd70970399ec75a8365c26d0479dedc534ffaa8651b707596c89e618e`)
  - `records/machines_2026-12-02/data/iqm_backends_readonly_2026-12-02.json` sha256 `3341a43a0eec04531c8b034dd1509fe96c54c0b782b0e040df3e5b345848472f`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 34. T40: review of whether any exhaustive or SAT search for a 40-Toffoli x4 block existed (answers to review questions)

- Date: Thu Dec 3, 1:44 PM
- Where it ran: reading of local code and records (no search run)
- Label: none (no result of its own)
- Result as recorded: no written exhaustive or SAT search existed; all earlier searches were time-bounded stochastic local searches that finished at 41 Toffoli + 19 CNOT + 8 X, an upper bound and not a proven minimum
- Files:
  - `records/dec1_2026-12-01/docs/T40_PROOF_ATTEMPT_QA_2026-12-03.md` sha256 `0f15895a5d760cbe82c62f6809eb3c1728fea9d78a5adb3d90b26a2751d45ed4`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 35. Item 3: relative-phase (Margolus) Toffoli analysis of Gidney's x4 block and of the A1 block, exact on the 42 specified points (numpy state vector)

- Date: Thu Dec 3 (time not recorded; reported in the 2:08 PM stage 1 status)
- Where it ran: local computer (simulator)
- Label: MODELED
- Result as recorded: Gidney block: 3 undo pairs (6 Toffolis), 0 of the other 35 usable, block 249 two-qubit gates, full circuit 2,243 (162 fewer than 2,405); A1 block: 4 undo pairs (8 Toffolis), 0 of 33 others, block 241, full circuit 2,171 (234 fewer than 2,405, 216 fewer than 2,387); the full counts are a modeled 9-block lift at that stage, re-simulated later (Dec 3 RTOF full-circuit item)
- Files:
  - `records/sat_stage1_2026-12-03/item3/rtof_analysis.json` sha256 `cc5679e45efff3bcb5a7b5d7161ffa685bce2c7d7e182ecbb75743762e6358bd`
  - `records/sat_stage1_2026-12-03/item3/ITEM3_RTOF_REPORT.md` sha256 `ee513f48f4d53ff2b38eafb245b04821b163f7465de1d23e98b623682f815c08`
- In the public v1.1.0 package (Dec 4): RESULT STATED in the package README ('Where the saving comes from': 2,405 to 2,243 and 2,171; 249 with 3 pairs, 241 with 4 pairs); the lab analysis files are not in the package

### 36. SAT stage 1 validation of the encoder: V1 identity on 64 states (k = 0), V2 single Toffoli on 64 states (k = 0 and k = 1), V3 controlled x4 mod 21 42-point spec at k = 0

- Date: Thu Dec 3 (time not recorded; listed as item 1 of the stage 1 status, before the k loop began)
- Where it ran: local CaDiCaL 3.1.0 SAT solver, seed 20261203
- Label: MODELED
- Result as recorded: all_passed true: V1 SAT and decoded circuit simulates correctly; V2 k = 0 UNSAT with verified certificate, k = 1 SAT and decodes; V3 k = 0 UNSAT with verified certificate
- Files:
  - `records/sat_stage1_2026-12-03/data/validation.json` sha256 `34a11d3e53bcb32175ebc952e26dee9946dfc064165f7a6734f9b7b85cf3727f`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 37. SAT stage 1, k = 0: is there a circuit with 0 Toffolis (free CNOT+X layers) for the 42-point controlled x4 mod 21?

- Date: Thu Dec 3, 2:05:58 PM
- Where it ran: local CaDiCaL SAT solver + drat-trim proof check
- Label: MODELED
- Result as recorded: UNSAT, certificate verified (drat-trim 's VERIFIED'), 0.008 s; expected because the 42-point map is not affine over GF(2)
- Files:
  - `records/sat_stage1_2026-12-03/results/k000.json` sha256 `f2e19245f7735a6429a87ed534add45d18c30a6098e712cb7f3529abc2bf6e68`
  - `records/sat_stage1_2026-12-03/proofs/k000.drat` sha256 `334e01ec4fbebddf882c59275f4f7b9a7adbbe0fcf6b6cb69a576c4ebf9889e9`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 38. SAT stage 1, k = 1: exactly 1 Toffoli

- Date: Thu Dec 3, 2:05:58 to 2:06:15 PM
- Where it ran: local CaDiCaL SAT solver + drat-trim proof check
- Label: MODELED
- Result as recorded: UNSAT, certificate verified, 16.509 s solver (drat-trim 15.286 s); so at most 1 Toffoli is ruled out in this model, lower bound at least 2 Toffolis; model: positive controls only, no helpers, no relative-phase Toffolis, free affine layers
- Files:
  - `records/sat_stage1_2026-12-03/results/k001.json` sha256 `10e959ed67072513036e9ae2d3f815e11e0f6185c227cdc7acfef4951b025b1b`
  - records/sat_stage1_2026-12-03/proofs/k001.drat.xz (shipped xz-compressed; uncompressed k001.drat sha256 `7847567e9a38496d4715be3aebc18f6711f01146b294cd1c23d55f93b464a4ef`, 120,128,336 bytes; compressed sha256 `7863478f1e1e32c2279684af4c98ac0dad211939cf2f56c14b447182cf5fe6ab`, 15,059,976 bytes)
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 39. SAT stage 1, k = 2, first attempt with ASCII proof output

- Date: Thu Dec 3, 2:06:30 to 2:08:16 PM
- Where it ran: local CaDiCaL SAT solver
- Label: MODELED
- Result as recorded: ABORTED by us after about 93 s (proof had grown to about 685 MB at about 7.4 MB/s, risk of filling the disk); incomplete proof deleted; seconds not charged to the 7,200 s budget; restarted with binary DRAT
- Files:
  - `records/sat_stage1_2026-12-03/logs/driver.restart.txt` sha256 `b07b8d431c6f41d7756fe48a16f928f04456edb5255c2bc6005a8ff443b8b1a1`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 40. SAT stage 1, k = 2 (binary DRAT), time cap 7,183 s

- Date: Thu Dec 3, 2:08:16 PM start; cap reached about 4:08 PM (7,183 s later)
- Where it ran: local CaDiCaL SAT solver
- Label: MODELED
- Result as recorded: UNKNOWN: solver reached the 7,183 s time limit with no verdict ('c UNKNOWN'; no results/k002.json; summary.json holds only k = 0 and k = 1); not a lower bound; the 13,636,506,526-byte k002.drat was deleted Dec 4, 2026; the 40-Toffoli instance was never started (driver refuses k of 40 or more)
- Files:
  - `records/sat_stage1_2026-12-03/logs/k002.cadical.log` public copy sha256 `32fa2edd0d9e5dfd8ad26cc8740919ec3ac15b1125c8b47efe5f3f8f11d40952` (original sha256 `37f865b98af288d1776f82dad06f992afe2876085734c8c802c8143f5656093b`)
  - `records/sat_stage1_2026-12-03/results/summary.json` sha256 `192c00170b20f762fdb09c0455f2707669bbde612268a1b2e77c7da8326ce113`
  - `records/sat_stage1_2026-12-03/STAGE1_STATUS.md` sha256 `d3d4b5bc715fb7fe03f607e7c15b879a7f916eb13cf69324c347b1a38bd258cb`
- Correction: the k = 2 proof file k002.drat is not shipped. It was deleted on Dec 4, 2026 at 9:37:38 AM ET because the run ended UNKNOWN and the file proves nothing. Before deletion it was 13,636,506,526 bytes with sha256 `006e1408355365965d0f6d98e220275ad9334eb49bb8d8524fc2a53ae0d7ffd4`, as recorded in the lab's backup log.
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 41. Full Shor-21 circuit with relative-phase Toffolis in every x4 and x16 block: two independent simulators (numpy state vector, Qiskit Operator/Statevector) on each block (42 points, control off and on) and on the full circuit vs Gidney's original

- Date: Thu Dec 3 (README dated 2026-12-03; status 4:10 PM)
- Where it ran: local computer (simulator)
- Label: MODELED
- Result as recorded: both checks passed: all blocks exact (loss and relative phase below 1e-9; largest 1.7e-14); full circuit vs Gidney max abs per outcome 1.93e-14 (numpy) and 4.30e-14 (Qiskit), TVD 5.80e-14 and 1.30e-13; two-qubit count parsed from the decomposed file 2,171 cx (confirms 2,171)
- Files:
  - `records/rtof_full_2026-12-03/data/compare.json` sha256 `7fb7e786b56ad3b64d2d90779051a6798995007dfeb787cdf37efb8c0a2c5819`
  - `records/rtof_full_2026-12-03/README.md` sha256 `ba1e80ffdd239ca487c980e80ba7e1bd1bb47c907be9db5218a461ffaa037fb6`
- In the public v1.1.0 package (Dec 4): RESULT STATED in the package README, tables (a) and (b) and the 2,171 count; the lab result files are not in the package. The circuit files themselves are in the package (header lines differ, gate lines identical per data/gate_line_identity_v1.1.json)

### 42. Check of the 'Dec 1 A1 block' file: found mislabeled (build bug applied the relative-phase substitution in nct mode); the true block rebuilt and checked on 42 points

- Date: Thu Dec 3, status 4:10 PM
- Where it ran: local computer (simulator)
- Label: MODELED
- Result as recorded: ERROR FOUND AND CORRECTED: a1_dec1_block.qasm held the same gates as the RTOF x4 block; the true block (41 ccx + 19 cx + 8 x) matches the A1 JSON gate for gate and is exact on 42 points on numpy and Qiskit (loss 0.0, phase deviation 0.0); the RTOF blocks and the full circuits were not affected
- Files:
  - `records/rtof_full_2026-12-03/fix_2026-12-03/true_dec1_check.json` sha256 `0a5e2bfb339998dddda912c93b1f142b7228d1b15faa49d30c11d04988bb9ebd`
  - `records/rtof_full_2026-12-03/STATUS_2026-12-03_1610ET.md` public copy sha256 `c89a83b0f8cf6a66674f4dd60511500cb6c15b48e65ac950c2c772eb06846e73` (original sha256 `38d445d0655212f64a57fd7b9f368055b40d2cbf0d61c7a6b75ae2988038ffc6`)
- In the public v1.1.0 package (Dec 4): PARTLY: the corrected block is in the package (a1_dec1_block_true_ccx.qasm, gate lines identical); the mislabel record is internal and is not in the package

### 43. Re-run of both simulators on the attributed (credited) copies of the circuit files, and proof that every gate line is byte-identical to its source

- Date: Thu Dec 3 (time not recorded)
- Where it ran: local computer (simulator)
- Label: MODELED
- Result as recorded: both_checks_passed true; all blocks exact on numpy and Qiskit; gate lines identical to the sources; wall 5.587 s
- Files:
  - `records/rtof_full_2026-12-03/attributed_2026-12-03/data/verify_attributed.json` public copy sha256 `b3fc07e1468634e912ff8e6e7a3b655aa3fc056c64189a901cb548a2d5d6f81d` (original sha256 `0fbd1b2001d14fb2262326f80f12da6cab841a7ef2298d78fdeb2fb5b0cebbbf`)
  - `records/rtof_full_2026-12-03/attributed_2026-12-03/data/gate_line_identity.json` public copy sha256 `ff7727241c67657a79b905680d657015097ae26230943f5a62dbe40dada7546c` (original sha256 `77af581001816eb1df313ecdaf70583f6a0eac0998cd5358a0f73f9d697702fc`)
- In the public v1.1.0 package (Dec 4): RESULT STATED in the package README tables (the package holds the v1.1 headers of these files); these lab result files are not in the package

### 44. Package v1.1 fresh-unzip run of run_all_checks.py: 42-point checks on each block (numpy, Qiskit), full circuit vs Gidney, two-qubit count, and the third simulator independent_check.py (sha256-checked before it runs)

- Date: Fri Dec 4, before the 6:22 AM zip
- Where it ran: local computer (three simulators)
- Label: MODELED
- Result as recorded: passed: all blocks exact on numpy and Qiskit; two-qubit count 2,171 confirmed; independent_check.py 'RESULT: all checks passed' (a1 block 265, RTOF blocks 241 each, full decomposed 2,171 with TVD 6.2e-14 vs Gidney and 6.4e-14 vs ideal, ccx version 2,171, factor21.qasm 2,405 with TVD 1.8e-15 vs ideal)
- Files:
  - `records/rtof_full_2026-12-03/package_v1.1_2026-12-04/fresh_unzip_run_all_checks.json` sha256 `2f4e937540995fa8830944992b833f69636ca214ac7c5bf92d800a91e0256f51`
  - `records/rtof_full_2026-12-03/package_v1.1_2026-12-04/independent_check_run.log` sha256 `d2a7b0a591fc5356eaee825fcdeee4a24ca6f203fcd9eb653614ce09836692bc`
- In the public v1.1.0 package (Dec 4): RESULT STATED in the package README (tables for the third simulator); the package contains independent_check.py and run_all_checks.py (so anyone can rerun them); these two log files are not in it

### 45. Public check: all 24 files of the Zenodo archive and of the GitHub v1.1.0 tag archive compared with the 24 files in our v1.1 zip; public MANIFEST.sha256 checked; scan for internal folder paths, internal assistant names and secrets

- Date: Fri Dec 4, morning (about 7:00 AM; no exact time recorded)
- Where it ran: public fetches only
- Label: none (no result of its own)
- Result as recorded: byte-identical on all 24 files; public MANIFEST.sha256 checks OK; no internal folder paths, no internal assistant names, no secrets or tokens found; the Zenodo and GitHub zip containers have different hashes from our zip because they are GitHub-generated (contents match)
- Files:
  - `records/dec1_2026-12-01/publications/PUBLICATION_shor21_v1.1.0_2026-12-04.md` public copy sha256 `91ad6a0e31c8bb2c4a0743d8f34f6c4ca2e7ae1bbf43a5a15c67a6ffab796223` (original sha256 `43d5a7940aa93048d519ce5e8349106424469ef3b482c95dcc4a31affb57a035`)
- In the public v1.1.0 package (Dec 4): THIS IS THE PACKAGE (the record of the check on the public package itself)

### 46. Re-check of the SAT k = 0 and k = 1 certificates with drat-trim after the unfinished k002.drat was deleted

- Date: Fri Dec 4, 9:37 to 9:38 AM
- Where it ran: local drat-trim
- Label: MODELED
- Result as recorded: both 's VERIFIED' after the delete; nothing else removed from proofs/
- Files:
  - `records/reviews/2026-12-04/sat_verify_rerun/k000.drat-trim.rerun_2026-12-04.log` sha256 `7c47290a984c7fbbc1cdca30fb6803ad3db7f39ed4d48db27c04bb02be41a7d2`
  - `records/reviews/2026-12-04/sat_verify_rerun/k001.drat-trim.rerun_2026-12-04.log` sha256 `312502963c5f5b0c46c0175cc517f291543c87de46a33acb9497e74e88cfca2d`
- In the public v1.1.0 package (Dec 4): NO

### 47. Read-only fetch of ibm_fez calibration (backend properties, 156 qubits / 352 edges) and durations, as inputs for Stage B and the echo prediction

- Date: Fri Dec 4, 1:38:45 PM (properties) and 1:56 PM (durations)
- Where it ran: IBM Quantum Platform API, read-only, no jobs
- Label: none (no result of its own)
- Result as recorded: calibration last_update 2026-12-04 11:36:17 ET; medians: sx error 3.1045e-4, readout p(1|0) 7.8125e-3 and p(0|1) 1.46484e-2, CZ 2.471e-3 (kingston 1.886e-3, marrakesh 2.401e-3 for context), T1 147.5 µs, T2 100.8 µs
- Files:
  - `records/stage_b_2026-12-04/sources/heron_properties_fetched_2026-12-04.json` sha256 `ac966b968bfa2dcbda1a01524c62e6c41e0cda2dfb1b7806f27eb9cf137eff40`
  - `records/stage_b_2026-12-04/sources/fez_durations_fetched_2026-12-04.json` sha256 `f950089b98388642a9d43ff68bffcef54b61cca7a64209fb5253587265dd0460`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 48. Stage B pre-run checks: noiseless pipeline check at zero noise, gate counts after transpiling, timing probes

- Date: Fri Dec 4, 1:58 PM (pre-registration written before any noisy run)
- Where it ran: local computer (simulator, transpiler)
- Label: MODELED
- Result as recorded: noiseless pipeline reproduces the ideal distributions to TVD about 4e-14; ibm_fez-routed circuit 4,345 CZ (mid-circuit) and 4,636 CZ (deferred), base-4 control 4,655; all-to-all 2,171 and 2,216
- Files:
  - `records/stage_b_2026-12-04/data/noiseless_check.json` sha256 `c46540cb32f7748c39e9f985115b67099bf268d2753ecaea181685128892bb30`
  - `records/stage_b_2026-12-04/STAGE_B_PREREG_2026-12-04.md` sha256 `c02b9cb9b4c48e27dd45d7cab8d5586b7585fb2cf4f0be79f595a4c478ae2baa`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 49. Prediction for the x4-then-x16 echo test on ibm_fez, DD on and off: Aer density matrix, 42 inputs, scenario grid (CZ error 0.75x, 1x, 1.5x median; T2 and T2/2)

- Date: Fri Dec 4, 2:15 PM (sealed before any hardware run)
- Where it ran: local Aer density-matrix simulator (model)
- Label: MODELED
- Result as recorded: central DD on 0.062 (interval 0.038 to 0.082), DD off 0.055 to 0.069 (interval 0.036 to 0.092), DD on minus DD off between -0.010 and +0.010; the intervals are scenario-grid ranges, not confidence intervals; used to judge the Dec 11 ibm_fez run
- Files:
  - `records/stage_b_2026-12-04/X4_ECHO_PREDICTION_2026-12-04.md` sha256 `527a70b60537ade7fd0431c5f03b9d7b0e85942cb93574ed244e4fcbd04d770d`
  - `records/stage_b_2026-12-04/data/echo_model_results.json` sha256 `6ff6c57bc90b1e4a4e9321f89f04c8d5221a18968d3032428277b5c3b541b39c`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 50. Stage B first sweep (v1) with the pre-registered seed scheme

- Date: Fri Dec 4, between 1:58 PM and about 4:04 PM
- Where it ran: local Aer trajectories (simulator)
- Label: MODELED
- Result as recorded: FAILED CHECK, SUPERSEDED: consecutive batch seeds re-used 99 of 100 trajectories (about 119 distinct per point, not 2,000), so the SEs were too small; found because the pre-registered second-simulator check disagreed (v1 lobe 0.0837 ± 0.0007 vs native 0.0993 ± 0.0055, 2.85σ); outputs moved to runs_v1_SUPERSEDED_seed_overlap and not used
- Files:
  - `records/stage_b_2026-12-04/STAGE_B_PREREG_AMENDMENT_1_2026-12-04.md` sha256 `bb7b65d78af67e17f13715cc3545ca43a4b9b08a85cda7e03b9c5f233c7548a3`
  - `records/stage_b_2026-12-04/data/diag_seed_overlap.json` sha256 `4cb09db817f4268074ed85a587d252ba4e899aec772c226e0786bd27bee290fb`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 51. Aer native mid-circuit validation runs at all-to-all p2 = 1e-3, base 2 (seeds 777, 778, 914253; 3,000 shots each)

- Date: Fri Dec 4 (before about 4:04 PM)
- Where it ran: local Qiskit Aer (simulator)
- Label: MODELED
- Result as recorded: seed 777: lobe 0.0993 ± 0.0055; seed 914253: 0.1013 ± 0.0055; seed 778 duplicated seed 777 for the same seed-overlap reason and was left out
- Files:
  - `records/stage_b_2026-12-04/data/validation_aer_native.json` sha256 `38bffb04c5c68b27cf2fe9e0135aecfac521b69fc6bca16cf8d3256f93d0d4ae`
  - `records/stage_b_2026-12-04/data/validation_aer_native_seed778.json` sha256 `04084385e46c44cf0164f160c7ab266c509716efc268174130ab1b9f8273440c`
  - `records/stage_b_2026-12-04/data/validation_aer_native_seed914253.json` sha256 `47c3e3b18443fb2519c08b13c717513463538dd09afe48f0561aa62deb444c5d`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 52. Stage B v2 sweep: 30 runs (all-to-all and ibm_fez-routed, mid-circuit and deferred, p2 = 1e-2, 3e-3, 1e-3, 3e-4, 1e-4; 2,000 trajectories per point), P(r = 6), lobe mass, shots for a 5σ signal

- Date: Fri Dec 4, v2 sweep started about 4:04 PM, analysed about 11:07 PM, report about 11:15 PM
- Where it ran: local Aer trajectories (noise model, simulator)
- Label: MODELED
- Result as recorded: ideal P(r = 6) 0.3307, uniform 0.0781; all-to-all mid-circuit P(r = 6) 0.0737 / 0.0971 / 0.1727 / 0.2444 / 0.2733 at 1e-2 to 1e-4; Heron routed (4,345 CZ) 0.0776 / 0.0740 / 0.0966 / 0.1359 / 0.1588, so at p2 of 3e-3 or higher the lobe is at or below uniform (negative result); shots vs matched base-4 control at 1e-3: 670 per arm all-to-all, 7,796 per arm Heron routed; the ibm_fez median CZ error 2.47e-3 was not simulated
- Files:
  - `records/stage_b_2026-12-04/data/stage_b_results.json` sha256 `976361d8cf721fa1adaec78aabd024e568b679d1f0e2b867e6a586c06ba9b28e`
  - `records/stage_b_2026-12-04/STAGE_B_REPORT_2026-12-04.md` sha256 `929d40447af07a5f405298ab922f971cee61ccc813d9be8eb324a122a82bf9ef`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 53. Stage B second-simulator comparison: v2 pipeline vs Aer's own native mid-circuit run (all-to-all, p2 = 1e-3, base 2)

- Date: Fri Dec 4, about 11:07 PM
- Where it ran: local Qiskit Aer (simulator)
- Label: MODELED
- Result as recorded: agree: lobe 0.09910 ± 0.00218 vs native 0.09933 (z = -0.04), 0.10133 (z = -0.38), pooled 0.10032 (z = -0.27); P(r = 6) 0.1727 vs pooled 0.1723 (z = +0.07); caveat: both sides use qiskit-aer, so this is not an independent code base
- Files:
  - `records/stage_b_2026-12-04/data/second_sim_comparison_v2.json` sha256 `e255472203e4ac57422b9dcfcd6d18d2c51954f5a0806a0806c5b9f167198623`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 54. Re-run of drat-trim on the kept SAT certificates k = 0 and k = 1

- Date: Fri Dec 5
- Where it ran: local drat-trim
- Label: MODELED
- Result as recorded: k = 0 's VERIFIED' (0.187 s, 4,038 variables, 13,068 clauses); k = 1 's VERIFIED' (14.306 s, 10,908 variables, 41,263 clauses)
- Files:
  - `records/reviews/2026-12-05/sat_verify_rerun/k000.drat-trim.rerun_2026-12-05.log` sha256 `645a53300c0eb7d9f7590765f400f50e3e5dd5d5680715768efeb8ca20dc08a8`
  - `records/reviews/2026-12-05/sat_verify_rerun/k001.drat-trim.rerun_2026-12-05.log` sha256 `7763d7a5390190c7252c5635d2b32dd19a59cbe7bcbeca5d20cd5170fedd4d1f`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 55. Daily re-hash of the kept SAT certificates and daily read of the public package (GitHub HEAD, Zenodo record)

- Date: Dec 5 to Dec 14, daily (latest listing: Dec 9)
- Where it ran: local sha256; public GitHub and Zenodo reads
- Label: none (no result of its own)
- Result as recorded: unchanged every day: k000.drat 334e01ec…, k001.drat 7847567e…; GitHub HEAD = v1.1.0 = bd93e8f0 unchanged; Zenodo 24829919 on Dec 14: 19 views, 2 downloads (Dec 13 not readable, 403)
- Files:
  - `records/reviews/evidence-2026-12-09/sat_cert_hashes_2026-12-09.txt` sha256 `8e8d03bcb5bb5ba8df5320102455f8052414984e01e9932d137b32876e3f2827`
  - `records/reviews/evidence-2026-12-14/zenodo_record_24829919.json` sha256 `c5dd8f279f7f7b197001cbcc276c7b8e9aa69d959494747d88e4985d3e15a309`
- In the public v1.1.0 package (Dec 4): NO (not in the public package)

### 56. Read-only dry run for the echo test: compile on the live ibm_fez coupling map (84 circuits = 42 inputs x DD on/off), ISA check, usage read, rule B qubit preview

- Date: Fri Dec 11, 12:58:36 PM
- Where it ran: IBM API read-only + local transpile (no job)
- Label: none (no result of its own)
- Result as recorded: 918 CZ, 1,920 sx, 70 x, 1,152 rz, matches the sealed prediction's 918 CZ; all 84 circuits exactly 918 CZ and native; SABRE layout {1, 2, 3, 4, 5, 16} as sealed; rule B preview {101, 116, 120, 121, 122, 123}
- Files:
  - `records/x4_echo_plan_2026-12-11/echo_dryrun_compile_readonly_2026-12-11_125836ET.json` sha256 `6a08701c39c3bcac9b72668cf1bab428d5a6c6680d7723ca9bb094636ca932ac`
  - `records/x4_echo_plan_2026-12-11/readonly_echo_dryrun.py` public copy sha256 `1487be9338a8ffd505a63611d516bdf9f72a4fd8cc26526c77f53386ddd817cb` (original sha256 `8e8b7c2007ed9147dc5e320d66a8ef3ac79d364d28a41d6508cff80585dc92ba`)
- In the public v1.1.0 package (Dec 4): NOT YET (after the package: the v1.1.0 README says 'Nothing was run on hardware'; no file of this run is in the package)

### 57. Echo-test plan v1 for ibm_fez (plain, DD on and DD off)

- Date: Fri Dec 11, plan v1 sealed 1:01:01 PM
- Where it ran: plan file (no run)
- Label: none (no result of its own)
- Result as recorded: SUPERSEDED before any run: replaced by plan v2 (re-sealed 5:01:04 PM) after later additions (qubit assumptions note, second no-signal check, accepted 2,048 shots and 120 s cap, day-of model rerun withdrawn); v1 kept unchanged; never submitted
- Files:
  - `records/x4_echo_plan_2026-12-11/PLAN_X4_ECHO_IBM_FEZ_2026-12-11.md` sha256 `3c3b1825ce7dd61eb4db7d3553ab4beb077d677a224cc9136ea2ca9ed47c34d5`
  - `records/x4_echo_plan_2026-12-11/PLAN_X4_ECHO_IBM_FEZ_2026-12-11_v2.md` sha256 `178c5daad0a4b079fceccfad5f4cbc54501f115e11b29c38ca8054f5bcddfbf4`
- In the public v1.1.0 package (Dec 4): NOT YET (after the package: the v1.1.0 README says 'Nothing was run on hardware'; no file of this run is in the package)

### 58. x4-then-x16 echo test (Shor-21 RTOF x4 block then its inverse x16, 918 CZ), 42 inputs x DD on/off = 84 circuits x 2,048 shots, raw counts, one SamplerV2 job, IBM DD off, twirling off, no mitigation, no Fire Opal

- Date: Fri Dec 11, job created 5:23:49 PM, finished 5:25:06 PM
- Where it ran: IBM ibm_fez, job dce7ft8m0k8s738m4b9g, qubits 101, 116, 120, 121, 122, 123 (rule B)
- Label: HARDWARE
- Result as recorded: mean return probability DD on 0.026948 (95% 0.025867 to 0.028030; sealed band 0.038 to 0.082): miss below the prediction; DD off 0.038295 (0.037020 to 0.039570; band 0.036 to 0.092): pass; DD on minus DD off -0.011347 (band -0.010 to +0.010): miss below the prediction; signal in both arms (z 20.46 and 32.77); 60 IBM s; one calibration; whole test: not a full pass
- Files:
  - `records/hardware_2026-12-11/x4_echo_run/RESULT_X4_ECHO_2026-12-11.md` sha256 `0bf58466219e94feb64c895650b28cc4cf79bd8743e18e75d5ce4455dfdd376a`
  - `records/hardware_2026-12-11/x4_echo_run/raw_counts_84.json` sha256 `f49cdb4fc6e5a08bb38fcba5ff265a29367c81d1298ce7b4611e3a3e34a971de`
  - `records/hardware_2026-12-11/x4_echo_run/job_record.json` sha256 `e8544bfb92c5eb52574d71383f9bc01e7a50fe8f92ef3459561385ba221e3b87`
- In the public v1.1.0 package (Dec 4): NOT YET (after the package: the v1.1.0 README says 'Nothing was run on hardware'; no file of this run is in the package)

### 59. Read-only reads of ibm_kingston and ibm_marrakesh calibration and usage, dry-run compile (918 CZ on both), and two new sealed predictions from the unchanged Stage B model; sanity check that the model copy reproduces the Dec 4 ibm_fez numbers

- Date: Fri Dec 11, reads 6:19 to 6:25 PM; predictions sealed 6:30:07 PM; plan v3 sealed 6:31:17 PM
- Where it ran: IBM API read-only + local Aer density-matrix model (no job)
- Label: MODELED
- Result as recorded: dry run: 918 CZ on both machines, 84 circuits each, 0 swaps, ISA check passed; model copy reproduces all 9 scenarios x 42 inputs of the Dec 4 fez file exactly (max difference 0); sealed bands: kingston DD on 0.077 to 0.152, DD off 0.069 to 0.166; marrakesh DD on 0.031 to 0.064, DD off 0.029 to 0.072
- Files:
  - `records/x4_echo_plan_v3_2026-12-11/X4_ECHO_PREDICTION_IBM_KINGSTON_2026-12-11.md` sha256 `edc10c212a263e7a95a2bc3bb70474eb1b1554730aaee293bfc0b804905b22ea`
  - `records/x4_echo_plan_v3_2026-12-11/X4_ECHO_PREDICTION_IBM_MARRAKESH_2026-12-11.md` sha256 `f1b4e312517b97e2c9a520bcf9fc8b5bce85d7626824e5342f9b5822c955cbc0`
  - `records/x4_echo_plan_v3_2026-12-11/sanity_repro_fez_dec4_echo_model_results.json` sha256 `636b9fb098867367b963f98633abf9f6890e024956a7e8a486181802f7301475`
- In the public v1.1.0 package (Dec 4): NOT YET (after the package: the v1.1.0 README says 'Nothing was run on hardware'; no file of this run is in the package)

### 60. Same echo test on ibm_kingston, 84 circuits x 2,048 shots, plan v3, all guards passed

- Date: Fri Dec 11, submitted 8:52:50 PM, finished 8:54:31 PM
- Where it ran: IBM ibm_kingston, job dceahtfamn1s73ar8si0, qubits 79, 91, 92, 93, 94, 95 (rule B)
- Label: HARDWARE
- Result as recorded: DD on 0.067371 (95% 0.065697 to 0.069045; sealed band 0.077 to 0.152): miss below the prediction; DD off 0.096098 (band 0.069 to 0.166): pass; DD on minus DD off -0.028727 (band -0.014 to +0.02): miss below the prediction; signal in both arms (z 59.50 and 78.68); 62 IBM s; one calibration; whole test: not a full pass
- Files:
  - `records/hardware_2026-12-11/x4_echo_run_kingston/RESULT_X4_ECHO_IBM_KINGSTON_2026-12-11.md` sha256 `83d1c88b146ce277ab3985ded191bbbc8442dc1762bc35a94132e7095479ca1b`
  - `records/hardware_2026-12-11/x4_echo_run_kingston/raw_counts_84.json` sha256 `5ec1d18cbc3ebe349d30b426ced41a32d2693b34cca45e258753f715aafb5e91`
  - `records/hardware_2026-12-11/x4_echo_run_kingston/job_record.json` sha256 `f14d632661e77eab400f30d0533ca8639b995544d9acb969792c7cdaaf5a41be`
- In the public v1.1.0 package (Dec 4): NOT YET (after the package: the v1.1.0 README says 'Nothing was run on hardware'; no file of this run is in the package)

### 61. Same echo test on ibm_marrakesh, 84 circuits x 2,048 shots, plan v3, all guards passed

- Date: Fri Dec 11, submitted 8:56:11 PM, finished 8:57:36 PM
- Where it ran: IBM ibm_marrakesh, job dceajft97ukc738s9740, qubits 137, 145, 146, 147, 148, 149 (rule B; plan-time preview was 91, 98, 109, 110, 111, 112)
- Label: HARDWARE
- Result as recorded: DD on 0.062105 (95% 0.060494 to 0.063716; sealed band 0.031 to 0.064): pass; DD off 0.060210 (band 0.029 to 0.072): pass; DD on minus DD off +0.001895 (band -0.007 to +0.010): pass; signal in both arms (z 55.48 and 53.31); 64 IBM s; one calibration; whole test: pass
- Files:
  - `records/hardware_2026-12-11/x4_echo_run_marrakesh/RESULT_X4_ECHO_IBM_MARRAKESH_2026-12-11.md` sha256 `7d7d9820af5eafa429330350e09a8afcc7eafd9c556f910c366f68e6aa225231`
  - `records/hardware_2026-12-11/x4_echo_run_marrakesh/raw_counts_84.json` sha256 `f0493a2fc87202437593a49fbe1aa8aeff74aa565ac4ba1a4deea8f0e9cd30a9`
  - `records/hardware_2026-12-11/x4_echo_run_marrakesh/job_record.json` sha256 `97ddb9875d7540f073eba4f2886c9481b3fd33eefac43b16f4bc9a52a593e787`
- In the public v1.1.0 package (Dec 4): NOT YET (after the package: the v1.1.0 README says 'Nothing was run on hardware'; no file of this run is in the package)

### 62. Read-only comparison of ibm_kingston, ibm_marrakesh and ibm_fez (per-qubit T1, T2, readout beside chip medians; CZ error dates)

- Date: Fri Dec 11 (v2 written)
- Where it ran: IBM API data already saved (no job)
- Label: none (no result of its own)
- Result as recorded: comparison only; no result statistic (v1 files left unchanged)
- Files:
  - `records/reviews/ibm_backends_kingston_marrakesh_fez_2026-12-11_v2.md` sha256 `1e6218890c6288a8b135d4f9b9d56e05c3d4c2637ee14588bb0d60e72d8b3aaf`
- In the public v1.1.0 package (Dec 4): NOT YET (after the package: the v1.1.0 README says 'Nothing was run on hardware'; no file of this run is in the package)

### 63. Echo-test rows and notes entered in the official results table (v25), with the sealed predictions and bands from a scenario grid, not confidence intervals

- Date: Mon Dec 14 (results table v25 approved Dec 15)
- Where it ran: results table (record of the three runs above)
- Label: none (no result of its own)
- Result as recorded: rows for the three echo runs match the run records; notes say signal in both arms and judged against sealed MODELED predictions
- Files:
  - Not shipped: results_table_2026-12-14_v25.md (sha256 `f977b5a378fd4902dfd9c1fd30e52ed355e2229a1f85cc511ff1a6acfae339db`), the lab's internal results table. The three run records it summarizes are shipped (items 58, 60 and 61).
- In the public v1.1.0 package (Dec 4): NOT YET (after the package: the v1.1.0 README says 'Nothing was run on hardware'; no file of this run is in the package)

### 64. Re-fetch of the public GitHub v1.1.0 tag archive and sha256 of its 24 files, compared with the package manifest and with the local package folder

- Date: Tue Dec 15 (this inventory)
- Where it ran: public fetch (github.com tag archive); Zenodo zip itself returned 403 to this box
- Label: none (no result of its own)
- Result as recorded: 24 of 24 files match the package MANIFEST.sha256 hashes; the live Zenodo record API (200) lists one file, EternityAion/shor21-circuit-v1.1.0.zip, 54,923 bytes, md5 4f632418229eb3fe378d9708655b8423, the same md5 as the Dec 4 record
- Files:
  - `v1.1.0/MANIFEST.sha256` sha256 `e2bf22785ad86dd2cf58c4215a02f2adaae3d04133730d432ce695e95b29497c`
- In the public v1.1.0 package (Dec 4): YES, byte-identical to public file MANIFEST.sha256; THIS IS THE PACKAGE

## Echo tests: recomputed versus recorded

verify_echo_numbers.py recomputes each number below from `raw_counts_84.json` in each run folder. Every recomputed value equals the recorded value in that run's `score.json` and RESULT file (81 numbers compared, largest relative difference 2.2e-16; all labels identical). Bands are the sealed MODELED predictions, written before each run.

| Machine, IBM job | Quantity | Recomputed | Recorded | Sealed band | Label |
|---|---|---|---|---|---|
| ibm_fez, dce7ft8m0k8s738m4b9g | Mean return, DD on | 0.026948 (SE 0.000552) | 0.026948 | 0.038 to 0.082 | miss below the prediction |
| ibm_fez, dce7ft8m0k8s738m4b9g | Mean return, DD off | 0.038295 (SE 0.000651) | 0.038295 | 0.036 to 0.092 | pass |
| ibm_fez, dce7ft8m0k8s738m4b9g | DD on minus DD off | -0.011347 (SE 0.000853) | -0.011347 | -0.010 to +0.010 | miss below the prediction |
| ibm_fez, dce7ft8m0k8s738m4b9g | Signal z (on / off) | 20.46 / 32.77 | 20.46 / 32.77 |  |  |
| ibm_fez, dce7ft8m0k8s738m4b9g | Whole test |  |  |  | not a full pass |
| ibm_kingston, dceahtfamn1s73ar8si0 | Mean return, DD on | 0.067371 | 0.067371 | 0.077 to 0.152 | miss below the prediction |
| ibm_kingston, dceahtfamn1s73ar8si0 | Mean return, DD off | 0.096098 | 0.096098 | 0.069 to 0.166 | pass |
| ibm_kingston, dceahtfamn1s73ar8si0 | DD on minus DD off | -0.028727 (SE 0.001314) | -0.028727 | -0.014 to +0.020 | miss below the prediction |
| ibm_kingston, dceahtfamn1s73ar8si0 | Signal z (on / off) | 59.50 / 78.68 | 59.50 / 78.68 |  |  |
| ibm_kingston, dceahtfamn1s73ar8si0 | Whole test |  |  |  | not a full pass |
| ibm_marrakesh, dceajft97ukc738s9740 | Mean return, DD on | 0.062105 | 0.062105 | 0.031 to 0.064 | pass |
| ibm_marrakesh, dceajft97ukc738s9740 | Mean return, DD off | 0.060210 | 0.060210 | 0.029 to 0.072 | pass |
| ibm_marrakesh, dceajft97ukc738s9740 | DD on minus DD off | +0.001895 (SE 0.001152) | +0.001895 | -0.007 to +0.010 | pass |
| ibm_marrakesh, dceajft97ukc738s9740 | Signal z (on / off) | 55.48 / 53.31 | 55.48 / 53.31 |  |  |
| ibm_marrakesh, dceajft97ukc738s9740 | Whole test |  |  |  | pass |

Bootstrap standard errors (400 resamples of the 42 inputs, seed 42), DD on / DD off / difference: ibm_fez 0.000558 / 0.000640 / 0.000831; ibm_kingston 0.000834 / 0.000934 / 0.001241; ibm_marrakesh 0.000823 / 0.000776 / 0.001140. They agree with the analytic standard errors.

## Compressed file

- `records/sat_stage1_2026-12-03/proofs/k001.drat.xz`: the SAT k = 1 certificate, compressed with xz (preset 9, extreme), 15,059,976 bytes, sha256 `7863478f1e1e32c2279684af4c98ac0dad211939cf2f56c14b447182cf5fe6ab`. Uncompressed k001.drat: 120,128,336 bytes, sha256 `7847567e9a38496d4715be3aebc18f6711f01146b294cd1c23d55f93b464a4ef`. Decompress with `xz -dk k001.drat.xz` and check the uncompressed hash before running drat-trim.

## Public copies

Public copies: internal labels changed and account details removed.

In the files below, internal assistant names were replaced with "Eternity Lab" (the name only), and account and project identifiers, a machine host name and a secret name were replaced with "[removed]". Nothing else was changed. Where a shipped seal lists the original file, the seal ships unchanged, so the public copy's hash differs from the sealed hash; the original hash is given here so readers can see which sealed entry it is.

| File | Original sha256 | Public copy sha256 | Sealed in (seal ships unchanged; public copy differs) |
|---|---|---|---|
| `records/dec1_2026-12-01/publications/PUBLICATION_shor21_v1.1.0_2026-12-04.json` | `b89a9df46a3f8069a3bd5fb62b9ecc83273132b6719b3c300384fb13f8955e84` | `d9ee36594460bb516bf3441e3e3337cb7526e8d33ad63c1505f38a99bb4bcc10` | not in a seal |
| `records/dec1_2026-12-01/publications/PUBLICATION_shor21_v1.1.0_2026-12-04.md` | `43d5a7940aa93048d519ce5e8349106424469ef3b482c95dcc4a31affb57a035` | `91ad6a0e31c8bb2c4a0743d8f34f6c4ca2e7ae1bbf43a5a15c67a6ffab796223` | not in a seal |
| `records/dec2_item4/SHOR21_THURSDAY_STATUS_ITEM4_v2_2026-12-02.md` | `be1f023af9d35c59d5b856225c7dd1cf78fff723cac61e568cfd5f05a641ca66` | `2fc868f7088e6bda1cb6e7b653233748a7acab93bb6ff68429865fbb12356420` | not in a seal |
| `records/hardware_2026-12-11/x4_echo_run/echo_lib.py` | `81f070dbe7f2614d406d190ba82184c1d5b5fefbf3ff0562aeff81ca348d8083` | `727ce0180e56c5bb90486c4ba831855e2c5d85b114297a1b52d0585b0f360f0d` | `records/hardware_2026-12-11/x4_echo_run/SHA256SUMS.txt`, `records/x4_echo_plan_v3_2026-12-11/PLAN_SEAL_v3.sha256` |
| `records/hardware_2026-12-11/x4_echo_run/prepare.py` | `38860b8bdc953ab25fc498010a26167005fa1949ec9e8b71233cc6596eb06f6c` | `39580882201ecf9bef96f340da6832d132ba30ae2fe875a479bae40f0b08dc93` | `records/hardware_2026-12-11/x4_echo_run/SHA256SUMS.txt` |
| `records/hardware_2026-12-11/x4_echo_run/run.py` | `e1d03b0cc0b32420e51c3da0978be1cbfc6be654d5de4e75236eaa652197d39c` | `d1990775a3cbc4a600d418bc53ff831af5d8e6e3503e158eb916e2faacdd62cc` | `records/hardware_2026-12-11/x4_echo_run/SHA256SUMS.txt` |
| `records/hardware_2026-12-11/x4_echo_run_kingston/echo_lib.py` | `86d1a519874f81ebfc9939684528fab29c88f08981ba4904f407ee69c38a2819` | `ddc04ab323b67fb08c488af156b1195b8c1e2bfde40bd970f925f3bff4b18c11` | `records/hardware_2026-12-11/x4_echo_run_kingston/SHA256SUMS.txt` |
| `records/hardware_2026-12-11/x4_echo_run_kingston/prepare.py` | `810aa0fcb2c16ca7aefebba1c8fc75a7e48e197f528185699458518705ce434d` | `5b02ad6c203312692b81dab78e24f6e6d2b09be243a15f9ffb5c7147a6d920a8` | `records/hardware_2026-12-11/x4_echo_run_kingston/SHA256SUMS.txt` |
| `records/hardware_2026-12-11/x4_echo_run_kingston/run.py` | `3ca1bd8a81091c6074149f6fc6c57985c9d9a1b481bbce3f987ff22b72c050b8` | `44766fc7c400001c4949fd147fa65e59795dbcb06491050e6900379713a1e65a` | `records/hardware_2026-12-11/x4_echo_run_kingston/SHA256SUMS.txt` |
| `records/hardware_2026-12-11/x4_echo_run_marrakesh/echo_lib.py` | `f47624b942200e58cb7897beb519f6057eb4c43d34650a5c2e33728cf3503019` | `96cf60dab26a01a6c6ef4b58fee435ae2594bfe164e425fcb43202ef1f1e35eb` | `records/hardware_2026-12-11/x4_echo_run_marrakesh/SHA256SUMS.txt` |
| `records/hardware_2026-12-11/x4_echo_run_marrakesh/prepare.py` | `d7c313cc858176b4cc8485c006c5801952741962da3f1ce4d7afc13c4e66fb74` | `c5f1a3ea4d3bbb8cffb79e051a4e6085dc5b21582928844ea48e2e644c764f33` | `records/hardware_2026-12-11/x4_echo_run_marrakesh/SHA256SUMS.txt` |
| `records/hardware_2026-12-11/x4_echo_run_marrakesh/run.py` | `f3d21b683cd89ad5f63bb4b8485827342a2b9a6954b012299aa3b29e2b32dda6` | `b41d1ed3a4a593ae1751564d9bb6a3b72059db7a9ccde87485dcc9d1462c379b` | `records/hardware_2026-12-11/x4_echo_run_marrakesh/SHA256SUMS.txt` |
| `records/machines_2026-12-02/SECTION_machines.md` | `946afb8ec641470b5e713869fa0225a2e7398ba6cea2e4ff5b096838e554459f` | `8dc0da5f965b9a1b8da4f162ea66188a9073da83652d73796a345e84069d89e9` | `records/machines_2026-12-02/MANIFEST.sha256`. Quantum Inspire support address replaced with "[support address omitted]". |
| `records/machines_2026-12-02/code/check_a2_iqm_gate_durations_readonly.py` | `f3b83dbad1c835ccb508c4b7a8190f9a10388f752063c3e65a359962e2fa9fd9` | `191239a84c8413fe43a7839c2528006bec12a57ffe67f001df45b72a05b766dd` | `records/machines_2026-12-02/MANIFEST.sha256` |
| `records/machines_2026-12-02/code/check_a_iqm_backends_readonly.py` | `72b78adc208d613b4ddeaf66c3ced2278cf03d284f535022ab11f3c230f8133a` | `44b692cdd68f039edc0f20705182dc4a8de36a80a0b086968698ffc47fac1b16` | `records/machines_2026-12-02/MANIFEST.sha256` |
| `records/machines_2026-12-02/code/check_b2_ibm_usage_readonly.py` | `22527a0ceffdffb16bd6e3a15acec0de15a7e519c8218eb729ff1e6fc64660e1` | `1b1883aeb60edbb020b2167a94168957eaaa98c3a13b46759d1778edfda9f26a` | `records/machines_2026-12-02/MANIFEST.sha256` |
| `records/machines_2026-12-02/code/check_b_ibm_backends_readonly.py` | `82aaab68d46c80934adcbcbda3fcd1e3b9940d696b1b9d6c944abd9c5ba56ef3` | `87d2356f2013f5ccbde6320c5571389f1ebc7817502754e322f56e345083792b` | `records/machines_2026-12-02/MANIFEST.sha256` |
| `records/machines_2026-12-02/code/m_machines.py` | `0a67bea94f870eb7a5b814d20e9c9503b440db2030c3f6ed4523ea90e5ccc049` | `5ec043daf3906db39022c1180bfd1e157c2f1eee5cd9429142b384df6948aae4` | `records/machines_2026-12-02/MANIFEST.sha256` |
| `records/machines_2026-12-02/code/m_section.py` | `a8c71be077d68d653571625ee207d4b39e13f8e7b7639f02181c60025e0d4654` | `471a48e811802b7bd4672e1f46d4c3e4a52539d5d5fc22f616e0e37fed689c17` | `records/machines_2026-12-02/MANIFEST.sha256`. Quantum Inspire support address replaced with "[support address omitted]". |
| `records/machines_2026-12-02/data/ibm_backends_readonly_2026-12-02.json` | `839795ed8242896101cdc2d14f3622777b3d98b3098a2e872157e9ded06ef8e7` | `e4a2eda5f229b1f968952c3c0997656e1fc61b8d8caa7eca6ab541806acfd2e9` | `records/machines_2026-12-02/MANIFEST.sha256` |
| `records/machines_2026-12-02/data/ibm_usage_readonly_2026-12-02.json` | `489e826fd70970399ec75a8365c26d0479dedc534ffaa8651b707596c89e618e` | `b0bf2f2f69081480ec71b7b2a64d52aba01a1134dc1f4b4321f9856a9fc9e176` | `records/machines_2026-12-02/MANIFEST.sha256` |
| `records/machines_2026-12-02/data/m_results_iqm_emerald.json` | `25bd610e72bb7a80503ad49f0d90711ec61e19841f50cb558183a0c6ade2d4f9` | `5963b6b74526197936abec09812d05be090f5ad5c89624eb8c9c1a50ef552820` | `records/machines_2026-12-02/MANIFEST.sha256` |
| `records/machines_2026-12-02/data/m_results_iqm_garnet.json` | `61dd1e5d10b94a83fd331983efbd0e689d92ef1bb8240dc3634801ec629b39a2` | `f22df552fa28992b26c4e771e89799017c354c2850fdc39b95f4619c8d5e3283` | `records/machines_2026-12-02/MANIFEST.sha256` |
| `records/machines_2026-12-02/data/machines_all_numbers_2026-12-02.json` | `fe0db426e637cee3218fef7c589c7384cd6ebee7222f7df24dd6239f78a10165` | `5a39863d7176646bd2790ca68880233fbe68dac197c1b54f27d3d86090e8dfac` | `records/machines_2026-12-02/MANIFEST.sha256` |
| `records/plan_2026-11-30/SHOR21_PLAN_REVIEW.md` | `55cef3d4c14247e2afa05014712cc9187bd3e40764cb100034d1c30bccd03a45` | `92a84f492909a20d6337a08651cabdbe731446c9c1315a58ade132c26945c6ad` | `records/plan_2026-11-30/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/STATUS_2026-12-03_1610ET.md` | `38d445d0655212f64a57fd7b9f368055b40d2cbf0d61c7a6b75ae2988038ffc6` | `c89a83b0f8cf6a66674f4dd60511500cb6c15b48e65ac950c2c772eb06846e73` | `records/rtof_full_2026-12-03/fix_2026-12-03/MANIFEST_fix.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/README.md` | `6800747b54e02a1f7dc6dde3d8d6742c609f9ce2ac7db1a33dd47ba1753afe6d` | `a70c616b664bd43d5a034e2d06d3e30f12abe12fb3cbc8a816e151d05138e6f9` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/UNDO_PAIRS.md` | `ec6ce89e5e27633a777232bd8730ff68e4baf8b71bd4dfedd5d0fbea83683d2e` | `e1bdaa05d0615b3a4f5e6c88649476a492197e266f5abcc8150a7b159ae9d434` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/code/make_attributed.py` | `64d78119ff941511bb96ddf4bf60d14a877619ca06894a4bd65bdd5c8922d793` | `c103c321f4aac516a72aad017d66b71a5daf6e148030746a9f03e85089724dc7` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/code/qasm_lib_nct_fixed.py` | `4dfe0da570947f9777fa62473ba8f74ea9144177fc58e482716988e76ea3b103` | `226cefe9ad6ff7afccc8068a156eed266841910d218df4d25def8d8703a1b9b0` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/code/verify_attributed.py` | `50141f51ecdce2aa21aadaf7a3198dce2b73ba963d938fd245cd3c616c399779` | `968b6934d86c55a76cfd508226bee8925e702cde8b607d83d2e1c3cebf2580c8` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/data/gate_line_identity.json` | `77af581001816eb1df313ecdaf70583f6a0eac0998cd5358a0f73f9d697702fc` | `ff7727241c67657a79b905680d657015097ae26230943f5a62dbe40dada7546c` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/data/verify_attributed.json` | `0fbd1b2001d14fb2262326f80f12da6cab841a7ef2298d78fdeb2fb5b0cebbbf` | `b3fc07e1468634e912ff8e6e7a3b655aa3fc056c64189a901cb548a2d5d6f81d` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/qasm/a1_dec1_block_true_ccx.qasm` | `58b88340310ffce09732552424b1ec00a9f0eaff4e2590cb19bc73008b4fd63b` | `d141e8adf6a41a2887704bdcbe9937fd8abeb3dde15f03bd028597c1da151e13` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/qasm/rtof_x16_block.qasm` | `d904e742595dce5da2294bd4f62c762c44d0ddb5e0721c9c3500f4c226569d88` | `8f9fbf0bcaf4e24fa04c2cf725b6b74542b2697fbe2b6a9953ad3cbad3014c7c` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/qasm/rtof_x16_block_decomposed.qasm` | `b1127e0a0bdf95249535291bcec137faee6911606def8c310f7dcce940bf6b1e` | `d8a1104853e43014d24115bf2614a941fb19ff6c6acb7e8b4485a671dfe2e7dc` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/qasm/rtof_x4_block.qasm` | `6c75532f40c283a4d229f46960c84f9a051f4d2c5855d47532087144629a86b6` | `15f2f54a9e984bdd4da1aa3a31b8048e917ce91dfd2035a3d535659a8c14e0ba` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/qasm/rtof_x4_block_decomposed.qasm` | `33fb3e2d7098abc9c61f2d6593e3bb69adf6129778e18fb505078253cfad4490` | `f565d68661a14bc8ed1e53e63b77ffb34e216a4a30853b80237699eee9363a12` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/qasm/shor21_rtof_full_ccx.qasm` | `e8134f73de27e0a90fccb9e848138d8af84d38c8a2ffcd456616365f2930e956` | `8eded8eb14ae969758621783965463808a4448ffa5426e8fc70d340d0bbdf798` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/rtof_full_2026-12-03/attributed_2026-12-03/qasm/shor21_rtof_full_decomposed.qasm` | `f696fa31ba88d48709b0f31cab2e1eb2e26c07a9317014b95553a8fc371d4174` | `60e31bd43b94678c93ff6e70630dcf76bb10e11c8417de1701b8125d697b36f5` | `records/rtof_full_2026-12-03/attributed_2026-12-03/MANIFEST.sha256` |
| `records/sat_stage1_2026-12-03/logs/k000.cadical.log` | `6b1345781a5aaf3813963d255befe954b709d22d9d68744b74b7e4d38a580fba` | `24f78867ffcc440243dc1605cccecf7bebad11321a9b9f45bd0dca2f6da41262` | not in a seal |
| `records/sat_stage1_2026-12-03/logs/k001.cadical.log` | `ac7d94d75b9d89b25ad53b12d03aa9608ab7c3bfe5051745aa466a4218e07a71` | `3ab0da41a0f9632bb5314ff98ed00673bc3ddf60988fa1ea93a7c2f11d39f16e` | not in a seal |
| `records/sat_stage1_2026-12-03/logs/k002.cadical.log` | `37f865b98af288d1776f82dad06f992afe2876085734c8c802c8143f5656093b` | `32fa2edd0d9e5dfd8ad26cc8740919ec3ac15b1125c8b47efe5f3f8f11d40952` | not in a seal |
| `records/sat_stage1_2026-12-03/logs/val_identity64_k0.cadical.log` | `8e548b72274968018bf6897a8b8d78844d4d5ebe13f4d151f5c6a331d49c604e` | `6e819757ac87c260dc725624be35157c8ef095351538a49a92471bcda60c9cc9` | not in a seal |
| `records/sat_stage1_2026-12-03/logs/val_toffoli64_k0.cadical.log` | `2608e26ed6841ac9468d5b26e804f75525a00432fc1713a9448ec40c8d514f43` | `d0a51b986405def36a9e9c5e717a2b96c409291adc3719560b1498c13f71480d` | not in a seal |
| `records/sat_stage1_2026-12-03/logs/val_toffoli64_k1.cadical.log` | `a0cac23ab447e1e70b58e188abc5bc095cf8d3ff1d9d81730ed492b3eaa8a8c2` | `9901d886ec0df50bed5666f256902dc724fadc8f1141727f590a4fc71f28881b` | not in a seal |
| `records/sat_stage1_2026-12-03/logs/val_x4mod21_42_k0.cadical.log` | `c13afeebc4c79d7cc5b8479cfbf7fd48260261d426e84c623836ce2e37289fd5` | `a8799a758ea34f650a8892e708c049b646024f00a3159b260c363b12c0b600fc` | not in a seal |
| `records/stage_b_2026-12-04/code/fetch_fez_durations.py` | `655cece17719560779d9403295f5f8eac344d194e671455949bcfb156e044d1f` | `859b60bdf7cb0d6d4412822015150a0436e6198be0510007ebd874f3e3de0ba3` | not in a seal |
| `records/stage_b_2026-12-04/code/fetch_heron_props.py` | `023aea1f8f13bcf608ca7317bc700cd1cd9e85a2812156694202c05c32731e34` | `9cd559395633c952d55b0e98b3405065f3ddd4bb50b8356e55dca2ab46e061c8` | not in a seal |
| `records/x4_echo_plan_2026-12-11/readonly_echo_dryrun.py` | `8e8b7c2007ed9147dc5e320d66a8ef3ac79d364d28a41d6508cff80585dc92ba` | `1487be9338a8ffd505a63611d516bdf9f72a4fd8cc26526c77f53386ddd817cb` | `records/x4_echo_plan_2026-12-11/PLAN_SEAL.sha256` |
| `records/x4_echo_plan_v3_2026-12-11/_build_step3.py` | `a7efb3a06481220c1490429ea096fac54cf3dba7116350afd7553131ad0b07f8` | `ba2a515cf0bdf40f7c338be9e909becdd4aac3d1078c815261619b1f905a2a2e` | not in a seal |
| `records/x4_echo_plan_v3_2026-12-11/echo_lib_copy_from_x4_echo_run.py` | `81f070dbe7f2614d406d190ba82184c1d5b5fefbf3ff0562aeff81ca348d8083` | `727ce0180e56c5bb90486c4ba831855e2c5d85b114297a1b52d0585b0f360f0d` | `records/hardware_2026-12-11/x4_echo_run/SHA256SUMS.txt`, `records/x4_echo_plan_v3_2026-12-11/PLAN_SEAL_v3.sha256` |
| `records/x4_echo_plan_v3_2026-12-11/readonly_echo_dryrun_v3.py` | `9408cc50a6d7b9c77b1e98de4f3a4f27ff0c688c72c93dd8aa885b10e62361ab` | `c81902b1cd2082d033aa24afae5271fc396bea0ac869a67c92ab5468b2a716bc` | `records/x4_echo_plan_v3_2026-12-11/PLAN_SEAL_v3.sha256` |
| `records/x4_echo_plan_v3_2026-12-11/readonly_live_read_v3.py` | `93f201e2e619f020284e1854ed4ea7f5955ee27e6394044b30b58f8fe1e773c8` | `664038746f39e05bd21c0fc9dccff687591ce3e902666bd7665d59dd2372cb56` | `records/x4_echo_plan_v3_2026-12-11/PLAN_SEAL_v3.sha256` |

Note: in `records/dec1_2026-12-01/publications/`, the publication checklist originally recorded a check that the package text contained no internal assistant name. After the name replacement, that line now reads as a check for "Eternity Lab". The original meaning was a check that no internal assistant name appeared.
