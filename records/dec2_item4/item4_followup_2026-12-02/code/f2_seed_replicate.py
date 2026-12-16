"""Seed replicate of the full-model point (A2 and Gidney-same-compile, s=1/6 and 1/7) with new seeds (5000+i),
to size Monte-Carlo noise in the breakdown shares. MODELED."""
import sys, json
sys.argv=[sys.argv[0]]
sys.path.insert(0,"/workspace/eternity-qjr/shor21/item4_followup_2026-12-02/code")
import f_error_breakdown as F
from multiprocessing import Pool
def lobe_seed(circ,p,pool,seed0,ntraj=1050,W=7):
    import numpy as np
    if circ not in F._ideal: F._ideal[circ]=F.H.ideal_dist(circ)
    ops=F.H.OPS_CACHE(circ); P0=F.H.p0_no_error(ops,p)
    res=pool.map(F.traj,[(circ,p,ntraj//W,seed0+i) for i in range(W)])
    Perr=sum(res)/(W*(ntraj//W)); Pn=P0*F._ideal[circ]+(1-P0)*Perr
    return float(Pn[F.B_IDX].sum())
out=[]
with Pool(7) as pool:
    for name,cv in (('A2 (1,910)',('rp','ws')),('Gidney same compile (1,928)',('rp','g'))):
        for s in (1/6,1/7):
            L={}
            for base in (2,4):
                ops,p=F.params((base,)+cv,s,()); L[base]=lobe_seed((base,)+cv,p,pool,5000)
            _,p2=F.params((2,)+cv,s,())
            N,arm=F.fired(L[2],L[4],p2['P_no_leak'],0.2)
            out.append({'circuit':name,'s':s,'lobe_b2':L[2],'lobe_b4':L[4],'fired_two_runs':N}); print(out[-1],flush=True)
json.dump(out,open('/workspace/eternity-qjr/shor21/item4_followup_2026-12-02/data/f2_seed_replicate.json','w'),indent=1)
