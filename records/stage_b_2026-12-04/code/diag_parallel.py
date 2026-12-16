import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import *
mode=sys.argv[1]; ps=int(sys.argv[2]); seed=int(sys.argv[3])
b=build(2,'mcm','a2a'); c=b['circ'].copy(); c.save_statevector(label='psi',pershot=True)
sim=AerSimulator(method='statevector',noise_model=noise_model(1e-3,'cx'),max_parallel_threads=ps,max_parallel_shots=ps,seed_simulator=seed)
rho=0; N=400
for s in sim.run(c,shots=N).result().data()['psi']: rho=rho+rho_exp(np.asarray(s),15,b['expq'])
P=mcm_channel(rho/N,b['iqft'],P1,E01,E10)[BR]
print(mode,ps,seed,'lobe',P[LOBE].sum(),'r6',P[R6].sum(),flush=True)
