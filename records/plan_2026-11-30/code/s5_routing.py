"""S5/S6: offline transpilation (no vendor calls) of Gidney's arithmetic and of one controlled x4 block to
IBM heavy-hex (FakeFez local snapshot) and IQM Garnet topology (from our Nov 30 read-only calibration record).
MEASURED gate counts (our transpiler runs); fidelity estimates are MODELED."""
import json, numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import CouplingMap
from qiskit_ibm_runtime.fake_provider import FakeFez
from s4_common import gidney_blocks, block_x4
names,gates,arith=gidney_blocks()
idx={n:i for i,n in enumerate(names)}
def qc_from(gl,nq,init_x=None,h=None):
    qc=QuantumCircuit(nq)
    if init_x is not None: qc.x(init_x)
    for q in (h or []): qc.h(q)
    for g,qs,*_ in gl:
        q=[idx[x] if isinstance(x,str) else x for x in qs]
        getattr(qc,{'x':'x','cx':'cx','ccx':'ccx'}[g])(*q)
    return qc
full=qc_from(arith,15,init_x=idx['val0'],h=[idx[f'exp{i}'] for i in range(10)])
blk=QuantumCircuit(6)
for g,q in block_x4(): getattr(blk,g)(*q)
garnet=json.load(open('/workspace/eternity-qjr/iqm/2026-11-30/calibration/garnet_topology_2026-11-30T1732.json'))
cm_g=CouplingMap([tuple(e) for e in garnet['edges']]); cm_g.make_symmetric()
fez=FakeFez()
out={}
def best(qc,target,label,seeds=range(6)):
    res=[]
    for s in seeds:
        if target=='fez': t=transpile(qc,backend=fez,optimization_level=3,seed_transpiler=s)
        else: t=transpile(qc,coupling_map=cm_g,basis_gates=['cz','rz','sx','x'],optimization_level=3,seed_transpiler=s)
        ops=t.count_ops(); res.append({'seed':s,'cz':int(ops.get('cz',0)),'depth':t.depth(),'ops':{k:int(v) for k,v in ops.items()}})
    b=min(res,key=lambda r:r['cz']); return {'label':label,'best':b,'all_cz':[r['cz'] for r in res]}
# logical decomposition count without routing (all-to-all, cz basis) for reference
out['all_to_all_cz_full']=int(transpile(full,basis_gates=['cz','rz','sx','x'],optimization_level=3,seed_transpiler=0).count_ops().get('cz',0))
out['all_to_all_cz_block']=int(transpile(blk,basis_gates=['cz','rz','sx','x'],optimization_level=3,seed_transpiler=0).count_ops().get('cz',0))
out['ibm_fez_full']=best(full,'fez','Gidney arithmetic, 15 qubits, ibm_fez heavy-hex (FakeFez snapshot)',seeds=range(4))
out['ibm_fez_block']=best(blk,'fez','controlled x4 mod 21 block, 6 qubits, ibm_fez')
out['garnet_full']=best(full,'garnet','Gidney arithmetic, 15 qubits, IQM Garnet topology',seeds=range(4))
out['garnet_block']=best(blk,'garnet','controlled x4 mod 21 block, 6 qubits, IQM Garnet')
# modeled fidelity: product of (1-e) over CZ only (optimistic: ignores 1Q, readout, T1/T2 idling)
e_ibm=0.00226; e_iqm=1-0.99486
for k,e in (('ibm_fez_full',e_ibm),('ibm_fez_block',e_ibm),('garnet_full',e_iqm),('garnet_block',e_iqm)):
    n=out[k]['best']['cz']; out[k]['cz_error_assumed']=e; out[k]['F_gate_product_optimistic']=(1-e)**n
json.dump(out,open('../data/s5_routing.json','w'),indent=1)
print(json.dumps(out,indent=1))
