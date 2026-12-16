#!/usr/bin/env python3
"""Rerun the package checks from the unzipped package root.

Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.
Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.
Verified in simulation on three independent simulators, with AI assistance. Not yet independently replicated. Nothing was run on hardware.

Usage (from this directory):
  python run_all_checks.py

Checks: 42-point amplitude and phase on each block (code/sim_numpy.py and, if
installed, code/sim_qiskit.py); full-circuit distribution vs the bundled
Gidney factor21.qasm; two-qubit count of the fully decomposed full circuit
(must be 2,171); and the third simulator, independent_check.py, run as a
subprocess after its sha256 is verified.
"""
from __future__ import annotations
import os, sys, json, hashlib, time, subprocess, re

PKG = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PKG, 'code'))
os.chdir(PKG)  # so relative paths are stable

import numpy as np
import sim_numpy
from qasm_lib import parse_qasm, count_2q_ops, load_a1, LINE_NAMES_BLOCK, compile_block, Gidney_QASM, A1_PATH
from count_2q import breakdown_from_comments

STATUS = (
    'Verified in simulation on three independent simulators, with AI assistance. '
    'Not yet independently replicated. Nothing was run on hardware.'
)
CREDIT = 'Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.'
AFFIL = 'Affiliation: Eternity Aion Inc. Contact: support@eternityqai.com.'
EXPECTED_INDEPENDENT_SHA256 = '47bc47878c8f9a6a52d882ad511c97b5e5342baacaa83afc85cf7f18f472ae6f'

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def run_independent_check():
    """Run independent_check.py as a subprocess. Do not import it."""
    path = os.path.join(PKG, 'independent_check.py')
    rec = {
        'script': 'independent_check.py',
        'present': os.path.isfile(path),
        'expected_sha256': EXPECTED_INDEPENDENT_SHA256,
    }
    if not rec['present']:
        rec.update(ran=False, passed=False, reason='script not present in package root')
        return rec
    rec['sha256'] = sha(path)
    rec['sha256_ok'] = rec['sha256'] == EXPECTED_INDEPENDENT_SHA256
    if not rec['sha256_ok']:
        rec.update(ran=False, passed=False,
                   reason='sha256 does not match the expected fingerprint')
        return rec
    env = os.environ.copy()
    env['OMP_NUM_THREADS'] = '1'
    t1 = time.monotonic()
    proc = subprocess.run(
        [sys.executable, os.path.abspath(path)],
        cwd=PKG,
        capture_output=True,
        text=True,
        env=env,
    )
    rec['wall_s'] = round(time.monotonic() - t1, 3)
    rec['returncode'] = proc.returncode
    rec['stdout'] = proc.stdout
    rec['stderr'] = proc.stderr
    rec['ran'] = True
    checks = []
    for line in proc.stdout.splitlines():
        m = re.match(r'^(PASS|FAIL)\s+(.*?):\s+(.*)$', line)
        if m:
            checks.append({
                'passed': m.group(1) == 'PASS',
                'name': m.group(2),
                'detail': m.group(3),
            })
        if line.startswith('RESULT:'):
            rec['result_line'] = line
    rec['checks'] = checks
    rec['passed'] = bool(
        proc.returncode == 0
        and checks
        and all(c['passed'] for c in checks)
        and 'all checks passed' in proc.stdout
    )
    return rec

def main():
    t0 = time.monotonic()
    qdir = os.path.join(PKG, 'qasm')
    out_dir = os.path.join(PKG, 'data')
    os.makedirs(out_dir, exist_ok=True)

    gid_sha = sha(Gidney_QASM)
    a1_sha = sha(A1_PATH)
    if not gid_sha.startswith('1349167d'):
        raise SystemExit(f'unexpected bundled factor21.qasm sha {gid_sha}')
    if not a1_sha.startswith('0fd74ae8'):
        raise SystemExit(f'unexpected bundled A1 JSON sha {a1_sha}')

    # compile_block in nct mode must keep every ccx
    ops, _ = compile_block(load_a1(), 'nct', LINE_NAMES_BLOCK)
    kinds = [o[0] for o in ops]
    nct_ok = (len(ops) == 68 and kinds.count('ccx') == 41 and kinds.count('cx') == 19
              and kinds.count('x') == 8 and kinds.count('ry') == 0)

    blocks = [
        ('a1_dec1_block_true_ccx.qasm', 4),
        ('rtof_x4_block.qasm', 4),
        ('rtof_x4_block_decomposed.qasm', 4),
        ('rtof_x16_block.qasm', 16),
        ('rtof_x16_block_decomposed.qasm', 16),
    ]
    numpy_blocks = {}
    for name, const in blocks:
        rec = sim_numpy.check_block_42(os.path.join(qdir, name), const=const)
        numpy_blocks[name] = rec

    have_qiskit = True
    qiskit_version = None
    qiskit_blocks = {}
    try:
        import sim_qiskit
        import qiskit
        qiskit_version = qiskit.__version__
        for name, const in blocks:
            qiskit_blocks[name] = sim_qiskit.check_block_42(os.path.join(qdir, name), const=const)
    except ImportError:
        have_qiskit = False

    full = os.path.join(qdir, 'shor21_rtof_full_decomposed.qasm')
    P_n = sim_numpy.exp_distribution(full)
    P_g = sim_numpy.exp_distribution(Gidney_QASM)

    def pack(P, G):
        mad = float(np.max(np.abs(P - G)))
        tvd = float(0.5 * np.abs(P - G).sum())
        return {
            'max_abs_diff_per_outcome': mad,
            'total_variation_distance': tvd,
            'ours_l1': float(P.sum()),
            'gidney_l1': float(G.sum()),
            # "about 1e-13": accept numerical residue well below a conservative 1e-12
            'matches': bool(mad < 1e-12 and tvd < 1e-12),
        }

    full_np = pack(P_n, P_g)
    full_qk = None
    if have_qiskit:
        P_q = sim_qiskit.exp_distribution(full)
        P_gq = sim_qiskit.exp_distribution(Gidney_QASM)
        full_qk = pack(P_q, P_gq)

    parsed = parse_qasm(full)
    totals = count_2q_ops(parsed['ops'])
    parts = breakdown_from_comments(parsed['ops'])
    confirms = bool(totals['quantum_2q'] == 2171)

    all_np = all(v['exact_on_42'] and not v['control_off_on_phase_disagree'] for v in numpy_blocks.values())
    all_qk = (not have_qiskit) or all(v['exact_on_42'] and not v['control_off_on_phase_disagree'] for v in qiskit_blocks.values())

    independent = run_independent_check()

    passed = bool(all_np and all_qk and full_np['matches'] and confirms and nct_ok
                  and (full_qk is None or full_qk['matches'])
                  and independent.get('passed'))

    result = {
        'attribution': CREDIT,
        'affiliation_contact': AFFIL,
        'status_label': STATUS,
        'python_version': sys.version.split()[0],
        'numpy_version': np.__version__,
        'qiskit_version': qiskit_version,
        'qiskit_available': have_qiskit,
        'bundled_factor21_sha256': gid_sha,
        'bundled_A1_json_sha256': a1_sha,
        'nct_compile_keeps_every_ccx': nct_ok,
        'numpy_block_42': {k: {kk: v[kk] for kk in ('exact_on_42', 'max_amplitude_loss', 'max_relative_phase_dev_all42', 'control_off_on_phase_disagree', 'const')} for k, v in numpy_blocks.items()},
        'qiskit_block_42': {k: {kk: v[kk] for kk in ('exact_on_42', 'max_amplitude_loss', 'max_relative_phase_dev_all42', 'control_off_on_phase_disagree', 'const')} for k, v in qiskit_blocks.items()},
        'all_blocks_exact_numpy': all_np,
        'all_blocks_exact_qiskit': all_qk if have_qiskit else None,
        'full_vs_gidney_numpy': full_np,
        'full_vs_gidney_qiskit': full_qk,
        'two_qubit_count': {
            'quantum_2q': totals['quantum_2q'],
            'cx': totals['cx'],
            'confirms_2171': confirms,
            'per_block': [{'k': p.get('k'), 'kind': p.get('kind'), 'cx': p.get('cx'), 'quantum_2q': p.get('quantum_2q')} for p in parts],
        },
        'independent_check': {
            'present': independent.get('present'),
            'sha256': independent.get('sha256'),
            'sha256_ok': independent.get('sha256_ok'),
            'ran': independent.get('ran'),
            'returncode': independent.get('returncode'),
            'passed': independent.get('passed'),
            'wall_s': independent.get('wall_s'),
            'result_line': independent.get('result_line'),
            'checks': independent.get('checks'),
            'reason': independent.get('reason'),
            'stdout': independent.get('stdout'),
            'stderr': independent.get('stderr'),
        },
        'passed': passed,
        'wall_s': round(time.monotonic() - t0, 3),
    }
    dest = os.path.join(out_dir, 'run_all_checks.json')
    json.dump(result, open(dest, 'w'), indent=1)
    print(json.dumps({
        'passed': passed,
        'numpy_blocks_exact': all_np,
        'qiskit_blocks_exact': all_qk if have_qiskit else 'qiskit not installed',
        'numpy_TVD_vs_gidney': full_np['total_variation_distance'],
        'qiskit_TVD_vs_gidney': None if full_qk is None else full_qk['total_variation_distance'],
        'confirms_2171': confirms,
        'quantum_2q': totals['quantum_2q'],
        'nct_compile_keeps_every_ccx': nct_ok,
        'independent_check_passed': independent.get('passed'),
        'independent_check_sha256_ok': independent.get('sha256_ok'),
        'wall_s': result['wall_s'],
        'wrote': 'data/run_all_checks.json',
    }, indent=2))
    if not passed:
        sys.exit(1)

if __name__ == '__main__':
    main()
