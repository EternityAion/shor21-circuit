# Shor-21 full circuit with Margolus relative-phase Toffolis in every ×4 and ×16 block

Folder: `research/shor21_2026-12-01/rtof_full_2026-12-03/`
Date: 2026-12-03. Computer work only. No originals were changed. The SAT stage-1 driver and its folder were not touched.

Everything below is **MEASURED**: both independent simulators passed the 42-point amplitude-and-phase checks (control off and on; no control-dependent phase) and the full-circuit distribution check against Gidney's original QASM. The two-qubit count was parsed from the fully decomposed file.

## Deliverables (the three files asked for, plus the pair list)

| file | what |
|------|------|
| `qasm/a1_dec1_block.qasm` | (i) Dec 1 A1 block, 41 Toffoli + 19 CX + 8 X, Toffolis as `ccx` |
| `qasm/rtof_x4_block.qasm` | (ii) the new RTOF ×4 block: 8 Toffolis as Margolus `ry`/`cx`, remaining 33 as `ccx` |
| `qasm/shor21_rtof_full_decomposed.qasm` | (iii) the full Shor-21 circuit, fully decomposed (no `ccx`); official 2q-count file |
| `UNDO_PAIRS.md` | the 4 undo pairs (NCT indices, qubits, forward vs inverse), and the same pairs in every ×16 block |

Also in this folder (not substitutes for the three deliverables): fully decomposed ×4 and ×16 blocks, an `rtof_x16_block.qasm` (`ccx` leftover), a full-circuit `ccx` version, verification scripts under `code/`, and JSON under `data/`.

## Construction

Source block: Dec 1 A1 `best_circuit` in `research/shor21_2026-12-01/data/s4_dontcare_search_run1.json` (read-only).

Structure and ordering, same as the 2,387 cleanup / Gidney `factor21.qasm`:

1. `x val0` (accumulator starts at 1)
2. `h` on `exp0..exp9`
3. k=0 ×2: `cx exp0, val0; cx exp0, val1` (unchanged; 2 CX)
4. k=1,3,5,7,9: ×4 = the A1 block, control = `exp{k}`
5. k=2,4,6,8: ×16 = the A1 block **reversed**. X, CX, and CCX are self-inverse, so the reversed NCT list is the inverse circuit. This is the same relation as in Gidney's file (`block_relations` in the S1 rebuild: every constant-16 segment is the exact gate-reverse of the k=1 ×4 block, control relabelled). The same 4 undo pairs are present after reversal (indices 1/3, 9/11, 19/28, 51/54); all four were applied in every ×16 slot. None were missing.
6. Semiclassical inverse QFT as in Gidney: H and measure from `exp9` down to `exp0`, with classically controlled `U(0, 0, pi/2^{k-j})` feedforward. Those U are single-qubit, not quantum two-qubit gates.

RTOF used (Margolus, 3 CNOT): `ry(pi/4) t; cx b,t; ry(pi/4) t; cx a,t; ry(-pi/4) t; cx b,t; ry(-pi/4) t`. The inverse is the reversed conjugate-transpose; for this angle pattern that list equals the forward list. Remaining Toffolis in the official full file are the Nielsen-Chuang 6-CNOT decomposition (`h`/`t`/`tdg`/`cx`). A parallel full file keeps those 33 as `ccx`.

No helper qubits. The only scratch in the block is the control line, which is restored.

## Checks

Two independent simulators, both using deferred measurement for the semiclassical IQFT (classically controlled U(0,0,λ) rewritten as a controlled-P, exact for the final computational-basis distribution of the exp bits):

- Independent numpy statevector (own gate matrices and apply loops). numpy 2.5.5. Script: `code/sim_numpy.py`.
- Qiskit `Operator` (6-line blocks) and `Statevector` (15-qubit full circuit). qiskit 2.5.2, via `/workspace/qvenv`. Script: `code/sim_qiskit.py`.

(a) Each distinct block, all 42 spec points, control off and on, amplitudes and phases against the ideal controlled multiply. Helpers: none; control is back in the target. Threshold: amplitude loss and relative-phase deviation < 1e-9, and no control-off vs control-on phase disagreement.

| block | const | numpy exact | qiskit exact | numpy loss / rel-phase | qiskit loss / rel-phase |
|-------|------:|:-----------:|:------------:|------------------------|-------------------------|
| a1_dec1_block.qasm | 4 | yes | yes | 8.9e-16 / 6.7e-16 | 7.8e-16 / 6.7e-16 |
| rtof_x4_block.qasm | 4 | yes | yes | 8.9e-16 / 6.7e-16 | 7.8e-16 / 6.7e-16 |
| rtof_x4_block_decomposed.qasm | 4 | yes | yes | 7.4e-15 / 3.3e-15 | 1.6e-14 / 3.8e-15 |
| rtof_x16_block.qasm | 16 | yes | yes | 8.9e-16 / 8.9e-16 | 8.9e-16 / 8.9e-16 |
| rtof_x16_block_decomposed.qasm | 16 | yes | yes | 7.7e-15 / 3.5e-15 | 1.7e-14 / 4.8e-15 |

(b) Full decomposed circuit vs Gidney's original `factor21.qasm` (S1 rebuild source). Outcome index = sum m_exp_i · 2^i, 1024 shots-worth of exact probabilities.

| simulator | max abs diff per outcome | total variation distance |
|-----------|-------------------------:|-------------------------:|
| numpy | 1.93e-14 | 5.80e-14 |
| qiskit | 4.30e-14 | 1.30e-13 |

The two simulators also agree with each other on our circuit: max abs 2.37e-14, TVD 7.16e-14.

Status: both checks passed.

## Two-qubit count (parsed from `qasm/shor21_rtof_full_decomposed.qasm`)

Quantum two-qubit gates in the file: **2,171**, all `cx`. No `cp`, no other 2q, no leftover `ccx`. This **confirms 2,171**.

Breakdown:

| block | k | kind | cx |
|-------|--:|------|---:|
| ×2 | 0 | x2 | 2 |
| ×4 | 1,3,5,7,9 (five copies) | x4 | 241 each |
| ×16 | 2,4,6,8 (four copies) | x16 | 241 each |
| IQFT | — | semiclassical | 0 quantum 2q (45 classically controlled 1q U) |
| **total** | | | **2,171** |

241 = 19 (the A1 CNOTs) + 3×8 (RTOF) + 6×33 (exact Toffolis). Full = 2 + 9×241 = 2,171.

Caveat: 2,171 is Gidney's convention (the same one as 2,405 and the 2,387 cleanup). The semiclassical IQFT's classically controlled U are not counted as quantum two-qubit gates. A deferred-measurement rewrite of that IQFT would add 45 CP gates and would not equal 2,171.

## Caveats

- Mid-circuit measure + `if` in the official full QASM is simulated via deferred measurement, which is exact for the recorded distribution, not a shot experiment.
- Codes 21–31 in a block are don't-cares; the 42-point check does not constrain them. The full-circuit comparison is against Gidney's original output distribution, which only reaches reachable residues.
- QASM headers written before the checks still say "MODELED until both verification checks pass." The checks have now passed; this README and `data/compare.json` are the status of record.

## Scripts

`code/build_qasm.py`, `code/qasm_lib.py`, `code/sim_numpy.py`, `code/sim_qiskit.py`, `code/count_2q.py`. Hashes are in `MANIFEST.sha256`.
