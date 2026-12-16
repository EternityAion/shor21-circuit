# Local Aer simulation only (no QPU). Gidney's factor-21 circuit under simple depolarizing noise.
import json, sys
from fractions import Fraction
from qiskit import qasm2, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError
qc = qasm2.load("factor21.qasm", custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
tq = transpile(qc, basis_gates=["cx","u","x","h","measure","rz","sx"], optimization_level=0)
ops = tq.count_ops(); print("qubits", tq.num_qubits, "ops", dict(ops))
def period_ok(bits):
    m = int(bits,2); 
    if m==0: return False
    r = Fraction(m,1024).limit_denominator(21).denominator
    return r>1 and r%6==0 or (r in (6,))
def score(counts):
    tot=sum(counts.values()); res={}
    for order in ("asis","rev"):
        ok=0
        for k,v in counts.items():
            b=k.replace(" ","")
            if order=="rev": b=b[::-1]
            r = Fraction(int(b,2),1024).limit_denominator(21).denominator if int(b,2) else 1
            if pow(2,r,21)==1 and r>1: ok+=v
        res[order]=ok/tot
    return res
def nm(p2,p1,ro):
    m=NoiseModel()
    if p2>0: m.add_all_qubit_quantum_error(depolarizing_error(p2/0.75,2),["cx"])
    if p1>0: m.add_all_qubit_quantum_error(depolarizing_error(p1*1.5,1),["u","x","h","rz","sx"])
    if ro>0: m.add_all_qubit_readout_error(ReadoutError([[1-ro,ro],[ro,1-ro]]))
    return m
out={}
cases={"ideal":(0,0,0),"helios_like_2q7.9e-4":(7.9e-4,2.5e-5,4.8e-4),"2q1e-3":(1e-3,3e-5,1e-3),
       "phoenix_like_2q2.0e-3_noRouting":(2.03e-3,2.2e-4,1e-2),"garnet_like_2q6.7e-3_noRouting":(6.7e-3,8.6e-4,2e-2),
       "2q3e-4":(3e-4,2e-5,5e-4),"2q1e-4":(1e-4,1e-5,3e-4)}
shots=int(sys.argv[1]) if len(sys.argv)>1 else 4000
for name,(p2,p1,ro) in cases.items():
    sim=AerSimulator(noise_model=nm(p2,p1,ro) if p2 else None, method="statevector", seed_simulator=7)
    c=sim.run(tq,shots=shots).result().get_counts()
    # uniform baseline
    out[name]={"success":score(c),"shots":shots,"p2_avg_infid":p2}
    print(name,out[name],flush=True)
import itertools
uni={}; 
for order in ("asis",):
    ok=0
    for m in range(1024):
        r=Fraction(m,1024).limit_denominator(21).denominator if m else 1
        if pow(2,r,21)==1 and r>1: ok+=1
    uni[order]=ok/1024
out["uniform_baseline"]=uni; print("uniform",uni)
json.dump({"ops":{k:int(v) for k,v in ops.items()},"qubits":tq.num_qubits,"results":out},open("shor21_sim_results.json","w"),indent=1)
