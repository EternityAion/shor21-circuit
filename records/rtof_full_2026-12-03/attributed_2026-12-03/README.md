# Attributed Shor-21 RTOF circuit files

Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.

verified in simulation (Eternity Lab, independent simulators); not externally checked

This subfolder, `research/shor21_2026-12-01/rtof_full_2026-12-03/attributed_2026-12-03/`, holds credited copies of the circuit files. Delivered originals were not overwritten. Only comment and header lines were changed; every gate line is byte-identical to its source (proved in `data/gate_line_identity.json`). Gidney's `factor21.qasm` and the Dec 1 A1 JSON were not touched.

## Corrected file list

The true Dec 1 A1 block is `qasm/a1_dec1_block_true_ccx.qasm` in this folder (41 ccx + 19 cx + 8 x, no relative-phase substitution).

The earlier file `research/shor21_2026-12-01/rtof_full_2026-12-03/qasm/a1_dec1_block.qasm` (sha256 `984e0d555cd707f1ec50731951fa0984a6f55d99c1487b0a3adfa6cf81a605e6`) was mislabeled: a build bug in `compile_block` applied the RTOF substitution even in `nct` mode, so that file held the same gates as the RTOF ×4 block. It is kept unchanged for the record and is not the Dec 1 block. The true Dec 1 file first written as `qasm/a1_dec1_block_true_ccx.qasm` (sha256 `37c0fb77cde0b95a0fe117eecd8f3f2d59e11910c98be8de875f9a2e6c3b9a1a`) is also kept unchanged; the copy here only adds the attribution header.

The RTOF ×4 and ×16 blocks and the full circuits were not affected by that bug (they substitute RTOF by design).

| file in this folder | what | sha256 |
|------|------|--------|
| `qasm/a1_dec1_block_true_ccx.qasm` | true Dec 1 A1 block, every Toffoli as `ccx` | `58b88340310ffce09732552424b1ec00a9f0eaff4e2590cb19bc73008b4fd63b` |
| `qasm/rtof_x4_block.qasm` | RTOF ×4 block: 8 Margolus `ry`/`cx`, remaining 33 as `ccx` | `6c75532f40c283a4d229f46960c84f9a051f4d2c5855d47532087144629a86b6` |
| `qasm/rtof_x4_block_decomposed.qasm` | same ×4, remaining 33 as Nielsen-Chuang 6-CNOT | `33fb3e2d7098abc9c61f2d6593e3bb69adf6129778e18fb505078253cfad4490` |
| `qasm/rtof_x16_block.qasm` | RTOF ×16 = A1 reversed, same four undo pairs, leftover `ccx` | `d904e742595dce5da2294bd4f62c762c44d0ddb5e0721c9c3500f4c226569d88` |
| `qasm/rtof_x16_block_decomposed.qasm` | same ×16, fully decomposed | `b1127e0a0bdf95249535291bcec137faee6911606def8c310f7dcce940bf6b1e` |
| `qasm/shor21_rtof_full_decomposed.qasm` | full Shor-21, fully decomposed; official 2q-count file | `f696fa31ba88d48709b0f31cab2e1eb2e26c07a9317014b95553a8fc371d4174` |
| `qasm/shor21_rtof_full_ccx.qasm` | full Shor-21, remaining Toffolis left as `ccx` | `e8134f73de27e0a90fccb9e848138d8af84d38c8a2ffcd456616365f2930e956` |
| `UNDO_PAIRS.md` | the 4 undo pairs (forward / inverse) in ×4 and in every ×16 block | `ec6ce89e5e27633a777232bd8730ff68e4baf8b71bd4dfedd5d0fbea83683d2e` |

## Checks (re-run on these credited files)

Both independent simulators were re-run on the files in this folder, with `/workspace/eternity-qjr/.venv/bin/python` (qiskit 2.5.2, numpy 2.5.5), `nice -n 19`, `OMP_NUM_THREADS=1`. Mid-circuit measure + `if` in the semiclassical IQFT is simulated by deferred measurement, which is exact for the final computational-basis distribution of the exp bits. Gidney comparison source: `research/shor21_plan_2026-11-30/sources/factor21.qasm`, sha256 `1349167dc4e60e4df6f4687b1e4e09550dfc2ba140076400e05a847f69739068` (unchanged).

(a) Each distinct block, all 42 spec points, control off and on, amplitudes and phases against the ideal controlled multiply; no control-dependent phase; no helpers.

| block | const | numpy exact | qiskit exact | numpy loss / rel-phase | qiskit loss / rel-phase |
|-------|------:|:-----------:|:------------:|------------------------|-------------------------|
| a1_dec1_block_true_ccx.qasm | 4 | yes | yes | 0 / 0 | 0 / 0 |
| rtof_x4_block.qasm | 4 | yes | yes | 8.9e-16 / 6.7e-16 | 7.8e-16 / 6.7e-16 |
| rtof_x4_block_decomposed.qasm | 4 | yes | yes | 7.4e-15 / 3.3e-15 | 1.6e-14 / 3.8e-15 |
| rtof_x16_block.qasm | 16 | yes | yes | 8.9e-16 / 8.9e-16 | 8.9e-16 / 8.9e-16 |
| rtof_x16_block_decomposed.qasm | 16 | yes | yes | 7.7e-15 / 3.5e-15 | 1.7e-14 / 4.8e-15 |

(b) Full decomposed circuit versus Gidney's original `factor21.qasm`. Outcome index = sum m_exp_i · 2^i.

| simulator | max abs diff per outcome | total variation distance |
|-----------|-------------------------:|-------------------------:|
| numpy | 1.93e-14 | 5.80e-14 |
| qiskit | 4.30e-14 | 1.30e-13 |

The two simulators also agree with each other on the credited full circuit: max abs 2.37e-14, TVD 7.16e-14.

Two-qubit count, parsed from the credited `qasm/shor21_rtof_full_decomposed.qasm`: **2,171** `cx`, no other quantum 2q, no leftover `ccx`. Confirms 2,171. Breakdown: k=0 ×2 has 2; each of five ×4 blocks has 241; each of four ×16 blocks has 241; the semiclassical IQFT has 0 quantum 2q (45 classically controlled 1q U). 241 = 19 + 3×8 + 6×33. Full = 2 + 9×241 = 2,171. A deferred-measurement rewrite of that IQFT would add 45 CP gates and would not equal 2,171.

Machine-readable results: `data/verify_attributed.json`, `data/gate_line_identity.json`.

## compile_block fix (copy only)

`code/qasm_lib_nct_fixed.py` is a copy of `code/qasm_lib.py` with `compile_block` corrected so that mode `nct` keeps every `ccx` (no RTOF substitution). The unfixed original was left unchanged so delivered artifacts are not disturbed. A unit check of the fixed function on the A1 JSON yields 68 NCT gates: 41 ccx + 19 cx + 8 x, and zero `ry`. Do not reuse the unfixed `compile_block` to emit a true NCT Dec 1 block.

Scripts used to build and check this folder: `code/make_attributed.py`, `code/verify_attributed.py`.
