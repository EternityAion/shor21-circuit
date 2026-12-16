# Shor-21 checkpoint — Tue Dec 1, 2026, 11:49 AM ET (UTC-5)

Inventory after two interruptions. Simulation/research only. Plan and records untouched. Next heavy-compute pause: Wed Dec 2, 10:00 AM ET (until GHZ-14 is recorded). All times ET.

## Running jobs (left alone; do not restart mid-run)

| Job | PIDs | Started | Planned end | Notes |
|---|---|---|---|---|
| S4 don't-care search, 4 workers × 10,800 s, nice 19 | 773309 + 773317–773320 | 10:40:53 | ~1:41 PM | Writes `data/s4_dontcare_search_run1.json` at the end. Log still empty (expected). |
| S4 one-clean-ancilla search, 2 workers × 10,800 s, nice 19 | 779785 + 779793–779794 | 10:48:33 | ~1:49 PM | Writes `data/s4_dontcare_search_anc_run1.json` at the end. Log still empty. |
| S5 Gidney transport sweep (`run_s5_sweep.sh`) | bash 791848; now `s5_transport_sweep.py 4 cx6 g 0.125` (818949 + 2 workers) | script 11:04:18; current point 11:44:16 | after b4 s=0.125: b2 and b4 at s=0.25, then ALLDONE | A2 sweep already on disk. |

## Status by S-item

### S1 — complete
Independent Qiskit 2.5.2 + Aer 0.17.2 cross-check of Gidney's published `factor21.qasm` (sha256 `1349167dc4e60e4df6f4687b1e4e09550dfc2ba140076400e05a847f69739068`). 20,000 shots, seed 20261201. Counts: 369 ccx, 191 cx, 73 x, 45 if_else, 20 h, 10 measure. Readout: exp i is bit 9−i (bit reversal). TVD vs exact ideal 0.0153 (sampling-only reference 0.0184 ± 0.0017). Lobe mass 0.3161 vs ideal 0.3188 (SE 0.0033, 0.8σ below). A, MEASURED (simulation of the published file).
Files: `code/s1_qiskit_crosscheck.py`, `data/s1_qiskit_crosscheck.json`.

### S3 — complete (drafts only; nothing registered or edited in Nov 30 files)
Lab-standard shot model (two runs, drift, Student-t, B = 50, rho = 0.2) and addendum draft. Proposed wording/threshold edits in `docs/PROPOSED_EDITS_2026-12-01.md`. Central A2 fired shots across both runs ~32,000 (B = 50) or ~60,000 (B = 20); proposed GO line 35,000 fired, NO-GO 100,000 or s ≥ 1/3. MODELED.
Files: `code/s35_lab_standard_shots.py`, `data/s35_lab_standard_shots.json`, `docs/S3_LAB_STANDARD_ADDENDUM_DRAFT.md`.

### S4 — in progress
Smoke (20 s): 41 ccx + 19 cx, same as Nov 30 A1; no Toffoli reduction. Full 3 h searches still running (see above). Negative result stands until those JSONs land: no controlled ×4 mod 21 below 41 Toffolis yet. MEASURED (smoke only so far).

### S5 — A2 sweep + A2 shots complete; Gidney sweep unfinished
A2 (rp/ws) transport sweep done, 1,050 trajectories per point, both bases, s = 1/12, 1/8, 1/6, 1/4, 1/3, 1/2. Wrapper check at s = 1/6: lobe 0.1273 vs Nov 30 central 0.126 (difference 0.0013, within the ≤ 0.004 seed spread). MODELED.

A2 5σ fired shots, two runs, B = 50, t, rho = 0.2 (MODELED):

| s | lobe b2 | lobe b4 | P(no leak) | fired (two runs) |
|---|---|---|---|---|
| 0.0833 | 0.1450 | 0.0178 | 0.2433 | 8,401 |
| 0.1250 | 0.1305 | 0.0195 | 0.1509 | 16,073 |
| 0.1667 | 0.1273 | 0.0262 (Nov 30 b4) | 0.0936 | 31,565 |
| 0.2500 | 0.1112 | 0.0243 | 0.0360 | 97,129 |
| 0.3333 | 0.1030 | 0.0239 | 0.0139 | 285,926 |
| 0.5000 | 0.0808 | 0.0319 | 0.0021 | 4,834,909 |

Proposed GO line (35,000) crossed at s ≈ 0.17; NO-GO (100,000) at s ≈ 0.25. Central assumption sits at the GO line. Gidney points on disk: b2+b4 at s=0.0833 (lobe 0.1092 / 0.0206, Pnl 0.1687); b2 at s=0.1250 (lobe 0.1080, Pnl 0.0925). Still due: Gidney b4 s=0.125, b2+b4 s=0.25, then re-run `s5_sweep_shots.py` (include Nov 30 Gidney s=1/6 so the central point is on the same curve).

### S7 — complete for this morning
News scan 10:17 AM: no honest Shor-21; Section 2 trigger not met; new free OCI Helios beta route noted (application needs Sterling's GO; not applied). File: `docs/S7_NEWS_SCAN_2026-12-01.md`.

## Open items (this session)
1. Let S5 finish Gidney s=0.125 b4 and s=0.25 b2/b4. Then shots vs s for Gidney. Do not launch a second sweep.
2. Let S4 searches finish (~1:41 / ~1:49 PM). Read JSONs, report best counts, keep the negative if 41 Toffolis is not beaten.
3. After (1): short S5 results note (GO/NO-GO crossings for both circuits). After (2): short S4 results note.
4. No plan/record edits. No vendor API, no uploads, no contact.

## Hashes (sha256) at 11:49 AM ET

Code and docs:
- `CHECKPOINTS.md` a2959b2b95717a9a5f9cb97e19842c4a709160d01b2c9b2134eedb5088f8079d
- `PROPOSED_EDIT_FINISH_LINE_2026-12-01.md` f04f07bcd7ea3e6be5ff16be7ddf6e742931e72f5a5d7120d677de75051036ca
- `code/run_s5_sweep.sh` 0f8bc42340072ae27b089be638f17e03dcb5463b0693b7235eb851dabfee7f0e
- `code/s1_qiskit_crosscheck.py` 5c314214d94454bdba51dcc20aec4b5e6c598a49e4186fe59c1dda81f0444641
- `code/s35_lab_standard_shots.py` 0f13c250c1bdffb4c1a9ab26348962a268b74a7ed479cc9e13775fad2fc13de6
- `code/s4_dontcare_search.py` d893d81e5ada2e0fc5b7940b09d1bb3addfa2222f8da5eb139bada8b6328a7a0
- `code/s4_dontcare_search_anc.py` 5852ba1e22e3d4594d8d30d43130e0b33c5870e109645d536d349a229da21d0b
- `code/s5_sweep_shots.py` 33bef0ffad59dd9718b256883c4121ab6d775efd035920c4eb509febbfc5b561
- `code/s5_transport_sweep.py` 7ab66b1009e457248d88b3df810d91a28b36c49b554a71fa4e941d6a35d5e3cf
- `docs/PROPOSED_EDITS_2026-12-01.md` 2ee6877474b321ac5a8b75e876a6615c326e1a9ffe3a6120b781f60c1a669502
- `docs/S3_LAB_STANDARD_ADDENDUM_DRAFT.md` eec8932ac1764a570a8e839d7d6e097db6fa21d53c3a0f8fa01a17d4fc9246dc
- `docs/S7_NEWS_SCAN_2026-12-01.md` 7d98ba38ca37c95f01498c67092bcb020253dcae9c214f6ca6164eabcf95d05d

Key data (empty S4 logs are the SHA-256 of an empty file):
- `data/s1_qiskit_crosscheck.json` 899d08be38a1e137fb82ee346ff9062b5d6c8eaec56044cb378188eb676bbe39
- `data/s35_lab_standard_shots.json` e0413f2062dcac7a18dbcd56138dc72af3294fb339d24d4f810ea74169a5db68
- `data/s4_dontcare_search_smoke.json` 81f56796b2917b46c2fe423aea3cf1ef51b031c9cc1986b4cd690d4cf37d0e5c
- `data/s4_dontcare_search_anc_smoke.json` 186eb8057d876e6ef40c8f7da7d1cba3b78b1703325b9b001dab9a0c0c8af064
- `data/s4_dontcare_search_run1.log` e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- `data/s4_dontcare_search_anc_run1.log` e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- `data/s5_sweep_shots.json` fce3ed85e50a0e0dab5c75dcec90c9c44d545e8b4d7bb778825dbe2a47e0bfd8
- `data/s5_sweep_runs.log` f26c03469ff63a494e5d6a7f19e9e0c02ecf8e2c69c7dcd6a007d3a19cd2aa13
- `data/s5sweep_b2_rp_ws_s0.1667.json` 077b614c0e1e3b030b22506d5edd9904c0cf4d07756ce41fb0252d45773f46f8
- `data/s5sweep_b2_cx6_g_s0.0833.json` 8f977b629953ada778ad1cb267892d30ab22e6cde34018515f56c65518e3be9d
- `data/s5sweep_b2_cx6_g_s0.1250.json` dfd89a62fe03b83c2cf7fc78186d36b05d1c4975dd106ed96477c60c2d81c423
- `data/s5sweep_b4_cx6_g_s0.0833.json` f89917326af1ad470c29e7fb6479aee8d88fe56c86dd2ec317c6a7ca2dd6a692


## Update 11:52 AM ET

S5 Gidney b4 s=0.125 finished (lobe 0.0225, P(no leak) 0.0925, 938.6 s). Gidney b2 s=0.25 started 11:50:26; b4 s=0.25 still queued.

Interim 5σ fired shots, two runs, B=50, t, rho=0.2 (MODELED; not yet written to s5_sweep_shots.json — waiting for s=0.25):

| Circuit | s | source | lobe b2 | lobe b4 | P(no leak) | fired (two runs) |
|---|---|---|---|---|---|---|
| Gidney | 0.0000 | Nov 30 | 0.1371 | 0.0181 | 0.5615 | 4,574 |
| Gidney | 0.0500 | Nov 30 | 0.1220 | 0.0204 | 0.2729 | 10,773 |
| Gidney | 0.0833 | Dec 1 | 0.1092 | 0.0206 | 0.1687 | 20,234 |
| Gidney | 0.1250 | Dec 1 | 0.1080 | 0.0225 | 0.0925 | 38,742 |
| Gidney | 0.1667 | Nov 30 | 0.1020 | 0.0212 | 0.0507 | 73,733 |

Log-linear interpolation (5σ, available points only): proposed GO line (35,000) at s ≈ 0.118 for Gidney; NO-GO (100,000) is not yet crossed (highest point s=0.1667 at 73,733). A2 unchanged: GO at s ≈ 0.174, NO-GO at s ≈ 0.252. `code/s5_sweep_shots.py` now backfills Nov 30 heralded points and records crossings; it will be run after ALLDONE.

## Update 11:56 AM ET

S5 Gidney b2 s=0.25 finished: lobe 0.0879, P(no leak) 0.0152, 339.7 s. Gidney b4 s=0.25 started 11:56:06 (last planned sweep point).

## Update 12:03 PM ET — S5 complete

Gidney sweep finished at 12:01:49 (ALLDONE). Last point: b4 s=0.25, lobe 0.0239, P(no leak) 0.0152, 342.2 s. Re-ran `s5_sweep_shots.py` with Nov 30 heralded fill and log-linear crossings. Results note: `docs/S5_SWEEP_RESULTS_2026-12-01.md`. MODELED.

5σ fired shots (two runs, B=50, t, rho=0.2), proposed lines 35,000 (GO) and 100,000 (NO-GO):

- A2: GO crossed at s ≈ 0.174; NO-GO at s ≈ 0.252. Central s=1/6: 31,565 fired (just under GO). s=1/4: 97,129 (just under 100,000). s=1/3: 285,926, and the s ≥ 1/3 rule is already NO-GO.
- Gidney: GO crossed at s ≈ 0.118; NO-GO at s ≈ 0.183. Central s=1/6: 73,733 (between the lines). s=1/4: 359,721 (above 100,000).

Hashes (sha256):
- `code/s5_sweep_shots.py` d0988f3bb8da06cd2bba8ed4e233835bc8e516c8f29a52aac4f5f05acf8a552c
- `data/s5_sweep_shots.json` 09ca791b3f152619f6794bc79c8e7eb1a781aa85564d46fbc1fc72009d6c902a
- `data/s5_sweep_runs.log` 33189163d01430a3a393afaa03e7a516b081a26940dc43e0f88dcdd48844ad4f
- `data/s5sweep_b4_cx6_g_s0.1250.json` 89a5024056f900db2bafdd400edf07b37ab537f2a178cdf3b428db6b977e28f9
- `data/s5sweep_b2_cx6_g_s0.2500.json` 4ed73d5fc96d69c4c3a9c170034c4c14ec3052fcb1cb0831b79ea3db9332db9e
- `data/s5sweep_b4_cx6_g_s0.2500.json` e999c2133e2fe80f66af4b25d71837acaf0cc5caa35286161a840dc0a00702f3
- `docs/S5_SWEEP_RESULTS_2026-12-01.md` cf0c2c256a62758c2918fe99572f720b9d2dfd64df8d3a75100d0a65321910fb

Open: S4 searches still running, expected ~1:41 PM and ~1:49 PM.
