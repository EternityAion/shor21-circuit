
import json, hashlib, datetime, os, math
from zoneinfo import ZoneInfo
ET=ZoneInfo("America/New_York"); now=lambda: datetime.datetime.now(ET).strftime("%Y-%m-%d %I:%M:%S %p ET")
D="/workspace/eternity-qjr/research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11"; SB="/workspace/eternity-qjr/research/shor21_2026-12-01/stage_b_2026-12-04"; REV="/workspace/eternity-qjr/reviews"
sha=lambda p: hashlib.sha256(open(p,'rb').read()).hexdigest()
cmp=json.load(open(f"{D}/_cmp_v2_build.json")); PB=json.load(open(f"{D}/_pred_build.json"))
lr=json.load(open(f"{D}/live_read_v3_readonly_2026-12-11_181936ET.json"))
LRN="live_read_v3_readonly_2026-12-11_181936ET.json"
def new(p,txt):
    assert not os.path.exists(p), p; open(p,'w').write(txt); return sha(p)
r3=lambda x: f"{x:.3f}"
fr=cmp['fez_run_qubits']
L=["# IBM backends: ibm_kingston, ibm_marrakesh, ibm_fez — comparison v2 (Fri Dec 11, 2026)","",
"Read-only. No job submitted. Written for Sterling t1244u. The v1 files (`ibm_backends_kingston_marrakesh_fez_2026-12-11.md/.json`) are unchanged.",
"**Changes from v1:** (1) per-qubit T1, T2 and readout tables added beside chip medians; (2) the \"calibration stability\" line is dropped and replaced by the dates IBM attaches to each CZ error; (3) GHZ chain scores are set aside (not part of this step).","",
"Sources (all times ET):",
f"- ibm_fez run qubits: `{cmp['sources']['fez_saved_calibration']['path']}` (sha256 `{cmp['sources']['fez_saved_calibration']['sha256']}`), calibration last_update 4:07:18 PM ET, read {cmp['sources']['fez_saved_calibration']['read_ET']}.",
f"- kingston, marrakesh, and all CZ dates: `{cmp['sources']['live_read']['path']}` (sha256 `{cmp['sources']['live_read']['sha256']}`), read kingston {lr['ibm_kingston']['read_ET']}, marrakesh and fez {lr['ibm_marrakesh']['read_ET']}. Script `readonly_live_read_v3.py` in the same folder.","",
"## 1. Per-qubit T1, T2, readout beside chip medians",""]
def table(title,qs,meds,p0110=None,chipp=None):
    o=[f"### {title}","","| qubit | T1 (µs) | T2 (µs) | readout error | p(1|0) | p(0|1) |","|---|---|---|---|---|---|"]
    for q,v in qs.items():
        a=p0110[q] if p0110 else v
        o.append(f"| {q} | {v['t1_us']:.1f} | {v['t2_us']:.1f} | {v['readout_error']:.4f} | {a['p01']:.4f} | {a['p10']:.4f} |")
    c=chipp or meds
    o.append(f"| **chip median (156)** | **{meds['t1_us']:.1f}** | **{meds['t2_us']:.1f}** | **{meds['readout_error']:.4f}** | **{c['p01']:.4f}** | **{c['p10']:.4f}** |"); o.append(""); return o
L+=table("ibm_fez — the six qubits we ran on (saved 4:07:18 PM ET calibration)",fr['qubits'],fr['chip_medians'],fr['live_p01_p10'],fr['live_chip_p01_p10'])
L+=["T1, T2, readout error and their chip medians come from the saved 4:07:18 PM ET file. That file does not store p(1|0)/p(0|1); those two columns come from the 6:19:43 PM ET live read of the same calibration (same last_update 4:07:18 PM ET; T1, T2, readout identical to the saved file).",""]
for m in ['ibm_kingston','ibm_marrakesh']:
    rb=cmp['ruleB_picks'][m]
    L+=table(f"{m} — Rule B picks {rb['pick']} (calibration last_update {rb['last_update_ET']}, read {rb['read_ET']})",rb['qubits'],rb['chip_medians'])
L+=["Note: fez 122 (T2 61.5 µs), marrakesh 98 (T2 77.0 µs) and kingston 79 (T2 102.8 µs) are below their chip-median T2 but above the half-median Rule B cutoff.",""]
L+=["## 2. Dates IBM gives with each CZ error (replaces the dropped \"calibration stability\" line)","",
"Read with `properties().gate_property('cz', (a,b), 'gate_error')`, which returns (value, date), for both directions of all 176 edges (352 entries) on each machine.","",
"| | ibm_fez | ibm_kingston | ibm_marrakesh |","|---|---|---|---|"]
cz=cmp['cz_error_dates']; M=['ibm_fez','ibm_kingston','ibm_marrakesh']
row=lambda lab,f: L.append(f"| {lab} | "+" | ".join(f(cz[m]) for m in M)+" |")
row("calibration last_update_date",lambda c:c['last_update_ET'])
row("distinct CZ date stamps (352 entries)",lambda c:str(c['distinct_timestamps']))
row("earliest CZ date",lambda c:c['earliest_ET'])
row("latest CZ date",lambda c:c['latest_ET'])
row("edges measured Dec 11 early morning",lambda c:f"{c['edges_dated_dec11_before_last_update']} of 176, {c['dec11_window_ET'][0][7:]} to {c['dec11_window_ET'][1][7:]}")
row("edges dated before Dec 11",lambda c:f"{len(c['edges_older_than_dec11'])} ("+", ".join(f"{e['edge']} {e['date_ET'][:6]}" for e in c['edges_older_than_dec11'])+")")
row("edges dated after last_update",lambda c:f"{len(c['edges_dated_after_last_update'])} ("+", ".join(f"{e['edge']} {e['date_ET'][7:]}, error = 1" for e in c['edges_dated_after_last_update'])+")")
row("5 Rule B edges: dates",lambda c:", ".join(f"{e['edge']} {e['date_ET'][7:]}" for e in c['picked_edges']))
row("5 Rule B edges predate last_update?",lambda c:"yes, all 5" if all(e['predates_last_update'] for e in c['picked_edges']) else "NO")
L+=["","**What the dates show:**",
"- On all three machines the CZ errors were measured in one early-morning batch on Dec 11 (fez about 4:03–4:09 AM ET, kingston about 4:04–4:10 AM ET, marrakesh about 5:55–6:03 AM ET). The afternoon last_update_date (fez 4:07:18 PM, kingston 4:07:50 PM, marrakesh 4:39:26 PM ET) is not when the CZ errors were measured.",
"- After that batch, the only CZ entries with newer dates are a few edges set to error = 1 in the afternoon (fez 1, kingston 4, marrakesh 1), which marks them unusable. No usable CZ value was re-measured after the morning batch.",
"- A few edges carry older dates (fez 6, kingston 2, marrakesh 6, back to Dec 2–3); IBM kept their last value.",
f"- So the identical fez CZ values at 12:58, 5:22, 5:25 and 5:41 PM ET (and at 6:19 PM ET, identical to the 5:23 PM saved file: {cmp['fez_cz_values_saved_5_23PM_vs_live_6_19PM_identical']}) mean the CZ errors were not re-measured across the 4:07 PM update. That says nothing about stability. v1's stability line is withdrawn.",
"- All 5 Rule B edges on each machine were measured that morning, before that machine's last_update_date.",
"- Qubit values follow the same pattern (same read): T1/T2 dated about 2:20–4:06 AM ET, readout about 6:53–9:09 AM ET on Dec 11.","",
"## 3. Rule B score: picked six vs chip medians","",
"Rule B score = product over the 918 CZ of (1 − CZ error of its edge) × product over the 6 measured qubits of (1 − readout error). At chip medians: (1 − median CZ)^918 × (1 − median readout)^6, medians as in the Stage B fetch code (both directions, values ≥ 1 excluded).","",
"| machine | picked six | score | chip-median score | median CZ | median readout | source |","|---|---|---|---|---|---|---|"]
fz=cmp['fez_ruleB_chip_median_from_saved_cal']
L.append(f"| ibm_fez | [101, 116, 120, 121, 122, 123] | {fz['picked_score']:.4f} | {fz['score']:.4f} | {fz['cz_median_176_lt1']:.4e} | {fz['readout_median']:.4f} | saved 4:07:18 PM ET cal |")
for m in ['ibm_kingston','ibm_marrakesh']:
    r=lr[m]; c=r['chip_medians']
    L.append(f"| {m} | {r['ruleB']['pick']} | {r['ruleB']['score']:.4f} | {r['ruleB']['score_at_chip_medians']:.4f} | {c['cz_error_median_stageB_field']:.4e} | {c['readout_error_median_stageB_field']:.4f} | read {r['read_ET']} |")
L+=["","Calibration-based estimates only, not measurements."]
md="\n".join(L)+"\n"
p_md=f"{REV}/ibm_backends_kingston_marrakesh_fez_2026-12-11_v2.md"; s_md=new(p_md,md)
cmp['comparison_md']=dict(path=p_md,sha256=s_md)
p_js=f"{REV}/ibm_backends_kingston_marrakesh_fez_2026-12-11_v2.json"; s_js=new(p_js,json.dumps(cmp,indent=1,default=str))
print("CMP",s_md,s_js)
seals={}
for m in ['ibm_kingston','ibm_marrakesh']:
    pb=PB[m]; short=pb['short']; res=json.load(open(f"{D}/echo_model_results_{m}_2026-12-11.json")); pa=res['params']; S=res['scenarios']; du=pa['durations']
    g=lambda f,dd,t: S[f"p2x{f}_DD{dd}_T2x{t}"]
    props=f"{D}/{pb['props']}"; durs=f"{D}/{pb['durs']}"
    T=[f"# x4 block echo test on IBM Heron ({m}): MODELED prediction, DD on and off","",
    f"Written Fri Dec 11, 2026, before any hardware run of this test on {m}. No hardware run has taken place on {m}, and none is authorized by this file. Authority: Sterling t1244u.",
    "Eternity Aion Quantum Lab (Sterling Delano, founder). MODELED: our simulation of a noise model built from IBM's published calibration. This is not a measurement.","",
    "## What is the same as X4_ECHO_PREDICTION_2026-12-04.md and what changed",
    f"- Model: the exact Stage B script `stage_b_2026-12-04/code/echo_model.py` (sha256 `{sha(SB+'/code/echo_model.py')}`), copied to `echo_model_v3.py` (sha256 `{sha(D+'/echo_model_v3.py')}`). The only edits (`echo_model_v3.diff`, sha256 `{sha(D+'/echo_model_v3.diff')}`): calibration file, machine name and output path come from the command line; the output file is never overwritten. Same circuits, compile, schedule, noise channels, scenario grid and statistic.",
    f"- Sanity check: the copy, run on the Dec 4 ibm_fez inputs, reproduces all 9 scenarios × 42 inputs of `stage_b_2026-12-04/data/echo_model_results.json` exactly (max difference 0). File `sanity_repro_fez_dec4_echo_model_results.json` (sha256 `{sha(D+'/sanity_repro_fez_dec4_echo_model_results.json')}`).",
    f"- Changed: only {m}'s calibration inputs (same fields, same fetch code as `fetch_heron_props.py` and `fetch_fez_durations.py`) and its coupling map, which is the same 176-edge list as the Dec 4 ibm_fez map (identical: {pb['map_same_as_dec4_fez']}).",
    "- Nothing from the Dec 11 ibm_fez hardware result is used. No tuning, no new assumptions.","",
    "## The test (unchanged)",
    "- Per input: prepare |c, v⟩ with X gates; RTOF ×4 block (`rtof_x4_block_decomposed.qasm`), barrier, RTOF ×16 block (exact inverse); measure all 6 lines. All 42 inputs (c ∈ {0,1}, v = 0…20). Ideal return probability 1 (statevector check: "+str(res['ideal_ok'])+").",
    "- Statistic: mean over the 42 inputs of P(recorded 6-bit string = input), raw counts, no readout mitigation, no post-selection. No signal (uniform) = 1/64 = 0.0156.","",
    "## Compilation (fixed)",
    f"- qiskit 2.5.2 `transpile(basis_gates=['cz','rz','sx','x'], optimization_level=2, seed_transpiler=2026)` on the {m} coupling map. Result: {res['routed_cz']} CZ, {res['routed_ops']['sx']} sx, {res['routed_ops']['x']} x, {res['routed_ops']['rz']} rz: **918 CZ, same as Dec 4**.",
    f"- SABRE layout {res['physical_qubits_fez']}, initial {res['initial_layout_logical_to_phys']}, final {res['final_layout_logical_to_phys']} (same as Dec 4).",
    f"- Schedule: ALAP with {m} median durations: CZ {du['cz']['median_s']*1e9:.0f} ns, sx/x {du['sx']['median_s']*1e9:.0f} ns, rz 0, dt {du['dt_s']*1e9:.0f} ns. Circuit duration {g(1.0,'on',1.0)['duration_s']*1e6:.1f} µs before measure. DD on: XX (`PadDynamicalDecoupling`) in every idle window ({g(1.0,'on',1.0)['n_x_gates']} X in the modeled circuit); DD off: plain delays.","",
    "## Noise model inputs (chip medians over 156 qubits / 352 directed CZ entries, as on Dec 4)","",
    "| field | value | Dec 4 ibm_fez |","|---|---|---|",
    f"| median CZ error (p2 at 1.0×) | {pa['p2_median']:.4e} | 2.471e-3 |",
    f"| median sx error (p1 on sx and x) | {pa['p1']:.4e} | 3.10e-4 |",
    f"| readout p(1|0) | {pa['e01']:.4e} | 7.81e-3 |",
    f"| readout p(0|1) | {pa['e10']:.4e} | 1.465e-2 |",
    f"| T1 | {pa['T1_s']*1e6:.1f} µs | 147.5 µs |",
    f"| T2 (DD off also T2/2) | {pa['T2_s']*1e6:.1f} µs | 100.8 µs |",
    f"| durations CZ / sx,x / measure | {du['cz']['median_s']*1e9:.0f} / {du['sx']['median_s']*1e9:.0f} / {du['measure']['median_s']*1e9:.0f} ns | 68 / 24 / 1660 ns |","",
    f"- Source: `{pb['props']}` (sha256 `{sha(props)}`) and `{pb['durs']}` (sha256 `{sha(durs)}`), read {lr[m]['read_ET']}, calibration last_update {lr[m]['last_update_ET']}. Full read: `{LRN}`.",
    "- Scenario grid (same as Dec 4): p2 ∈ {0.75, 1.0, 1.5} × median CZ error; DD on uses T2; DD off uses T2 and T2/2 (T2/2 is OUR ASSUMPTION standing in for unrefocused low-frequency dephasing).",
    f"- Simulation: Aer density matrix, exact, 42 inputs per scenario. Results `echo_model_results_{m}_2026-12-11.json` (sha256 `{pb['results_sha']}`), log `echo_model_{short}.log`.","",
    "## Prediction (mean return probability over the 42 inputs)","",
    "| p2 (× median) | DD on (T2) | DD off (T2) | DD off (T2/2, assumption) |","|---|---|---|---|"]
    for f in (0.75,1.0,1.5):
        b="**" if f==1.0 else ""
        T.append(f"| {b}{f}× ({pa['p2_median']*f:.3e}){', central' if f==1.0 else ''}{b} | {b}{r3(g(f,'on',1.0)['mean_return_all42'])}{b} | {b}{r3(g(f,'off',1.0)['mean_return_all42'])}{b} | {b}{r3(g(f,'off',0.5)['mean_return_all42'])}{b} |")
    on,off,dfb=pb['on_band'],pb['off_band'],pb['diff_band']
    T+=["","- **Central prediction:**",
    f"  - DD on: {r3(pb['on_c'])}, range {r3(on[0])} to {r3(on[1])}.",
    f"  - DD off: {r3(pb['off_c'][0])} to {r3(pb['off_c'][1])}, range {r3(off[0])} to {r3(off[1])}.",
    f"  - DD on minus DD off: between {r3(dfb[0])} and +{r3(dfb[1])} across the grid (at each p2, DD on minus DD off at T2 and at T2/2: "+", ".join(f"{x:+.4f}" for x in pb['diffs'])+").",
    "  - **These ranges span the scenario grid. They are model-parameter ranges, not statistical confidence intervals.** Rounded to 0.001 as on Dec 4; unrounded: "+f"DD on {on[0]:.5f} to {on[1]:.5f}, DD off {off[0]:.5f} to {off[1]:.5f}, difference {dfb[0]:+.5f} to {dfb[1]:+.5f}.",
    f"- Subsets at central p2: c = 1: DD on {r3(g(1.0,'on',1.0)['mean_return_ctrl1'])}; DD off {r3(g(1.0,'off',1.0)['mean_return_ctrl1'])} (T2) or {r3(g(1.0,'off',0.5)['mean_return_ctrl1'])} (T2/2). c = 0: DD on {r3(g(1.0,'on',1.0)['mean_return_ctrl0'])}; DD off {r3(g(1.0,'off',1.0)['mean_return_ctrl0'])} or {r3(g(1.0,'off',0.5)['mean_return_ctrl0'])}.",
    f"- Spread across the 42 inputs (central): DD on {r3(g(1.0,'on',1.0)['min'])} to {r3(g(1.0,'on',1.0)['max'])}; DD off {r3(min(g(1.0,'off',0.5)['min'],g(1.0,'off',1.0)['min']))} to {r3(max(g(1.0,'off',0.5)['max'],g(1.0,'off',1.0)['max']))}.",
    f"- What falls outside the model: a mean return outside {r3(min(on[0],off[0]))} to {r3(max(on[1],off[1]))} (either DD setting), compiled as above on median-quality qubits.","",
    "## Caveats (same as Dec 4)",
    f"- The model gives every qubit and edge the same chip-median values. The run places the circuit by Rule B on {m}'s cleanest qubits (today's preview {lr[m]['ruleB']['pick']}, score {lr[m]['ruleB']['score']:.4f} vs {lr[m]['ruleB']['score_at_chip_medians']:.4f} at chip medians), so the qubit choice could raise the result. Per plan v3, a result above a band is a miss above the prediction, with the qubit choice as a candidate reason.",
    "- Not modeled: crosstalk/ZZ, leakage, coherent over-rotation, non-Markovian noise, measurement-induced effects, drift. Depolarizing p2 per CZ, no extra relaxation during gates.",
    "- No pre-submit model rerun is planned (as in plan v2). This file does not change after sealing."]
    fn=f"X4_ECHO_PREDICTION_{m.upper()}_2026-12-11.md"; p=f"{D}/{fn}"; s=new(p,"\n".join(T)+"\n"); t=now()
    new(f"{D}/{fn[:-3]}.sha256",f"{s}  {fn}\n"); new(f"{D}/seal_log_{short}.txt",f"{fn} sha256 {s} sealed {t}\n")
    for x in (p,f"{D}/{fn[:-3]}.sha256",f"{D}/seal_log_{short}.txt"): os.chmod(x,0o444)
    seals[m]=dict(file=fn,sha256=s,sealed_ET=t); print("PRED",m,s,t)
json.dump(seals,open(f"{D}/_pred_seals.json","w"),indent=1)
