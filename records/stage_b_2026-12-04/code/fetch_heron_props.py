"""Read-only: fetch current published calibration (backend.properties) for Heron machines. No jobs, no IBM seconds."""
import json, numpy as np, datetime
from qiskit_ibm_runtime import QiskitRuntimeService
svc=QiskitRuntimeService(name="[removed]")
out={}
for name in ["ibm_fez","ibm_kingston","ibm_marrakesh","ibm_torino"]:
    try:
        b=svc.backend(name); p=b.properties()
    except Exception as e:
        out[name]={'error':str(e)[:200]}; continue
    n=b.num_qubits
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
            L=[x.value for x in g.parameters if x.name=='gate_length']
            tq.setdefault(g.gate,[]).append((e[0] if e else None, L[0] if L else None))
    sxl=[p.gate_length('sx',[q]) for q in range(n)]
    med=lambda a: float(np.median([x for x in a if x is not None and x<1])) if any(x is not None for x in a) else None
    out[name]={'num_qubits':n,'last_update_date':str(p.last_update_date),'processor_type':str(getattr(b,'processor_type',None)),
      'median_sx_error':med(sx),'median_readout_error':med(ro),'median_prob_meas1_prep0':med(p01),'median_prob_meas0_prep1':med(p10),
      'median_T1_s':med(t1),'median_T2_s':med(t2),'median_readout_length_s':med(rl),'median_sx_length_s':med(sxl),
      'twoq':{k:{'n_edges':len(v),'median_error':med([a for a,_ in v]),'median_length_s':med([b_ for _,b_ in v])} for k,v in tq.items()},
      'coupling_map':[list(e) for e in b.coupling_map.get_edges()],'basis_gates':list(b.configuration().basis_gates)}
out['fetched_ET']=datetime.datetime.now().astimezone().isoformat()
json.dump(out,open('../sources/heron_properties_fetched_2026-12-04.json','w'),indent=1)
for k,v in out.items():
    if isinstance(v,dict): print(k,{kk:vv for kk,vv in v.items() if kk!='coupling_map'})
