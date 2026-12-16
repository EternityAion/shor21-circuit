"""S1 (Dec 1): independent cross-check of Gidney's factor21.qasm with Qiskit's own OpenQASM 2 parser and Aer
(our Nov 30 rebuild used our own parser/simulator). Compares Aer samples with the ideal Shor distribution for
base 2 computed from the math alone (no circuit): P(y) = |sum_{x: 2^x mod 21 = k} e^{2 pi i x y / 1024}|^2 / 1024^2."""
import hashlib, json, numpy as np, qiskit, qiskit_aer
from qiskit import qasm2
from qiskit_aer import AerSimulator
SRC='/workspace/eternity-qjr/research/shor21_plan_2026-11-30/sources/factor21.qasm'
sha=hashlib.sha256(open(SRC,'rb').read()).hexdigest()
qc=qasm2.load(SRC, custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
ops=dict(qc.count_ops())
Q=1024; P=np.zeros(Q)
xs=np.arange(Q); vals=np.array([pow(2,int(x),21) for x in xs])
for k in set(vals.tolist()):
    X=xs[vals==k]; amp=np.exp(2j*np.pi*np.outer(np.arange(Q),X)/Q).sum(1); P+=np.abs(amp)**2/Q**2
SHOTS=20000   # 200,000 was started 10:08 AM and stopped 10:29 AM: Aer runs this circuit per shot (~0.06 s each), ~3.3 h
sim=AerSimulator(method='statevector',max_parallel_threads=1,seed_simulator=20261201)
res=sim.run(qc,shots=SHOTS).result().get_counts()
# clbit order: creg declaration order m_exp9, m_exp8, ..., m_exp0 ; qiskit key = space-separated, last-declared first
emp={}
for key,n in res.items():
    bits=key.split()          # bits[0] = last declared creg = m_exp0 ; bits[-1] = m_exp9
    regs=dict(zip([c.name for c in qc.cregs][::-1],bits))
    for order,name in [('exp_i_is_bit_i',lambda i:i),('exp_i_is_bit_9-i',lambda i:9-i)]:
        y=sum(int(regs[f'm_exp{i}'])<<name(i) for i in range(10))
        emp.setdefault(order,np.zeros(Q))[y]+=n
out={'source':SRC,'source_sha256':sha,'qiskit':qiskit.__version__,'aer':qiskit_aer.__version__,'count_ops':ops,'shots':SHOTS,'seed':20261201}
lobe=np.r_[168:175,850:857]
for order,h in emp.items():
    f=h/SHOTS; tvd=0.5*np.abs(f-P).sum()
    out[order]={'TVD_vs_ideal':float(tvd),'lobe_mass_emp':float(f[lobe].sum()),'lobe_mass_ideal':float(P[lobe].sum())}
# sampling-noise reference for TVD: same shots drawn from ideal
rng=np.random.default_rng(1); ref=[0.5*np.abs(rng.multinomial(SHOTS,P/P.sum())/SHOTS-P).sum() for _ in range(20)]
out['TVD_sampling_reference_mean_sd']=[float(np.mean(ref)),float(np.std(ref))]
json.dump(out,open('../data/s1_qiskit_crosscheck.json','w'),indent=1); print(json.dumps(out,indent=1))
