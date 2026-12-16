# SAT model: k Toffolis and free CNOT/X layers

Stage 1, Dec 3 2026. The encoding is exact for the model below. Solver outcomes are MEASURED; comments about group generation are standard algebra (cited in outline).

## Circuit shape

A circuit with exactly k Toffolis is

    L0 , T1 , L1 , T2 , ... , Tk , Lk

- Each Ti is a Toffoli with **positive** controls on **any 3 distinct** of the 6 lines (60 placements: choose the target, then the two controls among the remaining 5). No negated controls, no helpers, no relative-phase Toffolis in this search.
- Each Li is a **free** affine-linear reversible map over GF(2)^6: x ↦ A x + b with A invertible 6×6 and b a 6-bit constant. CNOT and X counts are **not capped**.

## Why a free CNOT+X layer is exactly Aff(6,2)

- An X on line i is translation by the unit vector e_i.
- A CNOT with control c and target t is the transvection I + E_{t,c} (it adds bit c into bit t). The transvections generate SL(n,2).
- Over GF(2) the only nonzero scalar is 1, so GL(n,2) = SL(n,2). Hence the CNOT gates generate every invertible 6×6 matrix, and CNOT+X generate the full affine group Aff(6,2) = {x ↦ Ax+b : A ∈ GL(6,2), b ∈ GF(2)^6}.
- Conversely, every CNOT+X circuit is a composition of affine invertible maps, hence itself one affine invertible map.

So "any CNOT+X circuit as a layer" and "any (A,b) with A invertible" are the same set of maps. The SAT encoding uses the (A,b) form, and forces invertibility by exhibiting a right inverse A·Ainv = I (over a field, a right inverse is the inverse).

## Spec

6 lines, no helpers, control on line 5. The **42-point** spec only:

- control 0: identity on values 0..20
- control 1: v ↦ 4v mod 21 on values 0..20
- the control line is part of the 42 outputs, so it is restored on those points
- codes 21..31 are don't-cares (not constrained)

## "At most k"

Each SAT instance is **exactly k** Toffoli slots (each slot is a real Toffoli, not an identity). "No circuit with at most K Toffolis exists in this model" means the instances k = 0,1,...,K are all UNSAT with a **verified** DRAT certificate. That is monotone: a Toffoli is not an affine map, so an extra Toffoli cannot be absorbed into a neighboring free layer and dropped for free. A circuit that uses fewer than k Toffolis is a solution of a smaller instance. Bottom-up running therefore builds the lower bound one step at a time. A step that hits the time cap is **unknown**, not a lower bound.

## What this model does not cover

Negated controls, relative-phase Toffolis, measurement-based uncomputation, helper qubits, approximate equality, T-count / Clifford+T, and any bound on CNOT depth other than "whatever Aff(6,2) can do in one layer between Toffolis."
