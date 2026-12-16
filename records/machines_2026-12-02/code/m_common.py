"""Shared helpers for the Dec 2 machine-by-machine Shor-21 section (computer work only; nothing submitted).
Circuit: A1 = the current conditional x4 mod 21 block (41 Toffoli + 19 CNOT + 8 X; 265 CNOT-equivalent at 6 per
Toffoli), gate list read from research/shor21_2026-12-01/data/s4_dontcare_search_run1.json ['best_circuit'].
Lines 0..4 = value bits v0..v4 (little-endian), line 5 = control."""
import json, hashlib, math
import numpy as np
from qiskit import QuantumCircuit
R='/workspace/eternity-qjr/research/shor21_2026-12-01/'
A1_FILE=R+'data/s4_dontcare_search_run1.json'
A1_SHA='0fd74ae8fbbd88b981df155eab92ee145431cdf17641174cd60947db6d6709c7'
SEEDS=[1,2,3,4,5,6,7,8]
INPUTS=[(c,v) for c in (0,1) for v in range(21)]

def load_a1():
    raw=open(A1_FILE,'rb').read(); sha=hashlib.sha256(raw).hexdigest()
    assert sha==A1_SHA, f'A1 source hash changed: {sha}'
    gates=[(g,tuple(q)) for g,q in json.loads(raw)['best_circuit']]
    return gates

def block_circuit(gates, measure=True):
    qc=QuantumCircuit(6, name='A1_cx4mod21')
    for g,q in gates:
        getattr(qc, g)(*q)
    if measure: qc.measure_all()
    return qc

def classical(gates, x):
    b=[(x>>i)&1 for i in range(6)]
    for g,q in gates:
        if g=='x': b[q[0]]^=1
        elif g=='cx': b[q[1]]^=b[q[0]]
        else: b[q[2]]^=b[q[0]]&b[q[1]]
    return sum(v<<i for i,v in enumerate(b))

def expected(c,v):
    return (((4*v)%21) if c else v) | (c<<5)

def counts_2q(qc):
    return sum(1 for ci in qc.data if ci.operation.num_qubits==2 and ci.operation.name not in ('barrier',))

def depth_all(qc):
    return qc.depth(lambda ci: ci.operation.name not in ('barrier',))

def depth_2q(qc):
    return qc.depth(lambda ci: ci.operation.num_qubits==2 and ci.operation.name!='barrier')

def active_qubits(qc):
    s=set()
    for ci in qc.data:
        if ci.operation.name=='barrier': continue
        for q in ci.qubits: s.add(qc.find_bit(q).index)
    return sorted(s)

def proc_fid_idle(t,T1,T2):
    """Process fidelity of an idle period t under amplitude damping (T1) + dephasing (T2): (1+e^{-t/T1}+2e^{-t/T2})/4."""
    if t<=0: return 1.0
    T2=min(T2,2*T1)
    return (1+math.exp(-t/T1)+2*math.exp(-t/T2))/4
