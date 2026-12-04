#!/usr/bin/env python3
"""Independent check of the Eternity Aion Shor-21 package.

Third simulator: written separately from sim_numpy.py and sim_qiskit.py and
sharing no code with them. Needs only Python 3 and numpy.

Run from the package root:
    python independent_check.py

It checks, from the QASM files alone:
  1. each multiplication block on all 42 points (21 inputs, control off and
     on), amplitudes and phases;
  2. the two-qubit gate count of each full circuit (cx = 1, ccx = 6;
     classically controlled single-qubit gates are not counted);
  3. the full circuit's output distribution against Gidney's factor21.qasm
     and against ideal order finding for 2^e mod 21 with 10 exponent bits.
Mid-circuit measurement with classical feedforward is simulated by deferred
measurement, which gives the same final distribution.
"""
import math
import os
import re
import sys

import numpy as np

TOL = 1e-9
ROOT = os.path.dirname(os.path.abspath(__file__))
VAL = ["val0", "val1", "val2", "val3", "val4"]
EXP = ["exp%d" % i for i in range(10)]
H = np.array([[1, 1], [1, -1]]) / math.sqrt(2)
T = np.diag([1, np.exp(1j * math.pi / 4)])


def gate_lines(path):
    with open(path) as f:
        return [l.strip().rstrip(";") for l in f
                if l.strip() and not l.strip().startswith("//")]


def parse(path):
    ops = []
    for l in gate_lines(path):
        if l.startswith(("OPENQASM", "include", "qreg", "creg")):
            continue
        m = re.match(r"if \((\w+) == 1\) U\(0, 0, (.+)\) (\w+)$", l)
        if m:
            ops.append(("cphase", eval(m.group(2), {"pi": math.pi}),
                        m.group(1).replace("m_", ""), m.group(3)))
            continue
        m = re.match(r"measure (\w+) -> \w+$", l)
        if m:
            continue
        m = re.match(r"ry\((.+)\) (\w+)$", l)
        if m:
            ops.append(("ry", eval(m.group(1), {"pi": math.pi}), m.group(2)))
            continue
        g, args = l.split(" ", 1)
        ops.append((g,) + tuple(a.strip() for a in args.split(",")))
    return ops


def run(ops, names, state):
    n = len(names)
    ix = {q: i for i, q in enumerate(names)}
    st = state.reshape([2] * n)

    def one(st, M, q):
        return np.moveaxis(np.tensordot(M, st, axes=([1], [ix[q]])), 0, ix[q])

    def sel(qs, vals):
        s = [slice(None)] * n
        for q, v in zip(qs, vals):
            s[ix[q]] = v
        return tuple(s)

    for op in ops:
        g = op[0]
        if g == "x":
            st = np.flip(st, ix[op[1]])
        elif g == "h":
            st = one(st, H, op[1])
        elif g == "t":
            st = one(st, T, op[1])
        elif g == "tdg":
            st = one(st, T.conj(), op[1])
        elif g == "ry":
            c, s = math.cos(op[1] / 2), math.sin(op[1] / 2)
            st = one(st, np.array([[c, -s], [s, c]]), op[2])
        elif g in ("cx", "ccx"):
            k = len(op) - 1
            st = st.copy()
            a = sel(op[1:], [1] * (k - 1) + [0])
            b = sel(op[1:], [1] * k)
            t = st[a].copy()
            st[a] = st[b]
            st[b] = t
        elif g == "cphase":
            st = st.copy()
            st[sel([op[2], op[3]], [1, 1])] *= np.exp(1j * op[1])
        else:
            raise ValueError("unsupported gate: %r" % (op,))
    return st.reshape(-1)


def index(bits):
    i = 0
    for b in bits:
        i = (i << 1) | b
    return i


def block_deviation(ops, mult):
    """Largest |amplitude - 1| over the 42 points (covers size and phase)."""
    names = VAL + ["ctrl"]
    worst = 0.0
    for c in (0, 1):
        for v in range(21):
            s = np.zeros(64, complex)
            s[index([(v >> k) & 1 for k in range(5)] + [c])] = 1
            out = run(ops, names, s)
            w = (mult * v) % 21 if c else v
            amp = out[index([(w >> k) & 1 for k in range(5)] + [c])]
            worst = max(worst, abs(amp - 1))
    return worst


def two_qubit_count(ops):
    return (sum(o[0] == "cx" for o in ops)
            + 6 * sum(o[0] == "ccx" for o in ops))


def exponent_distribution(path):
    """P(m), m = sum_i m_exp_i * 2^i, as the README defines the outcome."""
    s = np.zeros(2 ** 15, complex)
    s[0] = 1
    p = np.abs(run(parse(path), VAL + EXP, s)) ** 2
    p = p.reshape(32, 1024).sum(axis=0)       # flat index: exp0 is the top bit
    d = np.zeros(1024)
    for flat in range(1024):
        m = sum(((flat >> (9 - i)) & 1) << i for i in range(10))
        d[m] += p[flat]
    return d


def ideal_distribution():
    """Ideal order finding for 2^e mod 21, 10 exponent bits."""
    vals = np.array([pow(2, e, 21) for e in range(1024)])
    d = np.zeros(1024)
    for r in set(vals.tolist()):
        a = (vals == r).astype(complex) / math.sqrt(1024)
        d += np.abs(np.fft.fft(a) / math.sqrt(1024)) ** 2
    # the semiclassical inverse QFT reports the outcome bit-reversed
    rev = np.zeros(1024)
    for m in range(1024):
        rev[int(format(m, "010b")[::-1], 2)] = d[m]
    return rev


def main():
    ok = True

    def report(name, passed, detail):
        nonlocal ok
        ok &= passed
        print("%-4s %s: %s" % ("PASS" if passed else "FAIL", name, detail))

    q = lambda f: os.path.join(ROOT, "qasm", f)
    blocks = [("a1_dec1_block_true_ccx.qasm", 4, 265),
              ("rtof_x4_block.qasm", 4, 241),
              ("rtof_x4_block_decomposed.qasm", 4, 241),
              ("rtof_x16_block.qasm", 16, 241),
              ("rtof_x16_block_decomposed.qasm", 16, 241)]
    for f, mult, count in blocks:
        ops = parse(q(f))
        dev = block_deviation(ops, mult)
        n2 = two_qubit_count(ops)
        report(f, dev < TOL and n2 == count,
               "x%d on 42 points, largest deviation %.1e; two-qubit gates %d"
               % (mult, dev, n2))

    gid_path = os.path.join(ROOT, "sources", "factor21.qasm")
    n_gid = two_qubit_count(parse(gid_path))
    report("factor21.qasm", n_gid == 2405, "two-qubit gates %d" % n_gid)
    p_gid = exponent_distribution(gid_path)
    p_ideal = ideal_distribution()
    report("factor21.qasm vs ideal order finding",
           0.5 * np.abs(p_gid - p_ideal).sum() < TOL,
           "total variation distance %.1e" % (0.5 * np.abs(p_gid - p_ideal).sum()))

    for f in ("shor21_rtof_full_decomposed.qasm", "shor21_rtof_full_ccx.qasm"):
        ops = parse(q(f))
        n2 = two_qubit_count(ops)
        p = exponent_distribution(q(f))
        tv_g = 0.5 * np.abs(p - p_gid).sum()
        tv_i = 0.5 * np.abs(p - p_ideal).sum()
        report(f, n2 == 2171 and tv_g < TOL and tv_i < TOL,
               "two-qubit gates %d; distance to Gidney %.1e, to ideal %.1e"
               % (n2, tv_g, tv_i))

    print("\nRESULT:", "all checks passed" if ok else "at least one check FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
