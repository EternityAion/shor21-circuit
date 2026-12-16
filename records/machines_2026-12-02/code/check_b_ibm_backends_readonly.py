"""Check (b), READ-ONLY: list backends visible to the saved IBM account and save each one's
configuration + latest calibration properties (no jobs, no sessions, nothing billable).
Uses the saved Qiskit login '[removed]'. No token is printed or written."""
import json, datetime, sys
from qiskit_ibm_runtime import QiskitRuntimeService
OUT='/workspace/eternity-qjr/research/shor21_2026-12-01/machines_2026-12-02/data/'
now=datetime.datetime.now().astimezone().isoformat()
svc=QiskitRuntimeService(name="[removed]", channel="ibm_quantum_platform", instance="[removed]", region="us-east", plans_preference=["open"])
rep={'mode':'read-only','checked_at_et':now,'account':'[removed]','instance':'[removed]','backends':[]}
for b in svc.backends(simulator=False):
    row={'name':b.name,'num_qubits':b.num_qubits}
    try:
        cfg=b.configuration(); row['processor_type']=getattr(cfg,'processor_type',None); row['basis_gates']=list(cfg.basis_gates)
        row['coupling_map']=cfg.coupling_map
    except Exception as e: row['cfg_error']=type(e).__name__
    try:
        st=b.status(); row['operational']=st.operational; row['pending_jobs']=st.pending_jobs; row['status_msg']=st.status_msg
    except Exception as e: row['status_error']=type(e).__name__
    try:
        p=b.properties()
        row['properties_last_update']=p.last_update_date.isoformat() if p.last_update_date else None
        row['properties']=p.to_dict()
    except Exception as e: row['props_error']=f'{type(e).__name__}: {str(e)[:200]}'
    rep['backends'].append(row)
json.dump(rep,open(OUT+'ibm_backends_readonly_2026-12-02.json','w'),indent=1,default=str)
print(json.dumps([{k:r.get(k) for k in ('name','num_qubits','processor_type','operational','pending_jobs','properties_last_update','basis_gates')} for r in rep['backends']],indent=1,default=str))
