import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import *
b=build(2,'mcm','a2a'); c=b['circ'].copy(); c.save_statevector(label='psi',pershot=True)
def run(seed,sh): return [np.asarray(s) for s in AerSimulator(method='statevector',noise_model=noise_model(1e-2,'cx'),max_parallel_threads=3,max_parallel_shots=3,seed_simulator=seed).run(c,shots=sh).result().data()['psi']]
a=run(20000,4); b2=run(20001,3)
out={'shot_k+1_of_seed20000_equals_shot_k_of_seed20001':[bool(np.allclose(a[k+1],b2[k])) for k in range(3)],'shot0_equal':bool(np.allclose(a[0],b2[0]))}
print(out); json.dump(out,open('../data/diag_seed_overlap.json','w'))
