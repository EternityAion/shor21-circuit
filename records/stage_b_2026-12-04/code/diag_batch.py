import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import *
z=np.load('../data/runs/a2a_pre_base2_p2_0.001.npz'); Pm=z['mcm']
print('stored batch lobes',np.round(Pm[:6,LOBE].sum(1),4))
b=build(2,'mcm','a2a'); c=b['circ'].copy(); c.save_statevector(label='psi',pershot=True)
for seed,sh in ((20000,100),(20001,100),(777001,100)):
    sim=AerSimulator(method='statevector',noise_model=noise_model(1e-3,'cx'),max_parallel_threads=3,max_parallel_shots=3,seed_simulator=seed)
    rho=0
    for s in sim.run(c,shots=sh).result().data()['psi']: rho=rho+rho_exp(np.asarray(s),15,b['expq'])
    P=mcm_channel(rho/sh,b['iqft'],P1,E01,E10)[BR]; print(seed,sh,'lobe',round(P[LOBE].sum(),4),flush=True)
