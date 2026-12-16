"""Small reversible/state-vector toolkit for the Shor-21 plan (Q, 2026-11-30).
Pure numpy. No vendor calls."""
import re, numpy as np

def parse_qasm(path):
    """Return (qubit_names, gates) for Gidney's factor21.qasm.
    gates: list of (name, qubits tuple, param) ; 'meas' and 'cphase_ff' for the semiclassical QFT."""
    names=[]; gates=[]
    for line in open(path):
        line=line.strip()
        if not line or line.startswith(('OPENQASM','include','creg')): continue
        m=re.match(r'qreg (\w+)\[1\];',line)
        if m: names.append(m.group(1)); continue
        m=re.match(r'if \(m_(\w+) == 1\) U\(0, 0, pi/(\d+)\) (\w+);',line)
        if m: gates.append(('cphase_ff',(m.group(1),m.group(3)),np.pi/int(m.group(2)))); continue
        m=re.match(r'measure (\w+) -> m_\w+;',line)
        if m: gates.append(('meas',(m.group(1),),None)); continue
        m=re.match(r'(x|h|cx|ccx) ([\w, ]+);',line)
        if m: gates.append((m.group(1),tuple(q.strip() for q in m.group(2).split(',')),None)); continue
        raise ValueError(line)
    return names,gates

def apply_classical(bits, gate):
    """bits: dict name->0/1 (or np arrays). In-place classical action of x/cx/ccx."""
    g,q,_=gate
    if g=='x': bits[q[0]]^=1
    elif g=='cx': bits[q[1]]^=bits[q[0]]
    elif g=='ccx': bits[q[2]]^=bits[q[0]]&bits[q[1]]
    else: raise ValueError(g)

def run_classical(gates, bits):
    for gt in gates: apply_classical(bits,gt)
    return bits

class SV:
    """State vector over named qubits; qubit k <-> bit k of the index."""
    def __init__(self,names):
        self.names=list(names); self.idx={n:i for i,n in enumerate(names)}
        self.n=len(names); self.psi=np.zeros(2**self.n,complex); self.psi[0]=1
        self.ar=np.arange(2**self.n)
    def bit(self,q): return (self.ar>>self.idx[q])&1
    def perm(self, gate):
        g,q,_=gate; ar=self.ar
        if g=='x': m=1<<self.idx[q[0]]; src=ar^m
        elif g=='cx': m=1<<self.idx[q[1]]; src=np.where(self.bit(q[0])==1,ar^m,ar)
        elif g=='ccx': m=1<<self.idx[q[2]]; src=np.where((self.bit(q[0])&self.bit(q[1]))==1,ar^m,ar)
        self.psi=self.psi[src]
    def h(self,q):
        m=1<<self.idx[q]; b=self.bit(q); p=self.psi; pf=p[self.ar^m]
        self.psi=np.where(b==0,(p+pf)/np.sqrt(2),(pf-p)/np.sqrt(2))
    def phase(self,mask_bits,theta):
        sel=np.ones(2**self.n,bool)
        for q in mask_bits: sel&=self.bit(q)==1
        self.psi=np.where(sel,self.psi*np.exp(1j*theta),self.psi)
    def apply(self,gate):
        g=gate[0]
        if g in('x','cx','ccx'): self.perm(gate)
        elif g=='h': self.h(gate[1][0])
        elif g=='cphase_ff': self.phase(gate[1],gate[2])   # deferred-measurement equivalent
        elif g=='meas': pass                                 # measure at end (deferred)
        else: raise ValueError(g)
    def marginal(self,qs):
        p=np.abs(self.psi)**2; out=np.zeros(2**len(qs))
        key=np.zeros(2**self.n,int)
        for j,q in enumerate(qs): key|=self.bit(q)<<j
        np.add.at(out,key,p); return out
