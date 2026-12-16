# timing only; prints no statistic
import sys, os, json, time
sys.path.insert(0,os.path.dirname(__file__))
from common import *
from qiskit import qasm2, transpile
from qiskit.transpiler import CouplingMap
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error
D=os.path.join(HERE,'..','data','qasm_variants')
props=json.load(open(os.path.join(HERE,'..','sources','heron_properties_fetched_2026-12-04.json')))
cm=CouplingMap(props['ibm_fez']['coupling_map']); cm.make_symmetric()
s=open(f'{D}/base2_mcm.qasm').read().split('// SECTION iqft')[0]
qc=qasm2.loads(s,custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
a2a=transpile(qc,basis_gates=['cx','rz','sx','x'],optimization_level=0)
her=transpile(qc,coupling_map=cm,basis_gates=['cz','rz','sx','x'],optimization_level=2,seed_transpiler=2026)
print('a2a ops',dict(a2a.count_ops()))
for name,c,g2 in [('a2a',a2a,'cx'),('heron',her,'cz')]:
    nm=NoiseModel(); nm.add_all_qubit_quantum_error(depolarizing_error(1e-3,2),[g2]); nm.add_all_qubit_quantum_error(depolarizing_error(3.1e-4,1),['sx','x'])
    c=c.copy()
    if name=='heron':
        lay=c.layout.final_index_layout(); exp=[lay[qc.find_bit(qc.qregs[5+k][0]).index] for k in range(10)]
    else: exp=[qc.find_bit(qc.qregs[5+k][0]).index for k in range(10)]
    c.save_density_matrix(qubits=exp,label='rho')
    for th in (2,3):
        sim=AerSimulator(method='statevector',noise_model=nm,max_parallel_threads=th,max_parallel_shots=1)
        tc=transpile(c,sim,optimization_level=0)
        t=time.time(); r=sim.run(tc,shots=60,seed_simulator=7).result(); dt=time.time()-t
        print(name,'threads',th,'sec/shot',round(dt/60,4),'nqubits',c.num_qubits,flush=True)
