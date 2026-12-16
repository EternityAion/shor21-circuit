"""READ-ONLY dry run for the x4 then x16 echo test plan on ibm_fez (Dec 11 2026).
NO JOB IS SUBMITTED. No Sampler, no job, no session is created. Reads only: usage, backend status, properties, target.
Compiles locally exactly as X4_ECHO_PREDICTION_2026-12-04.md (qiskit 2.5.2, opt level 2, seed 2026, basis cz/rz/sx/x)."""
import sys, os, json, hashlib, datetime, math, itertools
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, rustworkx as rx
from qiskit import qasm2, transpile, QuantumCircuit, ClassicalRegister
from qiskit.transpiler import CouplingMap, PassManager
from qiskit.transpiler.passes import ALAPScheduleAnalysis, PadDelay, PadDynamicalDecoupling
from qiskit.circuit.library import XGate
ET=ZoneInfo("America/New_York")
HERE=Path(__file__).resolve().parent
SB=HERE.parent/"stage_b_2026-12-04"; SRC=SB/"sources"
PRED=SB/"X4_ECHO_PREDICTION_2026-12-04.md"; PRED_SHA="527a70b60537ade7fd0431c5f03b9d7b0e85942cb93574ed244e4fcbd04d770d"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def nowet(): return datetime.datetime.now(ET).strftime("%Y-%m-%d %I:%M:%S %p ET")
def stamp(): return datetime.datetime.now(ET).strftime("%Y-%m-%d_%H%M%SET")
def scrub(s):
    s=str(s)
    try:
        from qiskit_ibm_runtime import QiskitRuntimeService as _Q
        s=s.replace(_Q.saved_accounts()["[removed]"]["token"],"<t>")
    except Exception: pass
    return s
def save_new(p,obj):
    p=Path(p)
    if p.exists(): raise SystemExit(f"refusing to overwrite {p}")
    p.write_text(scrub(json.dumps(obj,indent=1,default=str))); return sha(p)
def gc(f,*a):
    try: return f(*a)
    except Exception: return None
assert sha(PRED)==PRED_SHA, "prediction file changed"
from qiskit_ibm_runtime import QiskitRuntimeService
svc=QiskitRuntimeService(name="[removed]"); bk=svc.backend("ibm_fez")
# ---- 1. usage (read-only)
u=svc.usage(); usage={k:u.get(k) for k in ["usage_consumed_seconds","usage_limit_seconds","usage_remaining_seconds","usage_period"]}
usage_read=nowet()
st=bk.status(); status=dict(operational=st.operational,pending_jobs=st.pending_jobs,status_msg=st.status_msg,read_ET=nowet())
TS=stamp()
uf=HERE/f"ibm_usage_readonly_{TS}.json"
ush=save_new(uf,dict(note="READ-ONLY svc.usage(); no job submitted",read_ET=usage_read,usage=usage,backend_status=status))
# ---- 2. properties / target snapshot (read-only)
pr=bk.properties(refresh=True); tg=bk.target; props_read=nowet()
cmap=[list(e) for e in bk.coupling_map.get_edges()]
und=sorted({tuple(sorted(e)) for e in cmap})
def cz_err(a,b):
    for g in ("cz","ecr","cx"):
        e=gc(pr.gate_error,g,[a,b]) 
        if e is None: e=gc(pr.gate_error,g,[b,a])
        if e is not None: return e
    return None
def dur(name,qs):
    try: return tg[name][tuple(qs)].duration
    except Exception: return None
Q={}
for q in range(bk.num_qubits):
    Q[q]=dict(t1_us=gc(lambda q:pr.t1(q)*1e6,q),t2_us=gc(lambda q:pr.t2(q)*1e6,q),readout_error=gc(pr.readout_error,q),
      p_meas1_prep0=gc(lambda q:pr.qubit_property(q,"prob_meas1_prep0")[0],q),p_meas0_prep1=gc(lambda q:pr.qubit_property(q,"prob_meas0_prep1")[0],q),
      sx_error=gc(pr.gate_error,"sx",[q]),x_error=gc(pr.gate_error,"x",[q]),operational=gc(pr.is_qubit_operational,q),
      sx_dur_s=dur("sx",[q]),x_dur_s=dur("x",[q]),meas_dur_s=dur("measure",[q]))
E={f"{a}-{b}":dict(cz_error=cz_err(a,b),cz_dur_s=dur("cz",[a,b]) or dur("cz",[b,a])) for a,b in und}
def med(v): v=[x for x in v if x is not None]; return float(np.median(v)) if v else None
medians=dict(t1_us=med([q["t1_us"] for q in Q.values()]),t2_us=med([q["t2_us"] for q in Q.values()]),readout_error=med([q["readout_error"] for q in Q.values()]),
  sx_error=med([q["sx_error"] for q in Q.values()]),cz_error=med([e["cz_error"] for e in E.values()]),cz_dur_s=med([e["cz_dur_s"] for e in E.values()]),
  sx_dur_s=med([q["sx_dur_s"] for q in Q.values()]),meas_dur_s=med([q["meas_dur_s"] for q in Q.values()]))
conf=bk.configuration()
cfg=dict(default_rep_delay_s=gc(lambda:conf.default_rep_delay),rep_delay_range_s=gc(lambda:conf.rep_delay_range),dt_s=tg.dt,
  pulse_alignment=gc(lambda:tg.pulse_alignment),acquire_alignment=gc(lambda:tg.acquire_alignment),granularity=gc(lambda:tg.granularity),basis=sorted(tg.operation_names))
pf=HERE/f"ibm_fez_properties_target_readonly_{TS}.json"
psh=save_new(pf,dict(note="READ-ONLY bk.properties(refresh=True) + bk.target; no job submitted",read_ET=props_read,
  calibration_last_update=str(pr.last_update_date),num_qubits=bk.num_qubits,config=cfg,medians=medians,coupling_map_directed=cmap,qubits=Q,edges=E))
# ---- 3. compile exactly as the prediction
def blk(n): return qasm2.loads(open(SRC/n).read(),custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
core=QuantumCircuit(6); core.compose(blk("rtof_x4_block_decomposed.qasm"),inplace=True); core.barrier(); core.compose(blk("rtof_x16_block_decomposed.qasm"),inplace=True)
dec4=json.load(open(SRC/"heron_properties_fetched_2026-12-04.json"))["ibm_fez"]["coupling_map"]
same_cmap = sorted({tuple(sorted(e)) for e in dec4})==und
CM=CouplingMap(cmap); CM.make_symmetric()
tcore=transpile(core,coupling_map=CM,basis_gates=['cz','rz','sx','x'],optimization_level=2,seed_transpiler=2026)
init=list(tcore.layout.initial_index_layout()[:6]); fin=list(tcore.layout.final_index_layout()[:6])
ops=dict(tcore.count_ops())
used=sorted({tcore.find_bit(q).index for ins in tcore.data for q in ins.qubits if ins.operation.name!='barrier'}|set(init)|set(fin))
# per-edge CZ use in the routed core
use={}
for ins in tcore.data:
    if ins.operation.name=="cz":
        a,b=sorted(tcore.find_bit(q).index for q in ins.qubits); use[(a,b)]=use.get((a,b),0)+1
# ---- 4. qubit rule (rule B applied to every CZ and every measured qubit), dry-run preview on today's calibration
G=rx.PyGraph(); G.add_nodes_from(range(bk.num_qubits)); G.add_edges_from_no_data(und)
P=rx.PyGraph(); P.add_nodes_from(used); pi={p:i for i,p in enumerate(used)}; P.add_edges_from_no_data([(pi[a],pi[b]) for a,b in use])
cands=[]
seen=set()
for m in rx.vf2_mapping(G,P,subgraph=True,induced=False,id_order=True):
    # m: G node -> P node
    inv={pn:gn for gn,pn in m.items()}; phys=tuple(inv[pi[p]] for p in used)  # phys[i] = new qubit for old used[i]
    if phys in seen: continue
    seen.add(phys); mp=dict(zip(used,phys))
    ok=True; score=1.0; why=None
    for q in phys:
        d=Q[q]
        if d["operational"] is False or any(d[k] is None for k in ("readout_error","t1_us","t2_us")): ok=False; why=f"q{q} missing/not operational"; break
        if d["t1_us"]<0.5*medians["t1_us"] or d["t2_us"]<0.5*medians["t2_us"]: ok=False; why=f"q{q} T1/T2 below half median"; break
    if ok:
        for (a,b),k in use.items():
            e=E.get("-".join(map(str,sorted((mp[a],mp[b]))))); 
            if e is None or e["cz_error"] is None or e["cz_error"]>=1: ok=False; why="edge missing"; break
            score*= (1-e["cz_error"])**k
    if ok:
        for b in range(6): score*=(1-Q[mp[fin[b]]]["readout_error"])
    cands.append(dict(phys_for_used=list(phys),eligible=ok,why=why,score=score if ok else None,ro_sum=sum(Q[q]["readout_error"] or 1 for q in phys)))
el=sorted([c for c in cands if c["eligible"]],key=lambda c:(-c["score"],c["ro_sum"],sorted(c["phys_for_used"]),c["phys_for_used"]))
pick=el[0]; mp=dict(zip(used,pick["phys_for_used"]))
dec4_set=dict(zip(used,used)); dec4_c=[c for c in cands if c["phys_for_used"]==used]
# ---- 5. build the 42 ISA circuits on the picked qubits, DD on / off, schedule with live target
def build(xin,dd):
    qc=QuantumCircuit(bk.num_qubits); cr=ClassicalRegister(6,"c"); qc.add_register(cr)
    for b in range(6):
        if (xin>>b)&1: qc.x(mp[init[b]])
    for ins in tcore.data:
        if ins.operation.name=="barrier": qc.barrier([mp[p] for p in used]); continue
        qc.append(ins.operation,[mp[tcore.find_bit(q).index] for q in ins.qubits])
    qc.barrier([mp[p] for p in used])
    for b in range(6): qc.measure(mp[fin[b]],cr[b])
    pa=cfg["pulse_alignment"] or 1
    pm=PassManager([ALAPScheduleAnalysis(target=tg), PadDynamicalDecoupling(target=tg,dd_sequence=[XGate(),XGate()],qubits=[mp[p] for p in used],pulse_alignment=pa) if dd else PadDelay(target=tg)])
    return pm.run(qc)
rows=[]; isa_ok=True
for dd in (True,False):
    for c in (0,1):
        for v in range(21):
            xin=v|(c<<5); s=build(xin,dd); o=s.count_ops()
            for ins in s.data:
                nm=ins.operation.name
                if nm in ("barrier","delay"): continue
                qs=tuple(s.find_bit(q).index for q in ins.qubits)
                if not tg.instruction_supported(nm,qs): isa_ok=False
            meas_q=[s.find_bit(ins.qubits[0]).index for ins in s.data if ins.operation.name=="measure"]
            # duration excluding the final measure
            dur_s=s.estimate_duration(tg,unit="s")
            rows.append(dict(dd="on" if dd else "off",c=c,v=v,xin=xin,cz=o.get("cz",0),x=o.get("x",0),sx=o.get("sx",0),rz=o.get("rz",0),delay=o.get("delay",0),duration_incl_measure_s=dur_s))
czs=sorted({r["cz"] for r in rows})
out=dict(note="READ-ONLY dry run, NOT FROZEN, NOT a run manifest. No job submitted.",read_ET=nowet(),calibration_last_update=str(pr.last_update_date),
  versions=dict(qiskit=__import__("qiskit").__version__,runtime=__import__("qiskit_ibm_runtime").__version__,rustworkx=rx.__version__),
  prediction=dict(path=str(PRED),sha256=PRED_SHA,verified=True),
  compile=dict(rule="transpile(core, coupling_map=live ibm_fez map, basis_gates=[cz,rz,sx,x], optimization_level=2, seed_transpiler=2026)",
     live_cmap_equals_dec4_cmap=same_cmap,routed_ops=ops,routed_cz=ops.get("cz"),sabre_qubits=used,initial_layout=init,final_layout=fin,
     cz_per_edge={f"{a}-{b}":k for (a,b),k in sorted(use.items())}),
  qubit_rule=dict(text="Among every placement of the routed 6-qubit pattern on ibm_fez (same CZ edges), eligible if all 6 qubits operational with values present and T1,T2 >= half the device median; score = product over every CZ of (1-CZ error of its edge) x product over the 6 measured qubits of (1-readout error); highest wins; ties: lower readout sum, then lowest sorted qubit list.",
     n_placements=len(cands),n_eligible=len(el),pick=pick,mapping_old_to_new={str(k):v for k,v in mp.items()},top5=el[:5],dec4_qubits_candidate=dec4_c),
  circuits=dict(n=len(rows),cz_counts=czs,isa_ok=isa_ok,dd_on_x_range=[min(r["x"] for r in rows if r["dd"]=="on"),max(r["x"] for r in rows if r["dd"]=="on")],
     dd_off_x_range=[min(r["x"] for r in rows if r["dd"]=="off"),max(r["x"] for r in rows if r["dd"]=="off")],
     duration_s_range=[min(r["duration_incl_measure_s"] for r in rows),max(r["duration_incl_measure_s"] for r in rows)],rows=rows),
  evidence=dict(usage_file=uf.name,usage_sha256=ush,properties_file=pf.name,properties_sha256=psh))
df=HERE/f"echo_dryrun_compile_readonly_{TS}.json"; dsh=save_new(df,out)
print(json.dumps(dict(usage_read=usage_read,usage=usage,status=status,props_read=props_read,cal=str(pr.last_update_date),cfg={k:cfg[k] for k in cfg if k!="basis"},medians=medians,
  same_cmap=same_cmap,ops=ops,used=used,init=init,fin=fin,use=out["compile"]["cz_per_edge"],n_place=len(cands),n_el=len(el),pick=pick,top3=el[:3],dec4=dec4_c,
  czs=czs,isa=isa_ok,ddx=out["circuits"]["dd_on_x_range"],offx=out["circuits"]["dd_off_x_range"],dur=out["circuits"]["duration_s_range"],
  files={uf.name:ush,pf.name:psh,df.name:dsh}),default=str,indent=0))
