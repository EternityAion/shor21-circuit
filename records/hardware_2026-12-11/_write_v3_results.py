
import json, glob, hashlib, os, datetime
from zoneinfo import ZoneInfo
ET=ZoneInfo("America/New_York")
W="/workspace/eternity-qjr/weekly/2026-12-11"; MS="/workspace/eternity-qjr/milestones"
sha=lambda p: hashlib.sha256(open(p,'rb').read()).hexdigest()
def et(s):
    try: return datetime.datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(ET).strftime("%I:%M:%S %p ET")
    except Exception: return str(s)
def lu(s): return datetime.datetime.fromisoformat(s).astimezone(ET).strftime("%I:%M:%S %p ET")
V3="research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11"
info={"kingston":dict(pred="X4_ECHO_PREDICTION_IBM_KINGSTON_2026-12-11.md",psha="edc10c212a263e7a95a2bc3bb70474eb1b1554730aaee293bfc0b804905b22ea",preview="79, 91, 92, 93, 94, 95"),
      "marrakesh":dict(pred="X4_ECHO_PREDICTION_IBM_MARRAKESH_2026-12-11.md",psha="f1b4e312517b97e2c9a520bcf9fc8b5bce85d7626824e5342f9b5822c955cbc0",preview="91, 98, 109, 110, 111, 112")}
rows=[];notes=[];summ={}
for m,I in info.items():
    F=f"{W}/x4_echo_run_{m}"; s=json.load(open(F+"/score.json")); j=json.load(open(F+"/job_record.json"))
    man=json.load(open(F+"/"+j["manifest"]["name"])); g=json.load(open(F+"/"+j["guard_file"]["name"]))
    ts=(j.get("ibm_metrics") or {}).get("timestamps_utc") or {}
    A=s["arms"]; on,off,dd=A["on"],A["off"],s["dd_diff"]; mach="ibm_"+m
    q=", ".join(map(str,j["physical_qubits"]))
    reasons="Stage B report section 9: idle T1/T2 decoherence in the long routed circuits; crosstalk/ZZ, leakage, coherent errors, measurement-induced dephasing, feed-forward latency, drift; per-qubit and per-edge spread (one median for every qubit and gate); depolarizing, Markovian noise only; one SABRE seed (2026) at level 2. Plus the qubit choice: the prediction assumed median-quality qubits, and rule B picks cleaner ones."
    anymiss=s["overall"]!="pass"
    cal=lu(man["calibration_last_update"])
    T=[f"# RESULT: x4 then x16 echo test on {mach}, plain, DD on and DD off (Fri Dec 11, 2026)",
    f"Run under PLAN v3 ({V3}/PLAN_X4_ECHO_KINGSTON_MARRAKESH_2026-12-11_v3.md, sha256 59fba14f29a3ccdc80dbe4427a10be26e5a7a6c8a34db8856d0a6f5d0d0c1dbd), exactly as written. Authority: Sterling t1246u, 8:49 PM ET. No pre-submit model rerun. MEASURED, judged only against {mach}'s own sealed MODELED prediction {I['pred']} (sha256 {I['psha']}). Sealed bands are scenario-grid ranges, not confidence intervals.","",
    "## Run",
    f"- Guards: {g['result']} ({j['guard_file']['name']}, sha256 {j['guard_file']['sha256']}): "+"; ".join(c['check'] for c in g['checks'])+".",
    f"- Job {j['job_id']}: one SamplerV2 job, 84 circuits × 2,048 shots, runtime DD off, twirling off, max_execution_time 120 s, no mitigation, no Fire Opal. Submitted {j['submitted_ET']}; IBM timestamps created {et(ts.get('created',''))}, running {et(ts.get('running',''))}, finished {et(ts.get('finished',''))}; result back {j['result_back_ET']}.",
    f"- Qubits (rule B on run-day calibration): {q} (score {man['qubit_rule']['pick']['score']:.4f}; mapping Dec 4 qubit→physical {man['qubit_rule']['mapping_old_to_new']}). Plan-time preview was {I['preview']}.",
    f"- Calibration: {cal} in all 6 reads before and all 6 after; qubit/edge values equal to the manifest in all 12 (post equal: {j['post_values_equal']}). Spans more than one calibration: {j['spans_more_than_one_calibration']}.",
    f"- IBM seconds: {j['ibm_seconds']} billed (plan estimate about 62). Left {j['remaining_after_s']:,} of 10,800 ({j['usage_after']['usage_consumed_seconds']:,} used), read {j['usage_after']['read_ET']}.","",
    "## Score (plan v3 section 4; raw counts, plug-in binomial SE; 95% = ±1.96 SE)",
    "| | DD on | DD off |","|---|---|---|",
    f"| p̄_own (mean return) | {on['p_own_mean']:.6f} | {off['p_own_mean']:.6f} |",
    f"| SE, 95% CI | {on['SE']:.6f}, [{on['ci95'][0]:.6f}, {on['ci95'][1]:.6f}] | {off['SE']:.6f}, [{off['ci95'][0]:.6f}, {off['ci95'][1]:.6f}] |",
    f"| check (a) line 1/64 + 3 SE | {on['check_a_line']:.6f}: {'passed' if on['check_a'] else 'FAILED'} | {off['check_a_line']:.6f}: {'passed' if off['check_a'] else 'FAILED'} |",
    f"| p̄_other41 | {on['p_other41_mean']:.6f} | {off['p_other41_mean']:.6f} |",
    f"| Δ_sig, SE, z | {on['delta_sig']:.6f}, {on['SE_delta_sig']:.6f}, {on['z_sig']:.2f}: check (b) {'passed' if on['check_b'] else 'FAILED'} | {off['delta_sig']:.6f}, {off['SE_delta_sig']:.6f}, {off['z_sig']:.2f}: check (b) {'passed' if off['check_b'] else 'FAILED'} |",
    f"| signal | {'yes' if on['signal'] else 'no signal'} | {'yes' if off['signal'] else 'no signal'} |",
    f"| c = 1 / c = 0 subsets | {on['subset_c1']:.5f} / {on['subset_c0']:.5f} | {off['subset_c1']:.5f} / {off['subset_c0']:.5f} |",
    f"| per-input range | {on['min_input']:.4f} to {on['max_input']:.4f} | {off['min_input']:.4f} to {off['max_input']:.4f} |",
    f"| sealed band | {on['band'][0]} to {on['band'][1]} | {off['band'][0]} to {off['band'][1]} |",
    f"| **label** | **{on['label']}** | **{off['label']}** |","",
    f"- DD on − DD off = {dd['delta']:+.6f}, SE {dd['SE']:.6f}, 95% CI [{dd['ci95'][0]:+.6f}, {dd['ci95'][1]:+.6f}]. Sealed {dd['band'][0]} to +{dd['band'][1]}. **{dd['label']}**"+("; within shot noise of the line." if dd['within_shot_noise_of_a_line'] else "."),
    f"- Bootstrap check (400, seed 42): SE {s['bootstrap_check']['on']['se']:.6f} / {s['bootstrap_check']['off']['se']:.6f} / {s['bootstrap_check']['diff']['se']:.6f}, agreeing with the formulas.",
    f"- **Whole test on {mach}: {s['overall']}.**",""]
    if anymiss: T+=["## Candidate reasons for the misses (only candidates, not conclusions)",reasons,""]
    T+=["New rows only in milestones/results_table_2026-12-11_v22_PROPOSAL.md. No past row, label or ceilings.json changed. Nothing published. Files: sha256 in SHA256SUMS.txt."]
    rp=F+"/RESULT_X4_ECHO_"+mach.upper()+"_2026-12-11.md"; assert not os.path.exists(rp); open(rp,"w").write("\n".join(T)+"\n")
    files=sorted(f for f in os.listdir(F) if os.path.isfile(F+"/"+f) and f!="SHA256SUMS.txt")
    open(F+"/SHA256SUMS.txt","w").write("".join(f"{sha(F+'/'+f)}  {f}\n" for f in files))
    summ[m]=dict(result=rp,result_sha=sha(rp),sums=sha(F+"/SHA256SUMS.txt"),files={f:sha(F+'/'+f) for f in files if f in("raw_counts_84.json","score.json","job_record.json") or f.startswith(("manifest_","calibration_pre","calibration_post","guard_","circuits_"))},times=ts)
    rows.append(f"| IBM {mach} x4 then x16 echo test, plain (Shor-21 RTOF block and its inverse, 918 CZ; 42 inputs × DD on/off = 84 circuits, 2,048 shots each; qubits {q.replace(' ','')} by rule B; job {j['job_id']}; IBM {j['ibm_seconds']} s; authority Sterling t1246u; plan v3 sha 59fba14f…) | Fri Dec 11 2026 | IBM {mach} | MEASURED mean return: DD on {on['p_own_mean']:.5f}, DD off {off['p_own_mean']:.5f}, DD on − DD off {dd['delta']:+.5f} | 95% shot noise: ±{1.96*on['SE']:.5f} / ±{1.96*off['SE']:.5f} / ±{1.96*dd['SE']:.5f} (plug-in binomial; bootstrap 400, seed 42 agrees) | n/a (model check, not a GHZ test) | n/a | no | no |")
    notes.append(f"Proposed note (echo test, {mach}): judged only against its own sealed MODELED prediction {I['pred']} (sha {I['psha'][:8]}…), bands from a scenario grid, not confidence intervals. Signal in both arms (check a: above 1/64 + 3 SE; check b: own-input rate above the other-41 rate by z {on['z_sig']:.1f} DD on, {off['z_sig']:.1f} DD off). DD on {on['p_own_mean']:.5f} vs band {on['band'][0]}–{on['band'][1]}: {on['label']}. DD off {off['p_own_mean']:.5f} vs {off['band'][0]}–{off['band'][1]}: {off['label']}. DD on − DD off {dd['delta']:+.5f} vs {dd['band'][0]} to +{dd['band'][1]}: {dd['label']}. {'Full pass.' if s['overall']=='pass' else 'Not a full pass.'} One calibration (last update {cal} in all 6 reads before and all 6 after). "+("Candidate reasons only, not conclusions: Stage B section 9 items and the qubit choice. " if anymiss else "")+"Not externally validated.")
v21=f"{MS}/results_table_2026-12-11_v21_PROPOSAL.md"; out=f"{MS}/results_table_2026-12-11_v22_PROPOSAL.md"; assert not os.path.exists(out)
txt=f"# PROPOSAL ONLY: v22 addition (Fri Dec 11, 2026). Not applied. v19, the v20, v20b and v21 proposals and all earlier tables are unchanged.\nProposed by Q for Sterling's review. v22 = the v21 proposal text below, unchanged (source milestones/results_table_2026-12-11_v21_PROPOSAL.md, sha256 {sha(v21)}), plus two new hardware rows for the x4 echo test on ibm_kingston and ibm_marrakesh (plan v3). Changes no past row or label. ceilings.json not touched.\n\n---- v21 text, unchanged ----\n"+open(v21).read()+"\n---- v22 additions ----\n\n| test | date | machine | estimate | uncertainty | sigma above threshold | confidence level | repeated | Certified (≥3σ, repeated) |\n|---|---|---|---|---|---|---|---|---|\n"+"\n".join(rows)+"\n\n"+"\n\n".join(notes)+"\n"
open(out,"w").write(txt); summ["proposal"]=dict(path=out,sha=sha(out))
print(json.dumps(summ,indent=1,default=str))
