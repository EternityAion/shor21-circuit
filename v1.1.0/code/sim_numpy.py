"""Independent numpy statevector simulator. Own gate matrices and apply loops.
Reads QASM via qasm_lib.parse_qasm; does not use Qiskit or Cirq. Mid-circuit
measure + if_u are simulated via deferred measurement (controlled-P), which
is exact for the final computational-basis distribution of those bits.
Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.
Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.
Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.
"""
from __future__ import annotations
import os, sys, json, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qasm_lib import ROOT, Gidney_QASM, parse_qasm, to_deferred, LINE_NAMES_BLOCK

# Little-endian: qubit names[q] <-> bit q <-> last tensor axis is qubit 0.
# Same convention as Qiskit's default.

def I2():
    return np.eye(2, dtype=complex)

def X():
    return np.array([[0, 1], [1, 0]], dtype=complex)

def H():
    return np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)

def P(lam):
    return np.array([[1, 0], [0, np.exp(1j * lam)]], dtype=complex)

def Ry(th):
    c, s = np.cos(th / 2), np.sin(th / 2)
    return np.array([[c, -s], [s, c]], dtype=complex)

def U3(th, phi, lam):
    # OpenQASM U(theta,phi,lambda)
    c, s = np.cos(th / 2), np.sin(th / 2)
    return np.array([
        [c, -np.exp(1j * lam) * s],
        [np.exp(1j * phi) * s, np.exp(1j * (phi + lam)) * c],
    ], dtype=complex)

def T():
    return P(math.pi / 4)

def Tdg():
    return P(-math.pi / 4)

def S():
    return P(math.pi / 2)

def Sdg():
    return P(-math.pi / 2)

def apply1(psi, U, q, n):
    # psi shape (..., 2^n) or (2^n,)
    leading = psi.shape[:-1]
    psi = psi.reshape(leading + (2,) * n)
    ax = len(leading) + (n - 1 - q)  # qubit 0 is the last axis
    psi = np.moveaxis(psi, ax, -1)
    psi = psi @ U.T
    psi = np.moveaxis(psi, -1, ax)
    return psi.reshape(leading + (2 ** n,))

def apply_ctrl1(psi, U, c, q, n):
    """Apply U to qubit q when qubit c is |1>."""
    if c == q:
        raise ValueError('control = target')
    leading = psi.shape[:-1]
    psi = psi.reshape(leading + (2,) * n)
    axc = len(leading) + (n - 1 - c)
    axq = len(leading) + (n - 1 - q)
    # take control=1 slice
    sl = [slice(None)] * psi.ndim
    sl[axc] = 1
    sl = tuple(sl)
    sub = psi[sl]
    # after dropping control axis, target axis index shifts if it was after axc
    axq2 = axq if axq < axc else axq - 1
    sub = np.moveaxis(sub, axq2, -1)
    sub = sub @ U.T
    sub = np.moveaxis(sub, -1, axq2)
    out = psi.copy()
    out[sl] = sub
    return out.reshape(leading + (2 ** n,))

def apply_ccx(psi, a, b, t, n):
    """Toffoli: X on t when a=b=1."""
    leading = psi.shape[:-1]
    psi = psi.reshape(leading + (2,) * n)
    axa = len(leading) + (n - 1 - a)
    axb = len(leading) + (n - 1 - b)
    axt = len(leading) + (n - 1 - t)
    sl = [slice(None)] * psi.ndim
    sl[axa] = 1
    sl[axb] = 1
    sl = tuple(sl)
    sub = psi[sl]
    # target axis among remaining
    # drop axa and axb (higher index first when computing shift)
    dropped = sorted([axa, axb])
    axt2 = axt
    for d in dropped:
        if axt > d:
            axt2 -= 1
        elif axt == d:
            raise ValueError('target coincides with a control')
    sub = np.moveaxis(sub, axt2, -1)
    sub = sub @ X().T
    sub = np.moveaxis(sub, -1, axt2)
    out = psi.copy()
    out[sl] = sub
    return out.reshape(leading + (2 ** n,))

ONEQ = {
    'x': lambda: X(),
    'h': lambda: H(),
    't': T,
    'tdg': Tdg,
    's': S,
    'sdg': Sdg,
}

def apply_ops(psi, ops, index):
    n = len(index)
    for o in ops:
        t = o[0]
        if t == 'comment':
            continue
        if t in ONEQ:
            psi = apply1(psi, ONEQ[t](), index[o[1]], n)
        elif t == 'ry':
            psi = apply1(psi, Ry(o[1]), index[o[2]], n)
        elif t == 'u':
            psi = apply1(psi, U3(o[1], o[2], o[3]), index[o[4]], n)
        elif t == 'cx':
            psi = apply_ctrl1(psi, X(), index[o[1]], index[o[2]], n)
        elif t == 'cp':
            psi = apply_ctrl1(psi, P(o[1]), index[o[2]], index[o[3]], n)
        elif t == 'ccx':
            psi = apply_ccx(psi, index[o[1]], index[o[2]], index[o[3]], n)
        elif t == 'measure':
            continue  # deferred: measurements postponed; distribution via probs
        else:
            raise ValueError(f'numpy sim cannot apply {o}')
    return psi

def sim_basis(ops, names, inp, n=None):
    n = n or len(names)
    index = {q: i for i, q in enumerate(names)}
    psi = np.zeros((2 ** n,), dtype=complex)
    psi[inp] = 1.0
    return apply_ops(psi, ops, index)

def check_block_42(qasm_path, const=4, names=LINE_NAMES_BLOCK):
    parsed = parse_qasm(qasm_path)
    ops = to_deferred(parsed['ops'])
    # use file's qubit order if it matches
    qnames = parsed['qubit_order']
    assert qnames == names, (qnames, names)
    n = 6
    rows = []
    amps = []
    worst_loss = 0.0
    for c in (0, 1):
        for v in range(21):
            xin = v | (c << 5)
            tgt = (((const * v) % 21) if c else v) | (c << 5)
            psi = sim_basis(ops, qnames, xin, n)
            amp = psi[tgt]
            loss = 1 - abs(amp)
            worst_loss = max(worst_loss, loss)
            # mass on other basis states
            mass_else = float(np.linalg.norm(psi) ** 2 - abs(amp) ** 2)
            # helpers: none besides ctrl, which must be restored (already in tgt)
            rows.append({'c': c, 'v': v, 'xin': xin, 'target': tgt,
                         'amp_re': float(amp.real), 'amp_im': float(amp.imag),
                         'abs': float(abs(amp)), 'loss': float(loss),
                         'mass_elsewhere': mass_else})
            amps.append(amp)
    ph = np.array(amps, dtype=complex)
    # one global phase allowed; no control-off vs control-on disagreement
    rel = float(np.max(np.abs(ph / ph[0] - 1))) if abs(ph[0]) > 0 else 1.0
    ph0, ph1 = ph[:21], ph[21:]
    def spread(a):
        k = np.argmax(np.abs(a))
        if abs(a[k]) == 0:
            return 1.0
        return float(np.max(np.abs(a / a[k] - 1)))
    off_on = abs((ph0.mean() / ph0[np.argmax(np.abs(ph0))]) - (ph1.mean() / ph1[np.argmax(np.abs(ph1))])) if (np.max(np.abs(ph0)) > 0 and np.max(np.abs(ph1)) > 0) else 1.0
    exact = bool(worst_loss < 1e-9 and rel < 1e-9)
    return {
        'qasm': os.path.relpath(qasm_path, ROOT),
        'const': const,
        'max_amplitude_loss': float(worst_loss),
        'max_relative_phase_dev_all42': rel,
        'phase_spread_control_off': spread(ph0),
        'phase_spread_control_on': spread(ph1),
        'control_off_on_phase_disagree': bool(off_on > 1e-8),
        'helpers': 'none (6-line block; control restored in the 42 targets)',
        'exact_on_42': exact,
        'n_points': 42,
    }

def exp_distribution(qasm_path, n_exp=10):
    """Final distribution of exp0..exp9 (index = sum m_i 2^i), after deferred IQFT."""
    parsed = parse_qasm(qasm_path)
    ops = to_deferred(parsed['ops'])
    names = parsed['qubit_order']
    index = {q: i for i, q in enumerate(names)}
    n = len(names)
    psi = np.zeros((2 ** n,), dtype=complex)
    psi[0] = 1.0
    psi = apply_ops(psi, ops, index)
    # marginal on exp bits: exp{i} is bit index[exp{i}]
    exp_bits = [index[f'exp{i}'] for i in range(n_exp)]
    # reshape and sum |amp|^2 over val bits
    psi = psi.reshape((2,) * n)
    # axis for qubit q is (n-1-q)
    probs = np.zeros(2 ** n_exp, dtype=float)
    # iterate is 1024 * 32 — or use transpose + reshape
    # move exp axes to the end in order exp0, exp1, ... so last axis varies exp0 (little endian within exp)
    axes = []
    # current axis of qubit q:
    def ax(q):
        return n - 1 - q
    order = list(range(n))
    # We'll accumulate by flattening: for each exp assignment, sum over others.
    psi_f = psi.reshape(-1)
    # build index arrays
    # state integer s has bit q = (s>>q)&1
    # We can compute probabilities with a 2^n vector then bin.
    p = (np.abs(psi.reshape(-1)) ** 2)
    s = np.arange(2 ** n)
    key = np.zeros(2 ** n, dtype=int)
    for i, q in enumerate(exp_bits):
        key |= ((s >> q) & 1) << i
    # bincount
    dist = np.bincount(key, weights=p, minlength=2 ** n_exp)
    return dist

def main():
    t0 = time.monotonic()
    qdir = os.path.join(ROOT, 'qasm')
    out = {
        'simulator': 'independent_numpy_statevector',
        'numpy_version': np.__version__,
        'attribution': 'Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.',
        'affiliation_contact': 'Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.',
        'status_label': 'Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.',
        'endianness': 'little-endian: names[q] <-> bit q',
        'deferred_measurement': True,
    }
    # (a) each distinct block on 42 points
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
    # (b) full circuit vs Gidney original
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
    }
    out['wall_s'] = round(time.monotonic() - t0, 3)
    out['all_blocks_exact'] = all(v['exact_on_42'] and not v['control_off_on_phase_disagree'] for v in checks.values())
    out['full_dist_matches'] = bool(mad < 1e-9 and tvd < 1e-9)
    dest = os.path.join(ROOT, 'data', 'verify_numpy.json')
    json.dump(out, open(dest, 'w'), indent=1)
    np.save(os.path.join(ROOT, 'data', 'dist_ours_numpy.npy'), P_ours)
    np.save(os.path.join(ROOT, 'data', 'dist_gidney_numpy.npy'), P_gid)
    print(json.dumps({k: out[k] for k in out if k != 'block_42'}, indent=2))
    print('blocks', {k: {'exact': v['exact_on_42'], 'loss': v['max_amplitude_loss'], 'rel': v['max_relative_phase_dev_all42'], 'disagree': v['control_off_on_phase_disagree']} for k, v in checks.items()})

if __name__ == '__main__':
    main()
