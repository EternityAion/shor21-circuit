import sys, os, json, numpy as np, time
sys.path.insert(0,os.path.dirname(__file__))
from common import *
from qiskit import qasm2, transpile
from qiskit_aer import AerSimulator
D=os.path.join(HERE,'..','data','qasm_variants')
P2=ideal(2); P4=ideal(4); U=np.ones(M)/M
print('ideal lobe',P2[LOBE].sum(),'base4',P4[LOBE].sum(),'P(r6) perfect',P2[R6].sum(),'random',U[R6].sum(),'base4',P4[R6].sum())
sim=AerSimulator(method='statevector',max_parallel_threads=2,seed_simulator=1)
res={}
for v in ['base2_mcm','base2_deferred','base4_mcm','base4_deferred']:
    qc=qasm2.loads(open(f'{D}/{v}.qasm').read(),custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
    t=time.time(); r=sim.run(transpile(qc,sim),shots=20000).result().get_counts(); dt=time.time()-t
    ref=P2 if 'base2' in v else P4
    for br in (False,True):
        h=counts_to_hist(r,br)/20000
        print(v,'bitrev',br,'TV',0.5*np.abs(h-ref).sum(),'lobe',h[LOBE].sum(),'r6',h[R6].sum(),'time',round(dt,1))
