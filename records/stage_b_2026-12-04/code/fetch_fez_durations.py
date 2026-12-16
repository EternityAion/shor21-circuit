"""Read-only: median gate durations from the live ibm_fez Target (no jobs, no IBM seconds)."""
import json, numpy as np, datetime
from qiskit_ibm_runtime import QiskitRuntimeService
svc=QiskitRuntimeService(name="[removed]"); b=svc.backend('ibm_fez'); T=b.target
out={'fetched_ET':datetime.datetime.now().astimezone().isoformat(),'dt_s':T.dt}
for g in ['cz','sx','x','measure','rz']:
    d=[p.duration for p in T[g].values() if p is not None and p.duration is not None]
    out[g]={'n':len(d),'median_s':float(np.median(d)) if d else None,'min_s':float(min(d)) if d else None,'max_s':float(max(d)) if d else None}
out['last_update_date']=str(b.properties().last_update_date)
json.dump(out,open('../sources/fez_durations_fetched_2026-12-04.json','w'),indent=1); print(out)
