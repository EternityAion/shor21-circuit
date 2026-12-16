# Shor-21 Plan Review (S1 to S8)

**For:** Sterling Delano IV. **From:** Eternity Lab. **Date:** Mon Nov 30, 2026 (ET). **Brief:** t1122u.

**Scope:** research, simulation and analysis only. No quantum jobs, vendor API calls, sign-ups, registrations, purchases, publication or contact. The plan file and all records are unchanged; proposed edits are in `PROPOSED_PLAN_EDITS.md`. Everything is in `/workspace/eternity-qjr/research/shor21_plan_2026-11-30/` and on Drive under Quantum Lab / Shor-21 Plan 2026-11-30.

## Labels used

- **A**: peer-reviewed, or a primary source we checked ourselves (for example Gidney's QASM file, which we re-simulated).
- **B**: credible secondary source, vendor claim or author blog statement we could not verify.
- **C**: preprint or unverified.
- **MEASURED**: our own exact computation or our own records (gate counts, exact simulations, transpiler output, our calibration snapshots).
- **MODELED**: depends on an assumed physical or cost model (noise, shots, runtimes, HQC).

## Summary

| Task | Outcome | Labels | Call |
|---|---|---|---|
| S1 | Gidney's circuit reproduced exactly: 191 CNOT + 369 Toffoli = 2,405 (6 per Toffoli), 15 qubits, base 2, order ×2, ×4, ×16, ×4, ×16, ×4, ×16, ×4, ×16, ×4. Nine blocks of 41 Toffolis; the ×2 block is 2 CNOTs. Output distribution matches ideal Shor to 2e-14. | A, MEASURED | Done |
| S2 | Honesty rule drafted (Section 1 + R1 to R4), plus 6 proposed clarifications, including an operational "constant-swap" join test. | Draft | Needs GO to timestamp |
| S3 | All numbers reproduced: 0.31884, 0.013672, 0.0000167, 74.9% vs 57.8%, 14.5% vs 33.1%. One definitional flag on the 14.5% figure. | MEASURED | Done |
| S4 | **Negative result on the main target:** no conditional ×4 mod 21 below 41 Toffolis found. Bounded search found **41 Toffolis + 19 CNOTs** (Gidney: 21), so 2,387 in Gidney's convention, 18 fewer than 2,405 (0.7%). Join Toffoli savings exist but **fail Section 1's test** (banned). Helios-native compilation gives **1,910** two-qubit gates (vs 2,405), phases verified. | MEASURED | Stage A met only in the letter (−18 gates). In spirit, not met |
| S5 | Realistic Helios model: the signal survives gate noise. Transport leakage dominates and is the key unknown. Central model: candidate needs about **551 kept shots per arm, about 12,300 fired in total** (Gidney baseline: 696 and 28,100). Pessimistic transport model: no signal. IBM with routing: **out of reach** (4,592 CZ). | MODELED (params A/B) | Emulator: **yes, request after GO**. Partner: **conditional GO** (threshold below) |
| S6 | Component test plan: 42 inputs × 1,000 shots + coherence check = 50,000 shots on IBM ibm_fez, about 25 s (cap 60 s), December 2026. | MODELED | Needs GO |
| S7 | No honest Shor-21 claim since Oct 21, 2026. Tianyan-176 (Nov 10) is compiled. A Zenodo preprint (Oct 28) ran an honest ×16 mod 21 block on IBM but claims no factoring. Section 2 trigger **not met**. **Correction:** Li et al. 2506.15633 **is now published in Science** (Sep 17, 2026). | A/B/C | Section 2 text needs one fix |
| S8 | Proposed edits written (Row 8, Sections 1 and 2, honest-risk line, Stage C routes). | n/a | Needs GO |

## S1. Rebuilding Gidney's circuit

Source: `factor21.qasm` from https://algassert.com/post/2500 (downloaded Nov 30, 2026; sha256 `1349167dc4e60e4df6f4687b1e4e09550dfc2ba140076400e05a847f69739068`). Code: `code/s1_rebuild_gidney.py`, `code/revsim.py`. Data: `data/s1_gidney_rebuild.json`.

| Check | Gidney (post) | Our rebuild |
|---|---|---|
| CNOT | 191 | 191 (2 in the ×2 block + 9 × 21) (A, MEASURED) |
| Toffoli | 369 | 369 = 9 × 41; the ×2 block has 0 (A, MEASURED) |
| Entangling at 6 per Toffoli | 2,405 | 191 + 6 × 369 = 2,405 (MEASURED) |
| Base and constants | 2; 2, 4, 16, 4, 16, ... | g^(2^k) mod 21 = 2, 4, 16, 4, 16, 4, 16, 4, 16, 4, and every block implements its constant (MEASURED) |
| Qubits | 15 | 5 value + 10 exponent, no ancillas. The ×4 block uses its own control qubit as scratch and restores it (MEASURED) |
| Inverse QFT | not stated in post | semiclassical: 10 measurements + 45 classically controlled phases (MEASURED) |

Further checks (MEASURED):
- Each ×4 block is correct on all 21 inputs (0 to 20) with control 0 and 1, and restores the control. On the unused codes 21 to 31 it is a valid permutation (28→30→29→28 when control = 1). Using these "don't care" codes is allowed.
- The ×2 block is a controlled XOR of 3 and is correct only for input 1, which is the allowed first-multiplication shortcut.
- Every ×16 block is the exact gate-reverse of the ×4 block (allowed by Section 1). Every later ×4 block is identical to the first.
- A full state-vector simulation (2^15 amplitudes, deferred-measurement form) reproduces the ideal base-2 Shor distribution (total-variation distance 2.5e-14, after the bit-reversal readout mapping).

**Verdict:** reproduced exactly, not approximated.

## S2. Honesty rule (pre-registration draft)

Full draft: `S2_HONESTY_RULE_PREREG_DRAFT.md`. It contains Section 1 verbatim (final version, with "(when ×16 is built as its reverse)") plus:
- **R1**: state-vector verification on all 21 inputs × control 0/1, including phases (same phase on all 42 cases up to one global phase) and clean ancillas.
- **R2**: only the first multiplication may use its known input (1). Nothing may be restricted to {1, 2, 4, 8, 16, 11}.
- **R3**: counts reported as Toffoli + CNOT (Gidney's convention) and as Helios-native 2Q gates, listing every relative-phase Toffoli and every measurement-based uncomputation.
- **R4**: prepared for a private timestamp (embargoed OSF). Draft only.

**Proposed clarifications (Sterling decides):**
- **C1, constant-swap test:** a join saving is allowed only if a generic optimizer still finds it when the next block is swapped for a different constant (×4 then ×4, or ×16 then ×16). This makes Section 1's test mechanical. See S4.
- **C2:** no use of a multiplier's order (for example conditional ×4 as P^c with P^3 = I; the order of 4 is 3, half the period).
- **C3:** fixed binary (or another standard, N-generic) value encoding. The value register is never measured, so an encoding aligned with the 3-cycles of ×4 would make multiplication nearly free while encoding the period. This loophole is not covered by Section 1 as written.
- **C4:** the generator receives only N and g (it may compute g^(2^k) mod N and modular inverses), never 3, 7 or 6.
- **C5:** controls are built by the same generator (base 8 excluded).
- **C6:** publish the generator, QASM, hashes and verifier.

## S3. Statistical test (pre-registration draft)

Full draft: `S3_STATS_TEST_PREREG_DRAFT.md`. Code: `code/s3_stats.py`, `code/s3_pp_variants.py`. Data: `data/s3_*.json`.

| Number | Brief | Ours (MEASURED, exact) | Agree? |
|---|---|---|---|
| Ideal lobe mass, 14 bins (y = 168 to 174, 850 to 856) | 0.319 | 0.31884 | Yes |
| Random baseline | 0.0137 | 14/1024 = 0.013672 | Yes |
| Base-4 control lobe mass | 0.00002 | 0.0000167 | Yes (rounds to 0.00002) |
| Control (i) lobes | dark | 0 exactly | Yes |
| Factors found: random vs perfect | 75% vs 58% | 74.9% vs 57.8% | Yes |
| Order recovery: random vs perfect | 14.5% vs 33% | 14.5% vs 33.1% | Yes, with a flag |

**Flag:** 14.5% counts any convergent denominator r < 21 with 2^r ≡ 1 (r = 6, 12 or 18, so any multiple of the order). Requiring exactly r = 6 gives 7.8% for random numbers versus 33.1%. The post-processor that reproduces 75%/58% tries every convergent denominator. A "last convergent only" variant gives 31.3% vs 49.6%. Either way, random input beats a perfect quantum computer on "factors found", which confirms Gidney's warning (B: algassert.com/post/2601).

**Pass rule (draft):** a one-sided 5-sigma excess of the lobe fraction over (1) 14/1024, (2) control (i) and (3) control (ii), all on the same device and session, with shots, bins, qubits and any leakage post-selection fixed in advance and applied equally to all arms.

**New finding (MODELED):** under realistic noise, the base-4 control's lobe mass is **0.016 to 0.026**, *above* the random baseline 0.0137. Noise puts structure into the lobes. The matched control, not the random baseline, is the binding test, which supports Sterling's three-way pass rule. The first-pass table (vs random only) understates shots by about 3x (S5).

## S4. Stage A attempt

| Candidate | How found | Toffoli / CNOT per ×4 block | Whole circuit, Gidney convention | Helios-native 2Q | Verified (S2) |
|---|---|---|---|---|---|
| Gidney (baseline) | Shutty & Madhuk computer search (B: Gidney post) | 41 / 21 | 2,405 | 2,405 (6-CNOT Toffoli) | Yes (MEASURED) |
| **A1: Gidney block, 2 CNOTs removed** | bounded search (stochastic reordering + exhaustive optimal 3-line resynthesis) | **41 / 19** | **2,387** | 2,387 | Yes, all 42 cases, ancilla-free (MEASURED) |
| **A2: A1 compiled for Helios** | general compilation: Sleator–Weinfurter 5-gate Toffoli + 3 relative-phase (Margolus) pairs per block | 41 / 19 (logical) | 2,387 | **1,910** | Yes, unitary simulation incl. phases on all 42 cases; full 15-qubit distribution exact (MEASURED) |
| Textbook modular multiplier (VBE/Beauregard structure, Cuccaro adders) | general arithmetic construction, built and verified | 625 / 1,374 | 5,625 Toffoli (9 × 625) | n/a | Yes, 15 clean ancillas (MEASURED) |
| Draper/Beauregard QFT-adder multiplier | general construction, estimated only | about 2,500 to 3,000 2Q gates per block | n/a | n/a | Not built (MODELED, C) |
| Table lookup + measurement-based uncompute (Babbush 2018; Berry 2019; Gidney 2019 tricks) | general construction, estimated only | about 79 Toffoli (63 lookup + about 16 phase-fixup) | n/a | n/a | Not built (MODELED, B formulas) |

**Search effort (MEASURED):** 7 workers × 10 minutes, about 2.86 million rewrite iterations from Gidney's block. Every iteration was verified on all 42 cases. Plus a generic Toffoli-merge rule and 300 randomized peephole passes. Best: 41 Toffolis, 19 CNOTs. **Negative result: we did not beat 41 Toffolis.** An exhaustive search at 40 Toffolis is far beyond hours of compute (Gidney credits expensive searches for 41).

**Relative-phase Toffolis (S2 R3 disclosure):** A2 uses 54 relative-phase Toffolis (6 per block, in compute/uncompute pairs whose phases cancel; checked by unitary simulation) and 315 exact 5-gate Toffolis. It uses no measurement-based uncomputation. Native count: 173 CNOT + 54 × 3 + 315 × 5 = 1,910.

**Joins (small target), constant-swap test (MEASURED, `data/s4_joins.json`):**

| Join | Toffolis saved by a generic optimizer | Survives constant swap? | Section 1 status |
|---|---|---|---|
| ×4 then ×16 (mirror) | 1 | No (×4 then ×4: 0) | **Banned** |
| ×16 then ×4 (mirror) | 1 | No (×16 then ×16: 0) | **Banned** |

The 8 Toffolis available at Gidney's joins all come from the mirror structure (×16 is the reverse of ×4, which works because 4 × 16 ≡ 1). They fail the test, so we **did not use them**. No honest Toffoli saving at the joins was found.

**Honest reading:** A1 meets "fewer gates than Gidney's" by 18 CNOTs (0.7%). That is a cleanup, not a better multiplier, and we would not present it as beating Gidney's construction. A2's 21% cut in native 2Q gates is a compilation choice that anyone could apply to Gidney's file, so it is **not a new circuit result**. It matters for Stage B, though.

## S5. Stage B: realistic Helios noise model

**Published Helios parameters used:**
- 2Q avg infidelity 7.9e-4, incl. 2.4e-4 leakage (A: Nature s41586-026-10676-4; arXiv:2511.05465).
- 1Q 2.5e-5 (A).
- SPAM 4.8e-4 (A, arXiv; Nature: 3.3e-4).
- Transport-idle memory error per depth-1 time: linear 5e-4, of which 4.0e-4 is leakage, plus quadratic 7e-5 (A).
- Depth-1 time 55 ms for 98 qubits; batches of up to 16 qubits (A).
- Data sheet typical/max (B): https://docs.quantinuum.com.

**Model (our assumptions, MODELED):**
- **Noise channels:**
  - 2Q gate: depolarizing (non-leakage part), plus leakage.
  - 1Q gate: depolarizing.
  - Readout: bit flips that also corrupt the feed-forward.
  - Memory: Z dephasing plus leakage per qubit per sequential 2Q step, scaled by **s**, the fraction of a full depth-1 transport per step. The scenarios use s = 0, 1/20, **1/6 (central: one 16-qubit batch out of about 6 per 98-qubit layer)** and 1.
- **Leakage:** heralded by end-of-circuit ternary measurement and discarded, except in the pessimistic case (s = 1, unheralded).
- **Coherent case:** ZZ over-rotation δ = 0.022 rad on every RZZ (1e-4 infidelity per gate, coherent).
- **Simulation:** full 15-qubit state-vector trajectories (1,050 per point, conditioned on at least one error event, plus the exact no-error branch). A repeat with new seeds moved lobe masses by ≤ 0.004.
- **Depth assumption:** the circuit is treated as fully serial, but the true ASAP 2Q depth is 86 to 89% of the gate count, so this assumption is slightly pessimistic.
- **Code and data:** `code/s5_helios_noise.py`, `data/s5_*.json`.

**Sterling's first pass, reproduced (MODELED, `data/s5_shots.json`):**

| Gates | e = 7.9e-4 | e = 1.0e-3 | e = 1.5e-3 |
|---|---|---|---|
| 2,405 (brief) | ~380 | ~920 | ~8,700 |
| 2,405 (ours, vs random) | 375 | 922 | 8,665 |
| 2,405 (ours, per arm vs matched base-4 control) | 1,185 | 2,488 | 18,361 |
| 1,800 (brief) | ~160 | ~320 | ~1,600 |
| 1,800 (ours, vs random) | 164 | 315 | 1,579 |
| 1,910 (A2, vs random / per arm vs control) | 190 / 692 | 382 / 1,202 | 2,141 / 5,153 |

The first-pass numbers are reproduced. **Difference flagged:** the pass rule needs the matched control too, which roughly triples the shots per arm, and there are three arms.

**Realistic Helios table (MODELED):** kept = shots per arm after leakage post-selection. Total fired covers signal + base-4 control (both post-selected) + control (i). HQC uses Quantinuum's H-series formula 5 + C(N1q + 10·N2q + 5·Nm)/5000 (B), with Nm = 30.

| Circuit | Scenario | Lobe (base 2) | Lobe (base 4) | P(no leak) | Kept per arm | Total fired | HQC est. |
|---|---|---|---|---|---|---|---|
| Gidney, 2,405 | gates + SPAM only (s = 0) | 0.137 | 0.018 | 0.56 | 395 | 1,801 | 10,000 |
| Gidney | optimistic s = 1/20 | 0.122 | 0.020 | 0.27 | 502 | 4,181 | 23,100 |
| Gidney | **central s = 1/6** | 0.102 | 0.021 | 0.05 | 696 | **28,146** | 155,700 |
| Gidney | pessimistic s = 1, unheralded | 0.0137 (= random) | n/a | n/a | no signal | infinite | n/a |
| A2, 1,910 | gates + SPAM only | 0.163 | 0.016 | 0.63 | 293 | 1,218 | 4,800 |
| A2 | optimistic | 0.154 | 0.018 | 0.36 | 335 | 2,214 | 8,700 |
| A2 | **central** | 0.126 | 0.026 | 0.09 | **551** | **12,321** | **48,300** |
| A2 | central + coherent ZZ | 0.092 | 0.026* | 0.09 | 1,007 | 22,507 | 88,300 |
| A2 | pessimistic | 0.0137 (= random) | n/a | n/a | no signal | infinite | n/a |

\*central base-4 value reused. Control (i) lobe mass is about 1.5e-6 in every scenario (dark).

**Reading (MODELED):**
- Gate errors alone leave a strong signal. The realistic Pauli model keeps more signal than global depolarizing assumes (0.137 vs 0.059 at 2,405 gates).
- Transport-induced leakage on 15 qubits over about 2,000 sequential steps is the deciding factor. It ranges from harmless (s ≤ 1/20) to fatal (s = 1). Published specs cannot pin s for this circuit shape.
- Coherent ZZ error at 1e-4 per gate nearly doubles the shots. Randomized compiling should be part of any run plan.

**Calls:**
- **Quantinuum emulator: YES, worth requesting (after your GO).** It is the only way to resolve the transport and leakage scaling (s) and the true HQC cost before asking a partner for time. Access terms and price are not public to us (unknown).
- **IBM with routing: out of reach (confirmed).** Gidney's arithmetic transpiles to **4,592 CZ** on ibm_fez heavy-hex (FakeFez snapshot, best of 4 seeds, depth 12,600; MEASURED). With our recorded median CZ error 2.26e-3 (ibm_fez snapshot, Nov 21; MEASURED), gate-only F ≈ 3e-5 (MODELED), which needs more than 10^9 shots. IQM Garnet is worse: 4,102 CZ at 5.1e-3, F ≈ 7e-10.
- **Go/no-go threshold for seeking a hardware partner (proposed):** **GO** if the emulator (or the central model, if the emulator is unavailable) shows ≤ **1,000 kept shots per arm** and ≤ **15,000 fired shots** across all three arms. **NO-GO** above 50,000 fired shots, or if the emulator implies s ≥ 1/3. In between: optimize first (randomized compiling, leakage-detection gadgets, fewer native gates). Today: **A2 passes in the central model (551 / 12,321). Gidney as published does not (696 / 28,146). Pessimistic transport fails both.** So: **conditional GO, gated on the emulator.**

## S6. Component test (proposal only, nothing submitted)

| Item | IBM ibm_fez (recommended) | IQM Garnet (optional replicate) |
|---|---|---|
| Circuit | Gidney's controlled ×4 mod 21 block (6 qubits). Inputs x = 0 to 20 × control 0/1 = 42 circuits, prepared with X gates, all 6 qubits measured | same |
| Transpiled size | 478 CZ, depth 1,363 (FakeFez, MEASURED) | 420 CZ, depth 1,233 (our Nov 30 Garnet topology, MEASURED) |
| Primary metric | Truth-table fidelity F_TT = mean over 42 inputs of P(correct 6-bit output). Random baseline 1/64 = 0.0156. Pass: F_TT − 1/64 ≥ 5 sigma | same |
| Phase witness | x = 0 (fixed by any multiplier, so constant-agnostic), control in \|+⟩, control read in the X basis; ideal P(+) = 1. Two circuits × 4,000 shots | same |
| Expected F_TT | ≤ 0.34 (gate-only bound at 2.26e-3 per CZ; decoherence lowers it) (MODELED) | ≤ 0.11 (5.1e-3 per CZ) (MODELED) |
| Shots | 42 × 1,000 + 2 × 4,000 = **50,000** | 42 × 800 + 2 × 4,000 = **41,600** |
| Time / credits | about 25 s estimated (our GHZ-16 job: 298,528 shots in 80 s), **hard cap 60 s (1.0 min)** of 9,688 s | about 17 to 24 billed s ≈ **8.5 to 12 credits**, **hard cap 12 credits** (= day cap). December cap 40 is already planned for GHZ-14 |
| Allocation and month | IBM 180-min promo pool, **December 2026**. One pool, no monthly expiry; ends **Oct 25, 2027, 9:54 AM ET** | Referral credits (about 146 to 176 left; last read 176.00 on Nov 28), **January 2027**, before expiry about **Feb 18 to 19, 2027** (90 days from Nov 20/21; unconfirmed on dashboard) |

This would be a component benchmark, not a first. A Zenodo preprint (C, Oct 28, 2026) already ran a controlled ×16 mod 21 on ibm_kingston (585 CZ) under pre-registered rules. The IQM Starter 30 credits expire tonight (Nov 30). No use is proposed for them; that needs a GO that cannot come in time.

## S7. News scan (Oct 21 to Nov 30, 2026)

| Item | Date | What it is | Label | Meets our rule? |
|---|---|---|---|---|
| G. Li et al., IEICE ELEX 23(21), "Shor N=21 on Tianyan-176 via Fredkin gate synthesis" | Nov 10, 2026 | Compiled circuit, 6 qubits, 19 two-qubit gates | A (peer-reviewed); "compiled" per its own abstract | **No** (compiled; also a platform we don't touch) |
| "False witnesses for small Shor experiments" (Zenodo 10.5281/zenodo.23731577) | Oct 28, 2026 | Honest controlled ×16 mod 21 on ibm_kingston, ≥3.2σ and ≥4.9σ vs false witnesses; full N = 21 circuit at noise floor; "no factorization is claimed" | C (preprint) | No factoring claim. Relevant precedent for S6 |
| Sci. Rep. s41598-026-69823-6 | Oct 9, 2026 | Explicit multiplications only for Fermat-structured N (51, 85, 255, 771) | A | Not N = 21; not general |
| qdaycountdown.com records tracker | last reviewed Oct 21, 2026 | Still lists 15 as the honest record; 21 runs excluded as compiled | B | n/a |
| arXiv:2611.26605 (ancilla-free multiplication) | Nov 2026 | Theory, mod powers of 2 | C | Watch item for Stage A |

**Section 2 trigger:** not met (B/C). Quantinuum (Oct 19, 2026, B; arXiv:2610.24077, C) reported a distance-7 color-code logical memory on Helios. That is one logical qubit's memory, not a cloud service with logical Toffoli depth for 369 Toffolis + 191 CNOTs. Secondary trackers report no customer service with that depth (B).

**Correction to Section 2 (A):** Li, Bao, Peper, Li and Thompson **is published**: *Science* 393(6817):1213–1216, Sep 17, 2026, DOI 10.1126/science.adz9952 (Crossref checked Nov 30). The journal title is "Fast, continuous, and coherent atom reloading in a neutral-atom qubit array". The paper itself reports 7.3×10^4 atoms/s. We could not verify the APS 2026 talk or the DAMOP 2026 claims (C). A proposed corrected sentence is in `PROPOSED_PLAN_EDITS.md`. Your Section 2 text is otherwise placed verbatim.

## S8. Proposed plan edits

See `PROPOSED_PLAN_EDITS.md`. In short:
1. Row 8: add Gidney's count breakdown and our Stage A result.
2. Place Sections 1 and 2 verbatim, with one flagged correction to Section 2 (Level C → A, published in Science).
3. Honest-risk line: your wording plus the transport-leakage qualifier.
4. Stage C routes (research only, no contact):
   - DOE QCUP at Oak Ridge: the PI must be faculty or staff at an institution, so this needs an academic partner (B, OLCF FAQ).
   - Quantinuum Startup Partner Program: complimentary access for eligible startups, Helios included (B, vendor page).
   - Unitary Foundation microgrant: $4,000 (B, unitary.foundation).
5. A related correction to WORLD_RECORD_DIRECTIONS.md: its "keeps a clear signal under Helios-class noise" line holds only if transport leakage is moderate.

## Sources

- Gidney, "Why haven't quantum computers factored 21 yet?" (Aug 30, 2025) and factor21.qasm: https://algassert.com/post/2500
- Gidney, "The predictable failure of the QDay Prize" (Apr 25, 2026): https://algassert.com/post/2601
- Helios: https://arxiv.org/abs/2511.05465 ; https://www.nature.com/articles/s41586-026-10676-4 ; https://docs.quantinuum.com/systems/user_guide/hardware_user_guide/performance_validation.html ; HQC: https://learn.microsoft.com/en-us/azure/quantum/pricing and https://docs.quantinuum.com/systems/trainings/helios/getting_started/costing.html
- Li et al.: https://arxiv.org/abs/2506.15633 ; https://doi.org/10.1126/science.adz9952
- Tianyan-176 N = 21: https://doi.org/10.1587/elex.23.20260366 ; False witnesses: https://doi.org/10.5281/zenodo.23731577 ; Sci. Rep.: https://www.nature.com/articles/s41598-026-69823-6 ; qdaycountdown: https://qdaycountdown.com/trackers/quantum-records/
- Quantinuum Oct 19, 2026: https://ir.quantinuum.com/news-releases/news-release-details/quantinuum-breaks-error-correction-world-record-10x-validating ; arXiv:2610.24077
- Stage C routes: https://www.olcf.ornl.gov/olcf-resources/compute-systems/quantum-computing-user-program/qcup-faqs/ ; https://www.quantinuum.com/startup-partner-program ; https://unitary.foundation/
- Constructions: Smolin, Smith, Vargo, arXiv:1301.7007 (Nature 2013); Beauregard, arXiv:quant-ph/0205095; Cuccaro et al., arXiv:quant-ph/0410184; Babbush et al., arXiv:1805.03662; Berry et al., arXiv:1902.02134; Gidney, arXiv:1905.07682; Barenco et al. 1995 (Margolus / relative-phase Toffoli); Sleator & Weinfurter 1995.
- Our records: IBM usage `job_record.free_quantum_budget_2026-11-30.json`; IBM CZ errors `weekly/2026-11-21/calibration_snapshot_ghz20_plain_submit_time.json`; IQM `iqm/2026-11-30/` and `iqm/2026-12/credit_ledger.json`.

## Needs Sterling's GO

Nothing below has been started.

| # | Proposed action | Exact minutes, credits or cost | Allocation and its expiry |
|---|---|---|---|
| 1 | Approve the proposed plan edits (S8), including the Section 2 correction | $0, no quantum time | n/a |
| 2 | Private timestamp of the S2 honesty rule + S3 stats test (embargoed OSF registration; needs an account) | $0 | n/a |
| 3 | Request Quantinuum Helios emulator access (Nexus account / request) to pin transport leakage and HQC cost | price unknown; no free allocation known | n/a |
| 4 | S6 component test on IBM ibm_fez: 44 circuits, 50,000 shots, December 2026 | about 25 s, **hard cap 60 s (1.0 min)** of 9,688 s left | IBM 180-min promo pool; expires **Oct 25, 2027, 9:54 AM ET** |
| 5 | Optional S6 replicate on IQM Garnet: 44 circuits, 41,600 shots, January 2027 | about 8.5 to 12 credits, **hard cap 12 credits** | IQM referral credits; expire about **Feb 18 to 19, 2027** (unconfirmed) |
| 6 | Research only, then (separate GO) contact a Stage C partner: QCUP via an academic PI, or the Quantinuum Startup Partner Program | modeled need for A2: about 12,300 shots ≈ 48,300 HQC (central); price not public | Partner allocation; n/a until offered |
| 7 | Unitary Foundation microgrant application to fund Stage A | $0 cost; $4,000 if awarded | n/a |
| 8 | Continue the Stage A search (longer runs, 4-line windows, SAT bound) on the box | $0, box CPU only | n/a |
