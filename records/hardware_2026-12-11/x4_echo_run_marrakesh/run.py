"""Submit ONE plain x4-echo job (84 circuits) from the frozen manifest. Plan v2 section 1 guards + section 5. Never resubmits."""
import sys, json, time
sys.path.insert(0,"/workspace/eternity-qjr/weekly/2026-12-11/x4_echo_run_marrakesh")
from echo_lib import *
from qiskit import qpy
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
MP=Path(sys.argv[1]).resolve(); MSHA=sys.argv[2]
ST=OUT/"state.json"; S=json.loads(ST.read_text()) if ST.exists() else {}
def sv(): ST.write_text(json.dumps(S,indent=1,default=str))
GUARD=OUT/f"guard_output_{stamp()}.json"; G=dict(started_ET=nowet(),checks=[])
def stop(msg):
    G.update(result="STOP",reason=msg,ended_ET=nowet()); save_new(GUARD,G); log("GUARD STOP: "+msg); raise SystemExit("STOP: "+msg)
def ok(name,detail=None): G["checks"].append(dict(check=name,passed=True,detail=detail,at=nowet()))
try: check_seals()
except AssertionError as e: stop(str(e))
ok("seals: plan v3, own prediction, Dec 4 prediction, v1, v2, ceilings.json, PLAN_SEAL_v3 entries")
if sha(MP)!=MSHA: stop("manifest sha changed")
man=json.loads(MP.read_text())
if man["plan"]["sha256"]!=PLAN_SHA or man["prediction"]["sha256"]!=PRED_SHA: stop("manifest seal refs wrong")
qf=OUT/man["circuits_file"]["name"]
if sha(qf)!=man["circuits_file"]["sha256"]: stop("circuit file sha changed")
ok("manifest + circuit file sha256",dict(manifest=MSHA,circuits=man["circuits_file"]["sha256"]))
if "jid" in S: stop(f"state already has job {S['jid']}; never resubmit")
if S.get("status")=="SUBMITTING": stop("submit outcome unknown; do not resubmit")
with open(qf,"rb") as f: circs=qpy.load(f)
svc=QiskitRuntimeService(name="[removed]"); bk=svc.backend(BACK)
if len(circs)!=84 or [c.name for c in circs]!=[o["name"] for o in man["order"]]: stop("circuit list/order differs from manifest")
bad=[(c.name,check_circuit(bk,c)) for c in circs if check_circuit(bk,c)]
if bad: stop(f"circuit check failed {bad[:3]}")
ok("84 circuits: 918 CZ each, 0 swaps, ISA on ibm_marrakesh",dict(cz=sorted({c.count_ops().get('cz') for c in circs})))
tcore,init,fin,used,use=routed(bk)
if tcore.count_ops().get("cz")!=CZ_EXPECTED or init!=man["compile"]["initial_layout"] or fin!=man["compile"]["final_layout"]: stop("recompile differs from manifest")
ok("recompile seed 2026 level 2 = manifest")
mp_man={int(k):v for k,v in man["qubit_rule"]["mapping_old_to_new"].items()}
reads=[]; props=None
for i in range(6):
    pr=bk.properties(refresh=True); fp=fingerprint(pr,mp_man,use)
    reads.append(dict(read_ET=nowet(),last_update=str(pr.last_update_date),fingerprint_equal=(fp==man["fingerprint"]),fingerprint=fp))
    if str(pr.last_update_date)==man["calibration_last_update"]: props=pr
    time.sleep(4)
G["pre_submit_reads"]=reads
if props is None: stop(f"manifest calibration {man['calibration_last_update']} not seen in 6 reads {[r['last_update'] for r in reads]}")
if any(not r["fingerprint_equal"] for r in reads): stop("qubit/edge values differ from manifest in a pre-submit read")
ok("6 pre-submit reads: timestamp seen, values equal",[r["last_update"] for r in reads])
pick,mp,info=apply_rule(bk,props,used,use,fin)
if mp!=mp_man: stop(f"rule pick at submit {mp} differs from manifest {mp_man}")
ok("rule B pick unchanged",sorted(mp.values()))
try: u0=svc.usage(); u0={k:u0.get(k) for k in ["usage_consumed_seconds","usage_limit_seconds","usage_remaining_seconds","usage_period"]}; u0["read_ET"]=nowet(); r0=int(u0["usage_remaining_seconds"])
except Exception as e: stop("usage read failed "+scrub(repr(e))[:200])
if r0-EST_S<FLOOR: stop(f"budget: remaining {r0} - {EST_S} < {FLOOR}")
ok("usage + floor",u0)
st=bk.status()
if not st.operational: stop("ibm_marrakesh not operational")
ok("operational",dict(pending_jobs=st.pending_jobs,status_msg=st.status_msg))
pre=full_snapshot(props,bk)
G.update(result="ALL GUARDS PASSED",ended_ET=nowet()); gsha=save_new(GUARD,G)
precal=OUT/f"calibration_pre_submit_{stamp()}.json"; save_new(precal,dict(note="READ-ONLY full calibration used at submit (matching manifest timestamp)",**pre))
S.update(status="SUBMITTING",r0=r0,usage_before=u0,guard_file=GUARD.name,guard_sha=gsha,pre_cal_file=precal.name,submitted_ET=nowet()); sv()
sampler=SamplerV2(mode=bk)
sampler.options.default_shots=SHOTS
sampler.options.dynamical_decoupling.enable=False
sampler.options.twirling.enable_gates=False
sampler.options.twirling.enable_measure=False
sampler.options.max_execution_time=MAX_EXEC
job=sampler.run(circs,shots=SHOTS); jid=job.job_id()
S.update(status="SUBMITTED",jid=jid); sv(); log(f"x4 echo HW plain job {jid} submitted r0={r0}")
res=job.result(timeout=3000)
cm={}
for i,c in enumerate(circs):
    d=res[i].data; cm[c.name]=dict(d.c.get_counts())
cp=OUT/"raw_counts_84.json"; csha=save_new(cp,dict(job_id=jid,shots=SHOTS,bit_order=man["bit_order"],counts=cm))
time.sleep(5)
u1=svc.usage(); u1={k:u1.get(k) for k in ["usage_consumed_seconds","usage_limit_seconds","usage_remaining_seconds","usage_period"]}; u1["read_ET"]=nowet()
m={}
try: mm=job.metrics(); m=dict(timestamps_utc=mm.get("timestamps",{}),usage=mm.get("usage"))
except Exception as e: m=dict(error=scrub(repr(e))[:200])
post_reads=[]
for i in range(6):
    pr2=bk.properties(refresh=True); post_reads.append(dict(read_ET=nowet(),last_update=str(pr2.last_update_date),fingerprint_equal=(fingerprint(pr2,mp,use)==man["fingerprint"]))); props2=pr2; time.sleep(4)
newest=max(post_reads,key=lambda r:r["last_update"])["last_update"]
postcal=OUT/f"calibration_post_result_{stamp()}.json"; save_new(postcal,dict(note="READ-ONLY full calibration after result",all_reads=post_reads,newest_last_update=newest,**full_snapshot(props2,bk)))
after=int(u1["usage_remaining_seconds"])
rec=dict(record="x4_echo_ibm_marrakesh_2026-12-11",authority=AUTH,job_id=jid,status=str(job.status()),machine=BACK,manifest=dict(name=MP.name,sha256=MSHA),plan=man["plan"],prediction=man["prediction"],
  physical_qubits=man["physical_qubits"],measure_map=man["measure_map"],shots=SHOTS,options=man["options"],counts_file=dict(name=cp.name,sha256=csha),
  ibm_seconds=S["r0"]-after,ibm_metrics=m,usage_before=S["usage_before"],usage_after=u1,remaining_before_s=S["r0"],remaining_after_s=after,
  submitted_ET=S["submitted_ET"],result_back_ET=nowet(),calibration_before=man["calibration_last_update"],pre_submit_reads=[r["last_update"] for r in reads],
  post_result_reads=[r["last_update"] for r in post_reads],post_values_equal=[r["fingerprint_equal"] for r in post_reads],calibration_after_newest=newest,
  spans_more_than_one_calibration=(newest!=man["calibration_last_update"]),guard_file=dict(name=GUARD.name,sha256=gsha),pre_cal_file=precal.name,post_cal_file=postcal.name)
rp=OUT/"job_record.json"; save_new(rp,rec)
S.update(status="DONE",ibm_seconds=S["r0"]-after,remaining_after=after); sv()
log(f"x4 echo DONE job={jid} ibm_s={S['r0']-after} remaining={after} cal_before={man['calibration_last_update']} cal_after={newest}")
