import json
d=json.load(open('data/f_error_breakdown.json'))
ORDER=['mem_dephasing','leakage','gate_2q','gate_1q','readout','drift']
NAMES={'mem_dephasing':'Transport/memory, linear dephasing','leakage':'Leakage (gate + transport)','gate_2q':'Two-qubit gate (depolarizing part)',
       'gate_1q':'Single-qubit gate','readout':'Readout (SPAM)','drift':'Drift (ρ = 0.2 → 0)','transport_total':'Transport total (dephasing + transport leakage)'}
lines=[]
lines.append('| Source switched off | '+' | '.join(f"{'A2' if r['circuit'].startswith('A2') else 'Gidney same compile'}, s = 1/{round(1/r['s'])}" for r in d['rows'])+' |')
lines.append('|---|'+'---|'*len(d['rows']))
lines.append('| None (full model): fired, two runs | '+' | '.join(f"{r['variants']['none']['fired_two_runs']:,.0f}" for r in d['rows'])+' |')
for k in ORDER+['transport_total']:
    cells=[]
    for r in d['rows']:
        v=r['variants'][k]; tot=sum(max(r['variants'][j]['share_of_need'],0) for j in ORDER)
        cells.append(f"{v['fired_two_runs']:,.0f} → **{100*v['share_of_need']:.0f}%**"+("" if k=='transport_total' else f" ({100*max(v['share_of_need'],0)/tot:.0f}% norm.)"))
    lines.append(f"| {NAMES[k]} | "+' | '.join(cells)+' |')
open('data/h_table.md','w').write('\n'.join(lines)+'\n'); print('\n'.join(lines))
