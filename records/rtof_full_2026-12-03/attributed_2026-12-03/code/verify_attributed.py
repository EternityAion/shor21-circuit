"""Re-run 42-point and full-circuit checks on the credited QASM copies.
Writes only into attributed_2026-12-03/. Does not write delivered files,
Gidney's QASM, or the A1 JSON.

Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.
verified in simulation (Eternity Lab, independent simulators); not externally checked
"""
from __future__ import annotations
import os, sys, json, hashlib, time

DEST = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PARENT = os.path.abspath(os.path.join(DEST, '..'))
# Import simulators and counters from the parent tree (read-only).
sys.path.insert(0, os.path.join(PARENT, 'code'))
import numpy as np
import sim_numpy
import sim_qiskit
from count_2q import breakdown_from_comments
from qasm_lib import parse_qasm, count_2q_ops, Gidney_QASM, load_a1, LINE_NAMES_BLOCK

# Fixed compile_block lives only in this folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qasm_lib_nct_fixed as qfixed

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def main():
    t0 = time.monotonic()
    qdir = os.path.join(DEST, 'qasm')
    gid = Gidney_QASM
    gid_sha = sha(gid)
    if not gid_sha.startswith('1349167d'):
        raise SystemExit(f'unexpected factor21.qasm sha {gid_sha}')

    # --- unit test of the fixed nct mode ---
    a1 = load_a1()
    ops_nct, _ = qfixed.compile_block(a1, 'nct', LINE_NAMES_BLOCK)
    kinds = [o[0] for o in ops_nct]
    nct_test = {
        'n_ops': len(ops_nct),
        'ccx': kinds.count('ccx'),
        'cx': kinds.count('cx'),
        'x': kinds.count('x'),
        'ry': kinds.count('ry'),
        'h': kinds.count('h'),
        'matches_68_nct': bool(len(ops_nct) == 68 and kinds.count('ccx') == 41
                               and kinds.count('cx') == 19 and kinds.count('x') == 8
                               and kinds.count('ry') == 0),
    }

    blocks = [
        ('a1_dec1_block_true_ccx.qasm', 4),
        ('rtof_x4_block.qasm', 4),
        ('rtof_x4_block_decomposed.qasm', 4),
        ('rtof_x16_block.qasm', 16),
        ('rtof_x16_block_decomposed.qasm', 16),
    ]
    numpy_blocks, qiskit_blocks = {}, {}
    for name, const in blocks:
        path = os.path.join(qdir, name)
        numpy_blocks[name] = sim_numpy.check_block_42(path, const=const)
        qiskit_blocks[name] = sim_qiskit.check_block_42(path, const=const)

    full = os.path.join(qdir, 'shor21_rtof_full_decomposed.qasm')
    P_n = sim_numpy.exp_distribution(full)
    P_gn = sim_numpy.exp_distribution(gid)
    P_q = sim_qiskit.exp_distribution(full)
    P_gq = sim_qiskit.exp_distribution(gid)

    def pack(P, G):
        return {
            'max_abs_diff_per_outcome': float(np.max(np.abs(P - G))),
            'total_variation_distance': float(0.5 * np.abs(P - G).sum()),
            'ours_l1': float(P.sum()),
            'gidney_l1': float(G.sum()),
            'matches': bool(np.max(np.abs(P - G)) < 1e-9 and 0.5 * np.abs(P - G).sum() < 1e-9),
        }

    parsed = parse_qasm(full)
    totals = count_2q_ops(parsed['ops'])
    parts = breakdown_from_comments(parsed['ops'])

    out = {
        'attribution': 'Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.',
        'status_label': 'verified in simulation (Eternity Lab, independent simulators); not externally checked',
        'gidney_qasm': gid,
        'gidney_sha256': gid_sha,
        'numpy_version': np.__version__,
        'qiskit_version': sim_qiskit.qiskit.__version__,
        'fixed_nct_compile_block': nct_test,
        'numpy_block_42': numpy_blocks,
        'qiskit_block_42': qiskit_blocks,
        'all_blocks_exact_numpy': all(v['exact_on_42'] and not v['control_off_on_phase_disagree'] for v in numpy_blocks.values()),
        'all_blocks_exact_qiskit': all(v['exact_on_42'] and not v['control_off_on_phase_disagree'] for v in qiskit_blocks.values()),
        'full_distribution': {
            'ours_qasm': full,
            'ours_sha256': sha(full),
            'index': 'sum m_exp_i * 2^i',
            'numpy_vs_gidney': pack(P_n, P_gn),
            'qiskit_vs_gidney': pack(P_q, P_gq),
            'numpy_vs_qiskit_ours': pack(P_n, P_q),
        },
        'two_qubit_count': {
            'file': full,
            'totals_from_parse': totals,
            'confirms_2171': bool(totals['quantum_2q'] == 2171),
            'per_block': parts,
            'sum_of_block_quantum_2q': sum(p['quantum_2q'] for p in parts if p.get('kind') != 'iqft'),
            'iqft_quantum_2q': next((p['quantum_2q'] for p in parts if p.get('kind') == 'iqft'), None),
            'iqft_classical_feedforward_U': next((p.get('if_u_classical_1q') for p in parts if p.get('kind') == 'iqft'), None),
        },
        'wall_s': round(time.monotonic() - t0, 3),
    }
    out['both_checks_passed'] = bool(
        out['all_blocks_exact_numpy'] and out['all_blocks_exact_qiskit']
        and out['full_distribution']['numpy_vs_gidney']['matches']
        and out['full_distribution']['qiskit_vs_gidney']['matches']
        and out['two_qubit_count']['confirms_2171']
        and nct_test['matches_68_nct']
    )
    dest = os.path.join(DEST, 'data', 'verify_attributed.json')
    json.dump(out, open(dest, 'w'), indent=1)
    np.save(os.path.join(DEST, 'data', 'dist_ours_numpy.npy'), P_n)
    np.save(os.path.join(DEST, 'data', 'dist_gidney_numpy.npy'), P_gn)
    np.save(os.path.join(DEST, 'data', 'dist_ours_qiskit.npy'), P_q)
    np.save(os.path.join(DEST, 'data', 'dist_gidney_qiskit.npy'), P_gq)
    brief = {
        'both_checks_passed': out['both_checks_passed'],
        'nct_fix_ok': nct_test,
        'numpy_blocks_exact': out['all_blocks_exact_numpy'],
        'qiskit_blocks_exact': out['all_blocks_exact_qiskit'],
        'numpy_vs_gidney': out['full_distribution']['numpy_vs_gidney'],
        'qiskit_vs_gidney': out['full_distribution']['qiskit_vs_gidney'],
        'confirms_2171': out['two_qubit_count']['confirms_2171'],
        'quantum_2q': totals['quantum_2q'],
        'wall_s': out['wall_s'],
    }
    print(json.dumps(brief, indent=2))
    for name, const in blocks:
        n, q = numpy_blocks[name], qiskit_blocks[name]
        print(name, 'numpy', n['exact_on_42'], n['max_amplitude_loss'], n['max_relative_phase_dev_all42'],
              'qiskit', q['exact_on_42'], q['max_amplitude_loss'], q['max_relative_phase_dev_all42'])
    for p in parts:
        print(p.get('k'), p.get('kind'), {k: p[k] for k in ('cx', 'cp', 'ccx', 'if_u_classical_1q', 'quantum_2q') if k in p})
    if not out['both_checks_passed']:
        raise SystemExit('checks did not pass')

if __name__ == '__main__':
    main()
