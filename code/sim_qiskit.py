"""Qiskit Statevector / Operator check. Independent of sim_numpy.py's apply
loops: this builds a qiskit.QuantumCircuit and lets Qiskit evolve it.
Mid-circuit measure + if_u are rewritten to deferred CP before the circuit
is built, so the final exp-register distribution is exact.
Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.
Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.
Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.
"""
from __future__ import annotations
import os, sys, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qasm_lib import ROOT, Gidney_QASM, parse_qasm, to_deferred, LINE_NAMES_BLOCK

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, Operator
import qiskit

def circuit_from_ops(names, ops, skip_measure=True):
    qc = QuantumCircuit(len(names))
    idx = {q: i for i, q in enumerate(names)}
    for o in ops:
        t = o[0]
        if t in ('comment',):
            continue
        if t == 'measure' and skip_measure:
            continue
        if t == 'x':
            qc.x(idx[o[1]])
        elif t == 'h':
            qc.h(idx[o[1]])
        elif t == 't':
            qc.t(idx[o[1]])
        elif t == 'tdg':
            qc.tdg(idx[o[1]])
        elif t == 's':
            qc.s(idx[o[1]])
        elif t == 'sdg':
            qc.sdg(idx[o[1]])
        elif t == 'ry':
            qc.ry(o[1], idx[o[2]])
        elif t == 'u':
            qc.u(o[1], o[2], o[3], idx[o[4]])
        elif t == 'cx':
            qc.cx(idx[o[1]], idx[o[2]])
        elif t == 'cp':
            qc.cp(o[1], idx[o[2]], idx[o[3]])
        elif t == 'ccx':
            qc.ccx(idx[o[1]], idx[o[2]], idx[o[3]])
        else:
            raise ValueError(f'qiskit builder cannot apply {o}')
    return qc

def check_block_42(qasm_path, const=4, names=LINE_NAMES_BLOCK):
    parsed = parse_qasm(qasm_path)
    ops = to_deferred(parsed['ops'])
    qnames = parsed['qubit_order']
    assert qnames == names, (qnames, names)
    qc = circuit_from_ops(qnames, ops)
    U = Operator(qc).data  # Qiskit little-endian: column xin -> amplitudes over xout
    # Operator.data[out, in]
    amps = []
    worst = 0.0
    for c in (0, 1):
        for v in range(21):
            xin = v | (c << 5)
            tgt = (((const * v) % 21) if c else v) | (c << 5)
            amp = U[tgt, xin]
            worst = max(worst, 1 - abs(amp))
            amps.append(amp)
    ph = np.array(amps, dtype=complex)
    rel = float(np.max(np.abs(ph / ph[0] - 1))) if abs(ph[0]) > 0 else 1.0
    ph0, ph1 = ph[:21], ph[21:]
    def spread(a):
        k = np.argmax(np.abs(a))
        if abs(a[k]) == 0:
            return 1.0
        return float(np.max(np.abs(a / a[k] - 1)))
    off_on = abs((ph0.mean() / ph0[np.argmax(np.abs(ph0))]) - (ph1.mean() / ph1[np.argmax(np.abs(ph1))])) if (np.max(np.abs(ph0)) > 0 and np.max(np.abs(ph1)) > 0) else 1.0
    return {
        'qasm': os.path.relpath(qasm_path, ROOT),
        'const': const,
        'max_amplitude_loss': float(worst),
        'max_relative_phase_dev_all42': rel,
        'phase_spread_control_off': spread(ph0),
        'phase_spread_control_on': spread(ph1),
        'control_off_on_phase_disagree': bool(off_on > 1e-8),
        'helpers': 'none (6-line block; control restored in the 42 targets)',
        'exact_on_42': bool(worst < 1e-9 and rel < 1e-9),
        'n_points': 42,
        'engine': 'qiskit.quantum_info.Operator',
    }

def exp_distribution(qasm_path, n_exp=10):
    parsed = parse_qasm(qasm_path)
    ops = to_deferred(parsed['ops'])
    names = parsed['qubit_order']
    qc = circuit_from_ops(names, ops)
    sv = Statevector.from_instruction(qc)
    idx = {q: i for i, q in enumerate(names)}
    exp_qargs = [idx[f'exp{i}'] for i in range(n_exp)]
    # probabilities_dict on those qubits; Qiskit returns a bitstring with
    # the LAST qarg as the left (most significant) character? Need care.
    # Safer: use probabilities() on the full state and bin ourselves,
    # same indexing as the numpy sim (bit q of the state integer).
    p = np.array(sv.probabilities(), dtype=float)  # p[s] for little-endian integer s
    s = np.arange(p.size)
    key = np.zeros(p.size, dtype=int)
    for i, q in enumerate(exp_qargs):
        key |= ((s >> q) & 1) << i
    return np.bincount(key, weights=p, minlength=2 ** n_exp)

def main():
    t0 = time.monotonic()
    qdir = os.path.join(ROOT, 'qasm')
    out = {
        'simulator': 'qiskit_operator_statevector',
        'qiskit_version': qiskit.__version__,
        'numpy_version': np.__version__,
        'attribution': 'Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.',
        'affiliation_contact': 'Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.',
        'status_label': 'Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.',
        'endianness': 'qiskit little-endian: circuit qubit i <-> bit i',
        'deferred_measurement': True,
    }
    checks = {}
    for name, const in [
        ('a1_dec1_block_true_ccx.qasm', 4),
        ('rtof_x4_block.qasm', 4),
        ('rtof_x4_block_decomposed.qasm', 4),
        ('rtof_x16_block.qasm', 16),
        ('rtof_x16_block_decomposed.qasm', 16),
    ]:
        checks[name] = check_block_42(os.path.join(qdir, name), const=const)
    out['block_42'] = checks
    ours = os.path.join(qdir, 'shor21_rtof_full_decomposed.qasm')
    P_ours = exp_distribution(ours)
    P_gid = exp_distribution(Gidney_QASM)
    mad = float(np.max(np.abs(P_ours - P_gid)))
    tvd = float(0.5 * np.abs(P_ours - P_gid).sum())
    out['full_distribution'] = {
        'ours_qasm': 'qasm/shor21_rtof_full_decomposed.qasm',
        'gidney_qasm': 'sources/factor21.qasm',
        'index': 'sum m_exp_i * 2^i',
        'max_abs_diff_per_outcome': mad,
        'total_variation_distance': tvd,
        'ours_l1': float(P_ours.sum()),
        'gidney_l1': float(P_gid.sum()),
        'n_outcomes': 1024,
        'engine': 'qiskit.quantum_info.Statevector',
    }
    out['wall_s'] = round(time.monotonic() - t0, 3)
    out['all_blocks_exact'] = all(v['exact_on_42'] and not v['control_off_on_phase_disagree'] for v in checks.values())
    out['full_dist_matches'] = bool(mad < 1e-9 and tvd < 1e-9)
    json.dump(out, open(os.path.join(ROOT, 'data', 'verify_qiskit.json'), 'w'), indent=1)
    np.save(os.path.join(ROOT, 'data', 'dist_ours_qiskit.npy'), P_ours)
    np.save(os.path.join(ROOT, 'data', 'dist_gidney_qiskit.npy'), P_gid)
    print(json.dumps({k: out[k] for k in out if k != 'block_42'}, indent=2))
    print('blocks', {k: {'exact': v['exact_on_42'], 'loss': v['max_amplitude_loss'], 'rel': v['max_relative_phase_dev_all42'], 'disagree': v['control_off_on_phase_disagree']} for k, v in checks.items()})

if __name__ == '__main__':
    main()
