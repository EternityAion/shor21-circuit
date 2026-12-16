"""Follow-up (Dec 2, 2026, t1158u item 1): error-source breakdown of the Helios shot need. MODELED.
Model = Nov 30 S5 Helios model (s5_helios_noise.py, copied unchanged, sha256 6eff925f...89c4) + Dec 1 shot formula
(s35_lab_standard_shots.py: 5 sigma, B=50, Student t, rho=0.2, 90% power, three comparisons, 2 runs).
Sources switched off one at a time:
  mem_dephasing : transport/idle memory error, non-leakage (linear) part, 1e-4*s per qubit per 2Q step
  leakage       : all leakage (2Q gate 2.4e-4 per gate + transport 4.0e-4*s per qubit per step) -> P(no leak)=1
  gate_2q       : 2Q gate depolarizing part (7.9e-4 - 2.4e-4 = 5.5e-4 avg infidelity)
  gate_1q       : 1Q gate depolarizing (2.5e-5)
  readout       : SPAM / readout flips (4.8e-4 per measurement)
  drift         : batch-to-batch drift rho = 0.2 in the uncertainty model -> rho = 0
  (extra) transport_total : mem_dephasing AND transport leakage both off (gate leakage kept)
Share = (N_full - N_without)/N_full. One-at-a-time shares are NOT additive (interactions); a normalized column is also given.
Usage: python f_error_breakdown.py   (writes data/f_error_breakdown.json)"""
import sys, os, json, math, time
import numpy as np
from multiprocessing import Pool
CODE='/workspace/eternity-qjr/shor21/item4_2026-12-02/s5run/code'
sys.path.insert(0,CODE); os.chdir(CODE)
import s5_helios_noise as H
from scipy import stats
OUT='/workspace/eternity-qjr/shor21/item4_followup_2026-12-02/data/f_error_breakdown.json'
B_IDX=[168,169,170,171,172,173,174,850,851,852,853,854,855,856]
P0R=14/1024; ZP=1.2815515655446004; MC=1.5e-6
def params(circ,s,off):
    ops=H.OPS_CACHE(circ); p=H.scenario_params('central',ops); n2=p['n2q_native']; n=15
    p['mem_deph_per_qubit_layer']=1e-4*s; p['mem_per_2q']=p['mem_deph_per_qubit_layer']
    gate_leak=n2*2.4e-4; tr_leak=n*n2*4e-4*s
    if 'mem_dephasing' in off or 'transport_total' in off: p['mem_per_2q']=0.0
    if 'gate_2q' in off: p['p2']=0.0
    if 'gate_1q' in off: p['p1']=0.0
    if 'readout' in off: p['spam']=0.0
    leak=gate_leak+tr_leak
    if 'transport_total' in off: leak=gate_leak
    if 'leakage' in off: leak=0.0
    p['P_no_leak']=math.exp(-leak); p['heralded_leakage']=True
    return ops,p
def traj(args):
    circ,p,ntraj,seed=args
    ops=H.OPS_CACHE(circ); rng=np.random.default_rng(seed); sim=H.Sim(); acc=np.zeros(1024)
    for _ in range(ntraj): acc+=H.run(ops,p,rng,sim,force_error=True)
    return acc
_ideal={}
def lobe(circ,p,pool,ntraj=1050,W=7):
    if circ not in _ideal: _ideal[circ]=H.ideal_dist(circ)
    ops=H.OPS_CACHE(circ); P0=H.p0_no_error(ops,p)
    if P0>=1.0-1e-15: return float(_ideal[circ][B_IDX].sum())
    res=pool.map(traj,[(circ,p,ntraj//W,1000+i) for i in range(W)])
    Perr=sum(res)/(W*(ntraj//W)); Pn=P0*_ideal[circ]+(1-P0)*Perr
    return float(Pn[B_IDX].sum())
def n_req(ms,mr,crit,rho,B=50):
    D=ms-mr; V=ms*(1-ms)+mr*(1-mr); tau2=rho**2*(ms**2+mr**2)/B; den=(D/(crit+ZP))**2-tau2
    return V/den if (D>0 and den>0) else math.inf
def fired(ms,m4,pl,rho):
    crit=stats.t.isf(stats.norm.sf(5),49)
    V=ms*(1-ms); tau2=rho**2*ms**2/50; den=((ms-P0R)/(crit+ZP))**2-tau2; a=V/den if den>0 else math.inf
    arm=max(a,n_req(ms,m4,crit,rho),n_req(ms,MC,crit,rho),50)
    return 2*(arm/pl*2+arm), arm
if __name__=='__main__':
    t0=time.time(); out={'doc':__doc__,'rows':[]}
    sims={}  # cache lobes: key (variant_label, circ_mode_variant, base, s or None)
    with Pool(7) as pool:
        for name,cv in (('A2 (1,910)',('rp','ws')),('Gidney same compile (1,928)',('rp','g'))):
            for s in (1/6,1/7):
                full=None; row={'circuit':name,'s':s,'variants':{}}
                for off in ('none','mem_dephasing','leakage','gate_2q','gate_1q','readout','drift','transport_total'):
                    offs=() if off in('none','drift','leakage') else (off,)
                    L={}
                    for base in (2,4):
                        circ=(base,cv[0],cv[1]); ops,p=params(circ,s,offs)
                        # lobes for 'leakage' and 'drift' are identical to 'none' (leakage is heralded, drift is analysis-only)
                        key=(offs if offs!=('mem_dephasing',) and offs!=('transport_total',) else ('nomem',), base, cv, None if offs in(('mem_dephasing',),('transport_total',)) else s)
                        if key not in sims: sims[key]=lobe(circ,p,pool)
                        L[base]=sims[key]
                    _,p2=params((2,)+cv,s,(off,) if off in('leakage','transport_total') else offs)
                    N,arm=fired(L[2],L[4],p2['P_no_leak'],0.0 if off=='drift' else 0.2)
                    row['variants'][off]={'lobe_b2':L[2],'lobe_b4':L[4],'P_no_leak':p2['P_no_leak'],'kept_per_arm':arm,'fired_two_runs':N}
                    print(name,round(s,4),off,round(L[2],4),round(L[4],4),round(p2['P_no_leak'],4),round(N),round(time.time()-t0),flush=True)
                Nf=row['variants']['none']['fired_two_runs']
                for k,v in row['variants'].items():
                    v['share_of_need']=(Nf-v['fired_two_runs'])/Nf if k!='none' else None
                out['rows'].append(row)
                json.dump(out,open(OUT,'w'),indent=1)
    out['seconds']=time.time()-t0; json.dump(out,open(OUT,'w'),indent=1); print('ALLDONE',round(time.time()-t0))
