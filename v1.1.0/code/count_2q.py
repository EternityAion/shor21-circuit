"""Parse the final fully decomposed QASM and count quantum two-qubit gates.
Classically controlled U(0,0,theta) in the semiclassical IQFT is a 1q
feedforward, not a quantum 2q gate (Gidney's 2,405 convention).
Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.
Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.
Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.
"""
from __future__ import annotations
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qasm_lib import ROOT, parse_qasm, count_2q_ops, TWO_Q

def breakdown_from_comments(ops):
    blocks = []
    cur = None
    buf = []
    def flush():
        nonlocal cur, buf
        if cur is None:
            return
        c = count_2q_ops(buf)
        cur.update(c)
        blocks.append(cur)
        cur, buf = None, []
    for o in ops:
        if o[0] == 'comment' and o[1].startswith('BLOCK'):
            flush()
            # BLOCK k=1 const=4 kind=x4 ...
            m = re.search(r'k=(\d+)\s+const=(\d+)(?:\s+kind=(\w+))?', o[1])
            cur = {'header': o[1]}
            if m:
                kind = m.group(3) if m.group(3) else ('x2' if m.group(1)=='0' else None)
                cur.update({'k': int(m.group(1)), 'const': int(m.group(2)), 'kind': kind})
            buf = []
        elif o[0] == 'comment' and o[1].startswith('SECTION iqft') and cur is not None:
            flush()
            buf = [o]
            cur = {'header': 'iqft', 'k': None, 'const': None, 'kind': 'iqft'}
        else:
            if cur is None and o[0] not in ('comment',):
                # gates before first BLOCK (init + H) — not 2q except none
                continue
            if cur is not None:
                buf.append(o)
    flush()
    return blocks

def main():
    path = os.path.join(ROOT, 'qasm', 'shor21_rtof_full_decomposed.qasm')
    parsed = parse_qasm(path)
    ops = parsed['ops']
    totals = count_2q_ops(ops)
    parts = breakdown_from_comments(ops)
    claimed = 2171
    quantum_2q = totals['quantum_2q']
    out = {
        'attribution': 'Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.',
        'affiliation_contact': 'Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.',
        'status_label': 'Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.',
        'file': 'qasm/shor21_rtof_full_decomposed.qasm',
        'totals_from_parse': totals,
        'claimed_2171': claimed,
        'confirms_2171': bool(quantum_2q == claimed),
        'per_block': parts,
        'sum_of_block_quantum_2q': sum(p['quantum_2q'] for p in parts if p.get('kind') != 'iqft'),
        'iqft_quantum_2q': next((p['quantum_2q'] for p in parts if p.get('kind') == 'iqft'), None),
        'iqft_classical_feedforward_U': next((p['if_u_classical_1q'] for p in parts if p.get('kind') == 'iqft'), None),
        'note': '2,171 is 2 + 9*(19 + 3*8 + 6*33) under Gidney\'s convention: semiclassical IQFT uses mid-circuit measure + 1q U, which are not quantum two-qubit gates. A deferred-measurement rewrite would add 45 CP gates and would not equal 2,171.',
    }
    json.dump(out, open(os.path.join(ROOT, 'data', 'counts.json'), 'w'), indent=1)
    print(json.dumps({k: out[k] for k in out if k != 'per_block'}, indent=2))
    for p in parts:
        print(p.get('k'), p.get('kind'), {k: p[k] for k in ('cx','cp','ccx','if_u_classical_1q','quantum_2q') if k in p})

if __name__ == '__main__':
    main()
