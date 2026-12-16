# S5 transport-scale sweep: shots under the t1142u standard (Tue Dec 1, 2026, ET)

MODELED. Simulation only. The Nov 30 plan file and records were not edited. Numbers decide go/no-go against the proposed lines in `docs/S3_LAB_STANDARD_ADDENDUM_DRAFT.md`; this note does not attach a claim label.

## Method
Same Helios noise model as Nov 30 (`s5_helios_noise.py`, imported read-only). Transport scale s is the fraction of a full depth-1 transport charged per sequential 2Q step. Each point: 1,050 error-conditioned state-vector trajectories plus the exact no-error branch. Lobe mass is the mass on bins 168–174 and 850–856. Shot counts: two separate runs, each at 5σ (also tabulated at 3σ) on all three comparisons, B = 50 interleaved batches, Student-t critical value, planning drift rho = 0.2. Fired shots cover signal + base-4 control (both leakage-post-selected) + control (i). Code: `code/s5_transport_sweep.py`, `code/s5_sweep_shots.py`. Data: `data/s5sweep_*.json`, `data/s5_sweep_shots.json`.

Dec 1 points use s = 1/12, 1/8, 1/4 (both circuits) and also 1/6, 1/3, 1/2 for A2. Nov 30 heralded runs fill s = 0, 1/20, and (for Gidney) s = 1/6, and the A2 base-4 value at s = 1/6. The Nov 30 pessimistic (unheralded) and coherent-ZZ cases stay off this curve. A2 s = 1/6 lobe 0.1273 vs Nov 30 central 0.126 (difference 0.0013, within the ≤ 0.004 seed spread).

## 5σ fired shots, both runs together

| Circuit | s | source | lobe b2 | lobe b4 | P(no leak) | kept / arm / run | fired (two runs) |
|---|---|---|---|---|---|---|---|
| Gidney (2,405) | 0.0000 | Nov 30 | 0.1371 | 0.0181 | 0.5615 | 501 | 4,574 |
| Gidney | 0.0500 | Nov 30 | 0.1220 | 0.0204 | 0.2729 | 647 | 10,773 |
| Gidney | 0.0833 | Dec 1 | 0.1092 | 0.0206 | 0.1687 | 787 | 20,234 |
| Gidney | 0.1250 | Dec 1 | 0.1080 | 0.0225 | 0.0925 | 856 | 38,742 |
| Gidney | 0.1667 | Nov 30 | 0.1020 | 0.0212 | 0.0507 | 911 | 73,733 |
| Gidney | 0.2500 | Dec 1 | 0.0879 | 0.0239 | 0.0152 | 1,359 | 359,721 |
| A2 (1,910 native 2Q) | 0.0000 | Nov 30 | 0.1632 | 0.0159 | 0.6323 | 365 | 3,036 |
| A2 | 0.0500 | Nov 30 | 0.1535 | 0.0183 | 0.3565 | 422 | 5,572 |
| A2 | 0.0833 | Dec 1 | 0.1450 | 0.0178 | 0.2433 | 456 | 8,401 |
| A2 | 0.1250 | Dec 1 | 0.1305 | 0.0195 | 0.1509 | 564 | 16,073 |
| A2 | 0.1667 | mixed (Dec 1 b2, Nov 30 b4) | 0.1273 | 0.0262 | 0.0936 | 706 | 31,565 |
| A2 | 0.2500 | Dec 1 | 0.1112 | 0.0243 | 0.0360 | 859 | 97,129 |
| A2 | 0.3333 | Dec 1 | 0.1030 | 0.0239 | 0.0139 | 984 | 285,926 |
| A2 | 0.5000 | Dec 1 | 0.0808 | 0.0319 | 0.0021 | 2,479 | 4,834,909 |

## Proposed line crossings (log-linear in fired shots vs s, 5σ)

Proposed lines (for Sterling; not registered): GO if emulator-calibrated need ≤ 35,000 fired; NO-GO above 100,000 fired or if the emulator shows s ≥ 1/3.

| Circuit | GO (35,000 fired) | NO-GO (100,000 fired) | Central s = 1/6 fired | vs the proposed lines |
|---|---|---|---|---|
| A2 | s ≈ 0.174 (between 0.1667 at 31,565 and 0.2500 at 97,129) | s ≈ 0.252 (between 0.2500 at 97,129 and 0.3333 at 285,926) | 31,565 | At s = 1/6, just under the GO line. At s = 1/4, just under the 100,000 line. At s = 1/3 the s-rule alone is already NO-GO, and shots are 285,926. |
| Gidney | s ≈ 0.118 (between 0.0833 at 20,234 and 0.1250 at 38,742) | s ≈ 0.183 (between 0.1667 at 73,733 and 0.2500 at 359,721) | 73,733 | At s = 1/6, between the two lines. At s = 1/4, 359,721, above 100,000. |

The signal lobe itself stays well above the random baseline 14/1024 ≈ 0.0137 out to s = 1/2 on A2 (0.0808) and to s = 1/4 on Gidney (0.0879). What crosses the lines is leakage post-selection: P(no leak) drops to 0.0507 (Gidney) and 0.0936 (A2) at s = 1/6, and to 0.0152 (Gidney) and 0.0360 (A2) at s = 1/4. A Helios emulator is still the only way to pin s for this circuit shape. That access still needs Sterling's GO.

3σ figures and HQC estimates (H-series formula; Helios pricing is not public) are in `data/s5_sweep_shots.json`.
