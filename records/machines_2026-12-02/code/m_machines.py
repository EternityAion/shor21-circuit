"""Machine specs (topology, native gates, error rates, durations) for the Dec 2 Shor-21 machine section.
Every number has a source + date in SOURCES. Live calibrations were read read-only on Dec 2, 2026 (ET);
published figures are used where no live data is reachable. Nothing here submits anything."""
import json, pickle, os, itertools, statistics as st
from qiskit.transpiler import Target, InstructionProperties, QubitProperties
from qiskit.circuit import Parameter, Measure
from qiskit.circuit.library import CZGate, RXXGate, iSwapGate, RZGate, SXGate, XGate, RGate, RXGate, RYGate
D='/workspace/eternity-qjr/research/shor21_2026-12-01/machines_2026-12-02/data/'

SOURCES={
 'ibm_heron_live':'IBM backend.properties() via saved Open Plan account, read-only, Wed Dec 2 2026 ~7:12 PM ET (ibm_fez last_update 7:01 PM ET, ibm_kingston 6:42 PM ET, ibm_marrakesh 6:58 PM ET). data/ibm_backends_readonly_2026-12-02.json',
 'nighthawk_r1_fake_miami':'qiskit-ibm-runtime 0.49.0 FakeMiami calibration snapshot props_miami.json, last_update 2026-04-17 04:46:55 ET (IBM, Apache-2.0). Nighthawk r1, 120 qubits, square lattice.',
 'nighthawk_r2_phoenix':'arXiv:2611.14114 Table 1 (medians from ibm_phoenix calibration at test date 2026-09-03): 1Q 0.022%, 2Q 0.203%, RO 0.73%, gate 40/68 ns, T1/T2 176/140 us. Topology taken from FakeMiami (same 120-qubit Nighthawk square lattice, 218 couplers; r2 coupler set not separately published to us).',
 'iqm_live':'IQM Resonance quality-metric sets + calibration-set gate durations, read-only GET with GSM secret [removed] v1, Wed Dec 2 2026 7:13-7:20 PM ET. Garnet cal set 5c36e696 (created Dec 1 9:47 PM ET), Emerald 8c215443 (Dec 2 12:15 AM ET), Sirius/Star 24 04dcb330 (Dec 2 12:48 AM ET). data/iqm_backends_readonly_2026-12-02.json, data/iqm_gate_durations_readonly_2026-12-02.json',
 'ionq_forte':'IonQ Forte product page https://www.ionq.com/quantum-systems/forte (read Dec 2 2026): 1Q RB error 0.02%, 2Q DRB error 0.4%, SPAM 0.5%, T1 10-100 s, T2 ~1 s, 36 qubits all-to-all. Gate durations 135 us / 600 us from Microsoft Learn IonQ provider page (https://learn.microsoft.com/en-us/azure/quantum/provider-ionq, read Dec 2 2026; table not tied to a named system).',
 'aqt_ibex_q1':'AQT IBEX Q1 product page https://www.aqt.eu/products/ibex-q1/ (read Dec 2 2026): avg 1Q error 3.4e-4, avg 2Q error 1.3e-2 (min 0.9%, max 1.8%), 12 qubits all-to-all, basis RZ,R,RXX, max 2000 gates/circuit (text also says up to 1000). Readout 0.22%, T1 1 s, T2 163 ms, gate 45/335 us from arXiv:2611.14114 Table 1 (test date 2026-07-27).',
 'rigetti_cepheus_108':'arXiv:2611.14114 Table 1 (Cepheus-1-108Q medians, test date 2026-07-11): 1Q 0.263%, 2Q 1.312%, RO 3.10%, gate 40/60 ns (vendor doc), T1/T2 25/9 us; <k>=3.61. Topology: 3x4 array of 3x3 chiplets = 9x12 square lattice (AWS Braket blog Jun 1 2026; 195 edges gives <k>=3.61, matching the paper). AWS blog: median 2Q fidelity 99.1% at launch (Apr 2026). Native CZ, RX, RZ.',
 'qi_tuna9':'Topology: Quantum Inspire public API GET https://api.quantum-inspire.com/backend_types (read Dec 2 2026 7:16 PM ET; message: Q8 affected by a TLS). Rates: OpenSuperQPlus demonstrator page (https://opensuperqplus.eu/quantum-demonstrators, read Dec 2 2026; undated averages): 1Q RB 99.80%, CZ native avg 99.10% (2Q Clifford RB 97%), readout 1%, T1 27 us, T2 36 us, 20/60 ns gates.',
 'qi_tuna17':'Topology: Quantum Inspire public API backend_types (Dec 2 2026). Rates: OpenSuperQPlus page, marked "(best)" for CZ 99.5%, readout 1%, T1 33 us, T2 26 us (median NOT published); 1Q RB 99.80% avg; 20/60 ns gates. Optimistic by construction.',
 'callisto':'C12 Callisto docs https://c12qe.github.io/c12-callisto-clients/2.%20Using_the_C12_emulator.html (read Dec 2 2026): 13 qubits, all-to-all, basis rx/ry/rz + iswap (and squared_iswap), max 10 circuits per batch. Error rates are a proprietary noise model; the fidelity table on that page is an image, not text. No rate used.',
}

def _p(name): return Parameter(name)

def make_target(n, edges, twoq, oneq, e1, e2, ero, T1, T2, d1, d2, dm=None, name=''):
    """Generic Target. e1/ero/T1/T2: dict q->val ; e2: dict (a,b)->val (symmetric); d1,d2: seconds."""
    t=Target(num_qubits=n, description=name, qubit_properties=[QubitProperties(t1=T1[q],t2=min(T2[q],2*T1[q])) for q in range(n)])
    if twoq=='cz': g=CZGate()
    elif twoq=='rxx': g=RXXGate(_p('t'))
    elif twoq=='iswap': g=iSwapGate()
    props={}
    for (a,b) in edges:
        e=e2.get((a,b), e2.get((b,a)))
        props[(a,b)]=InstructionProperties(error=e, duration=d2.get((a,b),d2.get((b,a))) if isinstance(d2,dict) else d2)
        props[(b,a)]=props[(a,b)]
    t.add_instruction(g, props)
    for o in oneq:
        if o=='rz': t.add_instruction(RZGate(_p('l')), {(q,):InstructionProperties(error=0.0,duration=0.0) for q in range(n)})
        else:
            gate={'sx':SXGate(),'x':XGate(),'r':RGate(_p('th'),_p('ph')),'rx':RXGate(_p('a')),'ry':RYGate(_p('b'))}[o]
            t.add_instruction(gate, {(q,):InstructionProperties(error=e1[q],duration=d1) for q in range(n)})
    t.add_instruction(Measure(), {(q,):InstructionProperties(error=ero[q] if not isinstance(ero[q],tuple) else sum(ero[q])/2, duration=dm or 0.0) for q in range(n)})
    return t

def uniform(n, edges, twoq, oneq, e1, e2, ero, T1, T2, d1, d2, name):
    U=lambda v:{q:v for q in range(n)}
    return make_target(n, edges, twoq, oneq, U(e1), {e:e2 for e in edges}, U(ero), U(T1), U(T2), d1, d2, name=name)

def grid(rows, cols):
    E=[]
    for r in range(rows):
        for c in range(cols):
            q=r*cols+c
            if c+1<cols: E.append((q,q+1))
            if r+1<rows: E.append((q,q+cols))
    return E

def all_pairs(n): return list(itertools.combinations(range(n),2))

# ---------------- IBM ----------------
def ibm_targets():
    """Live Heron targets (pickled at first build for reproducibility; read-only service call if absent)."""
    out={}
    pk=D+'ibm_heron_targets_2026-12-02.pkl'
    if os.path.exists(pk):
        out=pickle.load(open(pk,'rb'))
    else:
        from qiskit_ibm_runtime import QiskitRuntimeService
        svc=QiskitRuntimeService(name="[removed]", channel="ibm_quantum_platform", instance="[removed]", region="us-east", plans_preference=["open"])
        for nm in ['ibm_fez','ibm_kingston','ibm_marrakesh']:
            b=svc.backend(nm); out[nm]=b.target
        pickle.dump(out,open(pk,'wb'))
    return out

def fake_miami_target():
    from qiskit_ibm_runtime.fake_provider import FakeMiami
    return FakeMiami().target

def nighthawk_r2_target():
    tm=fake_miami_target(); n=tm.num_qubits
    edges=sorted({tuple(sorted(e)) for e in tm['cz'].keys()}) if 'cz' in tm.operation_names else None
    return uniform(n, edges, 'cz', ['rz','sx','x'], 0.00022, 0.00203, 0.0073, 176e-6, 140e-6, 40e-9, 68e-9, 'Nighthawk r2 (ibm_phoenix medians)')

# ---------------- IQM ----------------
def _iqm(alias):
    d=json.load(open(D+'iqm_backends_readonly_2026-12-02.json'))['details'][alias]
    dur=json.load(open(D+'iqm_gate_durations_readonly_2026-12-02.json'))['qpus'][alias]['duration_patterns']
    obs={o['dut_field']:o['value'] for o in d['quality_metric_set']['observations']}
    return d, obs, dur

def iqm_crystal_target(alias):
    d,obs,dur=_iqm(alias)
    da=d['dynamic_architecture']; qubits=da['qubits']; idx={q:i for i,q in enumerate(qubits)}; n=len(qubits)
    loci=[]
    for impl,v in da['gates']['cz']['implementations'].items():
        loci+= [tuple(l) for l in v['loci']]
    e2={}; edges=[]
    for a,b in loci:
        f=None
        for k in (f'metrics.irb.cz.slepian_crf.{a}__{b}.fidelity:par=d2', f'metrics.irb.cz.slepian_acstarkcrf.{a}__{b}.fidelity:par=d2'):
            if k in obs: f=obs[k]; break
        if f is None: continue   # uncalibrated coupler: not offered to the compiler
        edges.append((idx[a],idx[b])); e2[(idx[a],idx[b])]=1-f
    e1={idx[q]:1-obs.get(f'metrics.rb.prx.drag_crf_sx.{q}.fidelity:par=d2',float('nan')) for q in qubits}
    ero={idx[q]:(obs.get(f'metrics.ssro.measure.constant.{q}.error_0_to_1',0.05),obs.get(f'metrics.ssro.measure.constant.{q}.error_1_to_0',0.05)) for q in qubits}
    T1={idx[q]:obs.get(f'characterization.model.{q}.t1_time',20e-6) for q in qubits}
    T2={idx[q]:obs.get(f'characterization.model.{q}.t2_time',5e-6) for q in qubits}
    d1=[v for k,v in dur.items() if '.prx.' in k][0]['values_unique'][0]
    d2=max(v for k,vv in dur.items() if '.cz.' in k for v in vv['values_unique'])
    # qubits with no metrics: give pessimistic placeholders so the noise-aware layout avoids them (flagged)
    missing=[q for q in qubits if f'metrics.rb.prx.drag_crf_sx.{q}.fidelity:par=d2' not in obs]
    for q in missing: e1[idx[q]]=0.5
    t=make_target(n, edges, 'cz', ['r'], e1, e2, ero, T1, T2, d1, d2, name=f'IQM {alias} live Dec 2')
    return t, {'qubits':qubits,'missing_metrics':missing,'n_cal_edges':len(edges),'n_dqa_loci':len(loci)}

def iqm_star_data():
    d,obs,dur=_iqm('sirius'); da=d['dynamic_architecture']
    q=da['qubits']
    rows={}
    for x in q:
        cz=obs.get(f'metrics.irb.cz.crf_crf.{x}__COMPR1.fidelity', obs.get(f'metrics.irb.cz.tgss.{x}__COMPR1.fidelity'))
        mv=obs.get(f'metrics.irb.move.crf_crf.{x}__COMPR1.fidelity:n_interleaved_gates=2')
        mcm=obs.get(f'metrics.irb.circuit.move_ncz_move.{x}__COMPR1__{x}.fidelity:n_interleaved_gates=1')
        rows[x]={'cz_qr_fid':cz,'move_pair_fid':mv,'prx_fid':obs.get(f'metrics.rb.prx.drag_crf.{x}.fidelity:par=d1'),
                 'ro01':obs.get(f'metrics.ssro.measure.constant.{x}.error_0_to_1'),'ro10':obs.get(f'metrics.ssro.measure.constant.{x}.error_1_to_0'),
                 'T1':obs.get(f'characterization.model.{x}.t1_time'),'T2':obs.get(f'characterization.model.{x}.t2_time')}
    # move_ncz_move loci are 3 components; collect generically
    mcm={k:v for k,v in obs.items() if 'move_ncz_move' in k and 'n_interleaved_gates=1' in k}
    durs={'prx':dur['gates.prx.drag_crf.X.duration']['values_unique'][0],
          'cz':max(dur['gates.cz.crf_crf.X__X.duration']['values_unique']),
          'move':max(dur['gates.move.crf_crf.X__X.duration']['values_unique'])}
    return da, rows, mcm, durs
