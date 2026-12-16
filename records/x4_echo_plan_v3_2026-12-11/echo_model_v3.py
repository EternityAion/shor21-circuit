"""x4 block echo test on IBM Heron (ibm_fez): MODELED prediction, DD on / off.
Echo = prep |c,v> ; RTOF x4 block (241 cx) ; barrier ; RTOF x16 block (= x4 inverse, 241 cx) ; measure. Ideal return probability 1 for all 42 inputs (c in {0,1}, v in 0..20)."""
import sys, os, json, itertools, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from qiskit import qasm2, transpile, QuantumCircuit
from qiskit.transpiler import CouplingMap, PassManager, InstructionDurations
from qiskit.transpiler.passes import ALAPScheduleAnalysis, PadDelay, PadDynamicalDecoupling
from qiskit.circuit.library import XGate
from qiskit.circuit import Delay
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError, RelaxationNoisePass
from qiskit.quantum_info import Statevector
HERE=os.path.dirname(os.path.abspath(__file__)); S='/workspace/eternity-qjr/research/shor21_2026-12-01/stage_b_2026-12-04/sources'
# v3 change (only): calibration inputs and output path come from argv: PROPS_JSON MACHINE DURATIONS_JSON OUT_JSON
PROPS,MACHINE,DURF,OUTF=sys.argv[1:5]
FEZ=json.load(open(PROPS))[MACHINE]
DUR=json.load(open(DURF))
CM=CouplingMap(FEZ['coupling_map']); CM.make_symmetric()
P1=FEZ['median_sx_error']; P2MED=FEZ['twoq']['cz']['median_error']; E01=FEZ['median_prob_meas1_prep0']; E10=FEZ['median_prob_meas0_prep1']
T1=FEZ['median_T1_s']; T2=FEZ['median_T2_s']
def blk(name): return qasm2.loads(open(os.path.join(S,name)).read(),custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
x4=blk('rtof_x4_block_decomposed.qasm'); x16=blk('rtof_x16_block_decomposed.qasm')
core=QuantumCircuit(6); core.compose(x4,inplace=True); core.barrier(); core.compose(x16,inplace=True)
# ideal check on 42 inputs
ideal_ok=True
for c in (0,1):
    for v in range(21):
        xin=v|(c<<5); sv=Statevector.from_int(xin,64).evolve(core)
        ideal_ok &= abs(abs(sv.data[xin])**2-1)<1e-9
tcore=transpile(core,coupling_map=CM,basis_gates=['cz','rz','sx','x'],optimization_level=2,seed_transpiler=2026)
init=tcore.layout.initial_index_layout(); fin=tcore.layout.final_index_layout()
used=sorted({tcore.find_bit(q).index for ins in tcore.data for q in ins.qubits if ins.operation.name!='barrier'} | set(init[:6]) | set(fin[:6]))
idx={p:i for i,p in enumerate(used)}; n=len(used)
def circuit(xin):
    qc=QuantumCircuit(n)
    for b in range(6):
        if (xin>>b)&1: qc.x(idx[init[b]])
    for ins in tcore.data:
        qs=[idx[tcore.find_bit(q).index] for q in ins.qubits if tcore.find_bit(q).index in idx]
        if ins.operation.name=='barrier': qc.barrier(); continue
        qc.append(ins.operation,qs)
    qc.barrier()
    return qc
DT=DUR['dt_s']; dts=lambda s_: int(round(s_/DT))
durs=InstructionDurations([('cz',None,dts(DUR['cz']['median_s']),'dt'),('sx',None,dts(DUR['sx']['median_s']),'dt'),('x',None,dts(DUR['x']['median_s']),'dt'),('rz',None,0,'dt'),('measure',None,dts(DUR['measure']['median_s']),'dt')],dt=DT)
from qiskit.transpiler import Target
_sub=[[idx[a],idx[b]] for a,b in FEZ['coupling_map'] if a in idx and b in idx]
TGT=Target.from_configuration(basis_gates=['cz','rz','sx','x','measure','delay'],num_qubits=n,coupling_map=CouplingMap(_sub),instruction_durations=durs,dt=DT)
def schedule(qc,dd):
    pm=PassManager([ALAPScheduleAnalysis(target=TGT), PadDynamicalDecoupling(dd_sequence=[XGate(),XGate()],pulse_alignment=1,target=TGT) if dd else PadDelay(target=TGT)])
    return pm.run(qc)
def readout_ret(P,xin):
    # P indexed by logical bits b (bit b = logical qubit b); apply asymmetric readout, return P(record == xin)
    C=np.array([[1-E01,E10],[E01,1-E10]])
    t=P.reshape((2,)*6)
    for a in range(6): t=np.moveaxis(np.tensordot(C,t,axes=([1],[a])),0,a)
    Pm=t.reshape(64)
    return float(Pm[xin])
def run(p2,t2,dd):
    nm=NoiseModel(); nm.add_all_qubit_quantum_error(depolarizing_error(p2,2),['cz']); nm.add_all_qubit_quantum_error(depolarizing_error(P1,1),['sx','x'])
    rp=RelaxationNoisePass([T1]*n,[t2]*n,dt=DT,op_types=[Delay])
    sim=AerSimulator(method='density_matrix',noise_model=nm,max_parallel_threads=1)
    vals={}; info={}
    for c in (0,1):
        for v in range(21):
            xin=v|(c<<5); sc=schedule(circuit(xin),dd)
            info['duration_s']=sc.duration if sc.duration is None else sc.duration*(DUR['dt_s'] if sc.unit=='dt' else 1)
            info['n_x_gates']=sc.count_ops().get('x',0); info['delays']=sc.count_ops().get('delay',0)
            nc=rp(sc); nc.save_probabilities(qubits=[idx[fin[b]] for b in range(6)],label='p')
            P=np.asarray(sim.run(nc).result().data()['p'])
            # save_probabilities order: bit b of index <-> qubits[b] = logical b
            vals[xin]=readout_ret(P,xin)
    return vals,info
if __name__=='__main__':
    print('ideal echo returns all 42 inputs:',ideal_ok,'routed cz',tcore.count_ops().get('cz'),'qubits used',n,used, 'init',init[:6],'final',fin[:6])

    out={'ideal_ok':bool(ideal_ok),'routed_cz':tcore.count_ops().get('cz'),'routed_ops':dict(tcore.count_ops()),'physical_qubits_fez':used,'initial_layout_logical_to_phys':init[:6],'final_layout_logical_to_phys':fin[:6],
         'params':{'p1':P1,'p2_median':P2MED,'e01':E01,'e10':E10,'T1_s':T1,'T2_s':T2,'durations':DUR},'scenarios':{}}
    for f in (0.75,1.0,1.5):
        for dd,t2f in ((True,1.0),(False,1.0),(False,0.5)):
            t=time.time(); vals,info=run(P2MED*f,T2*t2f,dd)
            a=np.array(list(vals.values())); c1=np.array([vals[v|32] for v in range(21)]); c0=np.array([vals[v] for v in range(21)])
            k=f'p2x{f}_DD{"on" if dd else "off"}_T2x{t2f}'
            out['scenarios'][k]={'mean_return_all42':a.mean(),'mean_return_ctrl1':c1.mean(),'mean_return_ctrl0':c0.mean(),'min':a.min(),'max':a.max(),'per_input':vals,**info}
            print(k,round(a.mean(),4),round(c1.mean(),4),round(c0.mean(),4),info,round(time.time()-t),flush=True)
    assert not os.path.exists(OUTF), 'refusing to overwrite'
    out['machine']=MACHINE; out['props_file']=PROPS; out['durations_file']=DURF
    json.dump(out,open(OUTF,'w'),indent=1,default=float)
