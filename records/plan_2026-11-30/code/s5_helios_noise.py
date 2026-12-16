"""S5 Stage B: Helios-class noise model for the full 15-qubit Shor-21 circuit (state-vector trajectories, numpy).
Noise parameters from Quantinuum's published Helios benchmarks (arXiv:2511.05465 Table 2; Nature s41586-026-10676-4;
docs.quantinuum.com Performance Validation, Helios-1). Outputs: noisy outcome distribution, lobe mass, shots needed.
All outputs are MODELED (our simulation of a model); parameters are A/B-level published values; transport-scaling s is OUR ASSUMPTION."""
import numpy as np, json, sys, time, os
from s4_common import gidney_blocks, block_x4
from s4_native_compile import expand
n=15
names,gates,arith=gidney_blocks()
IDX={nm:i for i,nm in enumerate(names)}
VAL=[IDX[f'val{i}'] for i in range(5)]; EXP=[IDX[f'exp{i}'] for i in range(10)]
Hm=np.array([[1,1],[1,-1]],complex)/np.sqrt(2); Xm=np.array([[0,1],[1,0]],complex)
BR=np.array([int(format(i,'010b')[::-1],2) for i in range(1024)])
PAULI=[np.eye(2,dtype=complex),Xm,np.array([[0,-1j],[1j,0]]),np.diag([1,-1]).astype(complex)]
def build_ops(base=2,mode='cx6',block=None,no_mult=False):
    """Native op list for the full circuit. base 2: Gidney order (x2 first via xor 3, then x4/x16...).
    base 4: constants 4,16,4,16,... ; first multiplication (input known 1): xor 1^4=5 controlled. no_mult: control (i)."""
    blk=block if block is not None else block_x4()
    ops=[('u1',Xm,VAL[0],'init')]
    for q in EXP: ops.append(('u1',Hm,q,'1q'))
    if not no_mult:
        first_xor = 1^2 if base==2 else 1^4
        for j in range(5):
            if (first_xor>>j)&1: ops.append(('cu',Xm,EXP[0],VAL[j],'2q'))
        consts=[pow(base,2**k,21) for k in range(10)]
        for k in range(1,10):
            m={i:VAL[i] for i in range(5)}; m[5]=EXP[k]
            b=[(g,tuple(m[q] for q in qs)) for g,qs in blk]
            if consts[k]==16: b=list(reversed(b))         # x16 = gate-reverse of x4 (self-inverse gates)
            elif consts[k]!=4: raise ValueError(consts[k])
            prim,_=expand(b,mode)
            for o in prim: ops.append(o+(('2q',) if o[0]=='cu' else ('1q',)))
    # semiclassical inverse QFT (Gidney's QASM ordering), deferred-measurement form: classically controlled phases (1Q gates)
    order=list(range(9,-1,-1))
    for pos,k in enumerate(order):
        for prev in order[:pos]:
            ops.append(('cphase',np.pi/2**(prev-k),EXP[prev],EXP[k],'ff'))
        ops.append(('u1',Hm,EXP[k],'1q'))
        ops.append(('meas',None,EXP[k],'meas'))
    return ops
class Sim:
    def __init__(s):
        s.ar=np.arange(2**n)
        s.sel={}
    def bits(s,q): return (s.ar>>q)&1
    def pairidx(s,c,t):
        key=(c,t)
        if key not in s.sel:
            m=(s.ar>>t)&1
            base=s.ar[m==0] if c is None else s.ar[(m==0)&(((s.ar>>c)&1)==1)]
            s.sel[key]=(base,base|(1<<t))
        return s.sel[key]
    def u(s,psi,U,q,c=None):
        i0,i1=s.pairidx(c,q); a=psi[i0]; b=psi[i1]
        psi[i0]=U[0,0]*a+U[0,1]*b; psi[i1]=U[1,0]*a+U[1,1]*b
    def zz(s,psi,theta,a,b):
        par=((s.ar>>a)^(s.ar>>b))&1
        psi*=np.where(par==1,np.exp(1j*theta/2),np.exp(-1j*theta/2))
    def cphase(s,psi,th,c,t):
        m=(((s.ar>>c)&1)&((s.ar>>t)&1))==1; psi[m]*=np.exp(1j*th)
def run(ops,p,rng,sim,force_error=True):
    """One trajectory. p: dict of probabilities. Returns probability vector over the 10 exp bits."""
    n2=sum(1 for o in ops if o[-1]=='2q')
    # pre-sample error events (conditioned on >=1 event if force_error)
    nops=len(ops)
    prob=np.zeros(nops); 
    for i,o in enumerate(ops):
        t=o[-1]
        if t=='2q': prob[i]=p['p2']+p['mem_per_2q']*n
        elif t in('1q','init'): prob[i]=p['p1']
        elif t=='meas': prob[i]=p['spam']
    while True:
        fire=rng.random(nops)<prob
        if fire.any() or not force_error: break
    psi=np.zeros(2**n,complex); psi[0]=1
    for i,o in enumerate(ops):
        k=o[0]
        if k=='u1': sim.u(psi,o[1],o[2])
        elif k=='cu':
            sim.u(psi,o[1],o[3],o[2])
            if p.get('delta',0): sim.zz(psi,p['delta']*(1.0 if np.allclose(o[1],Xm) else 0.5),o[2],o[3])
        elif k=='cphase': sim.cphase(psi,o[1],o[2],o[3])
        elif k=='meas': pass
        if fire[i]:
            t=o[-1]
            if t=='2q':
                # split between gate depolarizing and memory dephasing by relative rate
                if rng.random()<p['p2']/(p['p2']+p['mem_per_2q']*n):
                    r=rng.integers(1,16); pa,pb=r//4,r%4
                    if pa: sim.u(psi,PAULI[pa],o[2])
                    if pb: sim.u(psi,PAULI[pb],o[3])
                else:
                    q=rng.integers(0,n); sim.u(psi,PAULI[3],q)
            elif t in('1q','init'):
                sim.u(psi,PAULI[rng.integers(1,4)],o[2])
            elif t=='meas':
                sim.u(psi,Xm,o[2])     # recorded bit flipped (also feeds forward)
    pr=np.abs(psi)**2
    key=np.zeros(2**n,int)
    for j,q in enumerate(EXP): key|=((sim.ar>>q)&1)<<j
    out=np.zeros(1024); np.add.at(out,key,pr)
    return out[BR]   # convert register index to y (bit-reversed, verified against ideal Shor distribution)
def p0_no_error(ops,p):
    lp=0.0
    for o in ops:
        t=o[-1]
        if t=='2q': lp+=np.log1p(-(p['p2']+p['mem_per_2q']*n))
        elif t in('1q','init'): lp+=np.log1p(-p['p1'])
        elif t=='meas': lp+=np.log1p(-p['spam'])
    return float(np.exp(lp))
def scenario_params(name,ops):
    n2=sum(1 for o in ops if o[-1]=='2q')
    depth_layers=n2          # serial circuit: one sequential 2Q step per native 2Q gate (conservative; see report)
    base=dict(p2=5.5e-4*5/4, leak2=2.4e-4, p1=2.5e-5*3/2, spam=4.8e-4, delta=0.0)
    s={'central':1/6,'optimistic':1/20,'pessimistic':1.0,'central_unheralded':1/6,'central_coherent':1/6,'no_memory':0.0}[name]
    base['mem_deph_per_qubit_layer']=1.0e-4*s      # non-leakage part of the 5e-4 linear transport memory error
    base['mem_leak_per_qubit_layer']=4.0e-4*s      # leakage part (arXiv:2511.05465 III.2.4)
    base['mem_per_2q']=base['mem_deph_per_qubit_layer']*depth_layers/n2 if n2 else 0.0
    base['transport_scale_s']=s
    base['heralded_leakage']= name!='central_unheralded' and name!='pessimistic'
    if name=='central_coherent': base['delta']=2*np.arcsin(np.sqrt(1e-4*5/4))
    # expected leakage events per shot
    base['expected_leak_events']=n2*base['leak2']+n*depth_layers*base['mem_leak_per_qubit_layer']
    base['P_no_leak']=float(np.exp(-base['expected_leak_events']))
    base['n2q_native']=n2
    return base
def worker(args):
    circ,scen,ntraj,seed=args
    ops=OPS_CACHE(circ); p=scenario_params(scen,ops); rng=np.random.default_rng(seed); sim=Sim()
    acc=np.zeros(1024)
    for _ in range(ntraj): acc+=run(ops,p,rng,sim,force_error=True)
    return acc,ntraj
_cache={}
def OPS_CACHE(circ):
    if circ not in _cache:
        base,mode,variant=circ
        blk=block_x4()
        if variant=='ws':
            d=json.load(open('../data/s4_window_search.json')); blk=[(g,tuple(q)) for g,q in d['best_circuit']]
        _cache[circ]=build_ops(base=base,mode=mode,block=blk,no_mult=(variant=='nomult'))
    return _cache[circ]
def ideal_dist(circ):
    ops=OPS_CACHE(circ); sim=Sim(); p=dict(p2=0,p1=0,spam=0,mem_per_2q=0,delta=0)
    return run(ops,p,np.random.default_rng(0),sim,force_error=False)
if __name__=='__main__':
    from multiprocessing import Pool
    circ=(int(sys.argv[1]),sys.argv[2],sys.argv[3]); scen=sys.argv[4]; ntraj=int(sys.argv[5])
    ops=OPS_CACHE(circ); p=scenario_params(scen,ops)
    t0=time.time(); Pid=ideal_dist(circ)
    P0=p0_no_error(ops,p)
    W=7; per=max(1,ntraj//W)
    with Pool(W) as pool:
        import os
        so=int(os.environ.get('SEED_OFFSET','1000'))
        res=pool.map(worker,[(circ,scen,per,so+i) for i in range(W)])
    acc=sum(r[0] for r in res); nt=sum(r[1] for r in res)
    Perr=acc/nt
    Pnoisy=P0*Pid+(1-P0)*Perr
    if not p['heralded_leakage']:
        Pnoisy=p['P_no_leak']*Pnoisy+(1-p['P_no_leak'])*np.ones(1024)/1024
    tag=f"b{circ[0]}_{circ[1]}_{circ[2]}_{scen}"+os.environ.get("TAG_SUFFIX","")
    np.save(f'../data/s5_dist_{tag}.npy',Pnoisy)
    B=[168,169,170,171,172,173,174,850,851,852,853,854,855,856]
    # per-trajectory lobe-mass spread for an error bar
    out={'circuit':{'base':circ[0],'mode':circ[1],'variant':circ[2]},'scenario':scen,'params':{k:(float(v) if not isinstance(v,bool) else v) for k,v in p.items()},
         'trajectories_with_errors':nt,'P_no_error_event':P0,'lobe_mass_ideal':float(Pid[B].sum()),'lobe_mass_noisy':float(Pnoisy[B].sum()),
         'lobe_mass_error_branch':float(Perr[B].sum()),'seconds':time.time()-t0}
    json.dump(out,open(f'../data/s5_{tag}.json','w'),indent=1)
    print(json.dumps(out,indent=1))
