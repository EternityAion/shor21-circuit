import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import _depol1,_depol2,_op1,_cp,H2
import numpy as np
from qiskit.quantum_info import DensityMatrix, random_density_matrix
from qiskit_aer.noise import depolarizing_error
from qiskit import QuantumCircuit
n=4; rng=np.random.default_rng(1)
r=random_density_matrix(2**n,seed=3)
for q in range(n):
    e=depolarizing_error(0.3,1).to_quantumchannel()
    ref=r.evolve(e,qargs=[q]).data; got=_depol1(r.data,n,q,0.3); print('d1',q,np.abs(ref-got).max())
for (a,b) in [(0,1),(2,0),(3,1),(1,3)]:
    e=depolarizing_error(0.3,2).to_quantumchannel()
    ref=r.evolve(e,qargs=[a,b]).data; got=_depol2(r.data,n,a,b,0.3); print('d2',a,b,np.abs(ref-got).max())
qc=QuantumCircuit(n); qc.h(2); print('h',np.abs(r.evolve(qc).data-_op1(r.data,n,2,H2)).max())
qc=QuantumCircuit(n); qc.cp(0.7,3,1); print('cp',np.abs(r.evolve(qc).data-_cp(r.data,n,3,1,0.7)).max())
