"""Fix t1190u: the delivered a1_dec1_block.qasm contained the RTOF substitution
(compile_block substituted undo pairs in every mode). Emit the true Dec 1 block,
all 41 Toffolis as ccx, to a NEW file. Delivered files are not overwritten."""
import os, sys, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qasm_lib import load_a1, LINE_NAMES_BLOCK, emit_qasm, oneq_qregs, A1_PATH, parse_qasm
import build_qasm as B
import sim_numpy, sim_qiskit
a1 = load_a1()
names = LINE_NAMES_BLOCK
ops = []
for g, q in a1:
    qs = [names[x] for x in q]
    ops.append((g, *qs))
out = 'qasm/a1_dec1_block_true_ccx.qasm'
hdr = B.block_header('TRUE Dec 1 A1 block (41 Toffoli + 19 CX + 8 X), every Toffoli as ccx, no relative-phase substitution. Replaces the mislabeled a1_dec1_block.qasm (kept unchanged)')
hdr = [h for h in hdr if not h.startswith('Undo pairs')] + ['Undo pairs present (NCT indices, here still plain ccx): 13/16, 39/48, 56/58, 64/66.']
open(out, 'w').write(emit_qasm(oneq_qregs(names), [], ops, hdr))
t = open(out).read()
cnt = {k: sum(1 for l in t.splitlines() if l.startswith(k + ' ')) for k in ['ccx', 'cx', 'x', 'ry', 'u', 'u3', 'h', 't', 'tdg']}
p = parse_qasm(out)
res = {'file': out, 'sha256': hashlib.sha256(open(out, 'rb').read()).hexdigest(), 'gate_counts': cnt,
       'matches_A1_json_gate_list': [tuple([o[0]] + list(o[1:])) for o in ops] == [tuple([g] + [names[x] for x in q]) for g, q in a1],
       'numpy_42': sim_numpy.check_block_42(out, const=4), 'qiskit_42': sim_qiskit.check_block_42(out, const=4)}
json.dump(res, open('fix_2026-12-03/true_dec1_check.json', 'w'), indent=1, default=str)
print(json.dumps(res, indent=1, default=str)[:3000])
