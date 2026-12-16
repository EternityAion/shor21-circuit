import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import *
v=sys.argv[1]
qc=load(v); tq=transpile(qc,basis_gates=['cx','rz','sx','x','cp'],optimization_level=0)
nm=NoiseModel(); nm.add_all_qubit_quantum_error(depolarizing_error(3e-3,1),['sx','x'])
sim=AerSimulator(method='statevector',noise_model=nm,max_parallel_threads=1,max_parallel_shots=1,seed_simulator=31)
cnt=sim.run(tq,shots=2000).result().get_counts(); h=counts_to_hist(cnt,True); n=h.sum(); L=h[LOBE].sum()/n
# pipeline equivalent (p2 only, no p1, no readout), 400 traj
b=build(2,'mcm','a2a'); c=b['circ'].copy(); c.save_statevector(label='psi',pershot=True)
s2=AerSimulator(method='statevector',noise_model=noise_model(0,'cx',p1=3e-3),max_parallel_threads=1,max_parallel_shots=1,seed_simulator=32)
rho=0
for s in s2.run(c,shots=400).result().data()['psi']: rho=rho+rho_exp(np.asarray(s),15,b['expq'])
rho/=400
P=(mcm_channel(rho,b['iqft'],3e-3,0,0) if 'mcm' in v else deferred_channel(rho,iqft_lines('base2_deferred'),3e-3,0,0,0))[BR]
out={'variant':v,'ops':dict(tq.count_ops()),'native_lobe':L,'native_se':math.sqrt(L*(1-L)/n),'pipeline_lobe_400traj':P[LOBE].sum()}
print(out); json.dump(out,open(f'../data/diag_native_p1x3e-3_{v}.json','w'),default=float)
