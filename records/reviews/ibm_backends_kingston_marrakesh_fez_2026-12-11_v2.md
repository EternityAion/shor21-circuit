# IBM backends: ibm_kingston, ibm_marrakesh, ibm_fez — comparison v2 (Fri Dec 11, 2026)

Read-only. No job submitted. Written for Sterling t1244u. The v1 files (`ibm_backends_kingston_marrakesh_fez_2026-12-11.md/.json`) are unchanged.
**Changes from v1:** (1) per-qubit T1, T2 and readout tables added beside chip medians; (2) the "calibration stability" line is dropped and replaced by the dates IBM attaches to each CZ error; (3) GHZ chain scores are set aside (not part of this step).

Sources (all times ET):
- ibm_fez run qubits: `/workspace/eternity-qjr/weekly/2026-12-11/x4_echo_run/calibration_pre_submit_2026-12-11_172346ET.json` (sha256 `c98900ff683b7bccc7dc25abde553ac39ba4db63be020038e4e5660c30af687a`), calibration last_update 4:07:18 PM ET, read 2026-12-11 05:23:46 PM ET.
- kingston, marrakesh, and all CZ dates: `/workspace/eternity-qjr/research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11/live_read_v3_readonly_2026-12-11_181936ET.json` (sha256 `d89a6b8f634a988640cd7104510c421ca52a8a6901654ca1dae713e08bf5b347`), read kingston 2026-12-11 06:19:37 PM ET, marrakesh and fez 2026-12-11 06:19:43 PM ET. Script `readonly_live_read_v3.py` in the same folder.

## 1. Per-qubit T1, T2, readout beside chip medians

### ibm_fez — the six qubits we ran on (saved 4:07:18 PM ET calibration)

| qubit | T1 (µs) | T2 (µs) | readout error | p(1|0) | p(0|1) |
|---|---|---|---|---|---|
| 101 | 274.5 | 236.9 | 0.0330 | 0.0305 | 0.0354 |
| 116 | 179.6 | 164.9 | 0.0177 | 0.0132 | 0.0222 |
| 120 | 114.9 | 154.7 | 0.0156 | 0.0129 | 0.0183 |
| 121 | 135.9 | 159.8 | 0.0073 | 0.0051 | 0.0095 |
| 122 | 121.9 | 61.5 | 0.0057 | 0.0039 | 0.0076 |
| 123 | 155.9 | 114.5 | 0.0056 | 0.0044 | 0.0068 |
| **chip median (156)** | **130.8** | **91.9** | **0.0109** | **0.0077** | **0.0142** |

T1, T2, readout error and their chip medians come from the saved 4:07:18 PM ET file. That file does not store p(1|0)/p(0|1); those two columns come from the 6:19:43 PM ET live read of the same calibration (same last_update 4:07:18 PM ET; T1, T2, readout identical to the saved file).

### ibm_kingston — Rule B picks [79, 91, 92, 93, 94, 95] (calibration last_update 2026-12-11 04:07:50 PM ET, read 2026-12-11 06:19:37 PM ET)

| qubit | T1 (µs) | T2 (µs) | readout error | p(1|0) | p(0|1) |
|---|---|---|---|---|---|
| 79 | 303.0 | 102.8 | 0.0054 | 0.0017 | 0.0090 |
| 91 | 169.1 | 122.0 | 0.0029 | 0.0012 | 0.0046 |
| 92 | 285.2 | 304.1 | 0.0330 | 0.0396 | 0.0264 |
| 93 | 402.8 | 142.1 | 0.0033 | 0.0020 | 0.0046 |
| 94 | 285.6 | 204.4 | 0.0315 | 0.0320 | 0.0310 |
| 95 | 301.4 | 345.3 | 0.0071 | 0.0051 | 0.0090 |
| **chip median (156)** | **250.5** | **146.5** | **0.0099** | **0.0051** | **0.0129** |

### ibm_marrakesh — Rule B picks [91, 98, 109, 110, 111, 112] (calibration last_update 2026-12-11 04:39:26 PM ET, read 2026-12-11 06:19:43 PM ET)

| qubit | T1 (µs) | T2 (µs) | readout error | p(1|0) | p(0|1) |
|---|---|---|---|---|---|
| 91 | 111.9 | 170.7 | 0.0447 | 0.0510 | 0.0383 |
| 98 | 337.9 | 77.0 | 0.0165 | 0.0012 | 0.0317 |
| 109 | 281.8 | 95.7 | 0.0142 | 0.0100 | 0.0183 |
| 110 | 260.1 | 184.4 | 0.0205 | 0.0183 | 0.0227 |
| 111 | 168.3 | 95.6 | 0.0225 | 0.0195 | 0.0254 |
| 112 | 232.9 | 168.1 | 0.0199 | 0.0203 | 0.0195 |
| **chip median (156)** | **161.5** | **93.3** | **0.0191** | **0.0145** | **0.0247** |

Note: fez 122 (T2 61.5 µs), marrakesh 98 (T2 77.0 µs) and kingston 79 (T2 102.8 µs) are below their chip-median T2 but above the half-median Rule B cutoff.

## 2. Dates IBM gives with each CZ error (replaces the dropped "calibration stability" line)

Read with `properties().gate_property('cz', (a,b), 'gate_error')`, which returns (value, date), for both directions of all 176 edges (352 entries) on each machine.

| | ibm_fez | ibm_kingston | ibm_marrakesh |
|---|---|---|---|
| calibration last_update_date | 2026-12-11 04:07:18 PM ET | 2026-12-11 04:07:50 PM ET | 2026-12-11 04:39:26 PM ET |
| distinct CZ date stamps (352 entries) | 144 | 157 | 141 |
| earliest CZ date | Dec 03 06:07:44 AM ET | Dec 09 06:52:47 PM ET | Dec 02 01:32:57 AM ET |
| latest CZ date | Dec 11 04:35:33 PM ET | Dec 11 04:15:26 PM ET | Dec 11 04:52:39 PM ET |
| edges measured Dec 11 early morning | 169 of 176, 04:02:56 AM ET to 04:09:01 AM ET | 170 of 176, 04:04:22 AM ET to 04:09:50 AM ET | 169 of 176, 05:55:19 AM ET to 06:02:34 AM ET |
| edges dated before Dec 11 | 6 (49-50 Dec 09, 54-55 Dec 10, 71-72 Dec 03, 72-73 Dec 03, 145-146 Dec 10, 149-150 Dec 06) | 2 (111-112 Dec 09, 131-132 Dec 09) | 6 (21-36 Dec 09, 38-49 Dec 09, 60-61 Dec 09, 81-82 Dec 03, 82-83 Dec 02, 83-96 Dec 08) |
| edges dated after last_update | 1 (32-33 04:35:33 PM ET, error = 1) | 4 (112-113 04:15:25 PM ET, error = 1, 130-131 04:15:26 PM ET, error = 1, 145-146 04:15:25 PM ET, error = 1, 146-147 04:15:25 PM ET, error = 1) | 1 (113-119 04:52:39 PM ET, error = 1) |
| 5 Rule B edges: dates | 122-123 04:03:57 AM ET, 121-122 04:07:22 AM ET, 116-121 04:04:31 AM ET, 120-121 04:05:11 AM ET, 101-116 04:08:11 AM ET | 91-92 04:06:31 AM ET, 92-93 04:06:54 AM ET, 93-94 04:09:06 AM ET, 79-93 04:07:49 AM ET, 94-95 04:04:36 AM ET | 109-110 06:02:01 AM ET, 110-111 06:00:49 AM ET, 98-111 06:01:07 AM ET, 111-112 06:01:24 AM ET, 91-98 06:00:03 AM ET |
| 5 Rule B edges predate last_update? | yes, all 5 | yes, all 5 | yes, all 5 |

**What the dates show:**
- On all three machines the CZ errors were measured in one early-morning batch on Dec 11 (fez about 4:03–4:09 AM ET, kingston about 4:04–4:10 AM ET, marrakesh about 5:55–6:03 AM ET). The afternoon last_update_date (fez 4:07:18 PM, kingston 4:07:50 PM, marrakesh 4:39:26 PM ET) is not when the CZ errors were measured.
- After that batch, the only CZ entries with newer dates are a few edges set to error = 1 in the afternoon (fez 1, kingston 4, marrakesh 1), which marks them unusable. No usable CZ value was re-measured after the morning batch.
- A few edges carry older dates (fez 6, kingston 2, marrakesh 6, back to Dec 2–3); IBM kept their last value.
- So the identical fez CZ values at 12:58, 5:22, 5:25 and 5:41 PM ET (and at 6:19 PM ET, identical to the 5:23 PM saved file: True) mean the CZ errors were not re-measured across the 4:07 PM update. That says nothing about stability. v1's stability line is withdrawn.
- All 5 Rule B edges on each machine were measured that morning, before that machine's last_update_date.
- Qubit values follow the same pattern (same read): T1/T2 dated about 2:20–4:06 AM ET, readout about 6:53–9:09 AM ET on Dec 11.

## 3. Rule B score: picked six vs chip medians

Rule B score = product over the 918 CZ of (1 − CZ error of its edge) × product over the 6 measured qubits of (1 − readout error). At chip medians: (1 − median CZ)^918 × (1 − median readout)^6, medians as in the Stage B fetch code (both directions, values ≥ 1 excluded).

| machine | picked six | score | chip-median score | median CZ | median readout | source |
|---|---|---|---|---|---|---|
| ibm_fez | [101, 116, 120, 121, 122, 123] | 0.1458 | 0.0961 | 2.4769e-03 | 0.0109 | saved 4:07:18 PM ET cal |
| ibm_kingston | [79, 91, 92, 93, 94, 95] | 0.2744 | 0.1947 | 1.7161e-03 | 0.0099 | read 2026-12-11 06:19:37 PM ET |
| ibm_marrakesh | [91, 98, 109, 110, 111, 112] | 0.2048 | 0.0758 | 2.6811e-03 | 0.0191 | read 2026-12-11 06:19:43 PM ET |

Calibration-based estimates only, not measurements.
