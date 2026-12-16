# Shor-21 Thursday status, item 4, v2 (labels per plan + t1158u follow-ups)

**For:** Sterling Delano IV. **From:** Eternity Lab. **v1 written:** Wed Dec 2, 2026, 11:24–11:42 AM ET (brief t1156u item 4). **v2 written:** Wed Dec 2, 2026, about 11:58 AM–12:50 PM ET (brief t1158u items 1, 3, 4, 6, 8).

**Version note:** v2 is a new dated file. The v1 files `shor21/SHOR21_THURSDAY_STATUS_ITEM4_2026-12-02.md` (sha256 `3e70de06aa19caf47f39586c6cce39e2e63bc655568765b2d1f514c7706a523c`) and its PDF (`e30fb138d84523f517df9895e3df931384085ac8b320925066a79102a0c8058a`) are unchanged. v2 changes **only** source labels (list in Section 12) and adds Sections 9–12. Sections 1–8 keep v1 numbers and wording otherwise; Section 8 is verbatim.

**Scope:** research, simulation and analysis only. I used no quantum time, made no vendor jobs or vendor API calls, signed up for nothing and contacted no one. The Shor-21 plan file and all records are unchanged, and proposed edits are in Section 8. Lab decisions rest on primary sources and our own data, not on your articles or posts. Work folder: `/workspace/eternity-qjr/shor21/item4_2026-12-02/` (code, data, render check). The flower note itself is `shor21/FLOWER_GATE_NOTE_2026-12-02.md` (sha256 `6e2f9064…f0823`).

**Labels (v2, per the plan's 'Verification levels', `research/world_record_survey_2026-11-30_v2_2026-12-01.md` lines 9–12):** A = independently replicated or verified by another group. B = peer-reviewed only. C = preliminary (preprint, vendor or press release, not peer-reviewed). A/B/C apply to **outside sources only**. Our own work is tagged **MEASURED** (our exact computation or records) or **MODELED** (depends on an assumed noise or cost model) and never A/B/C.

## Bottom line

1. **"Our simpler circuit" is A1 (logical) and A2 (A1 compiled for Helios).** A1 is Gidney's own ×4 block with 2 CNOTs removed. It computes **exactly the same function as Gidney's block on all 64 inputs**, so it is a cleanup, not a new multiplier. Counts: 15 qubits, 173 CNOT, 369 Toffoli, 2,387 entangling at 6 per Toffoli (Gidney: 191, 369, 2,405; his counts are C, author blog post). Our counts: MEASURED
2. **The circuit question is settled: Gidney's circuit is not worse.** When Gidney's file is compiled the same way as A2, it has 1,928 native two-qubit gates against A2's 1,910 (0.9% more). In the central Helios model it needs **29,330 fired shots against A2's 32,076**. That difference sits inside the model's seed noise. The 2,405-vs-1,910 contrast in the Nov 30 and Dec 1 tables compared two different compilations, and Section 8 has a proposed fix. (MEASURED counts; MODELED shots)
3. **Transport noise** is our dimensionless scale *s*: the fraction of one Helios "depth-1" transport memory error charged to every qubit at each sequential native two-qubit step. Helios publishes 5(1)×10⁻⁴ per qubit per depth-1 transport, of which 4.0(2)×10⁻⁴ is leakage. *s* itself is **our assumption, not a published number**. (Parameters A; *s* MODELED)
4. **The 35,000 and 100,000 shot lines are proposed decision thresholds, not derived limits.** They come from the Dec 1 S3 addendum and are compared against each circuit's modeled fired shots (formula in Section 3). (MODELED)
5. **Merging Toffolis inside the ×4 block gives nothing on any machine you can use today. This is a negative result.**
   - No two of the 41 Toffolis share a control pair and can be brought together, so there are 0 fan-out ("blooming") merges.
   - Resynthesising the block with multi-control gates gives 38–39 gates instead of 41, but they need 3–5 controls. Decomposed, that is 1,128–1,134 CNOTs against 265.
   - **AQT offers no native multi-qubit gate to cloud users.** Its gates are RZ, R and two-qubit RXX. IBEX Q1 also has only 12 qubits, and Shor-21 needs 15.
6. **Flower gate:** every physical mechanism in it is prior art. What isn't published, as far as our search found, is applying it to this ×4 block (MEASURED: our own literature search, limited). On neutral atoms with Evered et al. (2023) figures, a native CCZ "flower" raises gate-only success about 26× but **still leaves the Shor-21 signal undetectable**, needing about 2×10⁸ kept shots per arm. (MODELED)

## 1. "Our simpler circuit": identity, counts and honesty check

The phrase "our simpler circuit" does not appear in our files. The only candidate circuits we built are A1 and A2 (Nov 30 S4, Dec 1 S4 re-run), so this section covers those.

**How it was built (MEASURED):**
- We started from Gidney's controlled ×4 mod 21 block in `factor21.qasm` (sha256 `1349167d…9068`, from algassert.com/post/2500), with 41 Toffolis, 21 CNOTs and 8 X gates.
- A generic optimiser (Section 4) then removed 2 CNOTs.
- A2 compiles each Toffoli as a Sleator–Weinfurter 5-gate Toffoli, except 3 compute/uncompute pairs per block, which use 3-CNOT relative-phase (Margolus) Toffolis whose phases cancel.
- Every ×16 block is the exact gate-reverse of the ×4 block.

| Whole circuit | Qubits | CNOT | Toffoli | Entangling, 6 per Toffoli | Helios native 2Q, SW5 | Helios native 2Q, SW5 + relative-phase pairs |
|---|---|---|---|---|---|---|
| Gidney (published) | 15 | 191 | 369 | **2,405** | 2,036 | **1,928** |
| A1 / A2 (ours) | 15 | 173 | 369 | **2,387** | 2,018 | **1,910** |

Source: `data/a_verify_independent.json`. It uses our own new QASM parser and bit simulator (not the Nov 30 helpers) plus a full 15-qubit Qiskit 2.5.2 state vector. (Gidney's file: C, author blog post; our checks: MEASURED)

- Both full circuits reproduce the ideal Shor distribution: TVD 2.5×10⁻¹⁴, lobe mass 0.318838 against an ideal 0.318838. (MEASURED)
- **A1 and Gidney's block give identical outputs on all 64 six-bit inputs**, including the 22 unused codes. The Dec 1 search's best gate list differs from the Nov 30 one but is the same function. (MEASURED)
- In the 6-per-Toffoli count, Toffolis are 2,214 of 2,405 = 92.1%. (MEASURED)

**Honesty rules (S2 draft: Section 1, R1 to R4, C1 to C6), checked against A1/A2:**

| Rule | Status | Evidence |
|---|---|---|
| Section 1 ban: no ×4/×16 join merge that relies on 4×16 ≡ 1 | **Met.** No join merge used; each of the 9 blocks stands alone. ×16 = reverse of ×4 (allowed) | `x16_is_reverse: true` (MEASURED) |
| Any-other-constants test (C1) | **Not triggered**: all savings are inside one block. Nov 30 join savings (1 Toffoli per join) failed the swap test and were **not used** | `research/shor21_plan_2026-11-30/data/s4_joins.json` (MEASURED) |
| R1: all 21 inputs × control 0/1, phases, clean ancillas | **Met.** A1 is a permutation (exact phases), with no ancilla. A2: max relative phase deviation 4.4×10⁻¹⁶ on all 42 cases | `a_verify_independent.json`; Nov 30 `s4_native_compile.json` (MEASURED) |
| R2: only the first multiplication may use its known input | **Met.** The ×2 block is XOR 3 on input 1 (allowed). Every other block works on all 21 inputs, not just {1,2,4,8,16,11} | MEASURED |
| R3: both count conventions, every relative-phase Toffoli listed | **Met.** 54 relative-phase Toffolis (6 per block, in 27 cancelling pairs), 315 exact 5-gate Toffolis, no measurement-based uncomputation | Nov 30 S4 (MEASURED) |
| C2 (no multiplier-order tricks), C3 (plain binary), C4 (inputs N and g only) | **Met.** The search saw only the ×4 truth table. One caveat: the starting block is Gidney's, which Shutty & Madhuk found by a computer search for this constant (C: Gidney's post) | — |
| C5: controls from the same generator | Met in the S5 model (base-4 control uses the same blocks) | MODELED |
| C6 / R4: publish or timestamp | **Not done.** Needs your GO | — |
| No compiled shortcut using the answer | **Met.** All 10 exponent qubits and all 9 multiplications are present, and nothing uses the period 6 or the factors 3 and 7 | MEASURED |

**Verdict:** A1/A2 passes the honesty rules. It is not a better circuit than Gidney's: it is the same function with 18 fewer CNOTs (0.75%), plus a compilation anyone could apply to his file.

## 2. Transport noise: definition, unit and comparison with Helios

**Definition (MODELED; code `research/shor21_plan_2026-11-30/code/s5_helios_noise.py`, sha256 `6eff925f…89c4`):**
- *s* is a **dimensionless scale** measured in depth-1 transports per native two-qubit step.
- At each of the circuit's N₂ sequential native two-qubit steps, every one of the 15 qubits suffers:
  - leakage with probability 4.0×10⁻⁴ × *s*
  - Z dephasing with probability 1.0×10⁻⁴ × *s*
- That is 5×10⁻⁴ × *s* in total, per qubit per step.
- Expected leakage per shot = N₂ × 2.4×10⁻⁴ + 15 × N₂ × 4.0×10⁻⁴ × *s*. Leaked shots are heralded and discarded.
- Example: A2 at *s* = 1/6 gives P(no leak) = 0.0936.

**Helios published figures (Ransford et al., arXiv:2511.05465 v1, Table II and §III.B.4 — figures quoted from the preprint text, C; the paper is published in Nature, s41586-026-10676-4, so the published version is B; not independently replicated):**
- Depth-1 memory error is the average infidelity per qubit after randomly pairing **all 98 qubits** and doing the transport and cooling that 2Q gates on every pair would need (no gates).
- Linear memory error rate: **5(1)×10⁻⁴** per depth-1. Leakage rate: **4.0(2)×10⁻⁴**, "nearly all of the linear memory error". Quadratic parameter: **0.7(2)×10⁻⁴**.
- Typical magnetic-field drift between calibrations (**every ~5 s**) gives a coherent error of about 3×10⁻⁵ per depth-1.
- 2Q average infidelity (2QRB): 7.9(2)×10⁻⁴.
- Quantinuum's Helios user guide (C, vendor documentation, docs.quantinuum.com/systems/user_guide/hardware_user_guide/helios.html): 16-qubit batches, 8 gate zones, and **7 gating rounds** to gate all pairs.

**How *s* compares with these (MODELED):**
- *s* = 1 means each of our 2Q steps costs a full 98-qubit depth-1 transport. That is our pessimistic case, and there is no signal.
- Our central *s* = 1/6 reads one 16-qubit batch as about 1/6 of a depth-1 layer. **Correction:** the user guide says 7 rounds, so the matching value is *s* ≈ 1/7 = 0.143. That puts A2 at about 21,500 fired shots for two runs, against 31,600 at *s* = 1/6 (log-linear interpolation between the Dec 1 sweep points).
- **The model has two limits:**
  - It **leaves out the published quadratic term (0.7×10⁻⁴)**.
  - It treats the circuit as fully serial.
- No published figure gives *s* for a 15-qubit circuit. That still needs the Helios emulator, which needs your GO.

## 3. The 35,000- and 100,000-shot lines

**What they are:** these are proposed GO/NO-GO thresholds from `research/shor21_2026-12-01/docs/S3_LAB_STANDARD_ADDENDUM_DRAFT.md` (sha256 `eec89327…46dc`), written Dec 1. They replaced the Nov 30 lines (15,000 GO, 50,000 NO-GO) once the Dec 1 standard required two runs.
- GO if the emulator-calibrated need is ≤ 35,000 fired shots across both runs.
- NO-GO if it is above 100,000 fired, or if the emulator shows *s* ≥ 1/3.
- **The two numbers are judgment calls, not derived quantities.** 35,000 was set just above A2's central-model need of about 32,000. 100,000 is about 3× that. The derived quantity is each circuit's fired-shot need. (MODELED)

**Formula (code `research/shor21_2026-12-01/code/s35_lab_standard_shots.py`, sha256 `0f13c250…de6`):**
- Kept shots per arm per run: n = V / [(Δ/(t + z))² − τ²]
  - V = m_s(1−m_s) + m_r(1−m_r)
  - Δ = m_s − m_r
  - τ² = ρ²(m_s² + m_r²)/B
- n is the largest of three comparisons:
  - against 14/1024 (one-sample)
  - against control (i), lobe about 1.5×10⁻⁶
  - against the base-4 control (ii)
- Fired per run = n/P(no leak) × 2 + n. Signal and base-4 arms are post-selected.
- Total = 2 runs.

**Inputs:**

| Input | Value |
|---|---|
| Sigma target | **5σ** (any "first" claim) |
| Critical value | Student t with 49 df at the 5σ tail (2.87×10⁻⁷) = **5.75** |
| Power | 90% (z = 1.2816) |
| Batches | B = 50 interleaved |
| Per-batch relative drift | ρ = 0.2 |
| Lobe masses and P(no leak) | from the S5 Helios model |

**Today's numbers (MODELED, `item4_2026-12-02/data/d_shots_and_signal.json`), central *s* = 1/6:**

| Circuit | Native 2Q | Lobe, base 2 | Lobe, base 4 | P(no leak) | Kept per arm | Fired, one run | Fired, two runs |
|---|---|---|---|---|---|---|---|
| A2 | 1,910 | 0.1262 | 0.0262 | 0.0936 | 717 | 16,038 | **32,076** |
| Gidney, same compile | 1,928 | 0.1263 | 0.0223 | 0.0916 | 642 | 14,665 | **29,330** |

**Effect of today's correction (t1156u item 1):**
- The repeat is now required only if F is within 0.030 of 0.5, or if the shots span more than one calibration.
- The F clause is written for GHZ fidelity and does not map to a Shor-21 lobe excess.
- The calibration clause probably still applies: Helios recalibrates field-related parameters about every 5 s (B: Ransford et al., published in Nature; quoted from arXiv v1), and a 15,000-shot run will span many of those cycles.
- So the two-run figures still apply until you define "calibration" for Helios. A proposed definition is in Section 8.

## 4. The multiplier search method (so the 41-Toffoli result can be checked)

**What "41" means:** none of our searches got below **41 Toffolis** per ×4 block, which is Gidney's count (C: Gidney post; our searches: MEASURED). The best found is 41 Toffolis + 19 CNOTs + 8 X. **This is an upper bound found by search, not a proven minimum.** We have no lower-bound proof.

| Run | Script (sha256) | Search space and moves | Constraints | Seeds and effort | Result |
|---|---|---|---|---|---|
| Nov 30 window search | `research/shor21_plan_2026-11-30/code/s4_window_search.py` (`b70a7252…51a1`) | NCT gates (X, CNOT, Toffoli, positive controls) on 6 lines, starting from Gidney's block. Each iteration: random commutation-respecting reorder, exact cancellation of adjacent equal gates, then **optimal** resynthesis of every 3-line window from a Dijkstra table over all 8! = 40,320 three-bit permutations (`data/opt3_table.pkl`, `23d37ea9…b728`). Cost is lexicographic: Toffoli 10,000, CNOT 100, X 1 | Must equal controlled ×4 mod 21 on all 21 inputs × control 0/1 (`check_cmul`, every iteration). Ancilla-free | `random.Random(seed)`, seeds 0–6, 7 workers × 600 s, 2.86 M iterations | 41/19/8, all 7 workers |
| Dec 1 don't-care search | `research/shor21_2026-12-01/code/s4_dontcare_search.py` (`d893d81e…a7a0`) | As above, plus (i) window resynthesis with **local don't-cares** (a window only has to match the 3-bit patterns that actually reach it from the 42 spec inputs) and (ii) deletion and control-removal moves, kept only if the 42-point spec holds. Accepts worse moves with probability 0.03 | 42-point spec, re-verified every iteration; codes 21–31 are free | `random.Random(1000+s)`, s = 0–3, 4 workers × 10,800 s, 1,892,124 iterations | 41/19/8, all 4 workers |
| Dec 1, one clean ancilla | `.../code/s4_dontcare_search_anc.py` (`5852ba1e…1d0b`) | Same, with a 7th line that must start and end at 0 | Same, plus clean ancilla | `random.Random(2000+s)`, s = 0–1, 2 × 10,800 s, 906,198 iterations | 41/19/8; ancilla never used |

**Reproduce:**
```
cd /workspace/eternity-qjr/research/shor21_2026-12-01/code
nice -n 19 python3 s4_dontcare_search.py 10800 4 run1        # writes data/s4_dontcare_search_run1.json
nice -n 19 python3 s4_dontcare_search_anc.py 10800 2 run1
cd /workspace/eternity-qjr/shor21/item4_2026-12-02
/workspace/qvenv/bin/python code/a_verify_independent.py      # independent check of the output circuit
```

**Checking:**
- The runs are time-bounded, so a re-run gives the same best counts (every worker reached 41/19 within 3.3 s) but not necessarily the same gate list.
- The checkable object is the output circuit: `data/s4_dontcare_search_run1.json` (sha256 `0fd74ae8…09c7`), field `best_circuit`.
- Anyone can verify it with the independent script, which has its own parser and simulator and checks all 42 points, ×16 = reverse, and the full 15-qubit distribution.

## 5. Honest gate merges inside the ×4 block

All counts below are for **one ×4 block** unless noted (×9 for the whole circuit). The A1 baseline is 41 Toffolis + 19 CNOTs = 265 CNOT-equivalent at 6 per Toffoli. (MEASURED; `data/b_merges_seed11/12.json`, `data/c_mcx_costs.json`; script `code/b_merges.py`, `043c37a3…dec379`, seeds 11 and 12, 90 s per target)

| Merge type | What it means | Result | Label |
|---|---|---|---|
| **Fan-out ("blooming")**: Toffolis with the same two controls and different targets, made adjacent by legal commutations, then run as one C²X^m | One "ovary" acting on several "petals" | **0 merges.** The 41 Toffolis use 11 different control pairs (largest share: 8 on (1,5) and 8 on (2,3)), and no same-pair Toffolis can be brought together. The same holds for the 19 CNOTs | MEASURED |
| **Multi-control resynthesis ("pollination")**: rebuild the block's truth table from multiple-control NOT gates (Miller–Maslov–Dueck bidirectional, random don't-care fills, about 295,000 trials) | Several Toffolis become one larger flower | **38–39 gates** instead of 41, but they need 3–5 controls (seed 12: 11 two-control, 9 three-control, 12 four-control, 6 five-control). Decomposed with Qiskit's synthesis (6, 14, 36 and 84 CNOTs for 2, 3, 4 and 5 controls), that is **1,128–1,134 CNOTs, against 265**. It helps only where 3–5-control gates are native and nearly as good as a CZ | MEASURED counts. This method is a weak upper bound, not optimal |
| **Merges across a ×4/×16 join** | Same synthesis on the two-block table | x4\|x16: 115 gates; x16\|x4: 118; swap-test x4\|x4: 102; x16\|x16: 111. Every one is far worse than two separate blocks (about 76), so there is nothing to bank. Nov 30's generic optimiser found 1 Toffoli per mirror join, which **failed the any-other-constants test** and stays banned | MEASURED |
| **Relative-phase pairs** (already in A2) | Toffoli compute/uncompute pairs at 3 CNOTs each | 3 pairs per block, phases checked. Allowed and disclosed under R3. It is a compilation choice, not a new circuit | MEASURED |

**Same-purpose merges inside one block pass the any-other-constants test automatically:** they use only that block's own truth table, computed from N and the constant, and touch no join. Merges that use 4×16 ≡ 1 remain banned, and none was used.

## 6. The flower gate: hardware, prior art, what's new, and the modeled signal

**Does AQT offer a native multi-qubit gate to cloud users? No (C: AQT vendor pages and AQT's provider docs).**
- IBEX Q1's basis gate set is **RZ, R, RXX** (aqt.eu/products/ibex-q1).
- AQT's Qiskit provider target lists `['rz','r','rxx','measure']`, and RXX acts on two qubits (qiskit-community.github.io/qiskit-aqt-provider/v2/transpilation.html).
- IBEX Q1 has 12 fully connected qubits, an average 2Q error of (1.3 ± 0.3)×10⁻², and at most 2,000 gates per circuit.
- **Shor-21 needs 15 qubits, so it cannot run on IBEX Q1 at all** (MEASURED, against AQT's vendor spec, C).

**Other machines (labels as noted):**
- **Helios:** native 2Q gates are ZZ and RZZ(θ), with no native multi-qubit gate (C: Quantinuum Helios user guide, vendor).
- **IBM and IQM:** two-qubit CZ-class gates on sparse coupling maps. A flower would just be a sequence of ordinary gates (your note says the same).
- **Neutral atoms:** a native CCZ has been shown. Evered et al., *Nature* 622, 268 (2023): CZ 99.5%, CCZ **97.9(2)%** from GHZ decay, which the authors say is "not a rigorous benchmarking" (B: peer-reviewed, not independently replicated). C⁴Z to C⁵Z exist only as numerical pulse designs (B/C).

**Prior art and what's new:**

| Flower part / mode | Status | Primary source |
|---|---|---|
| Receptacle = shared motion of an ion chain; blooming = one-step GHZ | **Prior art** | Mølmer & Sørensen, PRL 82, 1835 (1999): MS gate mechanism (A: realised independently by other groups, e.g. Sackett et al., Nature 404, 256 (2000)); Monz et al., PRL 106, 130506 (2011): 14-ion GHZ from one MS gate, F = 50.8(9)% (B: peer-reviewed; the 14-qubit result itself not independently replicated) |
| Receptacle = Rydberg reach; one control flipping many targets (ovary → petals) | **Prior art** | Müller et al., PRL 102, 170502 (2009), "mesoscopic Rydberg gate" (theory) (B); single-control multi-target C(Z⊗N) designs, arXiv:2504.15282 (2025) (C) |
| Pollination = multi-controlled gate through shared coupling | **Prior art** | Isenhower, Saffman & Mølmer, Quantum Inf. Process. 10, 755 (2011), CₖNOT by blockade (B); Levine et al., PRL 123, 170503 (2019), Toffoli truth-table fidelity 87.0(4)% after SPAM correction (B); Evered 2023 CCZ (B); trapped-ion Toffoli: Monz et al., PRL 102, 040501 (2009), process fidelity 71(3)% (B) |
| Multi-controlled gates from global MS gates on ions | **Prior art** | Maslov & Nam, New J. Phys. 20, 033018 (2018), arXiv:1707.06356: Toffoli-3 from 3 GMS gates against 5 local; Toffoli-4 from 7 GMS (B) |
| "Compound petals", choosing the petal count by modeled signal, and the honest-counting rules | **Design method and our own discipline, not physics.** Choosing gate sets by modeled fidelity is standard compiler practice | — |
| Applying flowers to the controlled ×4 mod 21 block of Shor-21 | **Not found in our search (MEASURED: our own literature search, limited). Sections 5 and 6 show it doesn't help on today's hardware** | this report |

**Plainly:** every physical mechanism in the note is published. The botanical framing and its application to this circuit are new to us, but they would not be an invention claim. (Outside sources B/A/C as marked; our search MEASURED)

**Modeled Shor-21 signal, with and without a flower (MODELED; gate errors only):**
- Model: P₀ = Π(1 − eᵢ) and lobe = P₀ × 0.3188 + (1 − P₀) × 14/1024. This white error branch understates the signal compared with S5's Pauli model.
- "Kept/arm" means 5σ above 14/1024 in one run, at 90% power. The matched control would need about 3× more.
- Transport, idling, atom loss and SPAM are left out.

| Platform | Flower? | Native ops (whole circuit) | Gate-only P₀ | Lobe | Kept/arm |
|---|---|---|---|---|---|
| IBM ibm_fez (routed) | not possible | 4,592 CZ at 2.26×10⁻³ (our records) | 3×10⁻⁵ | 0.0137 | 6×10⁹ |
| IQM Garnet (routed) | not possible | 4,102 CZ at 5.1×10⁻³ | 8×10⁻¹⁰ | 0.0137 | ~10¹⁹ |
| Helios, A2 | none native | 1,910 RZZ at 7.9×10⁻⁴ | 0.221 | 0.081 | 190 |
| Helios, Gidney same compile | none native | 1,928 | 0.218 | 0.080 | 195 |
| AQT IBEX Q1 | none native; **one ×4 block only** (doesn't fit) | 212 RXX at 1.3×10⁻² | 0.062 | 0.033* | 1,800* |
| Neutral atoms, no flower | — | 2,387 CZ at 5×10⁻³ (Evered 2023) | 6×10⁻⁶ | 0.0137 | 1.4×10¹¹ |
| Neutral atoms, **flower (native CCZ)** | yes | 173 CZ + 369 CCZ at 2.1×10⁻² | 1.7×10⁻⁴ | 0.0137 | **2×10⁸** |
| Neutral atoms, flower with CCZ as good as a CZ (hypothetical) | yes | 173 + 369 at 5×10⁻³ | 0.066 | 0.034 | 1,600 |
| Helios-class errors with a hypothetical global-MS flower (3 GMS per Toffoli, GMS error assumed equal to 2Q error, which is optimistic) | hypothetical | 1,280 at 7.9×10⁻⁴ | 0.364 | 0.125 | 82 |

\*Block-only metric, for illustration: it is not the Shor lobe.

**Break-even errors for a native flower Toffoli (MODELED):**

| Machine | Flower must beat (error) | Status |
|---|---|---|
| Neutral atoms, against 6 CZ at 0.5% | 2.96% | Evered's CCZ at 2.1% does, so the flower helps there (26×), but not enough to give a signal |
| Helios, against the 5-gate SW Toffoli | 0.39% | No such gate exists on Helios |
| IBM, against 6 CZ | 1.35% | No native flower possible |

**Reading (MODELED):**
- The flower helps only on hardware with a native multi-qubit gate, and none of the machines we can reach exposes one: not AQT, Helios, IBM or IQM.
- On neutral atoms with published fidelities, the flower helps but the signal stays at the random baseline.
- A flower would matter only on an ion machine offering global or multi-qubit MS gates at near two-qubit fidelity. None is known to us as a cloud service (MEASURED: our own search, limited).

## 7. Dated checkpoints (ET)

| Date | Time | Item | Status |
|---|---|---|---|
| Wed Dec 2 | 10:00 AM until GHZ-14 was recorded | Pause | Shor-21 heavy compute paused for GHZ-14, per the yield rule |
| Wed Dec 2 | 11:24 AM | Start | Brief t1156u item 4 received. Flower note read from `shor21/FLOWER_GATE_NOTE_2026-12-02.md` |
| Wed Dec 2 | 11:28 AM | 1, 4 | Independent re-verification done (`a_verify_independent.json`): A1 = Gidney's function on all 64 inputs |
| Wed Dec 2 | 11:29 to 11:38 AM | 5 | Merge searches: two bounded nohup jobs, 9 min, nice 19 (`b_merges_seed11/12`) |
| Wed Dec 2 | 11:30 AM | 5 | Qiskit multi-control NOT costs (`c_mcx_costs.json`) |
| Wed Dec 2 | 11:31 to 11:33 AM | 1, 3 | Helios central-model runs of Gidney's block in the same compile as A2 (`s5run/`, Nov 30 code copied unchanged, sha256s match) |
| Wed Dec 2 | 11:33 AM | 3, 6 | Shot and signal models (`d_shots_and_signal.json`) |
| Wed Dec 2 | ~12:00 PM | report | This report, PDF render check, Drive upload, send log |
| Wed Dec 2 | 11:57 AM | v2 | Brief t1158u received |
| Wed Dec 2 | 11:58 AM | 9 | Helios arXiv PDF and user guide fetched; quotes located |
| Wed Dec 2 | ~12:00 PM | 10 | Full-unitary checks: all pass |
| Wed Dec 2 | 12:00–12:35 PM | 11 | Error-source breakdown: bounded nohup job, nice 19, 29 min |
| Wed Dec 2 | 12:35–12:45 PM | 11 | Seed replicate for Monte Carlo noise |
| Wed Dec 2 | ~12:50 PM | v2 | v2 report, PDF render check, Drive upload, send log |
| Thu Dec 3 | 10:45 AM until Mermin finishes | Pause | No heavy Shor-21 compute. Nothing from item 4 is running |
| Thu Dec 3 | after Mermin | status | Full Shor-21 status with S1–S7 checkpoints; this file is its item-4 section |

## 8. Proposed edits (not applied; you decide)

1. **S5 tables and the Nov 30 summary:**
   - Relabel "Gidney, 2,405" as "Gidney, 6-CNOT compile".
   - Add a row "Gidney, same compile as A2: 1,928 native, about 29,300 fired (two runs, central)".
   - Delete the sentence "A2 passes in the central model … Gidney as published does not". Replace it with: "Under the same compilation the two circuits are indistinguishable in the model."
2. **"Our simpler circuit" wording:** use "A1: Gidney's ×4 block with 2 redundant CNOTs removed (same function)". Don't call it a new or simpler multiplier.
3. **S5 central transport scale:**
   - Note that the Helios user guide gives 7 gating rounds, which matches *s* ≈ 1/7, not 1/6.
   - Add the omitted quadratic memory term (0.7×10⁻⁴) in the next model revision.
4. **Shor-21 under today's corrected standard:** decide before any data whether a Helios "calibration" for the repeat clause means the ~5 s field recalibration, a daily cycle, or something else.
   - If a full run sits inside one calibration, one run of about 15,000–16,000 fired shots would decide the label.
   - Otherwise it's two runs.
   - Also fix a Shor-21 version of the margin clause in numbers (for example, a lobe excess over the base-4 control of at least a set amount).
5. **Flower gate:**
   - Record it as a design framework built on prior art (table in Section 6), not a new gate.
   - Keep it on the watch list only for hardware with native multi-qubit gates at near two-qubit fidelity.
6. **S4:** keep "no conditional ×4 below 41 Toffolis found" as the negative result. A lower-bound (SAT) attempt at 40 Toffolis is the only way to settle optimality, and it needs box CPU only.

## 9. Quotes behind *s* = 1/7 (t1158u item 3)

**(a) Helios memory error, arXiv:2511.05465 v1** (Ransford et al., "Helios: A 98-qubit trapped-ion quantum computer"; PDF downloaded Dec 2, 2026, 11:58 AM ET from https://arxiv.org/pdf/2511.05465v1, sha256 `7c28ed05…4117`, 25 pages). Section III.B.4 "Transport idle memory errors" (numbered III.2.4 in the arXiv HTML), **PDF page 10**, verbatim:

> "For this reason we fit the memory error versus l to a quadratic equation a + bl + cl² where b and c capture the linear memory error rate (from fast noise) and quadratic memory error parameter (from slow noise), respectively [66]. From the fit to the data, we infer a linear memory error rate of 5(1) × 10−4 and a quadratic memory error parameter of 7(2) × 10−5. We find that the leakage error scales linearly with the number of transport operations, with a rate of 4.0(2) × 10−4 and accounts for nearly all of the linear memory error."

Here l is the number of depth-1 transport operations. The same section (**PDF page 9**) defines depth-1, verbatim:

> "As a figure of merit we define the depth-n memory error to be the average infidelity per qubit after randomly pairing all qubits, performing the transport and cooling operations that would be required to apply 2Q gates on all pairs (but no actual gate operations), and repeating this process n times."

Table II (**PDF page 7**), "Component-level benchmark values, averaged over all operation zones", Value (×10⁻⁴): "Transport idle | Linear memory error rate | 5(1)" and "Transport idle | Quadratic memory error parameter | 0.7(2)".

**Plainly:** the words "per transport round" do **not** appear verbatim. The paper says "linear memory error rate", fitted against the number of depth-1 transport operations, each one a full random pairing of all 98 qubits. Label: C (arXiv text); the paper is published in Nature (B), and I did not re-check the Nature wording.

**(b) 7 gating rounds, Quantinuum Helios user guide** (https://docs.quantinuum.com/systems/user_guide/hardware_user_guide/helios.html, page "Helios Operation", section "QCCD Operation"; fetched Dec 2, 2026, 11:58 AM ET, HTML sha256 `89f2aa72…a41b`), verbatim:

> "The quantum logic region processes batches of up to 16 qubits at a time, using 8 high-fidelity operation zones, each with the capability to perform state preparation, measurement, ground-state laser cooling, and quantum logic gates. This system requires 7 gating rounds to perform 2-qubit gates on all \(\left[(N/2)\right]\) pairs for a maximally dense circuit."

Label: C (vendor documentation).

**What *s* = 1/7 rests on (MODELED, our inference):** both quotes exist verbatim as shown. Neither source says that one sequential 2Q step of a 15-qubit circuit costs 1/7 of a depth-1 transport; that mapping is ours. The paper also notes the memory error is "heavily dependent on the circuit structure and its specific transport schedule". So 1/7 is a better-matched assumption than 1/6, not a published figure. Only an emulator or hardware run can pin it.

## 10. A1 full-unitary check (t1158u item 4)

**What v1 did (honest answer):** the Dec 2 v1 check was a classical bit-level check (`item4_2026-12-02/code/a_verify_independent.py`). It compared output bit strings on all 64 six-bit inputs and ran a 15-qubit state vector from |0…0⟩. It was **not** a direct full-unitary check. For a circuit built only from X, CNOT and Toffoli, equal outputs on all basis inputs imply an equal permutation matrix with every phase +1. That argument was not run as a unitary comparison, though. The phase check under rule R1 existed only for the 42 specified cases (Nov 30, `s4_native_compile.json`).

**Full-unitary check run now (MEASURED; `code/e_full_unitary_check.py`, Qiskit 2.5.2 `Operator`, exact 64×64 matrices; data `data/e_full_unitary_check.json`):**

| Check | Result |
|---|---|
| U1: A1 vs Gidney's ×4 block, full 64×64 unitary, no global phase allowed | max abs difference **0.0**: **identical** |
| U2: A1 on the 42 specified states; amplitude exactly 1, same phase, control (helper) line restored | amplitude loss 0.0, relative phase deviation 0.0: **exact** |
| U3: A2 compile (SW5 + relative-phase pairs) vs A1, full 64×64 incl. the 22 unused codes, up to one global phase | max diff 3.1e-14, global phase -1.9e-13 rad: **equivalent** |
| U3: SW5-only and 6-CNOT compiles vs A1 | max diff 3.3e-14 and 1.3e-14: **equivalent** |
| U4: reverse(A1) = A1† and implements ×16 on the 42 cases | **yes / yes** |
| U5: one-clean-ancilla search output (7 lines) | ancilla line never used; the ancilla returns to 0 for all 64 inputs; restricted unitary = Gidney's block |

**Helpers:** A1 has **no ancilla qubits**. Its only helper is the control line, which Gidney's construction uses as scratch, and U1/U2 show it is restored. **Verdict (MEASURED):** A1 and its Helios compile pass a full-unitary check on the whole 6-qubit space, including phases. There was no negative result. Because A1 equals Gidney's block exactly, the full 15-qubit circuits are identical as unitaries too.

## 11. Error-source breakdown of the Helios shot need (t1158u item 1), MODELED

**Model:** the Nov 30 S5 Helios model (code copied unchanged, sha256 `6eff925f…89c4`) and the Dec 1 shot formula (5σ, B = 50, Student t, ρ = 0.2, 90% power, three comparisons, **two runs**). I switched off one source at a time and kept everything else. Script `code/f_error_breakdown.py`, data `data/f_error_breakdown.json`, 1,050 trajectories per point, seeds 1000–1006. **Share = (fired_full − fired_without) / fired_full.** "Norm." rescales the six one-at-a-time shares to sum to 100%. One-at-a-time shares are **not additive**, because sources interact through the post-selection and the base-4 control.

| Source switched off | A2, s = 1/6 | A2, s = 1/7 | Gidney same compile, s = 1/6 | Gidney same compile, s = 1/7 |
|---|---|---|---|---|
| None (full model): fired, two runs | 32,076 | 20,110 | 29,330 | 19,129 |
| Transport/memory, linear dephasing | 16,305 → **49%** (21% norm.) | 12,586 → **37%** (19% norm.) | 16,903 → **42%** (21% norm.) | 13,012 → **32%** (17% norm.) |
| Leakage (gate + transport) | 4,303 → **87%** (37% norm.) | 3,495 → **83%** (42% norm.) | 3,852 → **87%** (42% norm.) | 3,264 → **83%** (45% norm.) |
| Two-qubit gate (depolarizing part) | 9,855 → **69%** (30% norm.) | 6,718 → **67%** (34% norm.) | 10,007 → **66%** (32% norm.) | 7,007 → **63%** (34% norm.) |
| Single-qubit gate | 25,554 → **20%** (9% norm.) | 19,471 → **3%** (2% norm.) | 27,845 → **5%** (2% norm.) | 19,040 → **0%** (0% norm.) |
| Readout (SPAM) | 31,738 → **1%** (0% norm.) | 19,871 → **1%** (1% norm.) | 29,330 → **-0%** (0% norm.) | 19,029 → **1%** (0% norm.) |
| Drift (ρ = 0.2 → 0) | 29,972 → **7%** (3% norm.) | 18,927 → **6%** (3% norm.) | 27,568 → **6%** (3% norm.) | 18,091 → **5%** (3% norm.) |
| Transport total (dephasing + transport leakage) | 3,036 → **91%** | 3,036 → **85%** | 3,091 → **89%** | 3,091 → **84%** |

**Monte Carlo noise (MODELED, `code/f2_seed_replicate.py`, seeds 5000–5006):** a full-model replicate gave A2 31,241 / 22,739 and Gidney 31,012 / 19,278 (s = 1/6 / 1/7), against 32,076 / 20,110 and 29,330 / 19,129 above. That is a spread of up to about 13%. **Any share below about 15% is inside the noise.** That covers single-qubit gates (the 20% for A2 at s = 1/6 is noise: 308 one-qubit gates × 3.75×10⁻⁵ ≈ 0.01 expected errors per shot), readout and drift. The A2-vs-Gidney differences are also inside the noise.

**Reading (MODELED):**
- **Leakage is the largest single source** (83–87% of the need). Discarding leaked shots is what drives the fired count.
- The two-qubit gate depolarizing part comes next (63–69%), then transport dephasing (32–49%).
- Transport overall (dephasing plus transport leakage) is 84–91%. Without it, about 3,000–3,100 fired shots would do.
- Single-qubit, readout and drift are each at most about 7% and inside the Monte Carlo noise.
- At s = 1/7 the full need is about 19,000–20,000 fired shots (two runs) for either circuit, against 29,000–32,000 at s = 1/6.
- **Not modeled:** the quadratic memory term (0.7×10⁻⁴), coherent drift, and crosstalk.

## 12. Relabels in v2 (t1158u item 6)

Plan definitions, verbatim from `research/world_record_survey_2026-11-30_v2_2026-12-01.md` ("Eternity Aion Quantum Lab: Genuine World-Record Paths"), section "Verification levels", lines 9–12:

> - A = independently replicated or verified by another group
> - B = peer-reviewed only
> - C = preliminary (preprint, vendor or press release, not peer-reviewed)

Our own work carries only MEASURED or MODELED. Every relabel (each applies to every occurrence of the quoted text):

| # | Where | Old | New | Why |
|---|---|---|---|---|
| 1 | Label definitions | A = peer-reviewed or primary we checked; B = vendor/author unverified; C = preprint/unverified | plan definitions | t1158u item 6 |
| 2 | Bottom line 1 | A, MEASURED | C (Gidney post) + MEASURED (ours) | our verification is ours, not another group's |
| 3 | Bottom line 6 and Section 6 table | C | MEASURED (our search) | a search we ran is our work |
| 4 | Section 1 source line | A for Gidney's file | C | not peer-reviewed; our re-simulation is not another group |
| 5 | Section 1 honesty table, C2–C4 row | B | C | blog post = preliminary |
| 6 | Section 2 Helios figures | C as preprint, A as primary | B (published) / C (arXiv text) | plan definitions |
| 7 | Section 2 user guide | A | C | vendor document |
| 8 | Section 3 | A | B | peer-reviewed, not replicated |
| 9 | Section 4 | A, MEASURED | C + MEASURED | split outside vs ours |
| 10 | Section 6 AQT | A | C | vendor documentation |
| 11 | Section 6 AQT qubit fit | A spec | C | vendor documentation |
| 12 | Section 6 other machines | A unless noted | per item | see next items |
| 13 | Section 6 Helios | A (blanket) | C | vendor documentation |
| 14 | Section 6 neutral atoms | A (blanket) | B | peer-reviewed only |
| 15 | Section 6 prior-art row 1 | A | A (MS mechanism) / B (Monz 2011) | split |
| 16 | Section 6 prior-art row 2 | A | B | peer-reviewed proposal |
| 17 | Section 6 prior-art row 3 | A ×4 | B ×4 | peer-reviewed only |
| 18 | Section 6 prior-art row 4 | A | B | peer-reviewed only |
| 19 | Section 6 'Plainly' | A/C | B/A/C + MEASURED | follows row relabels |
| 20 | Section 6 reading | C | MEASURED | our search |

Not relabeled, and why: Sections 2, 3, 5 and 7 already tag our own numbers MEASURED or MODELED. Sections 9–11 were written under the plan's definitions from the start.

## Needs your GO

Nothing in item 4 needs quantum time, money or contact. The open GOs from Nov 30 (Helios emulator request, S6 component test, OSF timestamp) are unchanged.

## Sources

- Gidney, "Why haven't quantum computers factored 21 yet?" and factor21.qasm: https://algassert.com/post/2500
- Ransford et al., "Helios: a 98-qubit trapped-ion quantum computer", arXiv:2511.05465 (local copy `research/shor21_plan_2026-11-30/sources/helios_arxiv.txt`); Nature s41586-026-10676-4
- Quantinuum Helios user guide: https://docs.quantinuum.com/systems/user_guide/hardware_user_guide/helios.html
- AQT IBEX Q1: https://www.aqt.eu/products/ibex-q1/ ; Qiskit AQT provider: https://qiskit-community.github.io/qiskit-aqt-provider/v2/transpilation.html
- Evered et al., Nature 622, 268 (2023), doi:10.1038/s41586-023-06481-y; Levine et al., PRL 123, 170503 (2019); Isenhower, Saffman, Mølmer, QIP 10, 755 (2011), doi:10.1007/s11128-011-0292-4; Müller et al., PRL 102, 170502 (2009)
- Monz et al., PRL 106, 130506 (2011); Monz et al., PRL 102, 040501 (2009); Mølmer & Sørensen, PRL 82, 1835 (1999); Maslov & Nam, New J. Phys. 20, 033018 (2018), arXiv:1707.06356
- Miller, Maslov, Dueck, "A transformation based algorithm for reversible logic synthesis", DAC 2003; Sleator & Weinfurter, PRL 74, 4087 (1995); Barenco et al., PRA 52, 3457 (1995)
