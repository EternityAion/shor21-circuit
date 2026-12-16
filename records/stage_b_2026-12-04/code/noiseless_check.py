import sys, os, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import *
from qiskit.quantum_info import Statevector
P2=ideal(2); P4=ideal(4); U=np.ones(M)/M
out={'ideal':{'lobe_base2':P2[LOBE].sum(),'lobe_base4':P4[LOBE].sum(),'lobe_uniform':P_RAND,'r6_base2':P2[R6].sum(),'r6_base4':P4[R6].sum(),'r6_uniform':U[R6].sum()}}
print(out)
for layout in ('a2a','heron'):
  for version in ('mcm','deferred'):
    for base in (2,4):
        b=build(base,version,layout); c=b['circ']
        psi=Statevector(c).data; n=c.num_qubits
        if b['mode']=='deferred_diag': P=probs_exp(psi,n,b['expq'])
        else:
            r=rho_exp(psi,n,b['expq'])
            P=mcm_channel(r,b['iqft'],0,0,0) if b['mode']=='mcm' else deferred_channel(r,b['iqft'],0,0,0,0)
        ref=P2 if base==2 else P4
        tv=0.5*np.abs(P-ref).sum(); tvr=0.5*np.abs(P[BR]-ref).sum()
        print(layout,version,base,'n2q',b['n2q'],'nq',n,'TV',tv,'TV_bitrev',tvr,'ops',b['ops'],flush=True)
        out[f'{layout}_{version}_base{base}']={'n2q':b['n2q'],'n_qubits':n,'TV_direct':tv,'TV_bitrev':tvr,'ops':b['ops'],'phys':b.get('phys')}
json.dump(out,open('../data/noiseless_check.json','w'),indent=1,default=float)
