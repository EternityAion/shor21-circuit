"""S3/S5 (Dec 1): shots needed under the t1142u lab standard (MODELED).
Standard: a label needs >= 3 sigma ('proven'/'certified') or >= 5 sigma ('first'/'record') above the threshold, with an
uncertainty model that includes drift and other non-shot-noise effects, AND a repeat on a separate run.
Model per run: arms interleaved in B batches. Lobe mass of each arm drifts batch to batch with relative SD rho
(non-shot-noise; covers calibration drift, leakage-rate drift, crosstalk changes). Estimator D = m_signal - m_ref.
  Var(D) = [m_s(1-m_s) + m_r(1-m_r)]/n  +  rho^2 (m_s^2 + m_r^2)/B      (two-sample; one-sample vs 14/1024 drops m_r terms)
Design target: E[D]/sd(D) >= k + z_power, k in {3,5}, z_power = 1.2816 (90% power), evaluated on EACH of two runs.
Two uncertainty treatments: (Z) drift variance known from a model/calibration; (T) drift variance estimated from the
B batch means of the run itself, so the critical value is Student t with B-1 df at the same one-sided tail probability.
Inputs: Nov 30 Helios-model lobe masses (data/s5_shots.json, read-only)."""
import json, math
from scipy import stats
OLD='/workspace/eternity-qjr/research/shor21_plan_2026-11-30/data/s5_shots.json'
d=json.load(open(OLD)); P0=14/1024; ZP=1.2815515655446004
def n_req(ms,mr,k,rho,B,crit):
    Delta=ms-mr
    if Delta<=0: return math.inf
    V=ms*(1-ms)+(mr*(1-mr) if mr is not None else 0)
    tau2=rho**2*(ms**2+(mr**2 if mr is not None else 0))/B
    den=(Delta/(crit+ZP))**2-tau2
    return V/den if den>0 else math.inf
rows=[]
for r in d['helios_model']:
    ms=r['lobe_base2']; m4=r['lobe_base4_control']; mc=r['lobe_control_i']; pl=r['P_no_leak_heralded']
    for k in (3,5):
        tail=stats.norm.sf(k)
        for B in (20,50):
            for mode in ('Z','T'):
                crit=k if mode=='Z' else stats.t.isf(tail,B-1)
                for rho in (0.0,0.1,0.2,0.3):
                    a=math.inf
                    # one-sample vs fixed baseline: reference has no variance
                    if ms>P0:
                        V=ms*(1-ms); tau2=rho**2*ms**2/B; den=((ms-P0)/(crit+ZP))**2-tau2; a=V/den if den>0 else math.inf
                    b=n_req(ms,m4,k,rho,B,crit) if m4 is not None else 0
                    c=n_req(ms,mc,k,rho,B,crit)
                    arm=max(a,b,c); arm=max(arm,B)   # at least one kept shot per batch
                    fired_run=arm/pl*2+arm if math.isfinite(arm) else math.inf
                    rows.append({'circuit':r['circuit'][:30],'scenario':r['scenario'],'sigma':k,'B':B,'uncertainty':mode,'crit':round(crit,3),'rho':rho,
                                 'kept_per_arm_per_run':arm,'fired_per_run':fired_run,'fired_two_runs':2*fired_run,
                                 'HQC_two_runs':(2*(15+r['HQC_per_shot']*fired_run)) if math.isfinite(fired_run) else math.inf})
out={'doc':__doc__,'source':OLD,'rows':rows}
json.dump(out,open('../data/s35_lab_standard_shots.json','w'),indent=1,default=str)
# compact print: central + no_memory + optimistic, B=20
for r in rows:
    if r['B']==20 and r['scenario'] in('central','optimistic','no_memory','central_coherent') and r['rho'] in (0.0,0.2,0.3):
        f=r['fired_two_runs']; print(f"{r['circuit'][:12]:12s} {r['scenario']:16s} {r['sigma']}s {r['uncertainty']} crit={r['crit']:5.2f} rho={r['rho']} kept/arm/run={r['kept_per_arm_per_run']:9.0f} fired(2 runs)={f:9.0f} HQC={r['HQC_two_runs']:9.0f}")
