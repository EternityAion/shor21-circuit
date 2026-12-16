"""Follow-up (Dec 2, 2026, t1158u item 4): FULL-UNITARY checks on the whole 6-qubit space (64x64), incl. phases.
A1 has no ancilla; its only 'helper' is the control line (exp_k), which Gidney's block uses as scratch.
Checks (Qiskit Operator, exact matrices):
 U1  Operator(A1) == Operator(Gidney x4 block), exactly (no global phase allowed).
 U2  A1 on the 42 specified basis states: maps |c,v> -> |c, c?4v mod 21:v>, amplitude exactly 1 (phase 0), control restored.
 U3  A2-compiled A1 (Helios: SW5 + relative-phase pairs), and SW5-only and cx6 compiles: full 64x64 equivalence to A1
     up to one global phase; also report the 42-case check (rule R1) separately.
 U4  Reverse of A1 equals x16 on the 42 cases; Operator(rev A1) == Operator(A1)^dagger.
 U5  One-clean-ancilla search output: ancilla line untouched (7 lines, ancilla in |0> -> |0>) via Operator on 128 dims.
MEASURED."""
import sys, json, numpy as np
sys.path.insert(0,'/workspace/eternity-qjr/shor21/item4_2026-12-02/s5run/code')
import os; os.chdir('/workspace/eternity-qjr/shor21/item4_2026-12-02/s5run/code')
from s4_native_compile import expand
from s4_common import block_x4
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from qiskit.circuit.library import UnitaryGate
R='/workspace/eternity-qjr/research/shor21_2026-12-01/data/'
a1=[(g,tuple(q)) for g,q in json.load(open(R+'s4_dontcare_search_run1.json'))['best_circuit']]
anc=json.load(open(R+'s4_dontcare_search_anc_run1.json'))
gid=block_x4()
def qc_nct(c,n=6):
    qc=QuantumCircuit(n)
    for g,q in c: getattr(qc,g)(*q)
    return qc
def qc_native(c,mode,n=6):
    ops,_=expand(c,mode); qc=QuantumCircuit(n)
    for o in ops:
        if o[0]=='u1': qc.append(UnitaryGate(o[1]),[o[2]])
        else: qc.append(UnitaryGate(o[1]).control(1),[o[2],o[3]])
    return qc
def M(qc): return Operator(qc).data   # qiskit little-endian: qubit k <-> bit k (same as our convention)
out={}
UA=M(qc_nct(a1)); UG=M(qc_nct(gid))
out['U1_A1_equals_gidney_exact']={'max_abs_diff':float(np.abs(UA-UG).max()),'equal':bool(np.allclose(UA,UG,atol=1e-12))}
def case42(U):
    worst=0; ph=[]
    for c in (0,1):
        for v in range(21):
            x=v|(c<<5); y=(((4*v)%21) if c else v)|(c<<5)
            col=U[:,x]; amp=col[y]; worst=max(worst,1-abs(amp)); ph.append(amp)
    ph=np.array(ph); rel=float(np.abs(ph/ph[0]-1).max())
    return {'max_amplitude_loss':float(worst),'max_relative_phase_dev':rel,'global_phase_rad':float(np.angle(ph[0]))}
out['U2_A1_42cases']=case42(UA)
def eq_up_to_global(U,V):
    k=np.unravel_index(np.argmax(np.abs(V)),V.shape); g=U[k]/V[k]
    return float(np.abs(U-g*V).max()), float(np.angle(g)), float(abs(abs(g)-1))
for mode in ('rp','sw5','cx6'):
    UC=M(qc_native(a1,mode)); d,gp,mag=eq_up_to_global(UC,UA)
    out[f'U3_{mode}_vs_A1_full64']={'max_abs_diff_after_global_phase':d,'global_phase_rad':gp,'equivalent':bool(d<1e-9),
                                     'is_unitary':bool(np.allclose(UC.conj().T@UC,np.eye(64),atol=1e-10)),'42cases':case42(UC)}
UR=M(qc_nct(a1[::-1]))
ok16=all(np.isclose(abs(UR[((16*v)%21)|32, v|32]),1) for v in range(21))
out['U4_reverse']={'x16_on_42':bool(ok16 and all(np.isclose(abs(UR[v,v]),1) for v in range(21))),'rev_is_dagger':bool(np.allclose(UR,UA.conj().T))}
ca=[(g,tuple(q)) for g,q in anc['best_circuit']]
U7=M(qc_nct(ca,7))
anc_clean=all(abs(U7[:,x]).argmax()<64 for x in range(64))   # inputs with ancilla=0 stay in ancilla=0 subspace
out['U5_ancilla_variant']={'ancilla_line_used':any(6 in q for _,q in ca),'ancilla_returns_0_for_all_64_inputs':bool(anc_clean),
   'restricted_equals_gidney':bool(np.allclose(U7[:64,:64],UG))}
json.dump(out,open('/workspace/eternity-qjr/shor21/item4_followup_2026-12-02/data/e_full_unitary_check.json','w'),indent=1)
print(json.dumps(out,indent=1))
