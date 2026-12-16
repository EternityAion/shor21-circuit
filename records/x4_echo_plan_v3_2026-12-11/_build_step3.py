
import json, hashlib, datetime, os, math, sys
from zoneinfo import ZoneInfo
ET=ZoneInfo("America/New_York"); now=lambda: datetime.datetime.now(ET).strftime("%Y-%m-%d %I:%M:%S %p ET")
D="/workspace/eternity-qjr/research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11"; SB="/workspace/eternity-qjr/research/shor21_2026-12-01/stage_b_2026-12-04"; QJR="/workspace/eternity-qjr"; P1D=QJR+"/research/shor21_2026-12-01/x4_echo_plan_2026-12-11"
sha=lambda p: hashlib.sha256(open(p,'rb').read()).hexdigest()
sys.path.insert(0,D); import echo_lib_copy_from_x4_echo_run as L
L.check_seals()
from qiskit_ibm_runtime import QiskitRuntimeService
svc=QiskitRuntimeService(name="[removed]"); u=svc.usage()
TS=datetime.datetime.now(ET).strftime("%Y-%m-%d_%H%M%SET")
usage=dict(read_ET=now(),**{k:u.get(k) for k in ["usage_consumed_seconds","usage_limit_seconds","usage_remaining_seconds"]})
UF=f"ibm_usage_readonly_{TS}.json"; open(f"{D}/{UF}","w").write(json.dumps(usage,indent=1))
PB=json.load(open(f"{D}/_pred_build.json")); SE=json.load(open(f"{D}/_pred_seals.json"))
lr=json.load(open(f"{D}/live_read_v3_readonly_2026-12-11_181936ET.json")); DRN="echo_dryrun_compile_v3_readonly_2026-12-11_182506ET.json"; dr=json.load(open(f"{D}/{DRN}"))
jr=json.load(open(QJR+"/weekly/2026-12-11/x4_echo_run/job_record.json"))
r3=lambda x: f"{x:.3f}"; N=2048; n=42*N
rem=usage['usage_remaining_seconds']
# seconds estimate grounded in fez job dce7ft8m0k8s738m4b9g: 60 s billed, 172,032 shots, circuits 79.85-79.87 us incl measure
per=(60-2)/172032
est={}
for m in ['ibm_kingston','ibm_marrakesh']:
    du=dr[m]['duration_us_incl_measure'][1]; est[m]=2+172032*(per+(du-79.87)*1e-6)
tot=sum(est.values())
B=lambda s: "§"+s+"§"
T=["# Plan v3: x4 then x16 echo test on ibm_kingston AND ibm_marrakesh (one job per machine)","",
f"Written Fri Dec 11, 2026. PLAN ONLY. Nothing has run and nothing is submitted until Sterling's own chat GO naming this plan (for example \"GO plan v3\", or one machine by name). Authority for writing it: Sterling t1244u.","",
"Carries forward plan v2 (§PLAN_X4_ECHO_IBM_FEZ_2026-12-11_v2.md§, sha256 §178c5daad0a4b079fceccfad5f4cbc54501f115e11b29c38ca8054f5bcddfbf4§) unchanged except: two machines, and each machine is judged only against its own sealed prediction. v1, v2, §X4_ECHO_PREDICTION_2026-12-04.md§ (§527a70b6…d770d§) and §ceilings.json§ are not changed.","",
"## 0. Sealed predictions this plan judges against","",
"| machine | prediction file | sha256 | sealed |","|---|---|---|---|"]
for m in ['ibm_kingston','ibm_marrakesh']: T.append(f"| {m} | §{SE[m]['file']}§ | §{SE[m]['sha256']}§ | {SE[m]['sealed_ET']} |")
T+=["","Both made with the unchanged Stage B model and scenario grid (copy §echo_model_v3.py§; only calibration inputs changed; Dec 4 fez numbers reproduced exactly). Nothing from the Dec 11 ibm_fez result was used.","",
"## 1. Compile, qubits, guards (per machine, identical to v2)",
"- Compile: qiskit 2.5.2, §transpile(core, coupling_map=<machine>, basis_gates=['cz','rz','sx','x'], optimization_level=2, seed_transpiler=2026)§.",
f"- Dry run (read-only, §{DRN}§, sha256 §{sha(D+'/'+DRN)}§): on both machines **918 CZ** routed, SABRE {dr['ibm_kingston']['sabre_used']}, CZ per edge {dr['ibm_kingston']['cz_per_edge']}; all 84 circuits per machine exactly 918 CZ, 0 swaps, ISA check passed (failed checks: kingston {len(dr['ibm_kingston']['failed_checks'])}, marrakesh {len(dr['ibm_marrakesh']['failed_checks'])}). X per circuit DD on kingston {dr['ibm_kingston']['x_ddon']}, marrakesh {dr['ibm_marrakesh']['x_ddon']}; DD off {dr['ibm_kingston']['x_ddoff']}. Duration incl. measure kingston {dr['ibm_kingston']['duration_us_incl_measure']} µs, marrakesh {dr['ibm_marrakesh']['duration_us_incl_measure']} µs.",
"- **Qubit rule B (unchanged):** keep the routed circuit gate for gate, move its 6 qubits to the same T shape elsewhere on the chip. Eligible: all 6 operational, values present, T1 and T2 each ≥ half that machine's chip median at that read. Score = Π over 918 CZ (1 − CZ error) × Π over 6 measured qubits (1 − readout error); highest wins; tie: lower readout sum, then lowest sorted list. Code: §echo_lib_copy_from_x4_echo_run.py§ (byte-identical to §weekly/2026-12-11/x4_echo_run/echo_lib.py§, sha256 §"+sha(D+'/echo_lib_copy_from_x4_echo_run.py')+"§).",
"- **Today's preview** (applied again to run-day calibration; frozen in each run manifest):","",
"| machine | pick | Rule B score | chip-median score | eligible / placements | read |","|---|---|---|---|---|---|"]
for m in ['ibm_kingston','ibm_marrakesh']:
    r=lr[m]['ruleB']; T.append(f"| {m} | {r['pick']} | {r['score']:.4f} | {r['score_at_chip_medians']:.4f} | {r['n_eligible']} / {r['n_placements']} | {lr[m]['read_ET']} (cal {lr[m]['last_update_ET']}) |")
T+=["",f"- Note: marrakesh's last_update_date read 4:39:26 PM ET at 6:19:43 PM ET and 6:18:38 PM ET at the 6:25:24 PM ET dry run (a new stamp, dated before the earlier read). The sealed prediction uses the 6:19:43 PM read. The dry-run pick and score were unchanged ({dr['ibm_marrakesh']['pick']}, {dr['ibm_marrakesh']['score']:.4f}). The guards below stop on any change between the manifest and submit.",
"- **What the predictions assume:** chip-median rates for every qubit and edge. Rule B picks cleaner qubits, so it could raise the result. **Fixed line (from v2): a result above a band is reported as a miss above the prediction, with the qubit choice listed as a candidate reason.**",
"- DD setup: ALAP with the live machine target; DD on = XX (§PadDynamicalDecoupling§) in every idle window on the 6 qubits; DD off = plain delays. IBM runtime DD off, twirling off, no mitigation, **no Fire Opal twin**, plain runs only. **No pre-submit model rerun.**",
"- **Guards, applied to each machine (same as v2):**",
"  1. GO gate: no submit without Sterling's own chat GO naming this plan/machine. No routine or scheduler submits.",
"  2. STOP if this plan's seal, either prediction's sha256, v1, v2, the Dec 4 prediction, §ceilings.json§ or any frozen circuit file changed.",
"  3. 6 calibration reads (~4 s apart) right before submit: STOP if the manifest's calibration timestamp is not seen, or if any read's CZ/readout values for the 6 qubits and 5 edges differ from the manifest.",
"  4. STOP if the Rule B pick at submit differs from the manifest.",
"  5. STOP if any circuit is not exactly 918 CZ, has a swap, or fails the ISA check.",
"  6. STOP if the usage read fails, if seconds left minus that job's estimate < 260 s, or if the machine is not operational.",
"  7. Submit lock: unknown submit outcome → STOP, never resubmit. One job per machine; max execution time 120 s per job.",
"  8. After each result: 6 more calibration reads; if before ≠ after, flag \"spans more than one calibration\".",
"  - Order: ibm_kingston job first, then ibm_marrakesh. **If any guard stops either run, everything stops (the second job is not started); I tell Sterling what it found and wait for his word** (standing rule, Dec 9).","",
"## 2. Shots",
"**2,048 shots per circuit** (84 circuits per machine; 86,016 shots per DD arm; 172,032 per job). Change from the Dec 4 prediction's 1,000, accepted by Sterling t1237u. Binomial shot error at each machine's central DD on value; 95% = ±1.96 SE.","",
"| machine | p (central DD on) | SE mean | 95% mean | SE Δ | 95% Δ | DD on width | DD off width | Δ width |","|---|---|---|---|---|---|---|---|---|"]
for m in ['ibm_kingston','ibm_marrakesh']:
    pb=PB[m]; p=pb['on_c']; s=math.sqrt(p*(1-p)/n); sd=math.sqrt(2)*s
    on=[float(r3(x)) for x in pb['on_band']]; off=[float(r3(x)) for x in pb['off_band']]; df=[float(r3(x)) for x in pb['diff_band']]
    T.append(f"| {m} | {r3(p)} | {s:.5f} | ±{1.96*s:.4f} | {sd:.5f} | ±{1.96*sd:.4f} | {on[1]-on[0]:.3f} | {off[1]-off[0]:.3f} | {df[1]-df[0]:.3f} |")
T+=["","**The sealed ranges come from a scenario grid (CZ error 0.75×, 1×, 1.5× median; T2 or T2/2). They are model-parameter ranges, not confidence intervals.** Shot error covers shot noise only.","",
"## 3. IBM seconds",
f"- **Read live: {rem:,} of {usage['usage_limit_seconds']:,} s left ({usage['usage_consumed_seconds']:,} used)**, {usage['read_ET']}. Source: §{UF}§. Same as the 6:19:36 PM ET read (§ibm_usage_readonly_2026-12-11_181936ET.json§).",
f"- Grounding: today's ibm_fez echo job §{jr.get('job_id','dce7ft8m0k8s738m4b9g')}§ billed 60 s for the same 84 × 2,048 shots (circuits 79.9 µs incl. measure). Scaling by the longer circuits here: kingston ≈ {est['ibm_kingston']:.0f} s, marrakesh ≈ {est['ibm_marrakesh']:.0f} s (about 60 s each; cap 120 s each).",
f"- **Both jobs: ≈ {tot:.0f} s used, ≈ {rem-tot:,.0f} s left** ({rem-120:,} if each took exactly 60 s; {rem-240:,} if both hit the 120 s cap). The 260 s floor is easily met before each job.","",
"## 4. Decision lines (each machine judged ONLY against its own sealed prediction)",
"m = 42-input mean return for one DD arm; Δ = m(DD on) − m(DD off).","",
"| machine | DD on pass | DD off pass | Δ pass | no-signal (a) line ≈ |","|---|---|---|---|---|"]
for m in ['ibm_kingston','ibm_marrakesh']:
    pb=PB[m]; T.append(f"| {m} | {r3(pb['on_band'][0])} ≤ m ≤ {r3(pb['on_band'][1])} | {r3(pb['off_band'][0])} ≤ m ≤ {r3(pb['off_band'][1])} | {r3(pb['diff_band'][0])} ≤ Δ ≤ +{r3(pb['diff_band'][1])} | 0.0169 |")
T+=["",
"- **No signal (both checks from v2, in each arm of each machine, from the same raw counts):**",
"  - (a) p̄_own ≥ 1/64 + 3·SE(p̄_own), SE(p̄_own) = (1/42)√(Σ_i q_i(1−q_i)/N) (≈ 0.0169 at 2,048 shots).",
"  - (b) Δ_sig = p̄_own − p̄_other41 > 3·SE(Δ_sig), with p̄_other41 the mean rate of the other 41 valid input bitstrings, Var(Δ_i) = (1/N)[q_i(1−q_i) + r_i(1−r_i)/41² + 2·q_i·r_i/41], SE(Δ_sig) = (1/42)√(Σ_i Var(Δ_i)) (exact multinomial).",
"  - An arm has a signal only if both pass; otherwise it is labeled **no signal**. Δ is judged only if both arms have a signal. This changes only the no-signal label, not the pass and miss lines.",
"- **Pass:** inside that machine's own band. **Miss:** signal present but outside its band, low or high. **Above a band → miss above the prediction, with the qubit choice listed as a candidate reason.** Δ outside its band is a miss (above = a DD gain the model's idle noise leaves out).",
"- Labels go by the point value; if the 95% shot interval crosses a line, the report says \"within shot noise of the line\" and the label does not change. A machine passes only if DD on, DD off and Δ all pass; each part is reported on its own.",
"- **Where the sealed numbers sit:**"]
for m in ['ibm_kingston','ibm_marrakesh']:
    pb=PB[m]; T.append(f"  - {m}: DD on central {r3(pb['on_c'])} (band {r3(pb['on_band'][0])}–{r3(pb['on_band'][1])}) is {pb['on_c']-0.0169:.3f} above the no-signal line; DD off central {r3(pb['off_c'][0])}–{r3(pb['off_c'][1])}, low edge {r3(pb['off_band'][0])} is {float(r3(pb['off_band'][0]))-0.0169:.3f} above it; Δ band {r3(pb['diff_band'][0])} to +{r3(pb['diff_band'][1])}.")
T+=["  - Again: scenario-grid ranges, not confidence intervals.",
"- Below the claim bar: numbers only, MODELED vs MEASURED tags, no \"proven\" or \"record\".","",
"## 5. After Sterling's GO (none done)",
"1. Per machine: fresh calibration read, Rule B, build 84 circuits, freeze manifest (circuit sha256s, qubits, shots, calibration timestamp, this plan's seal and that machine's prediction sha256). No model rerun.",
"2. Guards (section 1). If one stops: stop everything, tell Sterling, wait.",
"3. One SamplerV2 job per machine, 84 circuits × 2,048 shots, order input by input, DD on then off for even inputs, off then on for odd.",
"4. Save raw counts (never overwritten, sha256), job id, IBM metrics, usage before/after, before/after calibration reads (run-day calibrations for both machines).",
"5. Score per section 4: means, SEs, ±1.96 SE, c-subsets, per-input values; check with 400 bootstrap resamples, seed 42.",
"6. Report the result as it came out, per machine: pass, miss, miss above the prediction, or no signal per part, both no-signal checks, IBM seconds used and left.",
"7. If a miss: Stage B section 9 items only as candidate reasons, not conclusions (idle decoherence; crosstalk/ZZ, leakage, coherent errors, measurement-induced dephasing, feed-forward latency, drift; one median per qubit/gate; Markovian depolarizing only; one SABRE seed at level 2) plus the qubit choice.",
"8. New rows only in a new proposal copy of the results table. No past row, label or §milestones/ceilings.json§ change. Publish nothing. Stop and wait for Sterling.","",
"## 6. Evidence (all in this folder unless a path is given; sha256 in §PLAN_SEAL_v3.sha256§)"]
ev=[UF,"ibm_usage_readonly_2026-12-11_181936ET.json","live_read_v3_readonly_2026-12-11_181936ET.json","kingston_properties_stageB_fields_readonly_2026-12-11_181936ET.json","kingston_durations_readonly_2026-12-11_181936ET.json","marrakesh_properties_stageB_fields_readonly_2026-12-11_181936ET.json","marrakesh_durations_readonly_2026-12-11_181936ET.json",DRN,"echo_model_v3.py","echo_model_v3.diff","echo_model_results_ibm_kingston_2026-12-11.json","echo_model_results_ibm_marrakesh_2026-12-11.json","sanity_repro_fez_dec4_echo_model_results.json","echo_lib_copy_from_x4_echo_run.py","readonly_live_read_v3.py","readonly_echo_dryrun_v3.py",SE['ibm_kingston']['file'],SE['ibm_marrakesh']['file']]
for e in ev: T.append(f"- §{e}§: §{sha(D+'/'+e)}§")
T+=["- Note: §readonly_live_read_v3.py§ contains one dead line (a conditional that always evaluates to None); it has no effect and the script is kept exactly as run.","",
"## Fast read",
f"1. **Qubits and rule:** Rule B (918 CZ × 6 readouts, T1/T2 ≥ half chip median), re-picked on run day. Preview kingston {lr['ibm_kingston']['ruleB']['pick']} score {lr['ibm_kingston']['ruleB']['score']:.4f} (chip median {lr['ibm_kingston']['ruleB']['score_at_chip_medians']:.4f}); marrakesh {lr['ibm_marrakesh']['ruleB']['pick']} score {lr['ibm_marrakesh']['ruleB']['score']:.4f} (chip median {lr['ibm_marrakesh']['ruleB']['score_at_chip_medians']:.4f}). Seed 2026, level 2, 918 CZ on both.",
"2. **Shots:** 2,048 × 84 circuits per machine, one job each.",
f"3. **IBM seconds:** ≈ {tot:.0f} s for both, ≈ {rem-tot:,.0f} s left of {rem:,} (read {usage['read_ET']}).",
f"4. **Lines:** kingston pass DD on {r3(PB['ibm_kingston']['on_band'][0])}–{r3(PB['ibm_kingston']['on_band'][1])}, DD off {r3(PB['ibm_kingston']['off_band'][0])}–{r3(PB['ibm_kingston']['off_band'][1])}, Δ {r3(PB['ibm_kingston']['diff_band'][0])} to +{r3(PB['ibm_kingston']['diff_band'][1])}; marrakesh pass DD on {r3(PB['ibm_marrakesh']['on_band'][0])}–{r3(PB['ibm_marrakesh']['on_band'][1])}, DD off {r3(PB['ibm_marrakesh']['off_band'][0])}–{r3(PB['ibm_marrakesh']['off_band'][1])}, Δ {r3(PB['ibm_marrakesh']['diff_band'][0])} to +{r3(PB['ibm_marrakesh']['diff_band'][1])}; miss = signal but outside (above = miss above the prediction, qubit choice a candidate reason); no signal = fails check (a) ≈ 0.0169 or check (b) in that arm."]
md="\n".join(T).replace("§",chr(96))+"\n"
fn="PLAN_X4_ECHO_KINGSTON_MARRAKESH_2026-12-11_v3.md"; p=f"{D}/{fn}"; assert not os.path.exists(p)
open(p,"w").write(md); s=sha(p); t=now()
seal=[f"{s}  {fn}"]+[f"{sha(D+'/'+e)}  {e}" for e in ev]
open(f"{D}/PLAN_SEAL_v3.sha256","w").write("\n".join(seal)+"\n"); open(f"{D}/seal_log_v3.txt","w").write(f"{fn} sha256 {s} sealed {t}\n")
for x in (p,f"{D}/PLAN_SEAL_v3.sha256",f"{D}/seal_log_v3.txt"): os.chmod(x,0o444)
print("PLAN",s,t,usage,est,tot)
