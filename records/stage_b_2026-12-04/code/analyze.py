import sys, os, json, glob, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
R=os.path.join(HERE,'..','data','runs_v2')
P2S=[1e-2,3e-3,1e-3,3e-4,1e-4]; U6=float(np.ones(M)[R6].sum()/M)
def load(layout,ver,base,p2):
    runver='pre' if layout=='a2a' else ver
    fn=os.path.join(R,f'{layout}_{runver}_base{base}_p2_{p2:g}.npz')
    if not os.path.exists(fn): return None,None
    z=np.load(fn,allow_pickle=False); meta=json.loads(str(z['meta']))
    return z[ver],meta
def stats(Pb):
    L=Pb[:,LOBE].sum(1); r6=Pb[:,R6].sum(1)
    return L,r6
def ms(x): return float(x.mean()), float(x.std(ddof=1)/math.sqrt(len(x)))
rng=np.random.default_rng(42)
rows=[]
for layout in ('a2a','heron'):
  for ver in ('mcm','deferred'):
    for p2 in P2S:
        P2b,m2=load(layout,ver,2,p2); P4b,m4=load(layout,ver,4,p2)
        if P2b is None: continue
        L2,r2=stats(P2b); Lm,Ls=ms(L2); rm,rs=ms(r2)
        n2q=m2['n2q_runcirc']+(45 if (layout=='a2a' and ver=='deferred') else 0)
        row={'layout':layout,'version':ver,'p2':p2,'n2q':n2q,'n2q_base4':((m4 or {}).get('n2q_runcirc') or 0)+(45 if (m4 and layout=='a2a' and ver=='deferred') else 0),'trajectories':m2['batches']*m2['shots_per_batch'],
             'P_r6':rm,'P_r6_se':rs,'lobe':Lm,'lobe_se':Ls,'lobe_uniform':P_RAND,'P_r6_uniform':U6}
        # one-sample vs uniform
        res_a=(Lm-P_RAND)>2*Ls
        na=n_one(Lm,P_RAND)
        boot=[]
        for _ in range(2000):
            i=rng.integers(0,len(L2),len(L2)); boot.append(n_one(L2[i].mean(),P_RAND))
        row['shots_vs_uniform']=na if res_a else None
        row['shots_vs_uniform_95']=[float(np.percentile(boot,2.5)),float(np.percentile(boot,97.5))] if res_a else None
        row['resolvable_vs_uniform']=bool(res_a)
        if P4b is not None:
            L4,r4=stats(P4b); L4m,L4s=ms(L4); r4m,r4s=ms(r4)
            row.update({'lobe_base4':L4m,'lobe_base4_se':L4s,'P_r6_base4':r4m,'P_r6_base4_se':r4s})
            se=math.sqrt(Ls**2+L4s**2); res_b=(Lm-L4m)>2*se
            nb=n_two(Lm,L4m); boot=[]
            for _ in range(2000):
                i=rng.integers(0,len(L2),len(L2)); j=rng.integers(0,len(L4),len(L4)); boot.append(n_two(L2[i].mean(),L4[j].mean()))
            row['shots_per_arm_vs_base4']=nb if res_b else None
            row['shots_per_arm_vs_base4_95']=[float(np.percentile(boot,2.5)),float(np.percentile(boot,97.5))] if res_b else None
            row['resolvable_vs_base4']=bool(res_b)
        n1q=m2['ops'].get('sx',0)+m2['ops'].get('x',0)
        row['P_no_gate_error_analytic']=(1-p2*15/16)**n2q*(1-P1q*3/4)**n1q if (P1q:=m2['p1']) else None
        rows.append(row)
json.dump(rows,open(os.path.join(HERE,'..','data','stage_b_results.json'),'w'),indent=1,default=float)
def f(x,d=4): return 'n/a' if x is None else (f'{x:.{d}f}')
def fs(x): return 'not resolvable at N=2,000' if x is None else ('inf' if not math.isfinite(x) else f'{x:,.0f}')
def fi(iv): return '' if iv is None else ' ['+(f'{iv[0]:,.0f}')+'–'+('inf' if not math.isfinite(iv[1]) else f'{iv[1]:,.0f}')+']'
lines=['| layout | version | p2 | 2q gates (base 2 / base 4) | traj. | P(r=6) one run ± SE | lobe L ± SE | base-4 lobe ± SE | shots 5σ vs uniform [95%] | shots per arm 5σ vs base-4 [95%] |','|---|---|---|---|---|---|---|---|---|---|']
for r in rows:
    lines.append(f"| {r['layout']} | {r['version']} | {r['p2']:g} | {r['n2q']:,} / {r.get('n2q_base4') or 0:,} | {r['trajectories']:,} | {f(r['P_r6'])} ± {f(r['P_r6_se'],5)} | {f(r['lobe'],5)} ± {f(r['lobe_se'],5)} | {f(r.get('lobe_base4'),5)} ± {f(r.get('lobe_base4_se'),5)} | {fs(r['shots_vs_uniform'])}{fi(r['shots_vs_uniform_95'])} | {fs(r.get('shots_per_arm_vs_base4'))}{fi(r.get('shots_per_arm_vs_base4_95'))} |")
open(os.path.join(HERE,'..','data','stage_b_results_table.md'),'w').write('\n'.join(lines)+'\n'); print('\n'.join(lines))
