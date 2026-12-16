"""READ-ONLY live calibration read for plan v3 (Sterling t1244u). No job, no Sampler, no session, no IBM seconds.
Part A: Stage B input fields for ibm_kingston and ibm_marrakesh, computed with the SAME code as stage_b_2026-12-04/code/fetch_heron_props.py
        and fetch_fez_durations.py (copied below, unchanged except machine name and output path).
Part B: Rule B picks (echo_lib apply_rule, unchanged copy), per-qubit tables, Rule B at chip medians.
Part C: per-edge CZ gate_error dates on ibm_fez, ibm_kingston, ibm_marrakesh."""
import sys, json, hashlib, datetime, collections
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
D=Path("/workspace/eternity-qjr/research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11"); sys.path.insert(0,str(D))
import echo_lib_copy_from_x4_echo_run as L
from qiskit_ibm_runtime import QiskitRuntimeService
ET=ZoneInfo("America/New_York")
def nowet(): return datetime.datetime.now(ET).strftime("%Y-%m-%d %I:%M:%S %p ET")
def stamp(): return datetime.datetime.now(ET).strftime("%Y-%m-%d_%H%M%SET")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save_new(p,obj):
    p=Path(p); assert not p.exists(), f"refusing to overwrite {p}"
    p.write_text(L.scrub(json.dumps(obj,indent=1,default=str))); return sha(p)
L.check_seals()
svc=QiskitRuntimeService(name="[removed]")
u=svc.usage(); usage=dict(read_ET=nowet(),**{k:u.get(k) for k in ["usage_consumed_seconds","usage_limit_seconds","usage_remaining_seconds"]})
TS=stamp(); results={"usage":usage,"files":{}}
results["files"]["usage"]=dict(name=f"ibm_usage_readonly_{TS}.json",sha256=save_new(D/f"ibm_usage_readonly_{TS}.json",usage))
def et(dt):
    try: return dt.astimezone(ET).strftime("%Y-%m-%d %I:%M:%S %p ET")
    except Exception: return str(dt)
for name in ["ibm_kingston","ibm_marrakesh","ibm_fez"]:
    b=svc.backend(name); st=b.status(); p=b.properties(refresh=True); read=nowet(); n=b.num_qubits
    rec=dict(machine=name,read_ET=read,last_update_date=str(p.last_update_date),last_update_ET=et(p.last_update_date),
             status=dict(operational=st.operational,status_msg=st.status_msg,pending_jobs=st.pending_jobs))
    # ---- Part A: exact Stage B fields (body of fetch_heron_props.py, unchanged) ----
    def qp(q,k):
        try: return p.qubit_property(q,k)[0]
        except Exception: return None
    sx=[p.gate_error('sx',[q]) for q in range(n)]
    ro=[qp(q,'readout_error') for q in range(n)]
    p01=[qp(q,'prob_meas1_prep0') for q in range(n)]; p10=[qp(q,'prob_meas0_prep1') for q in range(n)]
    t1=[qp(q,'T1') for q in range(n)]; t2=[qp(q,'T2') for q in range(n)]
    rl=[qp(q,'readout_length') for q in range(n)]
    tq={}
    for g in p.gates:
        if len(g.qubits)==2:
            e=[x.value for x in g.parameters if x.name=='gate_error']
            Ln=[x.value for x in g.parameters if x.name=='gate_length']
            tq.setdefault(g.gate,[]).append((e[0] if e else None, Ln[0] if Ln else None))
    sxl=[p.gate_length('sx',[q]) for q in range(n)]
    med=lambda a: float(np.median([x for x in a if x is not None and x<1])) if any(x is not None for x in a) else None
    props={'num_qubits':n,'last_update_date':str(p.last_update_date),'processor_type':str(getattr(b,'processor_type',None)),
      'median_sx_error':med(sx),'median_readout_error':med(ro),'median_prob_meas1_prep0':med(p01),'median_prob_meas0_prep1':med(p10),
      'median_T1_s':med(t1),'median_T2_s':med(t2),'median_readout_length_s':med(rl),'median_sx_length_s':med(sxl),
      'twoq':{k:{'n_edges':len(v),'median_error':med([a for a,_ in v]),'median_length_s':med([b_ for _,b_ in v])} for k,v in tq.items()},
      'coupling_map':[list(e) for e in b.coupling_map.get_edges()],'basis_gates':list(b.configuration().basis_gates)}
    # durations: body of fetch_fez_durations.py, unchanged except backend
    T=b.target; dur={'fetched_ET':datetime.datetime.now().astimezone().isoformat(),'dt_s':T.dt}
    for g in ['cz','sx','x','measure','rz']:
        d=[pp.duration for pp in T[g].values() if pp is not None and pp.duration is not None]
        dur[g]={'n':len(d),'median_s':float(np.median(d)) if d else None,'min_s':float(min(d)) if d else None,'max_s':float(max(d)) if d else None}
    dur['last_update_date']=str(p.last_update_date)
    short=name.replace("ibm_","")
    if name!="ibm_fez":
        pf=f"{short}_properties_stageB_fields_readonly_{TS}.json"; df=f"{short}_durations_readonly_{TS}.json"
        results["files"][short+"_props"]=dict(name=pf,sha256=save_new(D/pf,{name:props,'fetched_ET':datetime.datetime.now().astimezone().isoformat(),'read_ET':read}))
        results["files"][short+"_durations"]=dict(name=df,sha256=save_new(D/df,dur))
    rec["stageB_fields"]={k:v for k,v in props.items() if k!='coupling_map'}; rec["durations"]=dur
    # ---- Part C: per-edge CZ error dates ----
    und=sorted({tuple(sorted(e)) for e in b.coupling_map.get_edges()})
    E={}
    for a,c in und:
        ent={}
        for qq in ((a,c),(c,a)):
            try:
                v,dt=p.gate_property('cz',qq,'gate_error'); ent[f"{qq[0]}_{qq[1]}"]=dict(value=v,date=str(dt),date_ET=et(dt))
            except Exception as ex: pass
        E[f"{a}-{c}"]=ent
    dates=[x["date"] for ent in E.values() for x in ent.values()]
    cnt=collections.Counter(dates)
    rec["cz_dates"]=dict(n_edges=len(und),n_entries=len(dates),distinct=len(cnt),earliest=min(dates),latest=max(dates),
        by_date={k:cnt[k] for k in sorted(cnt)},edges=E)
    # ---- Part B: Rule B and per-qubit tables ----
    tcore,init,fin,used,use=L.routed(b)
    rec["routed"]=dict(cz=tcore.count_ops().get("cz"),ops=dict(tcore.count_ops()),sabre_used=used,init=init,fin=fin,cz_per_edge={f"{a}-{c}":k for (a,c),k in sorted(use.items())})
    Q=L.qtable(p,n)
    for q in range(n): Q[q].update(p01=qp(q,'prob_meas1_prep0'),p10=qp(q,'prob_meas0_prep1'),
        t1_date=str(gc(p.qubit_property,q,'T1')[1]) if gc(p.qubit_property,q,'T1') else None) if False else None
    for q in range(n):
        Q[q]["p01"]=qp(q,'prob_meas1_prep0'); Q[q]["p10"]=qp(q,'prob_meas0_prep1')
        try: Q[q]["readout_date_ET"]=et(p.qubit_property(q,'readout_error')[1]); Q[q]["T1_date_ET"]=et(p.qubit_property(q,'T1')[1]); Q[q]["T2_date_ET"]=et(p.qubit_property(q,'T2')[1])
        except Exception: pass
    m=lambda k: float(np.median([Q[q][k] for q in range(n) if Q[q][k] is not None]))
    chip=dict(t1_us=m("t1_us"),t2_us=m("t2_us"),readout_error=m("readout_error"),p01=m("p01"),p10=m("p10"),
              cz_error_median_176_undirected=float(np.median([L.cz_err(p,a,c) for a,c in und if L.cz_err(p,a,c) is not None])),
              cz_error_median_stageB_field=props['twoq']['cz']['median_error'],readout_error_median_stageB_field=props['median_readout_error'])
    pick,mp,info=L.apply_rule(b,p,used,use,fin)
    picked=sorted(mp.values())
    ruleB_chipmed=(1-chip["cz_error_median_stageB_field"])**918*(1-chip["readout_error_median_stageB_field"])**6
    ruleB_chipmed_176=(1-chip["cz_error_median_176_undirected"])**918*(1-chip["readout_error"])**6
    pick_edges={}
    for (a,c),k in sorted(use.items()):
        x,y=sorted((mp[a],mp[c])); key=f"{x}-{y}"; pick_edges[key]=dict(n_cz=k,cz_error=L.cz_err(p,x,y),dates=E[key],
            predates_last_update=all(ent["date"]<str(p.last_update_date) for ent in E[key].values()))
    rec["ruleB"]=dict(pick=picked,mapping={str(k):v for k,v in mp.items()},score=pick["score"],n_placements=info["n_placements"],n_eligible=info["n_eligible"],
        tie=info["tie"],top3=info["top5"][:3],medians_for_cutoff=info["medians"],score_at_chip_medians=ruleB_chipmed,score_at_chip_medians_176edge_median=ruleB_chipmed_176,
        picked_edges=pick_edges,measured_qubits_in_bit_order=[mp[fin[bb]] for bb in range(6)])
    rec["chip_medians"]=chip
    rec["picked_qubits"]={str(q):Q[q] for q in picked}
    rec["fingerprint"]=L.fingerprint(p,mp,use)
    results[name]=rec
    print(name,read,rec["last_update_ET"],"cz",rec["routed"]["cz"],"pick",picked,"score",round(pick["score"],4),"chipmed",round(ruleB_chipmed,4),"dates",rec["cz_dates"]["distinct"],rec["cz_dates"]["earliest"],rec["cz_dates"]["latest"],flush=True)
def gc(f,*a):
    try: return f(*a)
    except Exception: return None
u2=svc.usage(); results["usage_after"]=dict(read_ET=nowet(),**{k:u2.get(k) for k in ["usage_consumed_seconds","usage_limit_seconds","usage_remaining_seconds"]})
fn=f"live_read_v3_readonly_{TS}.json"; s=save_new(D/fn,results); print("SAVED",fn,s); print(json.dumps(results["files"]))
print("usage",usage,results["usage_after"])
