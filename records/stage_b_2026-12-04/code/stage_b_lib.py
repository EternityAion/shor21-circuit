"""Stage B (MODELED) pipeline. See ../STAGE_B_PREREG_2026-12-04.md."""
import sys, os, json, re, time, math
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from qiskit import qasm2, transpile, QuantumCircuit
from qiskit.transpiler import CouplingMap
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error
D=os.path.join(HERE,'..','data','qasm_variants')
PROPS=json.load(open(os.path.join(HERE,'..','sources','heron_properties_fetched_2026-12-04.json')))
FEZ=PROPS['ibm_fez']
P1=FEZ['median_sx_error']; E01=FEZ['median_prob_meas1_prep0']; E10=FEZ['median_prob_meas0_prep1']
CM=CouplingMap(FEZ['coupling_map']); CM.make_symmetric()
SEED_T=2026
def load(v,part=None):
    s=open(f'{D}/{v}.qasm').read()
    if part=='pre': s=s.split('// SECTION iqft')[0]+'\n'
    return qasm2.loads(s,custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
def iqft_lines(v):
    s=open(f'{D}/{v}.qasm').read().split('// SECTION iqft')[1]
    return [l.strip() for l in s.split('\n') if l.strip() and not l.strip().startswith('//')]
def compact(tq, keep_meas=False):
    used=sorted({tq.find_bit(q).index for ins in tq.data for q in ins.qubits})
    idx={p:i for i,p in enumerate(used)}
    nc=QuantumCircuit(len(used)); measmap={}
    for ins in tq.data:
        qs=[idx[tq.find_bit(q).index] for q in ins.qubits]
        if ins.operation.name=='measure':
            measmap[tq.find_bit(ins.clbits[0]).index]=qs[0]; continue
        if ins.operation.name=='barrier': continue
        nc.append(ins.operation,qs)
    return nc, idx, used, measmap
def build(base,version,layout):
    """returns dict: circ (compact, no measurement), expq (compact idx of exp0..9 at end), mode ('mcm'|'deferred_channel'|'deferred_diag'), n2q, info"""
    v=f'base{base}_{version}'
    if layout=='a2a':
        qc=load(v,'pre')   # mcm and deferred share the pre-IQFT part; IQFT applied as exact channel
        tq=transpile(qc,basis_gates=['cx','rz','sx','x'],optimization_level=0)
        nc,idx,used,_=compact(tq)
        # opt0 keeps virtual order; compact may drop nothing (all 15 used)
        expq=[idx[qc.find_bit(qc.qregs[5+k][0]).index] for k in range(10)]
        n2q_pre=tq.count_ops().get('cx',0)
        mode='mcm' if version=='mcm' else 'deferred_channel'
        n2q=n2q_pre+(45 if version=='deferred' else 0)
        return dict(circ=nc,expq=expq,mode=mode,n2q=n2q,g2='cx',ops=dict(tq.count_ops()),iqft=iqft_lines(v),v=v)
    if version=='mcm':
        qc=load(v,'pre')
        tq=transpile(qc,coupling_map=CM,basis_gates=['cz','rz','sx','x'],optimization_level=2,seed_transpiler=SEED_T)
        fin=tq.layout.final_index_layout()
        nc,idx,used,_=compact(tq)
        expq=[idx[fin[qc.find_bit(qc.qregs[5+k][0]).index]] for k in range(10)]
        return dict(circ=nc,expq=expq,mode='mcm',n2q=tq.count_ops().get('cz',0),g2='cz',ops=dict(tq.count_ops()),iqft=iqft_lines(v),v=v,phys=used)
    qc=load(v)
    tq=transpile(qc,coupling_map=CM,basis_gates=['cz','rz','sx','x'],optimization_level=2,seed_transpiler=SEED_T)
    # check measurements are final on their qubits
    last={}
    for i,ins in enumerate(tq.data):
        for q in ins.qubits: last.setdefault(tq.find_bit(q).index,[]).append(ins.operation.name)
    for q,l in last.items():
        if 'measure' in l: assert l[-1]=='measure' and l.count('measure')==1,(q,l[-3:])
    nc,idx,used,measmap=compact(tq)
    expq=[measmap[k] for k in range(10)]
    return dict(circ=nc,expq=expq,mode='deferred_diag',n2q=tq.count_ops().get('cz',0),g2='cz',ops=dict(tq.count_ops()),iqft=None,v=v,phys=used)
def noise_model(p2,g2,p1=P1):
    nm=NoiseModel()
    if p2>0: nm.add_all_qubit_quantum_error(depolarizing_error(p2,2),[g2])
    if p1>0: nm.add_all_qubit_quantum_error(depolarizing_error(p1,1),['sx','x'])
    return nm
# ---------- reduced state of exp register, index bit k = exp_k
def rho_exp(psi,n,expq):
    t=np.asarray(psi).reshape((2,)*n)           # axis a <-> qubit n-1-a
    ax=[n-1-q for q in reversed(expq)]           # exp9..exp0 first -> flattened MSB = exp9
    rest=[a for a in range(n) if a not in ax]
    A=np.transpose(t,ax+rest).reshape(1024,-1)
    return A@A.conj().T
def probs_exp(psi,n,expq):
    t=np.abs(np.asarray(psi).reshape((2,)*n))**2
    ax=[n-1-q for q in reversed(expq)]; rest=tuple(a for a in range(n) if a not in ax)
    return np.transpose(t.sum(axis=rest) if rest else t, np.argsort(np.argsort(ax))[np.argsort(np.argsort(ax))*0+np.arange(10)] if False else None) if False else _marg(t,ax,rest)
def _marg(t,ax,rest):
    m=t.sum(axis=rest) if rest else t
    kept=[a for a in range(t.ndim) if a in ax]   # ascending axes order after sum
    order=[kept.index(a) for a in ax]
    return np.transpose(m,order).reshape(1024)
# ---------- channels on density matrices (index bit j = qubit j, n qubits)
H2=np.array([[1,1],[1,-1]])/np.sqrt(2)
def _op1(rho,n,q,U):
    t=rho.reshape((2,)*(2*n)); a=n-1-q
    t=np.moveaxis(np.tensordot(U,t,axes=([1],[a])),0,a)
    t=np.moveaxis(np.tensordot(U.conj(),t,axes=([1],[n+a])),0,n+a)
    return t.reshape(2**n,2**n)
def _depol1(rho,n,q,p):
    if p==0: return rho
    t=rho.reshape((2,)*(2*n)); a=n-1-q
    tr=np.trace(t,axis1=a,axis2=n+a)               # removes both axes
    mixed=np.multiply.outer(np.eye(2)/2,tr)        # axes: (a_row,a_col, rest...)
    rest_axes=[x for x in range(2*n) if x not in (a,n+a)]
    mixed=np.moveaxis(mixed,[0,1],[a,n+a]) if True else mixed
    return ((1-p)*t+p*mixed).reshape(2**n,2**n)
def _depol2(rho,n,q1,q2,p):
    if p==0: return rho
    t=rho.reshape((2,)*(2*n)); a,b=n-1-q1,n-1-q2
    tgt=[a,b,n+a,n+b]
    u=np.moveaxis(t,tgt,[0,1,2,3])                 # (ar,br,ac,bc,rest)
    tr=np.einsum('ijij...->...',u)
    mixed=np.multiply.outer(np.eye(4).reshape(2,2,2,2)/4,tr)   # (ar,br,ac,bc,rest)
    mixed=np.moveaxis(mixed,[0,1,2,3],tgt)
    return ((1-p)*t+p*mixed).reshape(2**n,2**n)
def _cp(rho,n,c,tg,th):
    idx=np.arange(2**n); ph=np.where(((idx>>c)&1)&((idx>>tg)&1),np.exp(1j*th),1.0)
    return ph[:,None]*rho*ph.conj()[None,:]
def readout(P,e01=E01,e10=E10):
    t=P.reshape((2,)*10); C=np.array([[1-e01,e10],[e01,1-e10]])   # C[m,a]
    for a in range(10): t=np.moveaxis(np.tensordot(C,t,axes=([1],[a])),0,a)
    return t.reshape(1024)
def parse_theta(s): return eval(s.replace('pi','np.pi'))
def deferred_channel(rho,lines,p1,p2,e01,e10):
    n=10
    for l in lines:
        m=re.match(r'h exp(\d);',l)
        if m: q=int(m.group(1)); rho=_op1(rho,n,q,H2); rho=_depol1(rho,n,q,p1); continue
        m=re.match(r'cp\(([^)]+)\) exp(\d), exp(\d);',l)
        if m: c,tg=int(m.group(2)),int(m.group(3)); rho=_cp(rho,n,c,tg,parse_theta(m.group(1))); rho=_depol2(rho,n,c,tg,p2); continue
        if l.startswith('measure'): continue
        raise ValueError(l)
    P=np.real(np.diag(rho)).copy()
    return readout(P,e01,e10)
def mcm_channel(rho,lines,p1,e01,e10):
    """exact semiclassical IQFT: steps exp9..exp0: h (+p1), measure, recorded bit (readout flip) drives later phases."""
    steps=[]; cur=None
    for l in lines:
        m=re.match(r'h exp(\d);',l)
        if m: cur={'q':int(m.group(1)),'ph':[]}; steps.append(cur); continue
        m=re.match(r'if \(m_exp(\d) == 1\) U\(0, 0, ([^)]+)\) exp(\d);',l)
        if m: assert int(m.group(1))==cur['q']; cur['ph'].append((int(m.group(3)),parse_theta(m.group(2)))); continue
        if l.startswith('measure'): continue
        raise ValueError(l)
    assert [s['q'] for s in steps]==list(range(9,-1,-1))
    out=np.zeros(1024)
    W=np.array([[1-e01,e10],[e01,1-e10]])  # W[m,a]
    def rec(r,k,yacc):
        n=k+1; s=steps[9-k]
        r=_op1(r,n,k,H2); 
        h=2**k
        R0=r[:h,:h]; R1=r[h:,h:]
        if p1: R0,R1=(1-p1)*R0+p1/2*(R0+R1),(1-p1)*R1+p1/2*(R0+R1)
        for mbit in (0,1):
            rm=W[mbit,0]*R0+W[mbit,1]*R1
            y=yacc|(mbit<<k)
            if k==0: out[y]+=np.real(rm[0,0]); continue
            if mbit:
                idx=np.arange(h); ph=np.ones(h,complex)
                for (j,th) in s['ph']: ph*=np.where((idx>>j)&1,np.exp(1j*th),1.0)
                rm=ph[:,None]*rm*ph.conj()[None,:]
            rec(rm,k-1,y)
    rec(rho,9,0)
    return out
