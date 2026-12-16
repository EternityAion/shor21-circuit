"""Dec 2 machine-by-machine compile + success estimate for the A1 block (conditional x4 mod 21; 41 Toffoli/265 CNOT).
COMPUTER WORK ONLY: local Qiskit transpile + local Aer density-matrix simulation. No job is submitted anywhere.
Usage: python m_compile_estimate.py [machine ...]   (default: all)  -> data/m_results_<machine>.json
Tags: everything this script outputs is MODELED."""
import sys, json, time, math, datetime
import numpy as np
from qiskit import transpile, QuantumCircuit
from qiskit.circuit.library import SwapGate
from qiskit_aer import AerSimulator
from qiskit_aer.noise import depolarizing_error, thermal_relaxation_error
from m_common import *
import m_machines as M
D=M.D

# op = (name, [phys qubits], qiskit Operation, error, duration)
def ops_from_compiled(qc, err_fn, dur_fn):
    ops=[]; meas={}
    for ci in qc.data:
        op=ci.operation; q=[qc.find_bit(x).index for x in ci.qubits]
        if op.name in ('barrier','delay','id'): continue
        if op.name=='measure':
            meas[qc.find_bit(ci.clbits[0]).index]=q[0]; continue
        ops.append((op.name,q,op,err_fn(op.name,q),dur_fn(op.name,q)))
    return ops, meas

def schedule(ops):
    """ASAP schedule: per-op start times and total duration T."""
    t={}; starts=[]
    for name,q,op,e,d in ops:
        s=max([t.get(x,0.0) for x in q]); starts.append(s)
        for x in q: t[x]=s+d
    return starts, (max(t.values()) if t else 0.0)

def esp(ops, meas, ero_fn, idle_fn, prep_avg, resonators=()):
    """Product-of-fidelities estimate. Idle: from a qubit's first operation to the end (|0> before it is a fixed point)."""
    g=1.0
    for name,q,op,e,d in ops: g*=(1-e)
    g*=prep_avg
    ro=1.0
    for cb,q in meas.items():
        r=ero_fn(q); ro*=1-(sum(r)/2 if isinstance(r,tuple) else r)
    starts,T=schedule(ops)
    busy={}; first={}
    for (name,q,op,e,d),s in zip(ops,starts):
        for x in q: busy[x]=busy.get(x,0.0)+d; first.setdefault(x,s)
    idle=1.0; idle_t={}
    for x in busy:
        if x in resonators: continue
        it=max(0.0,(T-first[x])-busy[x]); idle_t[x]=it; idle*=idle_fn(x,it)
    return {'gates':g,'readout':ro,'idle':idle,'esp_total':g*ro*idle,'esp_no_idle':g*ro,'circuit_time_s':T,
            'idle_time_s_by_qubit':{str(k):v for k,v in idle_t.items()}}

def _build(ops, meas, init_layout, x, xe, T12, include_idle, resonators, noisy):
    used=sorted({y for _,q,_,_,_ in ops for y in q} | set(meas.values()) | set(init_layout))
    cmap={p:i for i,p in enumerate(used)}; k=len(used)
    starts,T=schedule(ops); qc=QuantumCircuit(k)
    for i in range(6):
        if (x>>i)&1:
            p=init_layout[i]; qc.x(cmap[p]); e=xe(p) if noisy else 0
            if e>0: qc.append(depolarizing_error(min(2*e,1.0),1).to_instruction(),[cmap[p]])
    last={}
    def relax(xq,gap):
        if noisy and include_idle and gap>0 and xq not in resonators:
            T1,T2=T12(xq); qc.append(thermal_relaxation_error(T1,min(T2,2*T1),gap).to_instruction(),[cmap[xq]])
    for (name,q,op,e,d),s in zip(ops,starts):
        for xq in q:
            if xq in last: relax(xq, s-last[xq])
        qq=[cmap[y] for y in q]
        qc.append(SwapGate() if name=='move' else op, qq)
        if noisy and e>0:
            dd=2**len(q); lam=min(e*dd/(dd-1), dd*dd/(dd*dd-1))
            qc.append(depolarizing_error(lam,len(q)).to_instruction(),qq)
        for xq in q: last[xq]=s+d
    for xq,tl in last.items(): relax(xq, T-tl)
    qc.save_probabilities()
    return qc, cmap, k

def dm_success(ops, meas, init_layout, xe, ero_fn, T12, include_idle=True, resonators=()):
    """Exact P(correct 6-bit output) per input (no shot noise): depolarizing gate errors with average infidelity = quoted
    error, T1/T2 thermal relaxation in idle gaps, per-qubit readout confusion."""
    sim=AerSimulator(method='density_matrix'); res=[]
    for c,v in INPUTS:
        x=v|(c<<5)
        qc,cmap,k=_build(ops,meas,init_layout,x,xe,T12,include_idle,resonators,True)
        p=np.asarray(sim.run(qc).result().data()['probabilities'])
        want=expected(c,v); idx=np.arange(2**k); pr=np.ones(2**k)
        for cb in range(6):
            bit=(idx>>cmap[meas[cb]])&1; wb=(want>>cb)&1
            r=ero_fn(meas[cb]); p01,p10=(r if isinstance(r,tuple) else (r,r))
            pr*=np.where(bit==0, (1-p01) if wb==0 else p01, p10 if wb==0 else (1-p10))
        res.append(float((p*pr).sum()))
    return res

def ideal_check(ops, meas, init_layout):
    """Noise-free: number of the 42 inputs NOT mapped to the right output with probability 1 (MOVE simulated as SWAP)."""
    sim=AerSimulator(method='statevector'); bad=0
    for c,v in INPUTS:
        x=v|(c<<5)
        qc,cmap,k=_build(ops,meas,init_layout,x,None,None,False,(),False)
        p=np.asarray(sim.run(qc).result().data()['probabilities'])
        want=expected(c,v); idx=np.arange(2**k); okm=np.ones(2**k,bool)
        for cb in range(6): okm&=(((idx>>cmap[meas[cb]])&1)==((want>>cb)&1))
        if p[okm].sum()<1-1e-9: bad+=1
    return bad

def compile_best(qc, target, seeds=SEEDS, **kw):
    rows=[]; best=None
    for s in seeds:
        t0=time.time(); tc=transpile(qc, target=target, optimization_level=3, seed_transpiler=s, **kw)
        r={'seed':s,'n2q':counts_2q(tc),'depth':depth_all(tc),'depth2q':depth_2q(tc),'ops':dict(tc.count_ops()),'secs':round(time.time()-t0,1),'phys_used':len(active_qubits(tc))}
        rows.append(r)
        if best is None or (r['n2q'],r['depth2q'],r['depth'])<(best[0]['n2q'],best[0]['depth2q'],best[0]['depth']): best=(r,tc)
    return best[1], best[0], rows

def init_layout_of(tc):
    lay=tc.layout.initial_index_layout(filter_ancillas=True)
    return [lay[i] for i in range(6)]

def target_err_dur(target):
    def get(name,q,attr):
        if name=='rz': return 0.0
        try:
            p=target[name][tuple(q)]
            return float(getattr(p,attr) or 0.0) if p is not None else 0.0
        except KeyError: return 0.0
    return (lambda n,q:get(n,q,'error')), (lambda n,q:get(n,q,'duration'))

def evaluate(key,label,tc,best,rows,err,dur,ero_fn,T12,xgate,device_qubits,meta,resonators=()):
    ops,meas=ops_from_compiled(tc,err,dur); il=init_layout_of(tc)
    idle_fn=lambda q,t: proc_fid_idle(t,*T12(q))
    xe=lambda p: err(xgate,[p])
    prep=float(np.mean([np.prod([1-xe(il[i]) for i in range(6) if ((v|(c<<5))>>i)&1]) for c,v in INPUTS]))
    e=esp(ops,meas,ero_fn,idle_fn,prep,resonators)
    bad=ideal_check(ops,meas,il)
    dm=dm_success(ops,meas,il,xe,ero_fn,T12,True,resonators)
    dm0=dm_success(ops,meas,il,xe,ero_fn,T12,False,resonators)
    used=sorted({x for _,q,_,_,_ in ops for x in q})
    e2=[o[3] for o in ops if len(o[1])==2]
    return {'machine':key,'label':label,'tag':'MODELED','seeds':SEEDS,'best_seed':best['seed'],'compile_rows':rows,
         'logical_qubits':6,'physical_qubits_used':len([u for u in used if u not in resonators]),'device_qubits':device_qubits,
         'n2q':best['n2q'],'depth':best['depth'],'depth2q':best['depth2q'],'ops':best['ops'],
         'initial_layout_phys':il,'ideal_check_wrong_inputs':bad,
         'mean_2q_error_on_used_ops':float(np.mean(e2)) if e2 else None,
         'esp':e,'dm_success_mean':float(np.mean(dm)),'dm_success_min':float(np.min(dm)),'dm_success_max':float(np.max(dm)),
         'dm_success_no_idle_mean':float(np.mean(dm0)),'dm_success_by_input':dm,'meta':meta or {}}

def run_target_machine(key, label, target, ero_fn=None, T12=None, xgate='x', meta=None):
    gates=load_a1(); qc=block_circuit(gates,True)
    tc,best,rows=compile_best(qc,target)
    err,dur=target_err_dur(target)
    if ero_fn is None: ero_fn=lambda q: float(target['measure'][(q,)].error or 0.0)
    if T12 is None: T12=lambda q:(target.qubit_properties[q].t1, target.qubit_properties[q].t2)
    out=evaluate(key,label,tc,best,rows,err,dur,ero_fn,T12,xgate,target.num_qubits,meta)
    try:
        from qiskit import qasm3; open(D+f'compiled_{key}.qasm3','w').write(qasm3.dumps(tc))
    except Exception as ex: out['qasm_export_error']=str(ex)[:200]
    return out

def callisto_counts():
    gates=load_a1(); qc=block_circuit(gates,True)
    t=M.uniform(13,M.all_pairs(13),'iswap',['rx','ry','rz'],0.0,0.0,0.0,1.0,1.0,0.0,0.0,'Callisto (counts only)')
    tc,best,rows=compile_best(qc,t)
    return {'machine':'callisto','label':'C12 Callisto emulator (13 qubits, all-to-all, iSWAP)','tag':'MODELED (counts only)','seeds':SEEDS,
            'best_seed':best['seed'],'compile_rows':rows,'logical_qubits':6,'device_qubits':13,'physical_qubits_used':best['phys_used'],
            'n2q':best['n2q'],'depth':best['depth'],'depth2q':best['depth2q'],'ops':best['ops'],
            'success':'not modeled: Callisto error rates are not published as text (proprietary noise model)','meta':{'source':M.SOURCES['callisto']}}

def machines():
    m={}
    def ibm(nm):
        tg=M.ibm_targets()
        return run_target_machine(nm, f'IBM Heron r2 {nm} (live Dec 2)', tg[nm], meta={'source':M.SOURCES['ibm_heron_live']})
    for nm in ['ibm_fez','ibm_kingston','ibm_marrakesh']: m[nm]=(lambda nm=nm: ibm(nm))
    m['nighthawk_r1_miami_apr17']=lambda: run_target_machine('nighthawk_r1_miami_apr17','IBM Nighthawk r1 ibm_miami (FakeMiami Apr 17 snapshot)',M.fake_miami_target(),meta={'source':M.SOURCES['nighthawk_r1_fake_miami']})
    m['nighthawk_r2_phoenix_medians']=lambda: run_target_machine('nighthawk_r2_phoenix_medians','IBM Nighthawk r2 ibm_phoenix (published medians, Sep 3)',M.nighthawk_r2_target(),meta={'source':M.SOURCES['nighthawk_r2_phoenix']})
    def iqm(a,lab):
        t,info=M.iqm_crystal_target(a); d,obs,dur=M._iqm(a); qn=info['qubits']
        ero=lambda q:(obs.get(f'metrics.ssro.measure.constant.{qn[q]}.error_0_to_1',0.05),obs.get(f'metrics.ssro.measure.constant.{qn[q]}.error_1_to_0',0.05))
        return run_target_machine(f'iqm_{a}',lab,t,ero_fn=ero,xgate='r',meta={'source':M.SOURCES['iqm_live'],**info})
    m['iqm_garnet']=lambda: iqm('garnet','IQM Garnet (Crystal 20, live Dec 2)')
    m['iqm_emerald']=lambda: iqm('emerald','IQM Emerald (Crystal 54, live Dec 2)')
    m['ionq_forte']=lambda: run_target_machine('ionq_forte','IonQ Forte (published)',M.uniform(36,M.all_pairs(36),'rxx',['rz','r'],2e-4,4e-3,5e-3,10.0,1.0,135e-6,600e-6,'IonQ Forte'),xgate='r',meta={'source':M.SOURCES['ionq_forte'],'note':'T1 lower end (10 s) used; MS modeled as RXX'})
    m['aqt_ibex_q1']=lambda: run_target_machine('aqt_ibex_q1','AQT IBEX Q1 (published)',M.uniform(12,M.all_pairs(12),'rxx',['rz','r'],3.4e-4,1.3e-2,2.2e-3,1.0,0.163,45e-6,335e-6,'AQT IBEX Q1'),xgate='r',meta={'source':M.SOURCES['aqt_ibex_q1']})
    m['rigetti_cepheus_108q']=lambda: run_target_machine('rigetti_cepheus_108q','Rigetti Cepheus-1-108Q (published medians)',M.uniform(108,M.grid(9,12),'cz',['rz','rx'],2.63e-3,1.312e-2,3.1e-2,25e-6,9e-6,40e-9,60e-9,'Rigetti Cepheus-1-108Q'),xgate='rx',meta={'source':M.SOURCES['rigetti_cepheus_108']})
    def tuna(nm):
        bt=json.load(open(M.D.replace('/data/','/sources/')+'qi_backend_types_2026-12-02.json'))['items']
        topo={b['name']:sorted({tuple(sorted(e)) for e in b['topology']}) for b in bt}
        if nm=='Tuna-9':
            return run_target_machine('qi_tuna9','Quantum Inspire Tuna-9 (published averages)',M.uniform(9,topo['Tuna-9'],'cz',['rz','rx','ry'],2e-3,9e-3,1e-2,27e-6,36e-6,20e-9,60e-9,'Tuna-9'),xgate='rx',meta={'source':M.SOURCES['qi_tuna9']})
        return run_target_machine('qi_tuna17','Quantum Inspire Tuna-17 (published BEST-qubit values)',M.uniform(17,topo['Tuna-17'],'cz',['rz','rx','ry'],2e-3,5e-3,1e-2,33e-6,26e-6,20e-9,60e-9,'Tuna-17'),xgate='rx',meta={'source':M.SOURCES['qi_tuna17'],'note':'best-qubit figures, optimistic'})
    m['qi_tuna9']=lambda: tuna('Tuna-9'); m['qi_tuna17']=lambda: tuna('Tuna-17')
    m['callisto']=callisto_counts
    return m

if __name__=='__main__':
    ms=machines(); want=sys.argv[1:] or list(ms)
    for k in want:
        t0=time.time(); r=ms[k](); r['wall_s']=round(time.time()-t0,1); r['run_at_et']=datetime.datetime.now().astimezone().isoformat()
        json.dump(r,open(D+f'm_results_{k}.json','w'),indent=1,default=float)
        print(k, {x:r.get(x) for x in ('n2q','depth','depth2q','physical_qubits_used','ideal_check_wrong_inputs','dm_success_mean','dm_success_no_idle_mean','wall_s')}, 'esp', {a:round(b,4) for a,b in r.get('esp',{}).items() if isinstance(b,float)}, flush=True)
