"""READ-ONLY: current IBM Open Plan usage() for the saved account (no jobs). Writes data/ibm_usage_readonly_2026-12-02.json."""
import json, datetime
from qiskit_ibm_runtime import QiskitRuntimeService
svc=QiskitRuntimeService(name="[removed]", channel="ibm_quantum_platform", instance="[removed]", region="us-east", plans_preference=["open"])
u=svc.usage()
rep={'mode':'read-only','checked_at_et':datetime.datetime.now().astimezone().isoformat(),'usage':u}
try: rep['instances']=[{k:i.get(k) for k in ('name','plan','pricing_type')} if isinstance(i,dict) else str(i) for i in svc.instances()]
except Exception as e: rep['instances_error']=type(e).__name__
json.dump(rep,open('/workspace/eternity-qjr/research/shor21_2026-12-01/machines_2026-12-02/data/ibm_usage_readonly_2026-12-02.json','w'),indent=1,default=str)
print(json.dumps(rep,indent=1,default=str))
