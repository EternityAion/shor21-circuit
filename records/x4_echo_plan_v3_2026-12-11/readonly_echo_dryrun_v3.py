"""READ-ONLY dry-run compile for plan v3: builds the 84 circuits per machine with echo_lib (unchanged copy) and checks 918 CZ / no swap / ISA. No job, no Sampler, no session."""
import sys, json, hashlib, datetime
from pathlib import Path
from zoneinfo import ZoneInfo
D=Path("/workspace/eternity-qjr/research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11"); sys.path.insert(0,str(D))
import echo_lib_copy_from_x4_echo_run as L
from qiskit_ibm_runtime import QiskitRuntimeService
ET=ZoneInfo("America/New_York"); nowet=lambda: datetime.datetime.now(ET).strftime("%Y-%m-%d %I:%M:%S %p ET")
TS=datetime.datetime.now(ET).strftime("%Y-%m-%d_%H%M%SET")
svc=QiskitRuntimeService(name="[removed]"); out=dict(note="READ-ONLY dry run; NOT a run manifest; nothing frozen or submitted",started_ET=nowet())
for name in ["ibm_kingston","ibm_marrakesh"]:
    b=svc.backend(name); p=b.properties(refresh=True); read=nowet()
    tcore,init,fin,used,use=L.routed(b); pick,mp,info=L.apply_rule(b,p,used,use,fin)
    S,seq=L.order(); circs=[L.build(b,tcore,init,fin,used,mp,x,dd) for x,dd in seq]
    bad=[(c.name,L.check_circuit(b,c)) for c in circs if L.check_circuit(b,c)]
    cz=sorted({c.count_ops().get('cz') for c in circs})
    xon=[c.count_ops().get('x',0) for c in circs if 'ddon' in c.name]; xoff=[c.count_ops().get('x',0) for c in circs if 'ddoff' in c.name]
    dur=sorted({round(c.duration*b.target.dt*1e6,3) for c in circs if c.duration})
    out[name]=dict(read_ET=read,last_update_date=str(p.last_update_date),routed_ops=dict(tcore.count_ops()),sabre_used=used,init=init,fin=fin,
        cz_per_edge={f"{a}-{c}":k for (a,c),k in sorted(use.items())},pick=sorted(mp.values()),mapping={str(k):v for k,v in mp.items()},score=pick["score"],
        n_placements=info["n_placements"],n_eligible=info["n_eligible"],n_circuits=len(circs),cz_counts=cz,failed_checks=bad,x_ddon=[min(xon),max(xon)],x_ddoff=[min(xoff),max(xoff)],
        duration_us_incl_measure=[dur[0],dur[-1]] if dur else None,pulse_alignment=getattr(b.target,'pulse_alignment',None))
    print(name,read,out[name]["pick"],round(pick["score"],4),cz,len(bad),out[name]["x_ddon"],out[name]["x_ddoff"],out[name]["duration_us_incl_measure"],flush=True)
fn=D/f"echo_dryrun_compile_v3_readonly_{TS}.json"; assert not fn.exists(); fn.write_text(L.scrub(json.dumps(out,indent=1,default=str)))
print(fn.name, hashlib.sha256(fn.read_bytes()).hexdigest())
