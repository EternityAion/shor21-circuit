"""x4 then x16 echo test on ibm_marrakesh, run per PLAN v3 (sha 59fba14f...). Authority: Sterling t1246u, Fri Dec 11 2026 8:49 PM ET. Adapted from weekly/2026-12-11/x4_echo_run/echo_lib.py: only paths, machine, seal refs and estimate changed.
Shared helpers. Qubit rule and circuit build copied unchanged from research/shor21_2026-12-01/x4_echo_plan_2026-12-11/readonly_echo_dryrun.py."""
import json, hashlib, datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, rustworkx as rx
from qiskit import qasm2, transpile, QuantumCircuit, ClassicalRegister
from qiskit.transpiler import CouplingMap, PassManager
from qiskit.transpiler.passes import ALAPScheduleAnalysis, PadDelay, PadDynamicalDecoupling
from qiskit.circuit.library import XGate
ET=ZoneInfo("America/New_York")
QJR=Path("/workspace/eternity-qjr"); OUT=QJR/"weekly/2026-12-11/x4_echo_run_marrakesh"
SB=QJR/"research/shor21_2026-12-01/stage_b_2026-12-04"; SRC=SB/"sources"
PLANDIR=QJR/"research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11"; P2DIR=QJR/"research/shor21_2026-12-01/x4_echo_plan_2026-12-11"
PLAN=PLANDIR/"PLAN_X4_ECHO_KINGSTON_MARRAKESH_2026-12-11_v3.md"; PLAN_SHA="59fba14f29a3ccdc80dbe4427a10be26e5a7a6c8a34db8856d0a6f5d0d0c1dbd"
V2=P2DIR/"PLAN_X4_ECHO_IBM_FEZ_2026-12-11_v2.md"; V2_SHA="178c5daad0a4b079fceccfad5f4cbc54501f115e11b29c38ca8054f5bcddfbf4"
SEALF=PLANDIR/"PLAN_SEAL_v3.sha256"
PRED=PLANDIR/"X4_ECHO_PREDICTION_IBM_MARRAKESH_2026-12-11.md"; PRED_SHA="f1b4e312517b97e2c9a520bcf9fc8b5bce85d7626824e5342f9b5822c955cbc0"
PRED0=SB/"X4_ECHO_PREDICTION_2026-12-04.md"; PRED0_SHA="527a70b60537ade7fd0431c5f03b9d7b0e85942cb93574ed244e4fcbd04d770d"
CEIL=QJR/"milestones/ceilings.json"; CEIL_SHA="cde4e9c619e46e8ce4ee67c9b5e8cb1bd76493ebba331a0d9d19433558eff651"
V1=P2DIR/"PLAN_X4_ECHO_IBM_FEZ_2026-12-11.md"; V1_SHA="3c3b1825ce7dd61eb4db7d3553ab4beb077d677a224cc9136ea2ca9ed47c34d5"
BACK="ibm_marrakesh"; SHOTS=2048; EST_S=62; FLOOR=260; MAX_EXEC=120; CZ_EXPECTED=918
AUTH="Sterling t1246u, Fri Dec 11 2026 8:49 PM ET: GO. Run plan v3 (sha256 59fba14f...) exactly as written: ibm_kingston first, then ibm_marrakesh, one job each..."
LOG=OUT/"run.log"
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
def log(m):
    l=f"{datetime.datetime.now(ET).isoformat()} {scrub(m)}"; print(l,flush=True); open(LOG,"a").write(l+"\n")
def save_new(p,obj):
    p=Path(p)
    if p.exists(): raise SystemExit(f"refusing to overwrite {p}")
    p.write_text(scrub(json.dumps(obj,indent=1,default=str))); return sha(p)
def gc(f,*a):
    try: return f(*a)
    except Exception: return None
def check_seals():
    assert sha(PLAN)==PLAN_SHA, "STOP: plan v3 changed"
    assert sha(V2)==V2_SHA, "STOP: v2 changed"
    assert sha(PRED0)==PRED0_SHA, "STOP: Dec 4 prediction changed"
    assert sha(PRED)==PRED_SHA, "STOP: prediction file changed"
    assert sha(V1)==V1_SHA, "STOP: v1 changed"
    assert sha(CEIL)==CEIL_SHA, "STOP: ceilings.json changed"
    for line in SEALF.read_text().splitlines():
        h,f=line.split(None,1); f=f.strip()
        p=(PLANDIR/f) if not f.startswith("/") else Path(f)
        assert sha(p)==h, f"STOP: sealed file changed {f}"
def cz_err(pr,a,b):
    for g in ("cz","ecr","cx"):
        e=gc(pr.gate_error,g,[a,b])
        if e is None: e=gc(pr.gate_error,g,[b,a])
        if e is not None: return e
    return None
def qtable(pr,n):
    return {q:dict(t1_us=gc(lambda q:pr.t1(q)*1e6,q),t2_us=gc(lambda q:pr.t2(q)*1e6,q),readout_error=gc(pr.readout_error,q),
      sx_error=gc(pr.gate_error,"sx",[q]),operational=gc(pr.is_qubit_operational,q)) for q in range(n)}
def full_snapshot(pr,bk):
    und=sorted({tuple(sorted(e)) for e in bk.coupling_map.get_edges()})
    Q=qtable(pr,bk.num_qubits)
    E={f"{a}-{b}":cz_err(pr,a,b) for a,b in und}
    return dict(read_ET=nowet(),last_update_date=str(pr.last_update_date),qubits={str(k):v for k,v in Q.items()},edges_cz_error=E)
def compile_core():
    def blk(n): return qasm2.loads(open(SRC/n).read(),custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
    core=QuantumCircuit(6); core.compose(blk("rtof_x4_block_decomposed.qasm"),inplace=True); core.barrier(); core.compose(blk("rtof_x16_block_decomposed.qasm"),inplace=True)
    return core
def routed(bk):
    CM=CouplingMap([list(e) for e in bk.coupling_map.get_edges()]); CM.make_symmetric()
    tcore=transpile(compile_core(),coupling_map=CM,basis_gates=['cz','rz','sx','x'],optimization_level=2,seed_transpiler=2026)
    init=list(tcore.layout.initial_index_layout()[:6]); fin=list(tcore.layout.final_index_layout()[:6])
    used=sorted({tcore.find_bit(q).index for ins in tcore.data for q in ins.qubits if ins.operation.name!='barrier'}|set(init)|set(fin))
    use={}
    for ins in tcore.data:
        if ins.operation.name=="cz":
            a,b=sorted(tcore.find_bit(q).index for q in ins.qubits); use[(a,b)]=use.get((a,b),0)+1
    return tcore,init,fin,used,use
def apply_rule(bk,pr,used,use,fin):
    """Rule B over the whole circuit (plan v2 section 1). Same code as readonly_echo_dryrun.py section 4."""
    und=sorted({tuple(sorted(e)) for e in bk.coupling_map.get_edges()})
    Q=qtable(pr,bk.num_qubits); E={f"{a}-{b}":dict(cz_error=cz_err(pr,a,b)) for a,b in und}
    def med(v): v=[x for x in v if x is not None]; return float(np.median(v)) if v else None
    medians=dict(t1_us=med([q["t1_us"] for q in Q.values()]),t2_us=med([q["t2_us"] for q in Q.values()]))
    G=rx.PyGraph(); G.add_nodes_from(range(bk.num_qubits)); G.add_edges_from_no_data(und)
    P=rx.PyGraph(); P.add_nodes_from(used); pi={p:i for i,p in enumerate(used)}; P.add_edges_from_no_data([(pi[a],pi[b]) for a,b in use])
    cands=[]; seen=set()
    for m in rx.vf2_mapping(G,P,subgraph=True,induced=False,id_order=True):
        inv={pn:gn for gn,pn in m.items()}; phys=tuple(inv[pi[p]] for p in used)
        if phys in seen: continue
        seen.add(phys); mp=dict(zip(used,phys)); ok=True; score=1.0; why=None
        for q in phys:
            d=Q[q]
            if d["operational"] is False or any(d[k] is None for k in ("readout_error","t1_us","t2_us")): ok=False; why=f"q{q} missing/not operational"; break
            if d["t1_us"]<0.5*medians["t1_us"] or d["t2_us"]<0.5*medians["t2_us"]: ok=False; why=f"q{q} T1/T2 below half median"; break
        if ok:
            for (a,b),k in use.items():
                e=E.get("-".join(map(str,sorted((mp[a],mp[b])))))
                if e is None or e["cz_error"] is None or e["cz_error"]>=1: ok=False; why="edge missing"; break
                score*=(1-e["cz_error"])**k
        if ok:
            for b in range(6): score*=(1-Q[mp[fin[b]]]["readout_error"])
        cands.append(dict(phys_for_used=list(phys),eligible=ok,why=why,score=score if ok else None,ro_sum=sum(Q[q]["readout_error"] or 1 for q in phys)))
    el=sorted([c for c in cands if c["eligible"]],key=lambda c:(-c["score"],c["ro_sum"],sorted(c["phys_for_used"]),c["phys_for_used"]))
    if not el: raise SystemExit("STOP: no eligible placement")
    pick=el[0]; tie=len(el)>1 and el[1]["score"]==pick["score"]
    return pick,dict(zip(used,pick["phys_for_used"])),dict(n_placements=len(cands),n_eligible=len(el),top5=el[:5],tie=tie,medians=medians)
def fingerprint(pr,mp,use):
    ro={str(q):gc(pr.readout_error,q) for q in sorted(mp.values())}
    cz={f"{min(mp[a],mp[b])}-{max(mp[a],mp[b])}":cz_err(pr,mp[a],mp[b]) for (a,b) in sorted(use)}
    return json.dumps(dict(ro=ro,cz=cz),sort_keys=True)
def build(bk,tcore,init,fin,used,mp,xin,dd):
    tg=bk.target
    qc=QuantumCircuit(bk.num_qubits); cr=ClassicalRegister(6,"c"); qc.add_register(cr)
    for b in range(6):
        if (xin>>b)&1: qc.x(mp[init[b]])
    for ins in tcore.data:
        if ins.operation.name=="barrier": qc.barrier([mp[p] for p in used]); continue
        qc.append(ins.operation,[mp[tcore.find_bit(q).index] for q in ins.qubits])
    qc.barrier([mp[p] for p in used])
    for b in range(6): qc.measure(mp[fin[b]],cr[b])
    pa=gc(lambda:tg.pulse_alignment) or 1
    pm=PassManager([ALAPScheduleAnalysis(target=tg), PadDynamicalDecoupling(target=tg,dd_sequence=[XGate(),XGate()],qubits=[mp[p] for p in used],pulse_alignment=pa) if dd else PadDelay(target=tg)])
    s=pm.run(qc); s.name=f"echo_x{xin:02d}_dd{'on' if dd else 'off'}"
    return s
def order():
    """Plan v2 section 5 step 3: input by input; DD on then off for even inputs (by index k in S order), off then on for odd."""
    S=[v|(c<<5) for c in (0,1) for v in range(21)]
    seq=[]
    for k,xin in enumerate(S):
        seq += [(xin,True),(xin,False)] if k%2==0 else [(xin,False),(xin,True)]
    return S,seq
def check_circuit(bk,s):
    o=s.count_ops()
    if o.get("swap",0)!=0: return "swap present"
    if o.get("cz",0)!=CZ_EXPECTED: return f"cz {o.get('cz',0)} != 918"
    tg=bk.target
    for ins in s.data:
        nm=ins.operation.name
        if nm in ("barrier","delay"): continue
        qs=tuple(s.find_bit(q).index for q in ins.qubits)
        if not tg.instruction_supported(nm,qs): return f"not ISA {nm} {qs}"
    return None
