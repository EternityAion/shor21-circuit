# Item 3 — relative-phase Toffolis in the ×4 mod 21 block

Date: 2026-12-03. Work folder: `research/shor21_2026-12-01/sat_stage1_2026-12-03/`.
No long compute. Exact statevector check on the 42 spec points, both control values.

RTOF used: the lab Margolus 3-CNOT from `research/shor21_plan_2026-11-30/code/s4_native_compile.py`:
Ry(π/4) t, CNOT(b,t), Ry(π/4) t, CNOT(a,t), Ry(−π/4) t, CNOT(b,t), Ry(−π/4) t.
Inverse = reversed conjugate-transpose. 3 CNOTs vs 6 for a textbook Toffoli.

A gate is counted only if (a) it is paired with its own undo (RTOF + inverse, phases cancel on the 42 points), or (b) a lone RTOF's leftover phase falls only on basis states the 42 trajectories never reach at that position. A leftover phase that differs between control-off and control-on is not allowed. Gates fitting neither case are not counted.

## Gidney ×4 block (`block_x4()`, 41 Toffoli + 21 CNOT + 8 X) — MEASURED

Case (a): 3 undo pairs, 6 Toffolis. 42-point unitary with those six replaced (fwd then inverse) is exact (max amplitude loss 7.5e-15, max relative-phase deviation 2.9e-15; control-off vs control-on do not disagree).

| pair | gate i | gate j | Toffoli (a,b,t) | case |
|-----:|-------:|-------:|-----------------|------|
| 1 | 41 | 49 | (5, 1, 3) | (a) undo pair |
| 2 | 57 | 59 | (3, 2, 5) | (a) undo pair |
| 3 | 66 | 68 | (5, 3, 4) | (a) undo pair |

Case (b): 0 of the remaining 35 Toffolis. Every unpaired Toffoli failed the lone-RTOF 42-point check: leftover phase is not constant on the 42 reachable pre-states. 23 of 35 also have a leftover phase that differs between control off and control on (forbidden). Combined substitution (the 6 case-(a) gates only) remains exact on all 42 points.

Block two-qubit count: 21 + 3×6 + 6×35 = **249** (was 21 + 6×41 = 267 under the 6-CNOT convention).

## A1 Dec 1 block (41 Toffoli + 19 CNOT + 8 X) — MEASURED, comparison

Case (a): 4 undo pairs, 8 Toffolis. 42-point unitary exact (loss 7.4e-15, rel-phase 3.3e-15; no control disagreement).

| pair | gate i | gate j | Toffoli (a,b,t) | case |
|-----:|-------:|-------:|-----------------|------|
| 1 | 13 | 16 | (2, 0, 4) | (a) undo pair |
| 2 | 39 | 48 | (5, 1, 3) | (a) undo pair |
| 3 | 56 | 58 | (3, 2, 5) | (a) undo pair |
| 4 | 64 | 66 | (5, 3, 4) | (a) undo pair |

Case (b): 0 of 33 remaining. Same failure modes as above. Combined substitution exact on all 42 points.

Block two-qubit count: 19 + 3×8 + 6×33 = **241** (was 19 + 6×41 = 265).

## Full Shor-21 two-qubit count — MODELED lift

Formula (same arithmetic as the 2,405 / 2,387 convention): full = 2 + 9 × block_2q. This assumes the same replacement in every ×4 / ×16 block. Not a re-simulation of the 9-block circuit.

| circuit | block 2q | full 2q | vs Gidney 2,405 | vs A1 cleanup 2,387 |
|---------|---------:|--------:|----------------:|--------------------:|
| Gidney ×4, 6 case-(a) RTOF | 249 | **2,243** | −162 | n/a (Gidney block still has 21 CX) |
| A1 ×4, 8 case-(a) RTOF | 241 | **2,171** | −234 | −216 |

The −162 on the Gidney block is exactly 6×3 saved CNOTs × 9 blocks. The −216 on A1 vs 2,387 is exactly 8×3 × 9.

## Does Gidney's post already use or mention relative-phase Toffolis?

Primary source: local copy of https://algassert.com/post/2500
`research/shor21_plan_2026-11-30/sources/algassert_post_2500.html`
sha256 `7d0d2aa17c6c9b852e2f4afb6c44312cb0251a418249a9766606ef5e0757e864`.

No. The post does not mention “relative-phase Toffoli” or “Margolus”. It counts the factoring-21 circuit with a textbook 6-entangling-gate Toffoli:

> “In case you lost count: this circuit has 191 cnot gates and 369 Toffoli gates, implying a total of 2405 entangling gates.”

> “The best conditionally-multiply-by-4-mod-21 circuit that I know is the one being used in the diagram above, and it uses 41 Toffolis.”

CPHASE appears only in the factoring-15 comparison, not as a relative-phase Toffoli on the ×4 block:

> “This factoring-15 circuit has 6 two-qubit entangling gates (a mix of CNOT and CPHASE gates). It also has 2 Toffoli gates, which each decompose into 6 two-qubit entangling gates. So there’s a total of 21 entangling gates in this circuit.”

Machine-readable results: `item3/rtof_analysis.json`.
