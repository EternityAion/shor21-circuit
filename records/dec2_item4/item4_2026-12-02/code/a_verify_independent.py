"""Item 4 (Dec 2, 2026) part A: independent re-check of 'our simpler circuit' (A1/A2) vs Gidney's published file.
Own QASM parser and own bit simulator (no Nov 30 helper code). Full 15-qubit state-vector check with Qiskit.
Research/simulation only. MEASURED."""
import re, json, hashlib, numpy as np
R='/workspace/eternity-qjr/research/'
QASM=R+'shor21_plan_2026-11-30/sources/factor21.qasm'
A1F=R+'shor21_2026-12-01/data/s4_dontcare_search_run1.json'
WSF=R+'shor21_plan_2026-11-30/data/s4_window_search.json'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
G=[]
for ln in open(QASM):
    ln=ln.strip()
    m=re.match(r'(x|h|cx|ccx) ([\w, ]+);',ln)
    if m: G.append((m.group(1),[q.strip() for q in m.group(2).split(',')])); continue
    if ln.startswith('measure'): G.append(('meas',[ln.split()[1]]))
    elif ln.startswith('if'): G.append(('ff',[]))
tot={k:sum(1 for g in G if g[0]==k) for k in ('x','h','cx','ccx','meas','ff')}
# arithmetic = gates after the initial H layer, before the first measurement, excluding h
first_meas=[i for i,g in enumerate(G) if g[0]=='meas'][0]
arith=[g for g in G[:first_meas] if g[0]!='h']
# first gate is x val0 (init 1); then x2 block (2 cx on exp0); then x4 block on exp1
init=arith[0]; x2=arith[1:3]; blk=arith[3:3+70]
assert init==('x',['val0']) and all('exp0' in g[1] for g in x2)
L={f'val{i}':i for i in range(5)}; L['exp1']=5
assert all(set(q)<=set(L) for _,q in blk)
gid=[(g,tuple(L[q] for q in qs)) for g,qs in blk]
def sim(c,x,nl=6):
    for g,q in c:
        if g=='x': x^=1<<q[0]
        elif g=='cx': x^=((x>>q[0])&1)<<q[1]
        else: x^=(((x>>q[0])&(x>>q[1]))&1)<<q[2]
    return x
def ok42(c): return all(sim(c,v|(k<<5))==((((4*v)%21) if k else v)|(k<<5)) for k in (0,1) for v in range(21))
def rev16(c): return all(sim(c[::-1],v|32)==((16*v)%21)|32 for v in range(21))
def cnt(c): return {k:sum(1 for g in c if g[0]==k) for k in ('x','cx','ccx')}
a1=[(g,tuple(q)) for g,q in json.load(open(A1F))['best_circuit']]
ws=[(g,tuple(q)) for g,q in json.load(open(WSF))['best_circuit']]
# check A1 equals the Nov 30 window-search block as a function on all 64 inputs
same_fn=all(sim(a1,x)==sim(ws,x) for x in range(64))
out={'sources':{'factor21.qasm':sha(QASM),'s4_dontcare_search_run1.json':sha(A1F),'s4_window_search.json':sha(WSF)},
 'gidney_file_totals':tot,
 'gidney_block':{'counts':cnt(gid),'ok_42':ok42(gid),'x16_is_reverse':rev16(gid)},
 'A1_dec1_block':{'counts':cnt(a1),'ok_42':ok42(a1),'x16_is_reverse':rev16(a1),'same_function_as_nov30_A1_on_all_64':same_fn,
                  'identical_gate_list_to_nov30_A1':a1==ws}}
# where do A1 and Gidney differ (as functions on the 22 unused codes)?
out['A1_vs_gidney_differs_on_inputs']=[x for x in range(64) if sim(a1,x)!=sim(gid,x)]
# whole-circuit counts in several conventions
nb=9
for name,c,rp in (('gidney',gid,214),('A1/A2',a1,212)):
    k=cnt(c); cx=2+nb*k['cx']; tf=nb*k['ccx']
    out[f'whole_{name}']={'qubits':15,'cnot':cx,'toffoli':tf,'entangling_6_per_toffoli':cx+6*tf,
        'helios_native_2q_sw5':cx+5*tf,'helios_native_2q_sw5_plus_rp_pairs':2+nb*rp}
# full 15-qubit Qiskit state-vector check of the A1 circuit (deferred measurement), vs the ideal Shor distribution
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
names=[f'val{i}' for i in range(5)]+[f'exp{i}' for i in range(10)]
Q={n:i for i,n in enumerate(names)}
def full(block):
    qc=QuantumCircuit(15); qc.x(Q['val0'])
    for i in range(10): qc.h(Q[f'exp{i}'])
    qc.cx(Q['exp0'],Q['val0']); qc.cx(Q['exp0'],Q['val1'])   # x2 on known input 1: xor 3
    for k in range(1,10):
        m={i:Q[f'val{i}'] for i in range(5)}; m[5]=Q[f'exp{k}']
        b=block if k%2==1 else block[::-1]                     # x4 at odd k, x16 = reverse at even k
        for g,q in b:
            qq=[m[t] for t in q]; getattr(qc,g)(*qq)
    # inverse QFT on exp register (exp0 = least significant)
    E=[Q[f'exp{i}'] for i in range(10)]
    for j in reversed(range(10)):
        for k2 in reversed(range(j+1,10)):
            qc.cp(-np.pi/2**(k2-j),E[k2],E[j])
        qc.h(E[j])
    return qc
def dist(qc):
    p=Statevector(qc).probabilities_dict(qargs=list(range(5,15)))
    v=np.zeros(1024)
    for s,pr in p.items(): v[int(s,2)]+=pr
    return v
def ideal():
    P=np.zeros(1024); xs=np.arange(1024)
    for k in set(pow(2,int(x),21) for x in xs):
        S=xs[[pow(2,int(x),21)==k for x in xs]]
        P+=np.abs(np.exp(2j*np.pi*np.outer(np.arange(1024),S)/1024).sum(1))**2/1024**2
    return P
Pi=ideal(); B=[168,169,170,171,172,173,174,850,851,852,853,854,855,856]
res={}
for name,c in (('gidney',gid),('A1',a1)):
    d=dist(full(c))
    # our textbook IQFT reads y bit-reversed relative to the exp index; try both, keep the one that matches
    br=np.array([int(format(i,'010b')[::-1],2) for i in range(1024)])
    tv=min(0.5*np.abs(d-Pi).sum(),0.5*np.abs(d[br]-Pi).sum())
    dd=d if 0.5*np.abs(d-Pi).sum()<=0.5*np.abs(d[br]-Pi).sum() else d[br]
    res[name]={'tvd_to_ideal':float(tv),'lobe_mass':float(dd[B].sum())}
out['full_15q_statevector']=res
out['ideal_lobe_mass']=float(Pi[B].sum())
json.dump(out,open('data/a_verify_independent.json','w'),indent=1)
print(json.dumps(out,indent=1))
