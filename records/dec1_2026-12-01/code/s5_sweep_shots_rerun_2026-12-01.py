"""S5 (Dec 1): shots vs transport scale s under the t1142u standard (two runs, each >= 5 sigma on all three
comparisons, B = 50 interleaved batches, Student t, rho = 0.2 drift; also 3 sigma). MODELED.
Inputs: data/s5sweep_*.json (Dec 1) plus Nov 30 heralded scenarios (no_memory s=0, optimistic s=1/20,
central s=1/6) where no Dec 1 file exists. Pessimistic (unheralded) and coherent-ZZ runs are not mixed in.
Control (i) lobe mass taken from Nov 30 (central, ~1.5e-6; negligible).
Dated re-run 12:38 PM ET Dec 1, 2026: writes data/s5_sweep_shots_rerun_2026-12-01.json only; does not overwrite data/s5_sweep_shots.json."""
import json, glob, math, os
from scipy import stats
D='/workspace/eternity-qjr/research/shor21_2026-12-01/data/'; OLD='/workspace/eternity-qjr/research/shor21_plan_2026-11-30/data/'
P0=14/1024; ZP=1.2815515655446004
sys_HQC=json.load(open(OLD+'s5_shots.json'))['helios_model']
hqc={('rp','ws'):None,('cx6','g'):None}
for r in sys_HQC:
    if r['circuit'].startswith('Gidney'): hqc[('cx6','g')]=r['HQC_per_shot']
    else: hqc[('rp','ws')]=r['HQC_per_shot']
mc=json.load(open(OLD+'s5_b2_cx6_nomult_central.json'))['lobe_mass_noisy']
runs={}
src={}
for f in glob.glob(D+'s5sweep_b*.json'):
    d=json.load(open(f)); c=d['circuit']; k=(c['base'],c['mode'],c['variant'],round(d['transport_scale_s'],4))
    runs[k]=d; src[k]='Dec1'
for mode,var in (('rp','ws'),('cx6','g')):
    for scen in ('no_memory','optimistic','central'):
        for b in (2,4):
            path=OLD+f's5_b{b}_{mode}_{var}_{scen}.json'
            if not os.path.exists(path):
                continue
            o=json.load(open(path))
            s=round(o['params']['transport_scale_s'],4)
            k=(b,mode,var,s)
            if k not in runs:
                runs[k]={'lobe_mass_noisy':o['lobe_mass_noisy'],'params':o['params'],'from':'Nov30'}
                src[k]='Nov30'
def need(ms,mr,k,B,rho,one_sample=False):
    crit=stats.t.isf(stats.norm.sf(k),B-1); d=ms-mr
    if d<=0: return math.inf
    V=ms*(1-ms)+(0 if one_sample else mr*(1-mr)); tau2=rho**2*(ms**2+(0 if one_sample else mr**2))/B
    den=(d/(crit+ZP))**2-tau2
    return V/den if den>0 else math.inf
def loglin_s(pts, L):
    pts=sorted(pts)
    if not pts: return None
    if pts[0][1]>=L: return {'status':'at_or_below_lowest_s','s':pts[0][0],'fired_at_that_s':pts[0][1],'line':L}
    if pts[-1][1]<L: return {'status':'above_highest_s','s':pts[-1][0],'fired_at_that_s':pts[-1][1],'line':L}
    for (s0,f0),(s1,f1) in zip(pts,pts[1:]):
        if min(f0,f1)<=L<=max(f0,f1) and f0>0 and f1>0 and f0!=f1:
            t=(math.log(L)-math.log(f0))/(math.log(f1)-math.log(f0))
            return {'status':'log_linear','s':s0+t*(s1-s0),'s_lo':s0,'s_hi':s1,'fired_lo':f0,'fired_hi':f1,'line':L}
    return None
rows=[]
curve={c:[] for c in ('A2 (1,910 native 2Q)','Gidney (2,405)')}
for (b,mode,var,s),d in sorted(runs.items()):
    if b!=2: continue
    k4=(4,mode,var,s)
    if k4 not in runs: continue
    ms=d['lobe_mass_noisy']; m4=runs[k4]['lobe_mass_noisy']; pl=d['params']['P_no_leak']
    origin='Dec1'
    if src.get((2,mode,var,s))=='Nov30' and src.get(k4)=='Nov30': origin='Nov30'
    elif src.get((2,mode,var,s))!=src.get(k4): origin='mixed'
    for k in (3,5):
        arm=max(need(ms,P0,k,50,0.2,True),need(ms,m4,k,50,0.2),need(ms,mc,k,50,0.2),50)
        fired=2*(arm/pl*2+arm) if math.isfinite(arm) else math.inf
        name='A2 (1,910 native 2Q)' if mode=='rp' else 'Gidney (2,405)'
        rec={'circuit':name,'s':s,'sigma':k,'lobe_b2':ms,'lobe_b4':m4,'P_no_leak':pl,
             'kept_per_arm_per_run':arm,'fired_two_runs':fired,
             'HQC_two_runs':2*(15+hqc[(mode,var)]*fired/2) if math.isfinite(fired) else math.inf,
             'source':origin}
        rows.append(rec)
        if k==5 and math.isfinite(fired): curve[name].append((s,fired))
cross={'GO_35000_fired':{},'NOGO_100000_fired':{}}
for name,pts in curve.items():
    cross['GO_35000_fired'][name]=loglin_s(pts,35000)
    cross['NOGO_100000_fired'][name]=loglin_s(pts,100000)
OUT=D+'s5_sweep_shots_rerun_2026-12-01.json'
json.dump({'doc':__doc__,'script':os.path.basename(__file__),'rows':rows,'crossings_5sigma':cross},open(OUT,'w'),indent=1,default=str)
print('wrote',OUT)
for r in rows:
    print(f"{r['circuit'][:6]} {r['source']:6} s={r['s']:.4f} {r['sigma']}σ b2={r['lobe_b2']:.4f} b4={r['lobe_b4']:.4f} Pnl={r['P_no_leak']:.4f} kept/arm/run={r['kept_per_arm_per_run']:.0f} fired2={r['fired_two_runs']:.0f} HQC={r['HQC_two_runs']:.0f}")
print('crossings_5sigma', json.dumps(cross, indent=1, default=str))
