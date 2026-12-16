import sys, os, json, time
sys.path.insert(0,os.path.dirname(__file__))
from common import *
from qiskit import qasm2, transpile, QuantumCircuit
from qiskit.transpiler import CouplingMap
D=os.path.join(HERE,'..','data','qasm_variants')
props=json.load(open(os.path.join(HERE,'..','sources','heron_properties_fetched_2026-12-04.json')))
cm=CouplingMap(props['ibm_fez']['coupling_map']); cm.make_symmetric()
def load(v,part=None):
    s=open(f'{D}/{v}.qasm').read()
    if part=='pre': s=s.split('// SECTION iqft')[0]+'\n'
    return qasm2.loads(s,custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
B=['cz','rz','sx','x']
for v,part in [('base2_mcm','pre'),('base2_mcm',None),('base2_deferred',None)]:
    qc=load(v,part)
    for ol in (0,1,2,3):
        t=time.time(); tq=transpile(qc,coupling_map=cm,basis_gates=B,optimization_level=ol,seed_transpiler=2026)
        ops=tq.count_ops(); used=set()
        for ins in tq.data:
            if ins.operation.name not in ('barrier',): used|={tq.find_bit(q).index for q in ins.qubits}
        print(v,part,'opt',ol,'cz',ops.get('cz',0),'sx',ops.get('sx',0),'x',ops.get('x',0),'rz',ops.get('rz',0),'phys_used',len(used),'t',round(time.time()-t,1),flush=True)
