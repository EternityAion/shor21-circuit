import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage_b_lib import *
out={}
for v in ['base2_mcm','base2_deferred','base4_mcm','base4_deferred']:
    qc=load(v)
    for ol in (0,1,2,3):
        h=transpile(qc,coupling_map=CM,basis_gates=['cz','rz','sx','x'],optimization_level=ol,seed_transpiler=SEED_T).count_ops().get('cz',0)
        a=transpile(qc,basis_gates=['cz','rz','sx','x'],optimization_level=ol,seed_transpiler=SEED_T).count_ops().get('cz',0)
        out[f'{v}_opt{ol}']={'heron_fez_cz':h,'all_to_all_cz':a}
        print(v,ol,'heron',h,'a2a',a,flush=True)
json.dump(out,open('../data/gate_counts_by_opt_level.json','w'),indent=1)
