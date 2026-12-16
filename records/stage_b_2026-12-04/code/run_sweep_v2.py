"""Stage B sweep (MODELED). Pre-registration ../STAGE_B_PREREG_2026-12-04.md (sha c02b9cb9...) + amendment 1 (seed scheme)."""
import sys, os, json, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import *
P2S=[1e-2,3e-3,1e-3,3e-4,1e-4]; NB=20; SH=100
RUNS=[]
for base in (2,4):
    for p2 in P2S: RUNS.append(('a2a','pre',base,p2))
for base in (2,4):
    for p2 in P2S: RUNS.append(('heron','mcm',base,p2))
for base in (2,4):
    for p2 in P2S: RUNS.append(('heron','deferred',base,p2))
OUT=os.path.join(HERE,'..','data','runs_v2'); os.makedirs(OUT,exist_ok=True)
cache={}
for pi,(layout,ver,base,p2) in enumerate(RUNS):
    key=f'{layout}_{ver}_base{base}_p2_{p2:g}'; fn=os.path.join(OUT,key+'.npz')
    if os.path.exists(fn): continue
    ck=(layout,'mcm' if ver=='pre' else ver,base)
    if ck not in cache: cache[ck]=build(base,ck[1],layout)
    b=cache[ck]; c=b['circ'].copy(); n=c.num_qubits; c.save_statevector(label='psi',pershot=True)
    nm=noise_model(p2,b['g2'])
    res={}
    t0=time.time()
    for bi in range(NB):
        seed=10000*pi+100*bi
        sim=AerSimulator(method='statevector',noise_model=nm,max_parallel_threads=3,max_parallel_shots=3,seed_simulator=seed)
        r=sim.run(c,shots=SH).result(); psis=r.data()['psi']
        if b['mode']=='deferred_diag':
            P=sum(probs_exp(np.asarray(s),n,b['expq']) for s in psis)/SH
            res.setdefault('deferred',[]).append(readout(P)[BR])
        else:
            rho=sum(rho_exp(np.asarray(s),n,b['expq']) for s in psis)/SH
            res.setdefault('mcm',[]).append(mcm_channel(rho,b['iqft'] if layout=='heron' else build(base,'mcm','a2a')['iqft'] if False else b['iqft'],P1,E01,E10)[BR])
            if layout=='a2a':
                dl=iqft_lines(f'base{base}_deferred')
                res.setdefault('deferred',[]).append(deferred_channel(rho,dl,P1,p2,E01,E10)[BR])
        print(key,'batch',bi,'elapsed',round(time.time()-t0),flush=True)
    meta={'layout':layout,'base':base,'p2':p2,'p1':P1,'e01':E01,'e10':E10,'n2q_runcirc':b['n2q'],'ops':b['ops'],'n_qubits':n,'batches':NB,'shots_per_batch':SH,'seeds':[10000*pi+100*bi for bi in range(NB)],'seed_scheme':'amendment1: 10000*point+100*batch','mode':b['mode'],'sec':time.time()-t0}
    np.savez(fn,**{k:np.array(v) for k,v in res.items()},meta=json.dumps(meta,default=str))
    print('DONE',key,round(time.time()-t0),flush=True)
print('ALL DONE')
