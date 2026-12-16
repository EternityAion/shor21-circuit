"""Prepare and freeze the run manifest (plan v3 section 5 step 1). No job. No model rerun (dropped per plan v3 / t1238u)."""
import sys, json, time
sys.path.insert(0,"/workspace/eternity-qjr/weekly/2026-12-11/x4_echo_run_marrakesh")
from echo_lib import *
from qiskit import qpy
from qiskit_ibm_runtime import QiskitRuntimeService
check_seals()
svc=QiskitRuntimeService(name="[removed]"); bk=svc.backend(BACK)
pr=bk.properties(refresh=True); cal=str(pr.last_update_date); read=nowet()
snap=full_snapshot(pr,bk)
TS=stamp()
cal_sha=save_new(OUT/f"calibration_prepare_{TS}.json",dict(note="READ-ONLY full ibm_marrakesh calibration at prepare",**snap))
tcore,init,fin,used,use=routed(bk)
assert tcore.count_ops().get("cz")==CZ_EXPECTED, "STOP: routed core cz != 918"
pick,mp,info=apply_rule(bk,pr,used,use,fin)
S,seq=order()
circs=[build(bk,tcore,init,fin,used,mp,xin,dd) for xin,dd in seq]
bad=[(c.name,check_circuit(bk,c)) for c in circs if check_circuit(bk,c)]
if bad: raise SystemExit(f"STOP: circuit check failed {bad[:3]}")
qf=OUT/f"circuits_84_{TS}.qpy"
assert not qf.exists()
with open(qf,"wb") as f: qpy.dump(circs,f)
man=dict(record="x4_echo_ibm_marrakesh_2026-12-11",authority=AUTH,plan=dict(path=str(PLAN),sha256=PLAN_SHA),prediction=dict(path=str(PRED),sha256=PRED_SHA),
  machine=BACK,prepared_ET=read,calibration_last_update=cal,calibration_file=dict(name=f"calibration_prepare_{TS}.json",sha256=cal_sha),
  compile=dict(rule="transpile(core, coupling_map=ibm_marrakesh, basis_gates=[cz,rz,sx,x], optimization_level=2, seed_transpiler=2026)",routed_ops=dict(tcore.count_ops()),sabre_qubits=used,initial_layout=init,final_layout=fin,cz_per_edge={f"{a}-{b}":k for (a,b),k in sorted(use.items())}),
  qubit_rule=dict(pick=pick,mapping_old_to_new={str(k):v for k,v in mp.items()},**info),
  physical_qubits=sorted(mp.values()),measure_map={f"c[{b}]":mp[fin[b]] for b in range(6)},bit_order="get_counts string = c[5]..c[0]; recorded 6-bit int = input xin (bit b = logical b)",
  fingerprint=fingerprint(pr,mp,use),shots=SHOTS,order=[dict(i=i,name=c.name,xin=x,dd="on" if d else "off") for i,((x,d),c) in enumerate(zip(seq,circs))],
  circuits_file=dict(name=qf.name,sha256=sha(qf)),circuit_counts=[dict(name=c.name,**{k:int(v) for k,v in c.count_ops().items()}) for c in circs],
  options=dict(dynamical_decoupling=False,twirling_gates=False,twirling_measure=False,max_execution_time=MAX_EXEC,mitigation="none",fire_opal="none"),
  model_rerun="dropped (plan v3; Sterling t1238u)")
mf=OUT/f"manifest_frozen_{TS}.json"; msha=save_new(mf,man)
log(f"prepare: cal={cal} pick={sorted(mp.values())} mapping={mp} manifest={mf.name} sha={msha}")
print(json.dumps(dict(manifest=mf.name,sha=msha,cal=cal,read=read,pick=pick,top3=info["top5"][:3],tie=info["tie"],n_el=info["n_eligible"],
   cz=sorted({c.count_ops().get('cz') for c in circs}),x_on=[min(c.count_ops().get('x',0) for c in circs if 'ddon' in c.name),max(c.count_ops().get('x',0) for c in circs if 'ddon' in c.name)]),default=str))
