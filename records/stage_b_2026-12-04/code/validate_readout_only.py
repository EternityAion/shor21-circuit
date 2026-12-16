import sys, os, json, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import *
from qiskit_aer.noise import ReadoutError
from qiskit.quantum_info import Statevector
mode=sys.argv[1]
qc=load('base2_mcm'); tq=transpile(qc,basis_gates=['cx','rz','sx','x'],optimization_level=0)
nm=NoiseModel()
if mode in('ro','both'): nm.add_all_qubit_readout_error(ReadoutError([[1-E01,E01],[E10,1-E10]]))
p1=0.02 if mode in ('p1','both') else 0
if p1: nm.add_all_qubit_quantum_error(depolarizing_error(p1,1),['sx','x'])
sim=AerSimulator(method='statevector',noise_model=nm,max_parallel_threads=1,max_parallel_shots=1,seed_simulator=99)
cnt=sim.run(tq,shots=4000).result().get_counts(); h=counts_to_hist(cnt,True); n=h.sum()
# pipeline: only exact when p1 acts only in IQFT; here p1 also acts in pre-part, so for p1 mode use trajectories
b=build(2,'mcm','a2a')
if p1==0:
    psi=Statevector(b['circ']).data; r=rho_exp(psi,15,b['expq'])
    P=mcm_channel(r,b['iqft'],0,E01,E10)[BR]
else:
    c=b['circ'].copy(); c.save_statevector(label='psi',pershot=True)
    s2=AerSimulator(method='statevector',noise_model=noise_model(0,'cx',p1=p1),max_parallel_threads=1,max_parallel_shots=1,seed_simulator=5)
    rho=0; NS=400
    for s in s2.run(c,shots=NS).result().data()['psi']: rho=rho+rho_exp(np.asarray(s),15,b['expq'])
    P=mcm_channel(rho/NS,b['iqft'],p1,E01 if mode=='both' else 0,E10 if mode=='both' else 0)[BR]
Ln=h[LOBE].sum()/n; Rn=h[R6].sum()/n
print(mode,'aer lobe',Ln,'+-',math.sqrt(Ln*(1-Ln)/n),'pipe',P[LOBE].sum(),'| aer r6',Rn,'+-',math.sqrt(Rn*(1-Rn)/n),'pipe',P[R6].sum(),'TV',0.5*np.abs(h/n-P).sum())
