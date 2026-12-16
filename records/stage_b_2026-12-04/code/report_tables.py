"""Format data/stage_b_results.json into report tables (MODELED). Read-only on results."""
import json, math, os
HERE=os.path.dirname(os.path.abspath(__file__))
R=json.load(open(os.path.join(HERE,'..','data','stage_b_results.json')))
def s(x): return 'not resolvable at N = 2,000' if x is None else ('∞' if not math.isfinite(x) else f'{x:,.0f}')
def iv(v): return '' if v is None else f' [{v[0]:,.0f}–' + ('∞' if not math.isfinite(v[1]) else f'{v[1]:,.0f}') + ']'
LN={'a2a':'All-to-all','heron':'Heron (ibm_fez) routed'}; VN={'mcm':'mid-circuit','deferred':'deferred'}
out=[]
out.append('### Table 1. Chance one run recovers period 6, P(r=6) (MODELED)\n')
out.append('| Layout | Version | 2q gates | p2 | Trajectories | P(r=6) base 2 ± SE | P(r=6) base-4 control ± SE | Excess over uniform (0.0781) | Excess over base-4 |')
out.append('|---|---|---|---|---|---|---|---|---|')
for r in R:
    out.append(f"| {LN[r['layout']]} | {VN[r['version']]} | {r['n2q']:,} | {r['p2']:g} | {r['trajectories']:,} | {r['P_r6']:.4f} ± {r['P_r6_se']:.4f} | {r['P_r6_base4']:.4f} ± {r['P_r6_base4_se']:.4f} | {r['P_r6']-r['P_r6_uniform']:+.4f} | {r['P_r6']-r['P_r6_base4']:+.4f} ± {math.hypot(r['P_r6_se'],r['P_r6_base4_se']):.4f} |")
out.append('\n### Table 2. Lobe mass L and shots for a 5σ period-6 signal (one-sided, 90% power) (MODELED)\n')
out.append('| Layout | Version | p2 | L base 2 ± SE | L base-4 ± SE | (a) shots vs uniform 14/1024 [95%] | (b) shots per arm vs base-4 [95%] | (b) total fired |')
out.append('|---|---|---|---|---|---|---|---|')
for r in R:
    b=r.get('shots_per_arm_vs_base4'); tot='—' if b is None else f'{2*math.ceil(b):,}'
    out.append(f"| {LN[r['layout']]} | {VN[r['version']]} | {r['p2']:g} | {r['lobe']:.5f} ± {r['lobe_se']:.5f} | {r['lobe_base4']:.5f} ± {r['lobe_base4_se']:.5f} | {s(r['shots_vs_uniform'])}{iv(r['shots_vs_uniform_95'])} | {s(b)}{iv(r.get('shots_per_arm_vs_base4_95'))} | {tot} |")
open(os.path.join(HERE,'..','data','stage_b_report_tables.md'),'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
