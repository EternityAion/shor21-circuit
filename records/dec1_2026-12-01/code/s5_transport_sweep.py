"""S5 (Dec 1): transport-leakage sweep. Same Helios model as Nov 30 (s5_helios_noise.py, imported read-only), with the
transport scale s (fraction of a full depth-1 transport charged per sequential 2Q step) swept between the Nov 30
scenarios. Purpose: find the s at which the full Shor-21 test crosses the proposed GO / NO-GO lines under the t1142u
standard. MODELED. Usage: s5_transport_sweep.py BASE MODE VARIANT S NTRAJ WORKERS"""
import sys, os, json, time
import numpy as np
OLD='/workspace/eternity-qjr/research/shor21_plan_2026-11-30/code'
sys.path.insert(0,OLD); os.chdir(OLD)
import s5_helios_noise as M
_orig=M.scenario_params
def sp(name,ops):
    if not name.startswith('s='): return _orig(name,ops)
    s=float(name[2:]); p=_orig('central',ops)          # central = heralded leakage, no coherent term
    n2=p['n2q_native']; depth=n2
    p['mem_deph_per_qubit_layer']=1.0e-4*s; p['mem_leak_per_qubit_layer']=4.0e-4*s
    p['mem_per_2q']=p['mem_deph_per_qubit_layer']*depth/n2; p['transport_scale_s']=s
    p['expected_leak_events']=n2*p['leak2']+M.n*depth*p['mem_leak_per_qubit_layer']; p['P_no_leak']=float(np.exp(-p['expected_leak_events']))
    return p
M.scenario_params=sp
if __name__=='__main__':
    from multiprocessing import Pool
    circ=(int(sys.argv[1]),sys.argv[2],sys.argv[3]); s=float(sys.argv[4]); ntraj=int(sys.argv[5]); W=int(sys.argv[6])
    scen=f's={s:.6f}'; ops=M.OPS_CACHE(circ); p=sp(scen,ops)
    t0=time.time(); Pid=M.ideal_dist(circ); P0=M.p0_no_error(ops,p); per=max(1,ntraj//W)
    with Pool(W) as pool: res=pool.map(M.worker,[(circ,scen,per,5000+i) for i in range(W)])
    acc=sum(r[0] for r in res); nt=sum(r[1] for r in res); Perr=acc/nt; Pn=P0*Pid+(1-P0)*Perr
    B=list(range(168,175))+list(range(850,857))
    tag=f"b{circ[0]}_{circ[1]}_{circ[2]}_s{s:.4f}"
    out='/workspace/eternity-qjr/research/shor21_2026-12-01/data/'
    np.save(out+f's5sweep_dist_{tag}.npy',Pn)
    r={'circuit':{'base':circ[0],'mode':circ[1],'variant':circ[2]},'transport_scale_s':s,'params':{k:(float(v) if not isinstance(v,bool) else v) for k,v in p.items()},
       'trajectories_with_errors':nt,'P_no_error_event':P0,'lobe_mass_noisy':float(Pn[B].sum()),'seconds':time.time()-t0}
    json.dump(r,open(out+f's5sweep_{tag}.json','w'),indent=1); print(tag,round(r['lobe_mass_noisy'],4),round(p['P_no_leak'],4),round(r['seconds'],1))
