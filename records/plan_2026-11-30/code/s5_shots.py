"""S5: shots tables. (1) Reproduce Sterling's global-depolarizing first pass. (2) Shots from our Helios-model lobe masses.
Test: one-sided z=5 (5 sigma), power 90% (z_beta=1.2816). MODELED."""
import json, glob, math, numpy as np
from s5_helios_noise import OPS_CACHE, scenario_params
ZA,ZB=5.0,1.2815515655446004
P_IDEAL=0.31883847986299596; P_RAND=14/1024
def n_one(p1,p0):
    if p1<=p0: return math.inf
    return ((ZA*math.sqrt(p0*(1-p0))+ZB*math.sqrt(p1*(1-p1)))/(p1-p0))**2
def n_two(p1,p2):
    if p1<=p2: return math.inf
    pb=(p1+p2)/2
    return ((ZA*math.sqrt(2*pb*(1-pb))+ZB*math.sqrt(p1*(1-p1)+p2*(1-p2)))/(p1-p2))**2
out={'test':'one-sided 5 sigma, 90% power; one-sample vs random baseline 14/1024; two-sample (equal shots per arm) vs a measured control'}
# (1) global depolarizing reproduction
gd={}
for G in (2405,1800,1928,1910,2036):
    for e in (7.9e-4,1.0e-3,1.5e-3):
        F=(1-e)**G; p1=F*P_IDEAL+(1-F)*P_RAND
        gd[f'{G}_{e}']={'gates':G,'e':e,'F':F,'lobe':p1,'shots_vs_random':n_one(p1,P_RAND),
                        'shots_per_arm_vs_matched_base4_control':n_two(p1,F*1.6741936e-05+(1-F)*P_RAND)}
out['global_depolarizing']=gd
# (2) Helios model
res={}
for f in sorted(g for g in glob.glob('../data/s5_b*.json') if 'seedrep' not in g):
    d=json.load(open(f)); c=d['circuit']; key=(c['base'],c['mode'],c['variant'],d['scenario'])
    res[key]=d
def hqc_per_shot(circ):
    ops=OPS_CACHE(circ)
    n2=sum(1 for o in ops if o[-1]=='2q'); n1=sum(1 for o in ops if o[-1] in('1q','ff','init'))
    nm=15+10+5   # 15 preparations, 10 exp measurements, 5 end-of-circuit val measurements for leakage heralding
    return n2,n1,nm,(n1+10*n2+5*nm)/5000
table=[]
for circ,label in (((2,'cx6','g'),'Gidney 41T block, 6-CNOT Toffolis (2,405 native 2Q)'),((2,'rp','ws'),'Stage A candidate: 41T/19CX block, relative-phase pairs + 5-gate Toffolis')):
    for scen in ('no_memory','optimistic','central','central_coherent','pessimistic','central_unheralded'):
        k=circ+(scen,)
        if k not in res: continue
        d=res[k]; m2=d['lobe_mass_noisy']
        k4=(4,circ[1],circ[2],scen if (4,circ[1],circ[2],scen) in res else 'central')
        m4=res[k4]['lobe_mass_noisy'] if k4 in res else None
        kc=(2,'cx6','nomult','central'); mc=res[kc]['lobe_mass_noisy'] if kc in res else 0.0
        a=n_one(m2,P_RAND); b=n_two(m2,m4) if m4 is not None else math.nan; cc=n_two(m2,mc)
        per_arm=max(a,b if not math.isnan(b) else 0,cc)
        pl=d['params']['P_no_leak'] if d['params']['heralded_leakage'] else 1.0
        n2,n1,nm,h=hqc_per_shot(circ)
        total=per_arm/pl*2+per_arm   # signal + base-4 control (same depth) post-selected; control (i) is shallow
        table.append({'circuit':label,'scenario':scen,'native_2q':n2,'lobe_base2':m2,'lobe_base4_control':m4,'lobe_control_i':mc,
                      'P_no_error_event':d['P_no_error_event'],'P_no_leak_heralded':pl,
                      'shots_vs_random_kept':a,'shots_per_arm_vs_base4_kept':b,'shots_per_arm_vs_control_i_kept':cc,
                      'shots_per_arm_kept':per_arm,'total_shots_fired_all_three_arms':total,'HQC_per_shot':h,
                      'HQC_total_est':5*3+h*total if math.isfinite(total) else math.inf,
                      'm4_scenario_used':k4[3]})
out['helios_model']=table
json.dump(out,open('../data/s5_shots.json','w'),indent=1,default=lambda x: None if (isinstance(x,float) and not math.isfinite(x)) else x)
for r in table:
    print(f"{r['circuit'][:22]:22s} {r['scenario']:18s} 2q={r['native_2q']} m2={r['lobe_base2']:.4f} m4={(r['lobe_base4_control'] or 0):.4f} mc={r['lobe_control_i']:.4f} Pleak={r['P_no_leak_heralded']:.3f} n_rand={r['shots_vs_random_kept']:.0f} n_arm={r['shots_per_arm_kept']:.0f} total={r['total_shots_fired_all_three_arms']:.0f} HQC/shot={r['HQC_per_shot']:.2f}")
for k,v in gd.items(): print(k, round(v['F'],4), round(v['lobe'],4), round(v['shots_vs_random']), round(v['shots_per_arm_vs_matched_base4_control']))
