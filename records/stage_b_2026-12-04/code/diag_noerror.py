import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import *
from qiskit.quantum_info import Statevector
b=build(2,'mcm','a2a'); c0=b['circ']; ideal_psi=Statevector(c0).data
c=c0.copy(); c.save_statevector(label='psi',pershot=True)
sim=AerSimulator(method='statevector',noise_model=noise_model(1e-3,'cx'),max_parallel_threads=1,max_parallel_shots=1,seed_simulator=4242)
ps=sim.run(c,shots=300).result().data()['psi']
F=np.array([abs(np.vdot(ideal_psi,np.asarray(s)))**2 for s in ps])
ops=b['ops']; n1=ops['sx']+ops['x']
print('frac F>0.999',(F>0.999).mean(),'analytic P(no err)',(1-1e-3*15/16)**2171*(1-P1*3/4)**n1,'mean F',F.mean())
