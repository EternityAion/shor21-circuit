# Attribution

Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.
Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.
Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.

---

# Undo pairs in the Dec 1 A1 ×4 block

Source (read-only, unchanged): `sources/s4_dontcare_search_run1.json`
best_circuit, 68 NCT gates: 41 Toffoli + 19 CX + 8 X. Lines: 0–4 = val0–val4, 5 = ctrl.

Pairing rule: Toffoli i is paired with the next identical Toffoli j such that no intervening gate has its target in {a, b, t}. The first of the pair is replaced by the forward Margolus relative-phase Toffoli (3 CNOT); the second by that gate's inverse. For this Margolus sequence (Ry(π/4) t, CNOT(b,t), Ry(π/4) t, CNOT(a,t), Ry(−π/4) t, CNOT(b,t), Ry(−π/4) t) the formal inverse (reversed conjugate-transpose) is the same gate list.

## ×4 block (A1 as stored) — 4 pairs, 8 Toffolis

| pair | NCT index i (forward) | NCT index j (inverse) | Toffoli (a, b, t) |
|-----:|----------------------:|----------------------:|-------------------|
| 1 | 13 | 16 | (2, 0, 4) |
| 2 | 39 | 48 | (5, 1, 3) |
| 3 | 56 | 58 | (3, 2, 5) |
| 4 | 64 | 66 | (5, 3, 4) |

The other 33 Toffolis are not in an undo pair and stay exact (ccx, or a Nielsen-Chuang 6-CNOT decomposition in the fully decomposed files).

## ×16 blocks

Every ×16 block is the gate-reverse of the A1 ×4 block (X, CX, and CCX are each their own inverse, so reversing the NCT list is the inverse circuit). This is the same relation as in Gidney's factor21.qasm (k even, constant 16, is the exact gate-reverse of the k=1 ×4 block, with the control line relabelled). The same four undo pairs are present after reversal:

| pair | NCT index i (forward) | NCT index j (inverse) | Toffoli (a, b, t) | origin in the ×4 list |
|-----:|----------------------:|----------------------:|-------------------|-----------------------|
| 1 | 1 | 3 | (5, 3, 4) | ×4 64 / 66, reversed |
| 2 | 9 | 11 | (3, 2, 5) | ×4 56 / 58, reversed |
| 3 | 19 | 28 | (5, 1, 3) | ×4 39 / 48, reversed |
| 4 | 51 | 54 | (2, 0, 4) | ×4 13 / 16, reversed |

In the reversed block, the first of each pair is again the forward RTOF and the second is the inverse, which is the dagger of the compiled ×4 pair (phases still cancel). No ×16 block lacked these pairs; all four were applied in every ×16 slot.

## Full-circuit placement

k = 0: ×2, two CX, no Toffoli (unchanged).
k = 1, 3, 5, 7, 9: ×4 = A1 with the four pairs above.
k = 2, 4, 6, 8: ×16 = A1 reversed with the four reversed pairs above.
Control of block k is `exp{k}`; value lines are `val0..val4`.
