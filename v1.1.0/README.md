# Eternity Aion Shor-21 RTOF package, version 1.1 (Dec 4, 2026)

This package contains a factoring-21 circuit with 2,171 two-qubit gates, against 2,405 in Craig Gidney's published construction.

The counting rule is: each CNOT (`cx`) counts as 1, each Toffoli (`ccx`) counts as 6, and classically controlled single-qubit gates are not counted. The official 2,171 figure is the CNOT count of the fully decomposed file `qasm/shor21_rtof_full_decomposed.qasm`, in which every remaining Toffoli has already been written as six CNOTs. A version of either circuit without mid-circuit measurement (a deferred-measurement inverse quantum Fourier transform) adds 45 two-qubit gates to both counts, giving 2,216 and 2,450 respectively.

Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.

Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.

Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.

## Where the saving comes from

Relative-phase Toffolis, a known technique, bring Gidney's own circuit from 2,405 to 2,243 two-qubit gates (162 fewer). The standard reference is Dmitri Maslov, "Advantages of using relative-phase Toffoli gates with an application to multiple control Toffoli optimization," Physical Review A 93, 022311 (2016).

Eternity Aion's multiplication block, with two fewer CNOTs and one more undo pair, saves 72 more, for 2,171.

(Gidney's ×4 block is 249 two-qubit gates with 3 undo pairs; ours is 241 with 4 undo pairs. That is 8 fewer per block over 9 blocks = 72.)

## How it was made

The block search, the circuit build and the verification were carried out by the Eternity Aion Quantum Lab with AI assistance. The scripts are included, so anyone can rerun every check.

From this directory, with numpy and qiskit installed (see `requirements.txt`; the checks here used Python 3.13.5, numpy 2.5.5 and qiskit 2.5.2):

```
python run_all_checks.py
```

That reruns the 42-point amplitude-and-phase checks on each block (`code/sim_numpy.py`, and `code/sim_qiskit.py` if qiskit is installed), the full-circuit distribution against the bundled Gidney `factor21.qasm`, the two-qubit count of the fully decomposed full circuit (must be 2,171), and the third simulator, `independent_check.py`.

## File list

The Dec 1 A1 block is `qasm/a1_dec1_block_true_ccx.qasm` (41 ccx + 19 cx + 8 x, no relative-phase substitution).

| file in this package | what | sha256 |
|------|------|--------|
| `qasm/a1_dec1_block_true_ccx.qasm` | Dec 1 A1 block, every Toffoli as `ccx` | `492ddddaa8a3bc783bcc18351563f43fbb496aeb1299eddac8c4e257c5a8b4c6` |
| `qasm/rtof_x4_block.qasm` | RTOF ×4 block: 8 Margolus `ry`/`cx`, remaining 33 as `ccx` | `26b86388475229eaf5a059aaf50ae12a9ae776ccefdf1f361b6047dcd03737b9` |
| `qasm/rtof_x4_block_decomposed.qasm` | same ×4, remaining 33 as Nielsen-Chuang 6-CNOT | `c69947d606aab47162facb671fe392a4b52edae3e8966cb66cc71ce640760f04` |
| `qasm/rtof_x16_block.qasm` | RTOF ×16 = A1 reversed, same four undo pairs, leftover `ccx` | `218b704562f4120e08cb59de31e9cca51635512818452f4b79bdb2cf1234c458` |
| `qasm/rtof_x16_block_decomposed.qasm` | same ×16, fully decomposed | `10688da68e2a6dc1e4b57943ae5fc847f8af6ac1812d326c61f3686ae2c1849a` |
| `qasm/shor21_rtof_full_decomposed.qasm` | full Shor-21, fully decomposed; official 2q-count file | `64096bb56bc5d6a1784e6566300d193ef9c062fd3864507b25a1ddb17a962f99` |
| `qasm/shor21_rtof_full_ccx.qasm` | full Shor-21, remaining Toffolis left as `ccx` | `6ccfdda4609f8a1f390a7d742b4e348ea94fda6d4252e50e586535fec85bd8e7` |
| `UNDO_PAIRS.md` | the 4 undo pairs (forward / inverse) in ×4 and in every ×16 block | `c8a1c176e4cf9958fa1b75048d625b72e8f7493c7b165c3263e7df624a9d251c` |
| `independent_check.py` | third simulator; run from the package root, or via `run_all_checks.py` | `47bc47878c8f9a6a52d882ad511c97b5e5342baacaa83afc85cf7f18f472ae6f` |

`data/gate_line_identity_v1.1.json` proves that only comment lines changed between version 1 and version 1.1: the non-comment, non-blank lines of every QASM file are byte-identical.

## Bundled sources

`sources/factor21.qasm` is a copy of Craig Gidney's factoring-21 circuit, published at https://algassert.com/assets/2025-08-30-why-no-factor-21/factor21.qasm and used in the post https://algassert.com/post/2500 ("Why haven't quantum computers factored 21 yet?", 30 August 2025). sha256 `1349167dc4e60e4df6f4687b1e4e09550dfc2ba140076400e05a847f69739068`. That post states: “This work is licensed under a Creative Commons Attribution 4.0 International License” (https://creativecommons.org/licenses/by/4.0/). The copy in this package is unchanged.

`sources/s4_dontcare_search_run1.json` is the Dec 1 A1 search result (the NCT block the scripts read). sha256 `0fd74ae8fbbd88b981df155eab92ee145431cdf17641174cd60947db6d6709c7`.

## License and citation

Eternity Aion's own files are licensed under the Apache License, Version 2.0 (`LICENSE`). Third-party credit for Gidney's circuit is in `NOTICE`. Citation metadata is in `CITATION.cff`.

## Checks

The three simulators are:

- `code/sim_numpy.py` (Python 3.13.5, NumPy 2.5.5)
- `code/sim_qiskit.py` (Python 3.13.5, NumPy 2.5.5, Qiskit 2.5.2)
- `independent_check.py` (Python 3.13.5, NumPy 2.5.5)

They were run on these circuit files with `nice -n 19` and `OMP_NUM_THREADS=1`. Mid-circuit measure + `if` in the semiclassical IQFT is simulated by deferred measurement, which is exact for the final computational-basis distribution of the exp bits. Gidney comparison source: the bundled `sources/factor21.qasm`, sha256 `1349167dc4e60e4df6f4687b1e4e09550dfc2ba140076400e05a847f69739068`.

(a) Each distinct block, all 42 spec points, control off and on, amplitudes and phases against the ideal controlled multiply; no control-dependent phase; no helpers. The numpy and qiskit columns are from `code/sim_numpy.py` and `code/sim_qiskit.py`.

| block | const | numpy exact | qiskit exact | numpy loss / rel-phase | qiskit loss / rel-phase |
|-------|------:|:-----------:|:------------:|------------------------|-------------------------|
| a1_dec1_block_true_ccx.qasm | 4 | yes | yes | 0 / 0 | 0 / 0 |
| rtof_x4_block.qasm | 4 | yes | yes | 8.9e-16 / 6.7e-16 | 7.8e-16 / 6.7e-16 |
| rtof_x4_block_decomposed.qasm | 4 | yes | yes | 7.4e-15 / 3.3e-15 | 1.6e-14 / 3.8e-15 |
| rtof_x16_block.qasm | 16 | yes | yes | 8.9e-16 / 8.9e-16 | 8.9e-16 / 8.9e-16 |
| rtof_x16_block_decomposed.qasm | 16 | yes | yes | 7.7e-15 / 3.5e-15 | 1.7e-14 / 4.8e-15 |

`independent_check.py` reports a single largest \|amplitude − 1\| over the same 42 points (covering size and phase) and the two-qubit count of each block:

| block | const | exact | largest \|amp − 1\| | two-qubit gates |
|-------|------:|:-----:|--------------------:|----------------:|
| a1_dec1_block_true_ccx.qasm | 4 | yes | 0.0e+00 | 265 |
| rtof_x4_block.qasm | 4 | yes | 8.9e-16 | 241 |
| rtof_x4_block_decomposed.qasm | 4 | yes | 8.2e-15 | 241 |
| rtof_x16_block.qasm | 16 | yes | 8.9e-16 | 241 |
| rtof_x16_block_decomposed.qasm | 16 | yes | 8.4e-15 | 241 |

(b) Full decomposed circuit versus Gidney's original `factor21.qasm`. Outcome index = sum m_exp_i · 2^i.

| simulator | max abs diff per outcome | total variation distance |
|-----------|-------------------------:|-------------------------:|
| numpy (`code/sim_numpy.py`) | 1.93e-14 | 5.80e-14 |
| qiskit (`code/sim_qiskit.py`) | 4.30e-14 | 1.30e-13 |

The two simulators also agree with each other on the credited full circuit: max abs 2.37e-14, TVD 7.16e-14.

`independent_check.py` on the full circuits (total variation distance; it also checks the ideal order-finding distribution for 2^e mod 21 with 10 exponent bits, and confirms both full-circuit two-qubit counts are 2,171):

| circuit | two-qubit gates | TVD vs Gidney | TVD vs ideal |
|---------|----------------:|--------------:|-------------:|
| shor21_rtof_full_decomposed.qasm | 2,171 | 6.2e-14 | 6.4e-14 |
| shor21_rtof_full_ccx.qasm | 2,171 | 1.3e-16 | 1.9e-15 |
| sources/factor21.qasm | 2,405 | — | 1.8e-15 |

Two-qubit count, parsed from `qasm/shor21_rtof_full_decomposed.qasm`: **2,171** `cx`, no other quantum 2q, no leftover `ccx`. Confirms 2,171. Breakdown: k=0 ×2 has 2; each of five ×4 blocks has 241; each of four ×16 blocks has 241; the semiclassical IQFT has 0 quantum 2q (45 classically controlled 1q U). 241 = 19 + 3×8 + 6×33. Full = 2 + 9×241 = 2,171. A deferred-measurement rewrite of that IQFT would add 45 CP gates (2,171 + 45 = 2,216). The same rewrite adds 45 to Gidney's 2,405, giving 2,450.

## Scripts

`run_all_checks.py` is the one-command rerun. It also runs `independent_check.py` as a subprocess, after checking that the script's sha256 is `47bc47878c8f9a6a52d882ad511c97b5e5342baacaa83afc85cf7f18f472ae6f`. Supporting scripts are in `code/`: `sim_numpy.py`, `sim_qiskit.py`, `count_2q.py`, `build_qasm.py`, and `qasm_lib.py` (in `nct` mode every Toffoli stays `ccx`; in the RTOF modes, undo-pair Toffolis become Margolus relative-phase gates). Optional rebuilds from `code/build_qasm.py` write to `build_out/` so the shipped `qasm/` files are not overwritten. A unit check of `compile_block` in `nct` mode on the bundled A1 JSON yields 68 NCT gates: 41 ccx + 19 cx + 8 x, and zero `ry`.
