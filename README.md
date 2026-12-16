# Eternity Aion Shor-21 package, version 1.2.0 (Dec 16, 2026)

This package contains a factoring-21 circuit with 2,171 two-qubit gates, against 2,405 in Craig Gidney's published construction, together with the dated working records behind it and the raw counts of three hardware echo tests of one of its blocks.

The counting rule is: each CNOT (`cx`) counts as 1, each Toffoli (`ccx`) counts as 6, and classically controlled single-qubit gates are not counted. The official 2,171 figure is the CNOT count of the fully decomposed file `v1.1.0/qasm/shor21_rtof_full_decomposed.qasm`, in which every remaining Toffoli has already been written as six CNOTs. A version of either circuit without mid-circuit measurement (a deferred-measurement inverse quantum Fourier transform) adds 45 two-qubit gates to both counts, giving 2,216 and 2,450 respectively.

Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.

Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.

Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. The full Shor-21 circuit has not been run on hardware. The only hardware runs are three echo tests of one block, run on Dec 11, 2026 on IBM's ibm_fez, ibm_kingston and ibm_marrakesh processors (below).

## What is new in version 1.2.0

- The three Dec 11, 2026 hardware echo tests: sealed predictions, run code, raw counts and scores.
- The dated working records from Nov 30 to Dec 15, 2026: block searches, SAT search, noise studies (Stage B), a machine-by-machine study, plans and reviews. `INDEX.md` lists every result in order, with its date, where it ran, its label and its files with sha256 hashes.
- `verify_echo_numbers.py`: one short script that recomputes every echo-test number from the raw counts.
- The 24 files of version 1.1.0 (DOI 10.5281/zenodo.24829919) are included unchanged in `v1.1.0/`.

## Labels

Every result in this package is labeled:

- **HARDWARE**: measured on a real quantum processor. Only the three Dec 11 echo tests carry this label.
- **MODELED**: simulation, compilation or modeling on an ordinary computer.

## HARDWARE: the Dec 11, 2026 echo tests

What was tested: one ×4 multiplication block of the circuit (6 qubits) followed by its inverse (the ×16 block). Ideally the pair returns every input unchanged, so the measured chance of getting the input back (the mean return probability, averaged over 42 inputs) shows how much of the block survives the noise. Random output would return the input with probability 1/64, about 0.0156. Each test compiled to 918 CZ gates and ran 84 circuits (42 inputs, each with dynamical decoupling (DD) on and off; DD on used an XX pulse sequence in every idle window) at 2,048 shots each, in one IBM job, with raw counts, no error mitigation and no twirling. All three ran on one calibration each.

Before each run, a noise model of the same compiled circuit (Aer density matrix, scenario grid over CZ error and T2) gave a sealed prediction band for each quantity. The bands are scenario-grid ranges, not confidence intervals. A result is a "pass" if it falls inside its band and a "miss" if it falls outside.

| Machine | IBM job | Prediction sealed | Quantity | Sealed prediction (MODELED) | Measured result (HARDWARE) | Outcome |
|---|---|---|---|---|---|---|
| ibm_fez | dce7ft8m0k8s738m4b9g | Dec 4, 2:15 PM ET | DD on | 0.062, band 0.038 to 0.082 | 0.026948 (95% 0.025867 to 0.028030) | miss, below the band |
| | | | DD off | 0.055 to 0.069, band 0.036 to 0.092 | 0.038295 (95% 0.037020 to 0.039570) | pass |
| | | | DD on minus DD off | -0.010 to +0.010 | -0.011347 (SE 0.000853) | miss, below the band |
| | | | Whole test | | | **miss** (not a full pass) |
| ibm_kingston | dceahtfamn1s73ar8si0 | Dec 11, 6:30 PM ET | DD on | 0.119, band 0.077 to 0.152 | 0.067371 (95% 0.065697 to 0.069045) | miss, below the band |
| | | | DD off | 0.105 to 0.130, band 0.069 to 0.166 | 0.096098 | pass |
| | | | DD on minus DD off | -0.014 to +0.020 | -0.028727 (SE 0.001314) | miss, below the band |
| | | | Whole test | | | **miss** (not a full pass) |
| ibm_marrakesh | dceajft97ukc738s9740 | Dec 11, 6:30 PM ET | DD on | 0.049, band 0.031 to 0.064 | 0.062105 (95% 0.060494 to 0.063716) | pass |
| | | | DD off | 0.043 to 0.054, band 0.029 to 0.072 | 0.060210 | pass |
| | | | DD on minus DD off | -0.007 to +0.010 | +0.001895 (SE 0.001152) | pass |
| | | | Whole test | | | **pass** |

Run times (ET, Dec 11, 2026): ibm_fez 5:23 to 5:25 PM; ibm_kingston 8:52 to 8:54 PM; ibm_marrakesh 8:56 to 8:57 PM. In all six arms the return probability is far above the 1/64 random level (z from 20.5 to 78.7).

In short: ibm_fez missed, ibm_kingston missed and ibm_marrakesh passed. On ibm_fez and ibm_kingston the DD pulses lowered the return probability, by 0.011 and 0.029, where the model predicted almost no change; on ibm_marrakesh DD made no significant difference. These tests check one block and its inverse. They are not a run of Shor's algorithm and factor nothing.

The files are in `records/hardware_2026-12-11/` (one folder per machine: compiled circuits, `raw_counts_84.json`, `score.json`, the RESULT file and the run code) and the sealed predictions are in `records/stage_b_2026-12-04/X4_ECHO_PREDICTION_2026-12-04.md` (ibm_fez) and `records/x4_echo_plan_v3_2026-12-11/` (ibm_kingston and ibm_marrakesh), each with its `.sha256`.

## MODELED results (summary)

All of these ran on ordinary computers. `INDEX.md` gives the full list with numbers and files.

- **The circuit (v1.1.0).** The 2,171-gate circuit and its blocks match the ideal operation and Gidney's circuit on three simulators (details in `v1.1.0/README.md`).
- **Block searches.** Time-bounded stochastic searches (Nov 30 and Dec 1, 2026, about 5.7 million rewrite steps in total), a one-clean-ancilla variant and gate-merge searches all ended at 41 Toffolis + 19 CNOTs + 8 X gates for the controlled ×4 mod 21 block. 41 Toffolis is the best found, not a proven minimum.
- **SAT search.** An exact SAT model with free CNOT and X layers rules out 0 and 1 Toffolis (both UNSAT, with DRAT certificates checked by drat-trim; the k = 1 certificate is included, xz-compressed). The k = 2 run reached its 7,183-second limit with no answer (UNKNOWN), so no lower bound above 2 Toffolis exists and the 40-Toffoli case was never run.
- **Stage B noise study.** Simulations of the full circuit with depolarizing noise at two-qubit error rates from 1e-2 down to 1e-4, both all-to-all and routed to the ibm_fez layout (4,345 CZ). Routed to ibm_fez, the signal is at or below the uniform-random level at a two-qubit error of 3e-3 or higher. At 1e-3, a 5-sigma signal against a matched control would need about 670 shots per arm all-to-all and about 7,796 per arm routed. ibm_fez's median CZ error (2.47e-3) was not simulated. A second Aer simulation method agreed within error (same code base, so not an independent check). An earlier sweep with a seed-reuse error was caught and superseded; the erratum file corrects one time stamp only.
- **Machine study and other models.** Compiles and noise models of the block on 14 machines, models of a trapped-ion machine's shot needs under a range of transport-noise assumptions, and an error-source breakdown. These are estimates under stated assumptions, not measurements.

## How to check the numbers

To recompute every echo-test number from the raw counts (Python 3 with numpy):

```
python3 verify_echo_numbers.py
```

It reads only the three `raw_counts_84.json` files, recomputes the mean return probabilities, standard errors, signal tests, DD differences, bootstrap errors and pass/miss outcomes, and prints them. Its output is saved in `verify_echo_numbers_output.txt`; every number matches the values in each run's `score.json` and RESULT file (table in `INDEX.md`).

To rerun the v1.1.0 circuit checks: from `v1.1.0/`, run `python run_all_checks.py` (numpy and qiskit; see `v1.1.0/README.md`).

Some of the original lab scripts in `records/` check the hashes of files that are not shipped in this package (lab ledgers, budget files and other internal files), or read them, so they will not run as they are. They are included as the exact code that produced the records. `verify_echo_numbers.py` is the way to check the published hardware numbers. Sealed hash lists ship unchanged; `SEALS_NOTE.md` explains every sealed file that is not shipped or ships as an edited public copy.

## What is not done

- No full Shor-21 run on any hardware.
- Not independently replicated.
- 41 Toffolis per block is the best found, not a proven minimum.
- The Stage B model was not run at ibm_fez's measured median CZ error.

## Related work

- "False witnesses for small Shor experiments", Zenodo preprint, Oct 28, 2026, https://doi.org/10.5281/zenodo.23731577. It ran a controlled ×16 mod 21 block on ibm_kingston under pre-registered rules and states that no factorization is claimed.
- Craig Gidney, "Why haven't quantum computers factored 21 yet?", 30 August 2025, https://algassert.com/post/2500, with the circuit file https://algassert.com/assets/2025-08-30-why-no-factor-21/factor21.qasm (CC BY 4.0; included unchanged as `v1.1.0/sources/factor21.qasm`). Also https://algassert.com/post/2601.
- Dmitri Maslov, "Advantages of using relative-phase Toffoli gates with an application to multiple control Toffoli optimization," Physical Review A 93, 022311 (2016).

## Third-party sources (cited, not included)

Copies of these outside pages were used during the work and are not redistributed here:

- Quantinuum Helios: arXiv:2511.05465 (https://arxiv.org/abs/2511.05465) and the Helios hardware user guide (https://docs.quantinuum.com/systems/user_guide/hardware_user_guide/helios.html).
- arXiv:2611.14114 (https://arxiv.org/abs/2611.14114), Table 1, for IBM Nighthawk and Rigetti Cepheus calibration medians.
- Quantum Inspire backend pages and terms (https://www.quantum-inspire.com/backends/, https://www.quantum-inspire.com/kbase/tuna-operational-specifics/, https://www.quantum-inspire.com/terms-and-conditions/, https://api.quantum-inspire.com/backend_types).
- IQM Academy resource calculator (https://www.iqmacademy.com).
- OpenSuperQPlus demonstrators (https://opensuperqplus.eu/quantum-demonstrators).

Solvers used for the SAT search (source not included): CaDiCaL 3.1.0, https://github.com/arminbiere/cadical, commit e4d9bd93af444c6575a908a24da2c4130cb2a1c7; drat-trim, https://github.com/marijnheule/drat-trim, commit 2e3b2dc0ecf938addbd779d42877b6ed69d9a985.

## Acknowledgment

We acknowledge the use of IBM Quantum services for this work. The views expressed are those of the authors, and do not reflect the official policy or position of IBM® or the IBM Quantum team.

(Wording from IBM's documentation, https://quantum.cloud.ibm.com/docs/guides/faq, "How do I cite an IBM Quantum computer in my research?") The processors used were ibm_fez, ibm_kingston and ibm_marrakesh. IBM Quantum. https://quantum.cloud.ibm.com/, 2026.

## How it was made

The searches, circuit build, models, hardware runs and checks were carried out by the Eternity Aion Quantum Lab with AI assistance. The scripts are included.

## License and citation

Eternity Aion's own files are licensed under the Apache License, Version 2.0 (`v1.1.0/LICENSE`). Third-party credit for Gidney's circuit is in `v1.1.0/NOTICE`. Version 1.1.0 citation metadata is in `v1.1.0/CITATION.cff`; the DOI for version 1.2.0 will be assigned on publication.

Eternity Aion Quantum Lab (Sterling Delano, founder), Eternity Aion Inc. Contact: support@eternityqai.com.

Open questions
1. On two of the three chips tested, the dynamical-decoupling pulses lowered the echo return instead of leaving it unchanged. Why?
2. Would uneven pulse spacing, such as Uhrig decoupling chosen from a measured noise spectrum, fix it?
3. Can the noise model be extended to predict the decoupling effect before a run?
The raw counts, sealed predictions and code to start on these are in this package. If you take one up, please cite the DOI.
