"""Rebuild QASM from the A1 JSON (optional). In this package, output goes to
build_out/ so the shipped qasm/ files are not overwritten.
Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.
Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.
Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.
"""
from __future__ import annotations
import os, json, hashlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qasm_lib import (
    ROOT, A1_PATH, Gidney_QASM, A1_UNDO_PAIRS, LINE_NAMES_BLOCK,
    VAL_NAMES, EXP_NAMES, FULL_NAMES,
    load_a1, find_undo_pairs, rtof_ops, compile_block,
    emit_qasm, oneq_qregs, count_2q_ops, emit_op,
)

QASM = os.path.join(ROOT, 'build_out', 'qasm')
os.makedirs(QASM, exist_ok=True)

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(text)
    return path

def block_qregs():
    return oneq_qregs(LINE_NAMES_BLOCK)

def block_header(kind):
    return [
        'Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.',
        'Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.',
        'Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.',
        f'{kind}. 6 lines: val0..val4 (value, little-endian) and ctrl (line 5).',
        'No helper qubits. Source: Dec 1 A1 best_circuit in',
        'sources/s4_dontcare_search_run1.json',
        f'sha256 {sha(A1_PATH)}.',
        'Undo pairs (NCT indices): 13/16, 39/48, 56/58, 64/66; first = forward Margolus RTOF, second = inverse.',
        'x16 is this block reversed (X, CX, CCX are self-inverse, so reverse = inverse).',
    ]

def full_iqft_semiclassical():
    """Gidney factor21.qasm IQFT: H + measure MSB first, then classically
    controlled U(0,0, pi/2^{k-j}) on lower bits. These U's are 1q feedforward,
    not quantum 2q gates — same convention as the 2,405 / 2,387 / 2,171 counts.
    """
    ops = [('comment', 'SECTION iqft')]
    # declare cregs just before first use, as Gidney does, but our emitter
    # puts all cregs in the header. That's valid OpenQASM 2.
    for j in range(9, -1, -1):
        ops.append(('comment', f'iqft_step exp{j}'))
        ops.append(('h', f'exp{j}'))
        ops.append(('measure', f'exp{j}', f'm_exp{j}'))
        for k in range(j - 1, -1, -1):
            # if m_exp{j} == 1: U(0,0, pi/2^{j-k}) exp{k}
            lam = (2 * 3.141592653589793) / (2 ** (j - k + 1))  # pi / 2^{j-k}
            # use exact: pi / 2^{j-k}
            import math
            lam = math.pi / (2 ** (j - k))
            ops.append(('if_u', f'm_exp{j}', 0.0, 0.0, lam, f'exp{k}'))
    return ops

def assemble_full(mode):
    """Same structure and ordering as Gidney's factor21 sequence:
    x val0; H on all exp; 2-CX x2 on exp0; then k=1..9 with A1 at odd k (x4)
    and A1 reversed at even k (x16); then Gidney semiclassical IQFT.
    """
    a1 = load_a1()
    ops = [('comment', 'SECTION init accumulator = 1'), ('x', 'val0')]
    ops.append(('comment', 'SECTION Hadamards on exponent register'))
    for e in EXP_NAMES:
        ops.append(('h', e))
    ops.append(('comment', 'SECTION block k=0 x2 (2 CX; input known to be 1)'))
    ops.append(('comment', 'BLOCK k=0 const=2 nct_cx=2'))
    ops.append(('cx', 'exp0', 'val0'))
    ops.append(('cx', 'exp0', 'val1'))
    breakdown = [{'k': 0, 'const': 2, 'kind': 'x2', 'nct': '2 cx'}]
    for k in range(1, 10):
        const = 4 if (k % 2 == 1) else 16
        circ = a1 if (k % 2 == 1) else a1[::-1]
        kind = 'x4' if const == 4 else 'x16'
        names = VAL_NAMES + [f'exp{k}']  # line 5 = this block's control
        compiled, pairs = compile_block(circ, mode, names)
        ops.append(('comment', f'BLOCK k={k} const={const} kind={kind} mode={mode} n_nct={len(circ)} n_pairs={len(pairs)}'))
        ops.extend(compiled)
        c2 = count_2q_ops(compiled)
        breakdown.append({'k': k, 'const': const, 'kind': kind, 'mode': mode,
                          'n_undo_pairs': len(pairs), 'pairs_nct_indices': [
                              {'i': i, 'j': j, 'qubits': list(q)} for i, j, q in pairs
                          ], **c2})
    ops.extend(full_iqft_semiclassical())
    return ops, breakdown

def main():
    a1 = load_a1()
    fp = find_undo_pairs(a1)
    assert [(i, j, q) for i, j, q in fp] == [(p['i'], p['j'], p['qubits']) for p in A1_UNDO_PAIRS]
    n = len(a1)
    rpairs = find_undo_pairs(a1[::-1])
    expected = [(n - 1 - p['j'], n - 1 - p['i'], p['qubits']) for p in reversed(A1_UNDO_PAIRS)]
    # order of discovery is first-occurrence order in the reversed list
    got = [(i, j, q) for i, j, q in rpairs]
    assert set((i, j, q) for i, j, q in rpairs) == set(expected), (got, expected)
    # RTOF equals its formal inverse as a gate list
    assert rtof_ops(False) == rtof_ops(True)

    files = {}

    # (i) Dec 1 A1 block, NCT with ccx
    ops, _ = compile_block(a1, 'nct', LINE_NAMES_BLOCK)
    files['a1_dec1_block_true_ccx.qasm'] = emit_qasm(
        block_qregs(), [], ops,
        block_header('Dec 1 A1 block (41 Toffoli + 19 CX + 8 X), ccx left as ccx'))

    # (ii) new RTOF x4 block: RTOF -> ry/cx, remaining Toffolis as ccx
    ops, _ = compile_block(a1, 'rtof_ccx', LINE_NAMES_BLOCK)
    files['rtof_x4_block.qasm'] = emit_qasm(
        block_qregs(), [], ops,
        block_header('RTOF x4 block: 4 undo pairs as Margolus ry/cx (fwd then inv); remaining 33 Toffolis as ccx'))

    # extras: fully decomposed x4, and both forms of x16
    ops, _ = compile_block(a1, 'rtof_decomp', LINE_NAMES_BLOCK)
    files['rtof_x4_block_decomposed.qasm'] = emit_qasm(
        block_qregs(), [], ops,
        block_header('RTOF x4 block fully decomposed: Margolus ry/cx for 8 Toffolis; Nielsen-Chuang 6-CNOT (h/t/tdg/cx) for the remaining 33'))

    ops, _ = compile_block(a1[::-1], 'rtof_ccx', LINE_NAMES_BLOCK)
    files['rtof_x16_block.qasm'] = emit_qasm(
        block_qregs(), [], ops,
        block_header('RTOF x16 block = gate-reverse of the A1 x4 NCT list, then the same RTOF substitution on the 4 undo pairs (now at indices 1/3, 9/11, 19/28, 51/54). Remaining 33 as ccx'))

    ops, _ = compile_block(a1[::-1], 'rtof_decomp', LINE_NAMES_BLOCK)
    files['rtof_x16_block_decomposed.qasm'] = emit_qasm(
        block_qregs(), [], ops,
        block_header('RTOF x16 block fully decomposed (same substitution as the decomposed x4, on the reversed NCT list)'))

    # (iii) full circuit, fully decomposed, Gidney semiclassical IQFT
    ops, breakdown = assemble_full('rtof_decomp')
    cregs = [(f'm_exp{i}', 1) for i in range(10)]
    files['shor21_rtof_full_decomposed.qasm'] = emit_qasm(
        oneq_qregs(FULL_NAMES), cregs, ops,
        [
            'Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.',
            'Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.',
            'Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.',
            'Full Shor-21 with the Dec 1 A1 block in every x4 and x16 slot, 4 Margolus RTOF undo pairs per block, remaining Toffolis as Nielsen-Chuang 6-CNOT, semiclassical IQFT as in Gidney factor21.qasm (measure + classically controlled U(0,0,theta); those U are 1q feedforward, not quantum 2q).',
            'Structure: x val0; H exp0..exp9; cx exp0,val0; cx exp0,val1; k=1,3,5,7,9 x4 = A1; k=2,4,6,8 x16 = A1 reversed; IQFT on exp (exp9 first).',
            f'A1 source: sources/s4_dontcare_search_run1.json, sha256 {sha(A1_PATH)}.',
        ])

    # extra: full circuit with leftover ccx (easier to read)
    ops_ccx, breakdown_ccx = assemble_full('rtof_ccx')
    files['shor21_rtof_full_ccx.qasm'] = emit_qasm(
        oneq_qregs(FULL_NAMES), cregs, ops_ccx,
        [
            'Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.',
            'Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.',
            'Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.',
            'Full Shor-21, same structure as the decomposed file, but remaining Toffolis left as ccx. Semiclassical IQFT as in Gidney.',
        ])

    paths = {}
    for name, text in files.items():
        p = write(os.path.join(QASM, name), text)
        paths[name] = {'path': os.path.relpath(p, ROOT), 'sha256': sha(p), 'bytes': os.path.getsize(p)}

    # counts from the official decomposed full file are done later by count_2q.py
    meta = {
        'attribution': 'Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.',
        'affiliation_contact': 'Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.',
        'status_label': 'Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.',
        'a1_source': {'path': 'sources/s4_dontcare_search_run1.json', 'sha256': sha(A1_PATH)},
        'gidney_qasm': {'path': 'sources/factor21.qasm', 'sha256': sha(Gidney_QASM)},
        'x16_is_gate_reverse_of_x4': True,
        'rtof_equals_its_inverse_sequence': True,
        'x4_undo_pairs_nct': A1_UNDO_PAIRS,
        'x16_undo_pairs_nct': [
            {'i': n - 1 - p['j'], 'j': n - 1 - p['i'], 'qubits': p['qubits'],
             'origin_x4_pair': [p['i'], p['j']]}
            for p in A1_UNDO_PAIRS
        ],
        'files': paths,
        'full_decomposed_block_breakdown_from_builder': breakdown,
        'builder_quantum_2q_sum_over_blocks': sum(b.get('quantum_2q', 2 if b['k']==0 else 0) for b in breakdown),
    }
    # fix k=0 count
    meta['builder_quantum_2q_sum_over_blocks'] = sum(
        (2 if b['k'] == 0 else b['quantum_2q']) for b in breakdown)
    write(os.path.join(ROOT, 'build_out', 'build_meta.json'), json.dumps(meta, indent=1, default=list))
    print(json.dumps({k: paths[k]['sha256'] for k in paths}, indent=2))
    print('builder_2q_sum', meta['builder_quantum_2q_sum_over_blocks'])

if __name__ == '__main__':
    main()
