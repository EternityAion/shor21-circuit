# 40-Toffoli proof attempt: answers to Sterling t1187u

Prepared Thursday Dec 3, 2026, 1:44 PM ET (America/New_York). Research and analysis only. No search was started, no job was submitted, nothing was spent, and the plan and records were not edited.

## Bottom line

There is **no written exhaustive or SAT/exact search** in the tree for whether the conditional ×4 mod 21 block can be done with 40 Toffolis. What exists is a time-bounded **stochastic local search** (Nov 30 window search; Dec 1 don't-care and one-ancilla variants) that starts from Gidney's 41-Toffoli block and looks for a cheaper rewrite. All of those runs finished at **41 Toffolis + 19 CNOTs + 8 X** (MEASURED). The Thursday status already states that this is an upper bound found by search, not a proven minimum, and that "a lower-bound (SAT) attempt at 40 Toffolis is the only way to settle optimality" (Section 8, item 6, proposed, not applied).

A GO on a time limit would therefore be a GO to **write** a SAT (or other exact) encoder and then run a time-boxed instance whose model has to be fixed first. The precise "within X" sentences below are the ones that model would have to use. They cannot be attached to the existing S4 scripts, because those scripts are not exhaustive.

## 1. What the existing search covers, and the sentences a result can use

### Gate set

NCT only, **positive controls only**: X, CNOT, Toffoli (`x`, `cx`, `ccx` in the code). No negated controls, no relative-phase or Margolus Toffolis, no Fredkin, no measurement, no T gates. The three-bit optimal table used for window resynthesis is built from exactly those gates on three lines (`s4_window_search.py`, `build_table`). Cost is lexicographic: Toffoli 10,000, CNOT 100, X 1.

The search treats circuits as **classical permutations**. The Dec 1 docstring says: "NCT circuits are classical permutations: no phases, no ancillas." (The ancilla variant then adds one helper; still no phases.)

### Circuit structure

- **Lines:** 6 in the main search: value bits `val0..val4` on lines 0..4, **control included** on line 5 (`exp1` in Gidney's file). The control is used as scratch and must be restored (`check_cmul` in `s4_common.py`).
- **Start point:** Gidney's controlled ×4 mod 21 block (41 Toffoli + 21 CNOT + 8 X), not a blank canvas.
- **Moves (Dec 1):** (1) random commutation-respecting reorder + exact cancellation of equal gates that can meet; (2) 3-line window resynthesis from the optimal NCT table, with **local don't-cares** (a window only has to match the 3-bit patterns that the 42 spec inputs actually reach); (3) gate deletion or control removal (Toffoli → CNOT, CNOT → X), kept only if the 42-point spec still holds. Worse moves are accepted with probability 0.03. The Nov 30 search is (1) and (2) without local don't-cares and without deletion/control-removal.
- **No global gate-count cap is enumerated.** The cost function prefers fewer Toffolis, then fewer CNOTs, then fewer Xs. The run is a wall-clock limit, not a complete pass over a bounded set.
- **Ordering / symmetry:** only commutation-respecting reordering and 3-line windows. There is no prefix partition, no orbit pruning over the full 6-line group, and no SAT cube split.

### Input domain and don't-cares

The **enforced spec is 42 points only:** control 0 → identity on v = 0..20; control 1 → v → 4v mod 21 on v = 0..20. Values 21..31 are don't-cares for the Dec 1 search (`SPEC_IN` / `SPEC_OUT` in `s4_dontcare_search.py`; re-checked every iteration by `ok()`). The Nov 30 search uses the same 42-point check (`check_cmul`) every iteration; it resynthesizes each 3-line window as a full 8-element permutation (no local don't-cares).

The 42-point spec is the right correctness condition for this block **inside our Shor-21 circuit**, provided the value register stays in 0..20 at block boundaries (it does, if the block meets the spec). Mid-block, the five value lines may hold codes 21..31. That is the don't-care the Dec 1 search exploits.

The Dec 1 run also recorded, on the circuit it found, that control-off is identity on all 32 value codes and that the reverse implements ×16 on 0..20 (`ctrl0_identity_on_all_32` and `reverse_is_x16_on_0_20`, both true). Those are properties of the output circuit, not extra search constraints (except that every iteration already had to pass the 42-point spec). An independent Dec 2 check found that this A1 circuit and Gidney's block agree on all 64 six-bit basis states (`A1_vs_gidney_differs_on_inputs` was an empty list in `a_verify_independent.json`; full 64×64 unitary equality in `e_full_unitary_check.json`, U1).

### Helper qubits

- Main search: **no ancilla**.
- Variant `s4_dontcare_search_anc.py`: **one clean ancilla** on line 6, which "must start and end at 0". The 42-point check is run with `nl=7`, so a leftover 1 on the ancilla fails. The comment notes this would be 16 qubits in the full Shor-21 circuit (15 + 1). Window padding may pull the ancilla into a 3-line window. In run1 the ancilla was **never used** (`ancilla_used`: false).

### What the existing runs actually found (MEASURED)

| Run | Script (sha256) | Effort | Best (ccx / cx / x) |
|---|---|---|---|
| Nov 30 window search | `research/shor21_plan_2026-11-30/code/s4_window_search.py` `b70a7252c353b2a90b947d85a67591f7a6e3ba003571a0d42802d190827651a1` | 7 workers × 600 s, 2,857,105 iterations, seeds 0–6 | 41 / 19 / 8, all 7 workers |
| Dec 1 don't-care | `research/shor21_2026-12-01/code/s4_dontcare_search.py` `d893d81e5ada2e0fc5b7940b09d1bb3addfa2222f8da5eb139bada8b6328a7a0` | 4 workers × 10,800 s, 1,892,124 iterations, `random.Random(1000+s)`, s = 0–3 | 41 / 19 / 8, all 4 workers |
| Dec 1, one clean ancilla | `…/code/s4_dontcare_search_anc.py` `5852ba1e22e3d4594d8d30d43130e0b33c5870e109645d536d349a229da21d0b` | 2 workers × 10,800 s, 906,198 iterations, `random.Random(2000+s)`, s = 0–1 | 41 / 19 / 8; ancilla never used |

Output circuit (the checkable object): `research/shor21_2026-12-01/data/s4_dontcare_search_run1.json`, sha256 `0fd74ae8fbbd88b981df155eab92ee145431cdf17641174cd60947db6d6709c7`, field `best_circuit`. Compact extract: `data/s4_search_extract.json`, sha256 `fef1e52a99bb2651820c38357f8fe8bf345adf8048efdf1f4e73cfe94763efe9`.

### Precise sentences

**For the existing S4 scripts (what we can already say, MEASURED):**

- Found: "A 41-Toffoli, 19-CNOT, 8-X NCT circuit (positive controls, 6 lines, no ancilla) that meets the 42-point controlled-×4-mod-21 spec; found by time-bounded local search starting from Gidney's block."
- Not found: "No 40-Toffoli circuit was found by these local-search runs (2,857,105 + 1,892,124 + 906,198 iterations as above)." This is a **negative search result**, not a lower bound.

**For a future exact/SAT attempt, once the model X is fixed, the two allowed sentences are:**

- Found: "Found a 40-Toffoli circuit within X."
- None: "No circuit with at most 40 Toffolis exists within X."

A complete X, matching the existing library unless we deliberately widen it, would be:

> X = NCT gates X, CNOT and Toffoli with positive controls only; 6 lines (5 value + 1 control, control restored); 0 clean ancillas (or: exactly one clean ancilla that starts and returns to 0); circuit length at most L (or: at most 40 Toffolis and at most C CNOTs and U X gates); exact bitwise spec on the 42 points (v = 0..20, control 0 or 1), optionally also on all 64 basis states; no relative-phase gates, no measurement-based uncomputation, no approximate equality.

L (and C, U) must be stated. Without a length or remaining-gate bound, "at most 40 Toffolis" includes arbitrarily long NCT circuits, which is a different and larger problem.

### What the search does not cover

- Exhaustiveness or a SAT/UNSAT proof (no encoder, no solver script).
- Negated controls.
- Relative-phase Toffolis used as search primitives (those appear only later, in the Helios compile of the 41-Toffoli A1 block, in cancelling pairs; that is A2, not the S4 search).
- Measurement-based uncomputation (the plan estimated a lookup-style construction at about 79 Toffolis and did not build it).
- More than one ancilla; dirty ancillas; helpers that need not return to 0.
- Approximate circuits, or any cost other than exact bitwise equality.
- T-count / Clifford+T optimality.
- A different value encoding (plan loophole C3).
- Starting from a blank circuit rather than Gidney's block (the local search never claims to have explored all 40-Toffoli NCT circuits).

The Nov 30 plan review already recorded this limit: "An exhaustive search at 40 Toffolis is far beyond hours of compute (Gidney credits expensive searches for 41)." Gidney's post thanks Shutty and Madhuk "for making tools and running expensive computer searches to find the conditional-multiplication-by-4-mod-21 subroutine" and says the best he knows uses 41 Toffolis (C: `research/shor21_plan_2026-11-30/sources/algassert_post_2500.html`). That is not a published lower-bound proof either.

## 2. Parallelism and time

### Existing S4 code

It **can shard across cores**, but only as **independent timed restarts**, not by prefix or SAT cube-and-conquer. `multiprocessing.Pool(W)` runs `search(seed, seconds)` for `seed in range(W)`, each with its own RNG. There is no work sharing, no overlap of the search tree, and no combiner other than "keep the cheapest verified circuit." That is embarrassingly parallel for **effort**, with diminishing returns for **finding a better circuit** (every worker of every run already reached 41/19/8, all within a few seconds on the CNOT reductions, and none beat 41 Toffolis).

More time or more cores on these scripts still cannot prove that no 40-Toffoli circuit exists.

### Measured throughput (MEASURED, from the run JSONs)

Dec 1 don't-care, 10,800 s per worker (`s4_dontcare_search_run1.json` / `s4_search_extract.json`):

- Iterations: 473,530; 474,750; 473,064; 470,780. Total 1,892,124.
- Rate: 43.85, 43.96, 43.80, 43.59 iterations/s per worker. Mean **43.80 it/s** = 1,892,124 / (4 × 10,800).

Dec 1 one-ancilla, 10,800 s per worker:

- 453,317 and 452,881. Total 906,198. Mean **41.95 it/s**.

Nov 30 window search, 600 s per worker (`s4_window_search.json`):

- 408,838 + 408,548 + 406,606 + 403,920 + 410,991 + 409,008 + 409,194 = 2,857,105. Mean **680.26 it/s** (no don't-care mask, no deletion moves).

A 20 s smoke on one worker did 1,354 iterations (67.7 it/s). That short-run rate is not used below; the three-hour means are the right baseline. No new probe was run for this note.

This box is 8 cores, 15.6 GiB RAM (`nproc` = 8, `MemTotal` 16,386,416 kB, read Dec 3). The Dec 1 don't-care run already used 4 workers for 3 hours; the ancilla run used 2 more, overlapping in part.

### Wall time if we only re-ran the heuristic (MODELED from the rates above)

Pick a time budget T seconds per worker. Wall time is about T, with W ≤ number of cores.

- On this box: up to 8 workers. In 3 hours, about 8 × 10,800 × 43.8 ≈ 3.8 million don't-care iterations (MODELED). We already did 1.89 million in 3 hours on 4 workers and did not beat 41 Toffolis.
- On a 48-thread server: up to 48 workers if each thread is about as fast as one core here. In 3 hours, about 48 × 10,800 × 43.8 ≈ 23 million don't-care iterations (MODELED). Uncertainty: maybe 0.5–1.5× on per-thread speed (CPU generation, frequency, memory contention). Even the high end is still a local search, not a proof.

### Exhaustive enumeration is not feasible (MODELED counting, not a measured SAT time)

On 6 lines, positive-control NCT has 6 X + 30 CNOT + 60 Toffoli = 96 gate types. The number of length-67 sequences with exactly 40 Toffolis (a one-Toffoli cut from the current 68-gate 41/19/8 shape, with 27 other gates) is

C(67, 40) × 60^40 × 36^27 ≈ 10^131.9

(C(67,40) = 4.105…×10^18; 60^40 ≈ 1.337×10^71; 36^27 ≈ 1.047×10^42). At an optimistic 10^7 circuit checks per second this is about 10^125 seconds. 40 Toffolis alone, with no other gates, is already 60^40 ≈ 1.34×10^71 candidates. This is why the plan called an exhaustive 40-Toffoli search "far beyond hours of compute." Naive enumeration cannot be the method.

### SAT wall time: not estimable from our files

There is no SAT encoder, no CNF, and no solver log, so there is **no measured solver time per instance** to scale to 8 cores or 48 threads. Cube-and-conquer would be the natural way to make a SAT attempt embarrassingly parallel after a split, but that code is not here. I will not invent a SAT runtime.

### Largest honest slice, if you later GO writing and running a SAT attempt

1. **First, write and test the encoder**, and write X down in one paragraph (the sentence in §1). That is not itself the 40-Toffoli search.
2. **Then one time-boxed instance**, with a hard length (or CNOT/X) cap, for example:
   - 6 lines, 0 ancillas;
   - NCT, positive controls only;
   - at most 40 Toffolis, and length at most 67 (or at most 19 CNOTs and 8 Xs);
   - 42-point spec, control restored.
3. Run it under a time limit you set (for example 24 hours on this box, or on a 48-thread server), with solver logs. Outcomes:
   - SAT: a candidate circuit, then the §3 checks, then the "found … within X" sentence.
   - UNSAT with a verified certificate: the "no circuit with at most 40 Toffolis exists within X" sentence, and only that X (including the length cap).
   - Timeout: no proof and no circuit; report the bound and the time.

Anything wider (no length cap, negated controls, relative-phase gates, more ancillas) is a different, larger X and should be a separate GO.

## 3. Checks before any claim

### If a 40-Toffoli circuit is found

Do these before any public wording, using a checker that is not the search's own `sim_perm` as the only evidence. The scripts already on file for A1 are the pattern: `shor21/item4_2026-12-02/code/a_verify_independent.py` (own parser and bit simulator, plus a 15-qubit Qiskit statevector) and `shor21/item4_followup_2026-12-02/code/e_full_unitary_check.py` (Qiskit `Operator` on the 64×64 space, including phases). Plan rule R1 is the same list (`SHOR21_PLAN_REVIEW.md`): state-vector verification on all 21 inputs × control 0/1, including phases (one global phase allowed) and clean ancillas.

1. **All 21 valid inputs, control off and on.** Control off is identity on v = 0..20; control on is v → 4v mod 21; the control line is restored. This is the 42-point spec.
2. **All basis states if the block will sit inside Shor.** At least confirm the 0..20 subspace is invariant. Also report the action on codes 21..31 and on all 64 six-bit inputs. (For an NCT circuit, agreement on all 64 bit-strings plus all phases +1 is full unitary equality. The Dec 2 note in the Thursday status is that this implication should be run as a unitary comparison, not only argued.)
3. **Every helper starts and returns to 0**, on all 42 spec inputs, and on all 64 value+control inputs with helpers initially 0, if any helper is used.
4. **Phase check:** Qiskit `Operator` or statevector, up to one global phase. Mandatory if relative-phase gates are ever allowed in X. For positive-control NCT, the unitary should match a 0/1 permutation matrix (every phase +1), as U2 did for A1 (`max_amplitude_loss` 0, `max_relative_phase_dev` 0).
5. **Independent re-check with a second simulator**, for example Qiskit Aer / `Operator`, not only the search code. If the circuit is dropped into the 15-qubit Shor-21 wrapper, compare the exponent-register distribution to the ideal one, as `a_verify_independent.py` did for A1.
6. **Labels.** Our exact classical checks are **MEASURED**. A/B/C apply only to outside sources (Gidney's post is C). Do not call this a "first" or a "record"; those words need a rule written in advance, and the lab standard's 3σ/5σ tests are for hardware claims, not for an exact circuit identity. If the circuit is used as a claimed new construction, the Dec 2 outside-check refinement still applies: publish the raw circuit and the analysis code, seek an independent replication (plan level A), and say whether it has been independently replicated.

### If none is found

What it proves depends on the method.

- **Existing S4 local search, or a longer rerun of it:** proves nothing about minimality. It only supports the already-recorded negative result: no circuit below 41 Toffolis was found inside those runs. Still an upper bound of 41, not a lower bound of 41.
- **A completed SAT (or other exact) attempt with a verified UNSAT certificate:** proves that **no circuit with at most 40 Toffolis exists within the stated X** (gate set, helpers, length or remaining-gate cap, and spec). It is a lower bound **only inside that model**. It is not a proof of minimal T-count, not a proof that 41 is optimal for Clifford+T, not a proof for relative-phase Toffolis, measurement-based uncomputation, more ancillas, dirty helpers, negated controls, or a different encoding, and not a proof if the length cap is part of X and a longer 40-Toffoli circuit might exist.

### Reproducibility if UNSAT

Keep, and do not overwrite: the encoder and its sha256; the exact model paragraph X; solver name and version; seeds and command lines; the CNF (or a script that rebuilds it bit-identically); wall time and hardware; and an **UNSAT certificate** (DRAT or LRAT if a CDCL SAT solver is used) that a third party can check with a certificate checker such as DRAT-trim. A solver log that merely prints `UNSAT` is not enough. If the method is not SAT, name the corresponding certificate or independently replayable proof object.

## Sources (paths and sha256)

All hashes were computed on this box on Dec 3, 2026.

| File | sha256 |
|---|---|
| `research/shor21_2026-12-01/code/s4_dontcare_search.py` | `d893d81e5ada2e0fc5b7940b09d1bb3addfa2222f8da5eb139bada8b6328a7a0` |
| `research/shor21_2026-12-01/code/s4_dontcare_search_anc.py` | `5852ba1e22e3d4594d8d30d43130e0b33c5870e109645d536d349a229da21d0b` |
| `research/shor21_2026-12-01/data/s4_dontcare_search_run1.json` | `0fd74ae8fbbd88b981df155eab92ee145431cdf17641174cd60947db6d6709c7` |
| `research/shor21_2026-12-01/data/s4_dontcare_search_anc_run1.json` | `f7d253f6b19ffe1cc6d955acd48328386a20e01c490935b46c9815e6de85f61b` |
| `research/shor21_2026-12-01/data/s4_search_extract.json` | `fef1e52a99bb2651820c38357f8fe8bf345adf8048efdf1f4e73cfe94763efe9` |
| `research/shor21_plan_2026-11-30/code/s4_window_search.py` | `b70a7252c353b2a90b947d85a67591f7a6e3ba003571a0d42802d190827651a1` |
| `research/shor21_plan_2026-11-30/code/s4_common.py` | `60b14deb66090af82a86dc8a73da54ad64d4711d9bfae57d5934248209f5aa72` |
| `research/shor21_plan_2026-11-30/data/s4_window_search.json` | `5379c08ca39036fecf68364fdc18dfa41e990bb794f131e0cb0eb1f212f8ce3c` |
| `research/shor21_plan_2026-11-30/data/opt3_table.pkl` | `23d37ea904c66f81f74ec9c3c5e644a03e51b50179196f817735b2c334a9b728` |
| `research/shor21_plan_2026-11-30/SHOR21_PLAN_REVIEW.md` | `55cef3d4c14247e2afa05014712cc9187bd3e40764cb100034d1c30bccd03a45` |
| `shor21/SHOR21_THURSDAY_STATUS_ITEM4_v2_2026-12-02.md` | `be1f023af9d35c59d5b856225c7dd1cf78fff723cac61e568cfd5f05a641ca66` |
| `shor21/item4_2026-12-02/code/a_verify_independent.py` | `590f20803a1231eec1568127eea8dea50a8d46b32fcc9387011091babba9c6c4` |
| `shor21/item4_followup_2026-12-02/code/e_full_unitary_check.py` | `0f7ae6d7804162fae9e51daaef80815902b268ae4ded96e196407a6033c17242` |
| `shor21/item4_followup_2026-12-02/data/e_full_unitary_check.json` | `ac3849461dd30ba2a8205a4b89548d4d219696ee10cb4d0f6785f7df064b2016` |

Also read, not re-hashed above: `CHECKPOINT_1149ET.md`, `CHECKPOINT_1238ET.md`, `CHECKPOINTS.md`, `docs/PROPOSED_EDITS_2026-12-01.md`, and Gidney's post (`sources/algassert_post_2500.html`).
