# S5 results note: fired shots vs transport scale s (Tue Dec 1, 2026, ET)

A, MODELED. Simulation and analysis only. The Nov 30 plan file and records were not edited. Proposed GO / NO-GO lines are taken from `docs/S3_LAB_STANDARD_ADDENDUM_DRAFT.md` (not registered). This note reports numbers against those lines and does not attach a decision label.

## Method
Same Helios noise model and transport-scale definition as the Dec 1 sweep: s is the fraction of a full depth-1 transport charged per sequential 2Q step. Lobe mass is the mass on bins 168–174 and 850–856. Shot model (identical for both circuits): two separate runs, each clearing 5σ (3σ also tabulated in the JSON) on all three comparisons, B = 50 interleaved batches, Student-t critical value, planning drift rho = 0.2. Fired shots cover signal + base-4 control (both leakage-post-selected) + control (i). Control (i) lobe mass is the Nov 30 central value (~1.5e-6; negligible).

Code for this table: `code/s5_sweep_shots_rerun_2026-12-01.py` (dated copy of `code/s5_sweep_shots.py`; output path changed so existing files were not overwritten). Data: `data/s5sweep_*.json`, Nov 30 heralded fills read-only from `shor21_plan_2026-11-30/data/`, output `data/s5_sweep_shots_rerun_2026-12-01.json`. Pessimistic (unheralded) and coherent-ZZ runs stay off this curve.

Dec 1 sweep points (ALLDONE 12:01:49 ET): both circuits at s = 1/12, 1/8, 1/4; A2 also at s = 1/6 (base-2 only), 1/3, 1/2. Nov 30 heralded fills: s = 0 (no_memory), s = 1/20 (optimistic), and the central s = 1/6 point for Gidney (both bases) and for A2 base-4. A2 s = 1/6 is therefore mixed (Dec 1 b2 lobe 0.1273, Nov 30 b4 lobe 0.0262). The A2 s = 1/6 Dec 1 b2 lobe differs from the Nov 30 central 0.126 by 0.0013, within the ≤ 0.004 seed spread.

## 5σ fired shots, both runs together (A, MODELED)

### Gidney (2,405 two-qubit gates)

| s | source | lobe b2 | lobe b4 | P(no leak) | kept / arm / run | fired (two runs) |
|---|---|---|---|---|---|---|
| 0.0000 | Nov 30 | 0.1371 | 0.0181 | 0.5615 | 501 | 4,574 |
| 0.0500 | Nov 30 | 0.1220 | 0.0204 | 0.2729 | 647 | 10,773 |
| 0.0833 | Dec 1 | 0.1092 | 0.0206 | 0.1687 | 787 | 20,234 |
| 0.1250 | Dec 1 | 0.1080 | 0.0225 | 0.0925 | 856 | 38,742 |
| 0.1667 | Nov 30 (central) | 0.1020 | 0.0212 | 0.0507 | 911 | 73,733 |
| 0.2500 | Dec 1 | 0.0879 | 0.0239 | 0.0152 | 1,359 | 359,721 |

Gidney was not re-swept at s = 1/3 or s = 1/2 on Dec 1.

### A2 (1,910 native 2Q)

| s | source | lobe b2 | lobe b4 | P(no leak) | kept / arm / run | fired (two runs) |
|---|---|---|---|---|---|---|
| 0.0000 | Nov 30 | 0.1632 | 0.0159 | 0.6323 | 365 | 3,036 |
| 0.0500 | Nov 30 | 0.1535 | 0.0183 | 0.3565 | 422 | 5,572 |
| 0.0833 | Dec 1 | 0.1450 | 0.0178 | 0.2433 | 456 | 8,401 |
| 0.1250 | Dec 1 | 0.1305 | 0.0195 | 0.1509 | 564 | 16,073 |
| 0.1667 | mixed (Dec 1 b2, Nov 30 b4) | 0.1273 | 0.0262 | 0.0936 | 706 | 31,565 |
| 0.2500 | Dec 1 | 0.1112 | 0.0243 | 0.0360 | 859 | 97,129 |
| 0.3333 | Dec 1 | 0.1030 | 0.0239 | 0.0139 | 984 | 285,926 |
| 0.5000 | Dec 1 | 0.0808 | 0.0319 | 0.0021 | 2,479 | 4,834,909 |

## Where the curves cross the proposed lines (A, MODELED)

Proposed lines (for Sterling; not registered): GO if the emulator-calibrated need is ≤ 35,000 fired; NO-GO above 100,000 fired, or if the emulator shows s ≥ 1/3. Crossings below are log-linear in fired shots versus s, at 5σ.

| Circuit | GO (35,000 fired) | NO-GO (100,000 fired) | s ≥ 1/3 rule | Central s = 1/6 fired | versus the proposed lines |
|---|---|---|---|---|---|
| A2 | s ≈ 0.174 (between 0.1667 at 31,565 and 0.2500 at 97,129) | s ≈ 0.252 (between 0.2500 at 97,129 and 0.3333 at 285,926) | At s = 0.3333 the s-rule alone is already NO-GO, and shots are 285,926 | 31,565 | At s = 1/6, just under the 35,000 line. At s = 1/4, 97,129, just under 100,000. |
| Gidney | s ≈ 0.118 (between 0.0833 at 20,234 and 0.1250 at 38,742) | s ≈ 0.183 (between 0.1667 at 73,733 and 0.2500 at 359,721) | No Dec 1 Gidney point at s = 1/3; if an emulator showed s ≥ 1/3 the s-rule alone would be NO-GO. At s = 1/4 shots are already 359,721 | 73,733 | At s = 1/6, between the two fired-shot lines (above 35,000, below 100,000). At s = 1/4, 359,721, above 100,000. |

Exact interpolants in `data/s5_sweep_shots_rerun_2026-12-01.json`: A2 GO s = 0.174356, NO-GO s = 0.252247; Gidney GO s = 0.118479, NO-GO s = 0.182716.

## Negatives and limits (A, MODELED)

- Gidney is less tolerant of transport than A2: its 35,000 line is at s ≈ 0.118 versus A2 at s ≈ 0.174, and its 100,000 line is at s ≈ 0.183 versus A2 at s ≈ 0.252.
- Under the Nov 30 central assumption (s = 1/6), Gidney already sits above the proposed 35,000 GO line (73,733 fired). A2 at the same s is 31,565, just under that line, but A2's s = 1/6 base-4 lobe is a Nov 30 fill, not a new Dec 1 point.
- At s = 1/4, Gidney is well above 100,000 (359,721). A2 is 97,129, just under 100,000, then crosses it at s ≈ 0.252.
- The signal lobe stays above the random baseline 14/1024 ≈ 0.0137 out to s = 1/2 on A2 (0.0808) and to s = 1/4 on Gidney (0.0879). What drives the shot counts through the lines is leakage post-selection, not lobe collapse: P(no leak) falls to 0.0507 (Gidney) and 0.0936 (A2) at s = 1/6, and to 0.0152 (Gidney) and 0.0360 (A2) at s = 1/4.
- These crossings are interpolations of a Helios-model curve. A Helios emulator is still the only way to pin s for this circuit shape. That access still needs Sterling's GO. No vendor API, quantum time, or contact was used for this note.

3σ figures and HQC estimates (H-series formula; Helios pricing is not public) are in `data/s5_sweep_shots_rerun_2026-12-01.json`. A prior write of the same numbers, left unchanged, is in `data/s5_sweep_shots.json` and `docs/S5_SWEEP_RESULTS_2026-12-01.md`.
