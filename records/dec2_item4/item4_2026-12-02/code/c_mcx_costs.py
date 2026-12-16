"""Item 4 part C: native two-qubit cost of a k-control NOT, ancilla-free, all-to-all, from Qiskit's own synthesis
(transpile to {cx,u}, optimization_level 3). MEASURED (of Qiskit's synthesis; not proven optimal). Also Toffoli pair stats."""
import json, collections, qiskit
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import MCXGate
out={'qiskit':qiskit.__version__,'cx_per_k_control_not':{}}
for k in range(1,7):
    qc=QuantumCircuit(k+1); qc.append(MCXGate(k),list(range(k+1)))
    t=transpile(qc,basis_gates=['cx','u'],optimization_level=3,seed_transpiler=7)
    out['cx_per_k_control_not'][k]=t.count_ops().get('cx',0)
A1F='/workspace/eternity-qjr/research/shor21_2026-12-01/data/s4_dontcare_search_run1.json'
a1=[(g,tuple(q)) for g,q in json.load(open(A1F))['best_circuit']]
pairs=collections.Counter(tuple(sorted(q[:2])) for g,q in a1 if g=='ccx')
tg=collections.Counter(q[2] for g,q in a1 if g=='ccx')
out['A1_toffoli_control_pairs']={f'{a},{b}':n for (a,b),n in sorted(pairs.items())}
out['A1_toffoli_targets']={str(k):v for k,v in sorted(tg.items())}
out['A1_toffolis_using_control_line5']=sum(1 for g,q in a1 if g=='ccx' and 5 in q[:2])
json.dump(out,open('data/c_mcx_costs.json','w'),indent=1); print(json.dumps(out,indent=1))
