# timing only; prints no statistic
import sys, os, json, time
sys.path.insert(0,os.path.dirname(__file__))
from common import *
from qiskit import qasm2, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error
D=os.path.join(HERE,'..','data','qasm_variants')
s=open(f'{D}/base2_mcm.qasm').read().split('// SECTION iqft')[0]
qc=qasm2.loads(s,custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
a2a=transpile(qc,basis_gates=['cx','rz','sx','x'],optimization_level=0)
nm=NoiseModel(); nm.add_all_qubit_quantum_error(depolarizing_error(1e-3,2),['cx']); nm.add_all_qubit_quantum_error(depolarizing_error(3.1e-4,1),['sx','x'])
exp=[qc.find_bit(qc.qregs[5+k][0]).index for k in range(10)]
for save in ('dm','sv'):
    c=a2a.copy()
    if save=='dm': c.save_density_matrix(qubits=exp,label='rho')
    else: c.save_statevector(label='psi',pershot=True)
    for th,ps in ((3,3),(4,4)):
        sim=AerSimulator(method='statevector',noise_model=nm,max_parallel_threads=th,max_parallel_shots=ps)
        t=time.time(); r=sim.run(c,shots=60,seed_simulator=7).result(); dt=time.time()-t
        print(save,'threads',th,'pshots',ps,'sec/shot',round(dt/60,4),flush=True)
