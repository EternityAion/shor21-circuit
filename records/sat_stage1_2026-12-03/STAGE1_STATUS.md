# Stage 1 status — SAT search for controlled ×4 mod 21 (t1188u)

America/New_York (ET). Folder: `research/shor21_2026-12-01/sat_stage1_2026-12-03/`.
Nothing spent. No quantum submits. Run files, routines, ledgers, records, and the plan were not touched. No 40-Toffoli run was started. The driver refuses k ≥ 40 in this stage.

Gate model: exactly k positive-control Toffolis on 6 lines (no helpers), with a free Aff(6,2) layer (invertible 6×6 binary matrix plus constant) before, between, and after them. Aff(6,2) = all CNOT+X circuits on 6 lines (CNOT transvections generate SL(6,2)=GL(6,2) over F₂; CNOT+X generate the affine group). See `MODEL.md`.

“At most K” is encoded by running each k as *exactly* k Toffoli slots, separately. Because a Toffoli is not affine, it cannot be absorbed into a free layer, so the property is monotone: verified UNSAT for 0..K means no circuit with at most K Toffolis exists in this model. A step that hits the cap without finishing is **unknown**, not a lower bound. Only a finished step with a verified DRAT certificate counts.

Solver: CaDiCaL 3.1.0, seed 20261203, one process at a time. Budget: 7,200 s summed solver wall. UNSAT proofs checked with drat-trim (`s VERIFIED`). Official k=0 and k=1 proofs are ASCII DRAT. From k=2 on, proofs are binary DRAT (same certificate family; drat-trim auto-detects) after an aborted ASCII k=2 write grew to ~780 MB in ~93 s and risked filling the disk.

## Item 1 validation — MEASURED

`data/validation.json`, all_passed = true.

| test | result | vars / clauses | solver wall | cert |
|------|--------|-----------------|-------------|------|
| V1 identity on 64 states, k=0 | SAT, decode + sim OK (identity Aff layer) | 5,886 / 19,140 | 0.011 s | n/a (SAT) |
| V2 single Toffoli on 64 states, k=0 | UNSAT | (val_toffoli64_k0) | 0.009 s | verified |
| V2 single Toffoli on 64 states, k=1 | SAT, decode + sim OK | 16,056 / 60,403 | 0.059 s | n/a (SAT) |
| V3 42-point controlled ×4 mod 21, k=0 | UNSAT | 4,038 / 13,068 | 0.007 s | verified |

Independent linear-algebra check (also MEASURED): the 42-point map is not affine over GF(2). f(0)=0 and identity on the bit-5=0 slice would force A e₅ = (4v mod 21) ⊕ v for every v in 0..20, but those 21 values are not constant. So k=0 UNSAT is expected.

## Item 2 bottom-up k loop — MEASURED so far

Current driver PID: **1464930** (started 2026-12-03 14:08:16 ET after a binary-DRAT restart; original driver 1463432 started 14:05:58 ET).
Billed solver wall so far: **16.517 s** (k=0 + k=1). Remaining cap: **7,183.5 s**.
If k=2 uses the rest of the budget, expected finish **about 4:08 PM ET** (14:08:16 + 7,183 s ≈ 16:07:59 ET). If k=2 finishes earlier, the driver continues to k=3, … and still stops by that time, or at the first SAT, or before k=40.

An aborted ASCII k=2 attempt ran ~93 s (not added to billed_s in `summary.json`; disclosed here). Official k=0 and k=1 artifacts were kept.

| k | status | solver wall (billed) | cert verified | vars / clauses | claim |
|---|--------|----------------------|---------------|----------------|-------|
| 0 | UNSAT | 0.008 s | yes (drat-trim `s VERIFIED`, 0.0 s) | 4,038 / 13,068 | no circuit with exactly 0 Toffolis |
| 1 | UNSAT | 16.509 s | yes (drat-trim `s VERIFIED`, 15.286 s) | 10,908 / 41,263 | no circuit with exactly 1 Toffoli |
| 2 | **running** (binary DRAT) | — | — | 17,778 / 69,458 | not finished; if this hits the cap → unknown, not a bound |

Highest proven lower bound so far: **at least 2 Toffolis** (at most 1 is ruled out). k=2 is not a bound yet.

Whether k=40 is reachable in this 2-hour budget: **no, not in this run (MODELED from the early steps)**. k=0 was instant; k=1 took 16.5 s; k=2 was still unfinished after ~93 s in the aborted ASCII attempt and is now using essentially the entire remaining budget. The driver will not start k=40 in stage 1.

Live files: `results/summary.json`, `results/k000.json`, `results/k001.json`, `logs/driver.stdout`, `results/driver.pid`.

## Item 3 — see `item3/ITEM3_RTOF_REPORT.md`

Gidney ×4: 6 of 41 Toffolis are case (a) undo pairs (none case b). Block 249 two-qubit gates; full circuit **2,243** vs 2,405 (save 162, MODELED 9-block lift). 42-point phases exact (MEASURED).
A1: 8 case (a), 0 case (b). Block 241; full **2,171** vs 2,405 (save 234) and vs 2,387 (save 216).
Gidney's post does not mention relative-phase Toffolis / Margolus and counts 6 entangling gates per Toffoli.
