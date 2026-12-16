"""OpenQASM 2 helpers (fixed copy).

Circuit and block: Eternity Aion Quantum Lab (Sterling Delano, founder), Dec 3, 2026.

This is a copy of code/qasm_lib.py with compile_block fixed so that mode 'nct'
keeps every ccx (no relative-phase substitution). The original qasm_lib.py is
left unchanged so delivered artifacts are not disturbed. Use this file, not
the unfixed original, if you need to re-emit the true Dec 1 NCT block.

verified in simulation (Eternity Lab, independent simulators); not externally checked
"""
from __future__ import annotations
import os, re, json, math

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
A1_PATH = '/workspace/eternity-qjr/research/shor21_2026-12-01/data/s4_dontcare_search_run1.json'
Gidney_QASM = '/workspace/eternity-qjr/research/shor21_plan_2026-11-30/sources/factor21.qasm'

# NCT indices in the 68-gate A1 Dec 1 block (0-based). First of each pair is
# the forward Margolus RTOF; second is its inverse (this Margolus sequence is
# equal to its own inverse, but we still emit the formal dagger-reverse).
A1_UNDO_PAIRS = [
    {'i': 13, 'j': 16, 'qubits': (2, 0, 4)},
    {'i': 39, 'j': 48, 'qubits': (5, 1, 3)},
    {'i': 56, 'j': 58, 'qubits': (3, 2, 5)},
    {'i': 64, 'j': 66, 'qubits': (5, 3, 4)},
]

LINE_NAMES_BLOCK = ['val0', 'val1', 'val2', 'val3', 'val4', 'ctrl']
VAL_NAMES = [f'val{i}' for i in range(5)]
EXP_NAMES = [f'exp{i}' for i in range(10)]
FULL_NAMES = VAL_NAMES + EXP_NAMES

# ---- NCT circuits ----------------------------------------------------------

def load_a1():
    circ = [(g, tuple(q)) for g, q in json.load(open(A1_PATH))['best_circuit']]
    assert len(circ) == 68
    assert sum(g == 'ccx' for g, _ in circ) == 41
    assert sum(g == 'cx' for g, _ in circ) == 19
    assert sum(g == 'x' for g, _ in circ) == 8
    return circ

def find_undo_pairs(circ):
    used, pairs = set(), []
    for i, g in enumerate(circ):
        if g[0] != 'ccx' or i in used:
            continue
        L = set(g[1])
        for j in range(i + 1, len(circ)):
            h = circ[j]
            if h == g and j not in used:
                pairs.append((i, j, g[1]))
                used |= {i, j}
                break
            if h[1][-1] in L:
                break
    return pairs

def rtof_ops(inverse=False):
    """Margolus 3-CNOT as primitive ops on abstract lines a,b,t.
    ('ry', theta, 't') or ('cx', 'b'/'a', 't'). Inverse = reversed dagger.
    For this angle pattern the inverse sequence equals the forward one.
    """
    seq = [
        ('ry', math.pi / 4, 't'),
        ('cx', 'b', 't'),
        ('ry', math.pi / 4, 't'),
        ('cx', 'a', 't'),
        ('ry', -math.pi / 4, 't'),
        ('cx', 'b', 't'),
        ('ry', -math.pi / 4, 't'),
    ]
    if inverse:
        out = []
        for o in reversed(seq):
            if o[0] == 'ry':
                out.append(('ry', -o[1], o[2]))
            else:
                out.append(o)  # CX is self-inverse
        return out
    return seq

def textbook_toffoli_ops():
    """Nielsen-Chuang 6-CNOT Toffoli on abstract lines a,b,t (exact, including phase)."""
    return [
        ('h', 't'),
        ('cx', 'b', 't'),
        ('tdg', 't'),
        ('cx', 'a', 't'),
        ('t', 't'),
        ('cx', 'b', 't'),
        ('tdg', 't'),
        ('cx', 'a', 't'),
        ('t', 'b'),
        ('t', 't'),
        ('h', 't'),
        ('cx', 'a', 'b'),
        ('t', 'a'),
        ('tdg', 'b'),
        ('cx', 'a', 'b'),
    ]

def bind(ops, a, b, t):
    m = {'a': a, 'b': b, 't': t}
    out = []
    for o in ops:
        if o[0] == 'ry':
            out.append(('ry', o[1], m[o[2]]))
        elif o[0] == 'cx':
            out.append(('cx', m[o[1]], m[o[2]]))
        else:
            out.append((o[0], m[o[1]]))
    return out

def compile_block(circ, mode, names):
    """mode: 'nct' (EVERY ccx left as ccx; no RTOF substitution),
    'rtof_ccx' (undo-pair Toffolis -> Margolus ry/cx, rest ccx),
    'rtof_decomp' (undo-pair Toffolis -> Margolus ry/cx, rest textbook 6-CNOT).
    Returns a list of concrete ops using `names` for qubit 0..5.

    Fix (Dec 3, 2026): nct mode must keep every ccx. The previous version
    substituted undo pairs in every mode, so a 'nct' emit of the Dec 1 block
    was silently identical to the RTOF block. Do not reuse the unfixed
    compile_block for a true NCT emit.
    """
    pairs = find_undo_pairs(circ)
    first = {i: True for i, j, _ in pairs}
    second = {j: True for i, j, _ in pairs}
    out = []
    for i, (g, q) in enumerate(circ):
        qs = [names[x] for x in q]
        if g == 'x':
            out.append(('x', qs[0]))
        elif g == 'cx':
            out.append(('cx', qs[0], qs[1]))
        elif g == 'ccx':
            a, b, t = qs
            if mode == 'nct':
                # keep every Toffoli as ccx, including undo-pair slots
                out.append(('ccx', a, b, t))
            elif i in first or i in second:
                out.extend(bind(rtof_ops(inverse=(i in second)), a, b, t))
            elif mode == 'rtof_ccx':
                out.append(('ccx', a, b, t))
            elif mode == 'rtof_decomp':
                out.extend(bind(textbook_toffoli_ops(), a, b, t))
            else:
                raise ValueError(mode)
        else:
            raise ValueError(g)
    return out, pairs

# ---- QASM emit / parse -----------------------------------------------------

def _angle_tex(theta):
    """Format theta as an OpenQASM expression in units of pi over a power of two."""
    if abs(theta) < 1e-15:
        return '0'
    sign = '-' if theta < 0 else ''
    ratio = abs(theta) / math.pi
    for den in range(1, 4097):
        num = int(round(ratio * den))
        if abs(ratio * den - num) < 1e-12:
            if num == 0:
                return '0'
            if den == 1:
                return f'{sign}pi' if num == 1 else f'{sign}{num}*pi'
            if num == 1:
                return f'{sign}pi/{den}'
            return f'{sign}{num}*pi/{den}'
    return repr(float(theta))

def emit_op(o):
    tag = o[0]
    if tag == 'x':
        return f'x {o[1]};'
    if tag == 'h':
        return f'h {o[1]};'
    if tag == 't':
        return f't {o[1]};'
    if tag == 'tdg':
        return f'tdg {o[1]};'
    if tag == 's':
        return f's {o[1]};'
    if tag == 'sdg':
        return f'sdg {o[1]};'
    if tag == 'ry':
        return f'ry({_angle_tex(o[1])}) {o[2]};'
    if tag == 'u':  # u(theta,phi,lam)
        return f'U({_angle_tex(o[1])}, {_angle_tex(o[2])}, {_angle_tex(o[3])}) {o[4]};'
    if tag == 'cx':
        return f'cx {o[1]}, {o[2]};'
    if tag == 'ccx':
        return f'ccx {o[1]}, {o[2]}, {o[3]};'
    if tag == 'cp':
        return f'cp({_angle_tex(o[1])}) {o[2]}, {o[3]};'
    if tag == 'measure':
        return f'measure {o[1]} -> {o[2]};'
    if tag == 'if_u':
        # classically controlled U(0,0,lam) as in Gidney's factor21.qasm
        return f'if ({o[1]} == 1) U({_angle_tex(o[2])}, {_angle_tex(o[3])}, {_angle_tex(o[4])}) {o[5]};'
    if tag == 'barrier':
        return f'// {o[1]}'
    if tag == 'comment':
        return f'// {o[1]}'
    raise ValueError(o)

def emit_qasm(qregs, cregs, ops, header_comments):
    lines = ['OPENQASM 2.0;', 'include "qelib1.inc";']
    for c in header_comments:
        lines.append(f'// {c}')
    for name, n in qregs:
        lines.append(f'qreg {name}[{n}];')
    for name, n in cregs:
        lines.append(f'creg {name}[{n}];')
    for o in ops:
        lines.append(emit_op(o))
    return '\n'.join(lines) + '\n'

def oneq_qregs(names):
    return [(n, 1) for n in names]

# Angle parser for OpenQASM-style expressions used here.
_NUM = r'(?:[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)'
def parse_angle(s):
    s = s.strip().replace(' ', '')
    if s == '0':
        return 0.0
    # -? [k*] pi [/d]  or  -?k*pi/d
    m = re.fullmatch(r'(-)?(?:(\d+)\*)?pi(?:/(\d+))?', s)
    if m:
        sign = -1 if m.group(1) else 1
        num = int(m.group(2)) if m.group(2) else 1
        den = int(m.group(3)) if m.group(3) else 1
        return sign * num * math.pi / den
    return float(eval(s, {'__builtins__': {}}, {'pi': math.pi}))

def parse_qasm(text_or_path):
    """Parse a restricted OpenQASM 2 subset. Returns dict with names, ops, qregs, cregs.
    Each qreg name[1] is treated as a single qubit named `name` (Gidney style).
    name[k] with k>1 is qubits name[0].. as 'name[0]' etc. We only use [1] qregs.
    """
    if os.path.exists(text_or_path) and '\n' not in text_or_path[:80]:
        text = open(text_or_path).read()
        path = text_or_path
    else:
        text, path = text_or_path, None
    qregs, cregs, ops = [], [], []
    qubit_order = []
    for raw in text.splitlines():
        ln = raw.strip()
        if not ln or ln.startswith('OPENQASM') or ln.startswith('include') or ln.startswith('//'):
            # keep block comments that tag sections
            if ln.startswith('// BLOCK') or ln.startswith('// block') or ln.startswith('// SECTION'):
                ops.append(('comment', ln[3:].strip()))
            continue
        if ln.startswith('qreg '):
            m = re.match(r'qreg (\w+)\[(\d+)\];', ln)
            qregs.append((m.group(1), int(m.group(2))))
            n = int(m.group(2))
            if n == 1:
                qubit_order.append(m.group(1))
            else:
                qubit_order.extend(f'{m.group(1)}[{i}]' for i in range(n))
            continue
        if ln.startswith('creg '):
            m = re.match(r'creg (\w+)\[(\d+)\];', ln)
            cregs.append((m.group(1), int(m.group(2))))
            continue
        m = re.match(r'(x|h|t|tdg|s|sdg) (\w+);', ln)
        if m:
            ops.append((m.group(1), m.group(2))); continue
        m = re.match(r'ry\(([^)]+)\) (\w+);', ln)
        if m:
            ops.append(('ry', parse_angle(m.group(1)), m.group(2))); continue
        m = re.match(r'U\(([^,]+),([^,]+),([^)]+)\) (\w+);', ln)
        if m:
            ops.append(('u', parse_angle(m.group(1)), parse_angle(m.group(2)), parse_angle(m.group(3)), m.group(4))); continue
        m = re.match(r'cx (\w+), (\w+);', ln)
        if m:
            ops.append(('cx', m.group(1), m.group(2))); continue
        m = re.match(r'ccx (\w+), (\w+), (\w+);', ln)
        if m:
            ops.append(('ccx', m.group(1), m.group(2), m.group(3))); continue
        m = re.match(r'cp\(([^)]+)\) (\w+), (\w+);', ln)
        if m:
            ops.append(('cp', parse_angle(m.group(1)), m.group(2), m.group(3))); continue
        m = re.match(r'measure (\w+) -> (\w+);', ln)
        if m:
            ops.append(('measure', m.group(1), m.group(2))); continue
        m = re.match(r'if \((\w+) == 1\) U\(([^,]+),([^,]+),([^)]+)\) (\w+);', ln)
        if m:
            ops.append(('if_u', m.group(1), parse_angle(m.group(2)), parse_angle(m.group(3)), parse_angle(m.group(4)), m.group(5))); continue
        raise ValueError(f'unparsed QASM line: {ln!r} in {path}')
    return {'path': path, 'qregs': qregs, 'cregs': cregs, 'ops': ops, 'qubit_order': qubit_order}

def to_deferred(ops):
    """Replace mid-circuit measure + classically controlled U(0,0,lam) with
    a quantum CP(lam) from the measured qubit to the target, postponing
    all measurements. Equivalent for the final computational-basis
    distribution of those bits (deferred measurement).
    measure q -> c   followed later by  if (c == 1) U(0,0,lam) t
    becomes          cp(lam) q, t      (and one terminal measure).
    """
    meas = {}  # creg -> qubit
    out = []
    terminal = []
    for o in ops:
        if o[0] == 'measure':
            meas[o[2]] = o[1]
            terminal.append(o)
        elif o[0] == 'if_u':
            c, th, ph, lam, t = o[1], o[2], o[3], o[4], o[5]
            if c not in meas:
                raise ValueError(f'if on unknown creg {c}')
            if abs(th) > 1e-15 or abs(ph) > 1e-15:
                raise ValueError('only U(0,0,lam) feedforward is supported')
            out.append(('cp', lam, meas[c], t))
        else:
            out.append(o)
    return out + terminal

# Two-qubit quantum gates in this subset (classically controlled 1q U is not 2q).
TWO_Q = {'cx', 'cp', 'cz', 'cy', 'ch', 'swap', 'crz', 'crx', 'cry', 'cu', 'cu1', 'cu3'}
# ccx is 3q; counted separately, not as one 2q gate.

def count_2q_ops(ops, include_ccx_as=None):
    n_cx = sum(1 for o in ops if o[0] == 'cx')
    n_cp = sum(1 for o in ops if o[0] == 'cp')
    n_ccx = sum(1 for o in ops if o[0] == 'ccx')
    n_other2q = sum(1 for o in ops if o[0] in TWO_Q and o[0] not in ('cx', 'cp'))
    n_if_u = sum(1 for o in ops if o[0] == 'if_u')
    n_2q = n_cx + n_cp + n_other2q
    if include_ccx_as:
        n_2q += include_ccx_as * n_ccx
    return {'cx': n_cx, 'cp': n_cp, 'other_2q': n_other2q, 'ccx': n_ccx,
            'if_u_classical_1q': n_if_u, 'quantum_2q': n_cx + n_cp + n_other2q}
