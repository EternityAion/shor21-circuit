"""IQM Star 24 (Resonance alias 'sirius'): compile the A1 block (a) with IQM's own MOVE routing (qiskit-on-iqm
transpile_to_IQM, the 'plain mapping'), and (b) with the block's busiest qubit (the control) HELD in the central
computational resonator COMPR1, using our own MOVE-insertion policy on the same IQM fictional-CZ circuit.
Offline: built from the Dec 2 read-only DQA snapshot; no IQM connection, nothing submitted. Everything is MODELED."""
import json, time, datetime, math, sys
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import CZGate, SwapGate
from iqm.qiskit_iqm.iqm_backend import IQMBackendBase
from iqm.station_control.interface.models import DynamicQuantumArchitecture
from iqm.qiskit_iqm.iqm_naive_move_pass import transpile_to_IQM
from m_common import *
import m_machines as M
from m_compile_estimate import esp, dm_success, ideal_check, ops_from_compiled
D=M.D
da,rows,mcm,durs=M.iqm_star_data()
dqa=DynamicQuantumArchitecture.model_validate(da)
class Off(IQMBackendBase):
    @classmethod
    def _default_options(cls):
        from qiskit.providers import Options; return Options(shots=1000)
    @property
    def max_circuits(self): return None
    def run(self,*a,**k): raise RuntimeError('offline snapshot backend: execution disabled')
B=Off(dqa,name='star24_offline_dec2')
NQ=B.num_qubits; RES=NQ   # resonator index (qiskit-on-iqm puts resonators after qubits)
name=lambda i: B.index_to_qubit_name(i)
# per-qubit errors (Dec 2 quality metrics)
def ro_avg(r): return (r['ro01']+r['ro10'])/2
score={q:r['cz_qr_fid']*math.sqrt(r['move_pair_fid'])*r['prx_fid']*(1-ro_avg(r)) for q,r in rows.items() if r['cz_qr_fid'] and r['move_pair_fid']}
top6=sorted(score,key=lambda q:-score[q])[:6]
def e_of(nm,q):
    if nm=='r': return 1-rows[name(q[0])]['prx_fid']
    if nm in ('cz','move'):
        qb=[x for x in q if x!=RES]
        if len(qb)!=1: raise ValueError(f'{nm} between two qubits on {q}: not native')
        r=rows[name(qb[0])]
        return 1-r['cz_qr_fid'] if nm=='cz' else 1-math.sqrt(r['move_pair_fid'])
    return 0.0
def d_of(nm,q): return {'r':durs['prx'],'cz':durs['cz'],'move':durs['move']}.get(nm,0.0)
ero=lambda q:(rows[name(q)]['ro01'],rows[name(q)]['ro10'])
T12=lambda q:(rows[name(q)]['T1'],rows[name(q)]['T2'])

def ops_list(tc):
    ops=[];meas={}
    for ci in tc.data:
        op=ci.operation; q=[tc.find_bit(x).index for x in ci.qubits]
        if op.name in ('barrier','delay','id'): continue
        if op.name=='measure': meas[tc.find_bit(ci.clbits[0]).index]=q[0]; continue
        ops.append((op.name,q,op,e_of(op.name,q),d_of(op.name,q)))
    return ops,meas

def insert_moves(fops, meas, control, mode):
    """'control' = the qubit to hold (the logical control, or the busiest qubit)."""
    """fops: fictional op list (cz between qubits). mode 'hold_lazy' | 'hold_strict'. Returns real op list."""
    out=[]; st={'h':None}
    MV=SwapGate(); CZ=CZGate()
    def mv(q): out.append(('move',[q,RES],MV,e_of('move',[q,RES]),d_of('move',[q,RES])))
    def cz(q): out.append(('cz',[q,RES],CZ,e_of('cz',[q,RES]),d_of('cz',[q,RES])))
    def ensure_out(q):
        if st['h']==q: mv(q); st['h']=None
    def next_op_kind(i,q):
        for j in range(i+1,len(fops)):
            if q in fops[j][1]: return 'cz' if fops[j][0]=='cz' else '1q'
        return None
    def next_cz_dist(i,q):
        for j in range(i+1,len(fops)):
            if fops[j][0]=='cz' and q in fops[j][1]: return j
            if q in fops[j][1] and fops[j][0]!='cz': return 10**9   # a 1q gate comes first: would have to leave anyway
        return 10**9
    for i,(nm,q,op,e,d) in enumerate(fops):
        if nm!='cz':
            for x in q: ensure_out(x)
            out.append((nm,q,op,e_of(nm,q),d_of(nm,q))); continue
        a,b=q
        if st['h'] in (a,b):
            cz(b if st['h']==a else a)
        else:
            if st['h'] is not None: mv(st['h']); st['h']=None
            if control in (a,b): m=control
            else: m=a if next_cz_dist(i,a)<=next_cz_dist(i,b) else b
            mv(m); st['h']=m; cz(b if m==a else a)
        if mode=='hold_strict' and st['h']!=control and next_op_kind(i,control)=='cz':
            mv(st['h']); st['h']=None; mv(control); st['h']=control
    if st['h'] is not None: mv(st['h']); st['h']=None
    return out

def depth_of(ops):
    qc=QuantumCircuit(NQ+1)
    for nm,q,op,e,d in ops: qc.append(op,q)
    return qc.depth(), qc.depth(lambda ci: ci.operation.num_qubits==2)

def evaluate(ops,meas,il,label):
    xe=lambda p: 1-rows[name(p)]['prx_fid']
    prep=float(np.mean([np.prod([1-xe(il[i]) for i in range(6) if ((v|(c<<5))>>i)&1]) for c,v in INPUTS]))
    e=esp(ops,meas,ero,lambda q,t: proc_fid_idle(t,*T12(q)),prep,resonators=(RES,))
    bad=ideal_check(ops,meas,il)
    dm=dm_success(ops,meas,il,xe,ero,T12,True,(RES,))
    dm0=dm_success(ops,meas,il,xe,ero,T12,False,(RES,))
    n_cz=sum(1 for o in ops if o[0]=='cz'); n_mv=sum(1 for o in ops if o[0]=='move')
    dep,dep2=depth_of(ops)
    return {'variant':label,'cz':n_cz,'move':n_mv,'n2q_total':n_cz+n_mv,'depth':dep,'depth2q':dep2,'ideal_check_wrong_inputs':bad,
            'esp':e,'dm_success_mean':float(np.mean(dm)),'dm_success_min':float(np.min(dm)),'dm_success_max':float(np.max(dm)),'dm_success_no_idle_mean':float(np.mean(dm0))}

if __name__=='__main__':
    t0=time.time(); gates=load_a1(); qc=block_circuit(gates,True)
    il_names=top6; il_idx=[B.qubit_name_to_index(q) for q in il_names]
    per_seed=[]; best=None
    for s in SEEDS:
        # (a) plain mapping: IQM's own MOVE routing
        ta=transpile_to_IQM(qc,B,optimization_level=3,seed_transpiler=s,initial_layout=il_idx)
        opsA,measA=ops_list(ta)
        # (b) same IQM transpile without MOVE routing -> fictional qubit-qubit CZ circuit
        tf=transpile_to_IQM(qc,B,optimization_level=3,seed_transpiler=s,initial_layout=il_idx,perform_move_routing=False)
        fops,measF=ops_list_f=( [(ci.operation.name,[tf.find_bit(x).index for x in ci.qubits],ci.operation,0,0) for ci in tf.data if ci.operation.name not in ('barrier','measure','delay','id')],
                               {tf.find_bit(ci.clbits[0]).index:tf.find_bit(ci.qubits[0]).index for ci in tf.data if ci.operation.name=='measure'} )
        lay=tf.layout.initial_index_layout(filter_ancillas=True); il=[lay[i] for i in range(6)]
        vb=ta.layout.initial_layout.get_virtual_bits(); ilA=[None]*6
        for v,pidx in vb.items():
            if v._register is not None and v._register.name=='q': ilA[v._index]=pidx
        assert None not in ilA
        busy={}
        for nm,q,*_ in fops:
            if nm=='cz':
                for x in q: busy[x]=busy.get(x,0)+1
        control=il[5]; busiest=max(busy,key=busy.get)
        r={'seed':s,'plain_cz':sum(1 for o in opsA if o[0]=='cz'),'plain_move':sum(1 for o in opsA if o[0]=='move'),
           'fictional_cz':sum(1 for o in fops if o[0]=='cz'),'control_phys':name(control),'busiest_phys':name(busiest),
           'busy_cz_by_qubit':{name(k):v for k,v in sorted(busy.items(),key=lambda kv:-kv[1])}}
        for who,hq in (('control',control),('busiest',busiest)):
            for mode in ('hold_lazy','hold_strict'):
                ops=insert_moves(fops,measF,hq,mode); r[f'{mode}_{who}_move']=sum(1 for o in ops if o[0]=='move'); r[f'{mode}_{who}_cz']=sum(1 for o in ops if o[0]=='cz')
        r['plain_depth'],r['plain_depth2q']=depth_of(opsA)
        per_seed.append(r); print(r['seed'],{k:v for k,v in r.items() if k not in ('busy_cz_by_qubit',)},flush=True)
        key=(r['plain_cz']+r['plain_move'])
        if best is None or key<best[0]: best=(key,s,ta,tf,opsA,measA,ilA,fops,measF,il,control,busiest)
    _,s,ta,tf,opsA,measA,ilA,fops,measF,il,control,busiest=best
    res={'machine':'iqm_star24','label':'IQM Star 24 (Resonance alias sirius), live Dec 2 metrics, offline compile','tag':'MODELED',
         'seeds':SEEDS,'seed_note':'initial layout is fixed (top-6 qubits); all 8 seeds gave identical counts' ,'best_seed_by_plain_total':s,'qubits_chosen_top6':il_names,'qubit_choice_rule':'top 6 by cz(q,COMPR1) fid x sqrt(MOVE-pair fid) x prx fid x (1-readout err); star is all-to-all via the resonator so no SWAPs are needed',
         'calibrated_qubits':list(rows.keys()),'n_calibrated':sum(1 for r in rows.values() if r['cz_qr_fid']),
         'move_error_model':'per-MOVE error = 1 - sqrt(F_irb.move, n_interleaved_gates=2), i.e. the IRB figure is read as a MOVE pair (in+out); MODELED interpretation',
         'resonator_idle':'no decoherence applied while a state sits in COMPR1 (resonator T1/T2 not in the quality-metric set): optimistic for the hold variants',
         'per_seed':per_seed,'durations_s':durs}
    res['plain']=evaluate(opsA,measA,ilA,'plain mapping (IQM transpile_to_IQM MOVE routing)')
    DESC={'hold_lazy':'held qubit goes into COMPR1 whenever it takes part in a CZ and stays; leaves only for its own 1q gates/readout or a CZ not involving it',
          'hold_strict':'as hold_lazy, plus the held qubit is put back into COMPR1 right after every CZ not involving it, when its next operation is a CZ'}
    variants={}
    for who,hq in (('control',control),('busiest',busiest)):
        for mode in ('hold_lazy','hold_strict'):
            variants[f'{mode}_{who}']=(insert_moves(fops,measF,hq,mode),f'{DESC[mode]} (held qubit = {who}, {name(hq)})')
    # cheap metrics for every variant; full density-matrix simulation for the variant with the fewest 2q ops
    for k,(ops,desc) in variants.items():
        n_cz=sum(1 for o in ops if o[0]=='cz'); n_mv=sum(1 for o in ops if o[0]=='move'); dep,dep2=depth_of(ops)
        xe=lambda p: 1-rows[name(p)]['prx_fid']
        prep=float(np.mean([np.prod([1-xe(il[i]) for i in range(6) if ((v|(c<<5))>>i)&1]) for c,v in INPUTS]))
        res[k]={'variant':desc,'cz':n_cz,'move':n_mv,'n2q_total':n_cz+n_mv,'depth':dep,'depth2q':dep2,'ideal_check_wrong_inputs':ideal_check(ops,measF,il),
                'esp':esp(ops,measF,ero,lambda q,t: proc_fid_idle(t,*T12(q)),prep,resonators=(RES,))}
    bestk=min(variants,key=lambda k:(res[k]['n2q_total'],res[k]['depth']))
    res['best_hold_variant']=bestk
    res[bestk].update({kk:vv for kk,vv in evaluate(variants[bestk][0],measF,il,variants[bestk][1]).items() if kk.startswith('dm_')})
    res['busiest_qubit']={'phys':name(busiest),'logical':il.index(busiest) if busiest in il else None,'control_phys':name(control),'control_logical':5}
    res['busiest_is_control_all_seeds']=all(r['control_phys']==r['busiest_phys'] for r in per_seed)
    res['wall_s']=round(time.time()-t0,1); res['run_at_et']=datetime.datetime.now().astimezone().isoformat()
    json.dump(res,open(D+'m_results_iqm_star24.json','w'),indent=1,default=float)
    for k in ['plain']+list(variants):
        print(k,{x:res[k].get(x) for x in ('cz','move','n2q_total','depth','depth2q','ideal_check_wrong_inputs','dm_success_mean','dm_success_no_idle_mean')}, 'esp_total',round(res[k]['esp']['esp_total'],5))
