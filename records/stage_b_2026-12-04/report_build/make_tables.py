import json, math
R=json.load(open('../data/stage_b_results.json'))
LN={'a2a':'All-to-all','heron':'Heron routed'}; VN={'mcm':'mid-circ.','deferred':'deferred'}
def s(x): return 'not resolvable at N = 2,000' if x is None else f'{x:,.0f}'
def iv(v): return '' if v is None else f' [{v[0]:,.0f}–{v[1]:,.0f}]'
o=['| Layout | Version | 2q gates | p2 | Traj. | P(r=6) one run ± SE | vs uniform 0.0781 | Shots 5σ (a) vs uniform [95%] | Shots 5σ (b) per arm vs base-4 [95%] |','|---|---|---|---|---|---|---|---|---|']
for r in R:
    o.append(f"| {LN[r['layout']]} | {VN[r['version']]} | {r['n2q']:,} | {r['p2']:g} | {r['trajectories']:,} | {r['P_r6']:.4f} ± {r['P_r6_se']:.4f} | {r['P_r6']-r['P_r6_uniform']:+.4f} | {s(r['shots_vs_uniform'])}{iv(r['shots_vs_uniform_95'])} | {s(r.get('shots_per_arm_vs_base4'))}{iv(r.get('shots_per_arm_vs_base4_95'))} |")
o.append('\n**Table 2. Lobe mass L and the base-4 control (MODELED; 2,000 trajectories per cell)**\n')
o.append('| Layout | Version | p2 | L base 2 ± SE | L base-4 control ± SE | P(r=6) base-4 control ± SE | L − 14/1024 | L(base 2) − L(base 4) ± SE |'); o.append('|---|---|---|---|---|---|---|---|')
for r in R:
    o.append(f"| {LN[r['layout']]} | {VN[r['version']]} | {r['p2']:g} | {r['lobe']:.5f} ± {r['lobe_se']:.5f} | {r['lobe_base4']:.5f} ± {r['lobe_base4_se']:.5f} | {r['P_r6_base4']:.4f} ± {r['P_r6_base4_se']:.4f} | {r['lobe']-r['lobe_uniform']:+.5f} | {r['lobe']-r['lobe_base4']:+.5f} ± {math.hypot(r['lobe_se'],r['lobe_base4_se']):.5f} |")
open('tables.md','w').write('\n'.join(o)+'\n'); print('\n'.join(o[:4]))
