"""Second-simulator check (pre-registered): Aer native mid-circuit measurement + if + readout error, one shot per trajectory,
all-to-all, base 2, p2=1e-3, 3,000 shots. Compared with the pipeline (exact IQFT channel on averaged rho_exp)."""
import sys, os, json, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import *
from qiskit_aer.noise import ReadoutError
qc=load('base2_mcm')
tq=transpile(qc,basis_gates=['cx','rz','sx','x'],optimization_level=0)
nm=noise_model(1e-3,'cx'); nm.add_all_qubit_readout_error(ReadoutError([[1-E01,E01],[E10,1-E10]]))
sim=AerSimulator(method='statevector',noise_model=nm,max_parallel_threads=1,max_parallel_shots=1,seed_simulator=914253)
t=time.time(); cnt=sim.run(tq,shots=3000).result().get_counts(); dt=time.time()-t
h=counts_to_hist(cnt,True); n=h.sum()
L=h[LOBE].sum()/n; R=h[R6].sum()/n
out={'shots':int(n),'lobe':L,'lobe_se':math.sqrt(L*(1-L)/n),'r6':R,'r6_se':math.sqrt(R*(1-R)/n),'sec':dt,'ops':dict(tq.count_ops())}
json.dump(out,open('../data/validation_aer_native_seed914253.json','w'),indent=1,default=float); print(out)
