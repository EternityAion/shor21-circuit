"""Finish data/m_results_iqm_star24.json in short stages (computer work only; nothing submitted).

All 8 transpile seeds in logs/run_star24.log were identical, so this re-transpiles seed 1 once,
then computes ESP / ideal-check / density-matrix success in stages, saving after each.

MOVE is counted as a two-qubit operation in n2q_total and in the success model
(per-MOVE error = 1 - sqrt(F_irb.move, n_interleaved_gates=2)).
"""
import json, time, datetime, pickle, os, sys, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m_star24_resonator import (
    B, RES, name, rows, durs, top6, e_of, d_of, ero, T12,
    ops_list, insert_moves, depth_of, evaluate, score,
)
from m_common import SEEDS, load_a1, block_circuit, INPUTS
from m_compile_estimate import esp, dm_success, ideal_check
from iqm.qiskit_iqm.iqm_naive_move_pass import transpile_to_IQM
import m_machines as M

D = M.D
PKL = D + 'm_star24_ops.pkl'
OUT = D + 'm_results_iqm_star24.json'

# Counts from logs/run_star24.log (seeds 1-8, all identical).
LOG_COUNTS = {
    'plain_cz': 265, 'plain_move': 474, 'fictional_cz': 265,
    'control_phys': 'QB8', 'busiest_phys': 'QB20',
    'hold_lazy_control_move': 476, 'hold_lazy_control_cz': 265,
    'hold_strict_control_move': 770, 'hold_strict_control_cz': 265,
    'hold_lazy_busiest_move': 484, 'hold_lazy_busiest_cz': 265,
    'hold_strict_busiest_move': 534, 'hold_strict_busiest_cz': 265,
    'plain_depth': 803, 'plain_depth2q': 739,
}

DESC = {
    'hold_lazy': 'held qubit goes into COMPR1 whenever it takes part in a CZ and stays; leaves only for its own 1q gates/readout or a CZ not involving it',
    'hold_strict': 'as hold_lazy, plus the held qubit is put back into COMPR1 right after every CZ not involving it, when its next operation is a CZ',
}

def load_partial():
    return json.load(open(OUT)) if os.path.exists(OUT) else {}

def save_partial(res):
    res['run_at_et'] = datetime.datetime.now().astimezone().isoformat()
    json.dump(res, open(OUT, 'w'), indent=1, default=float)
    print('wrote', OUT, 'keys', sorted(k for k in res if k in ('plain','hold_lazy_control','hold_strict_control','hold_lazy_busiest','hold_strict_busiest','best_hold_variant','stage')))

def stage_transpile():
    t0 = time.time()
    gates = load_a1(); qc = block_circuit(gates, True)
    il_names = top6; il_idx = [B.qubit_name_to_index(q) for q in il_names]
    s = 1
    ta = transpile_to_IQM(qc, B, optimization_level=3, seed_transpiler=s, initial_layout=il_idx)
    tf = transpile_to_IQM(qc, B, optimization_level=3, seed_transpiler=s, initial_layout=il_idx, perform_move_routing=False)
    opsA, measA = ops_list(ta)
    fops = [(ci.operation.name, [tf.find_bit(x).index for x in ci.qubits], ci.operation, 0, 0)
            for ci in tf.data if ci.operation.name not in ('barrier', 'measure', 'delay', 'id')]
    measF = {tf.find_bit(ci.clbits[0]).index: tf.find_bit(ci.qubits[0]).index
             for ci in tf.data if ci.operation.name == 'measure'}
    lay = tf.layout.initial_index_layout(filter_ancillas=True); il = [lay[i] for i in range(6)]
    vb = ta.layout.initial_layout.get_virtual_bits(); ilA = [None] * 6
    for v, pidx in vb.items():
        if v._register is not None and v._register.name == 'q':
            ilA[v._index] = pidx
    assert None not in ilA
    busy = {}
    for nm, q, *_ in fops:
        if nm == 'cz':
            for x in q: busy[x] = busy.get(x, 0) + 1
    control = il[5]; busiest = max(busy, key=busy.get)
    got = {
        'plain_cz': sum(1 for o in opsA if o[0] == 'cz'),
        'plain_move': sum(1 for o in opsA if o[0] == 'move'),
        'fictional_cz': sum(1 for o in fops if o[0] == 'cz'),
        'control_phys': name(control), 'busiest_phys': name(busiest),
        'plain_depth': depth_of(opsA)[0], 'plain_depth2q': depth_of(opsA)[1],
    }
    print('transpile_got', got)
    for k in ('plain_cz', 'plain_move', 'fictional_cz', 'control_phys', 'busiest_phys', 'plain_depth', 'plain_depth2q'):
        if got[k] != LOG_COUNTS[k]:
            print('WARNING mismatch vs log', k, 'got', got[k], 'log', LOG_COUNTS[k])
    variants_ops = {}
    for who, hq in (('control', control), ('busiest', busiest)):
        for mode in ('hold_lazy', 'hold_strict'):
            ops = insert_moves(fops, measF, hq, mode)
            key = f'{mode}_{who}'
            variants_ops[key] = ops
            n_mv = sum(1 for o in ops if o[0] == 'move')
            n_cz = sum(1 for o in ops if o[0] == 'cz')
            print(key, 'cz', n_cz, 'move', n_mv, 'log', LOG_COUNTS[f'{mode}_{who}_move'])
            if n_mv != LOG_COUNTS[f'{mode}_{who}_move'] or n_cz != LOG_COUNTS[f'{mode}_{who}_cz']:
                print('WARNING mismatch vs log for', key)
    blob = {
        'il_names': il_names, 'ilA': ilA, 'il': il,
        'control': control, 'busiest': busiest,
        'opsA': opsA, 'measA': measA, 'measF': measF,
        'variants_ops': variants_ops,
        'busy': {name(k): v for k, v in sorted(busy.items(), key=lambda kv: -kv[1])},
        'wall_s': round(time.time() - t0, 1),
    }
    # ops contain Qiskit instruction objects; pickle them
    pickle.dump(blob, open(PKL, 'wb'))
    print('saved', PKL, 'wall_s', blob['wall_s'])

def _base_res(blob):
    per_seed = []
    for s in SEEDS:
        r = {'seed': s, **{k: v for k, v in LOG_COUNTS.items()}}
        r['busy_cz_by_qubit'] = blob['busy']
        per_seed.append(r)
    res = {
        'machine': 'iqm_star24',
        'label': 'IQM Star 24 (Resonance alias sirius), live Dec 2 metrics, offline compile',
        'tag': 'MODELED',
        'seeds': SEEDS,
        'seed_note': 'initial layout is fixed (top-6 qubits); all 8 seeds gave identical counts (logs/run_star24.log)',
        'best_seed_by_plain_total': 1,
        'qubits_chosen_top6': blob['il_names'],
        'qubit_choice_rule': 'Requested initial layout: top 6 by cz(q,COMPR1) fid x sqrt(MOVE-pair fid) x prx fid x (1-readout err). Star is all-to-all via the resonator so no SWAPs are needed.',
        'plain_layout_note': 'IQM transpile_to_IQM MOVE routing did not keep the requested top-6 initial_layout. The compiled plain circuit acts on the six qubits in measA (the measure_all map). That measurement-derived layout is used for plain ESP/DM/ideal-check. The Qiskit initial_layout field still lists the requested top-6 and does not match the ops; using it makes 40/42 ideal-check inputs fail (states are prepared on unused qubits). Hold variants are built from the fictional (no-MOVE-routing) circuit, which does keep the requested top-6.',
        'calibrated_qubits': [q for q, r in rows.items() if r['cz_qr_fid']],
        'n_calibrated': sum(1 for r in rows.values() if r['cz_qr_fid']),
        'move_counted_as_two_qubit': True,
        'move_counted_as_two_qubit_note': 'Each MOVE is counted in n2q_total (CZ + MOVE) and is given a two-qubit depolarizing error in ESP and DM success. Per-MOVE error = 1 - sqrt(F_irb.move, n_interleaved_gates=2); the IRB figure is read as a MOVE pair (in+out). This is a MODELED interpretation.',
        'move_error_model': 'per-MOVE error = 1 - sqrt(F_irb.move, n_interleaved_gates=2), i.e. the IRB figure is read as a MOVE pair (in+out); MODELED interpretation',
        'resonator_idle': 'no decoherence applied while a state sits in COMPR1 (resonator T1/T2 not in the quality-metric set): optimistic for the hold variants',
        'error_rate_source': M.SOURCES['iqm_live'],
        'unavailable_rates': 'COMPR1 (central resonator) T1 and T2 are not in the Dec 2 quality-metric set, so resonator idle is not modeled. 8 of 24 qubits (QB6, QB7, QB12, QB14, QB16, QB18, QB22, QB24) have no CZ/MOVE/PRX/readout/T1/T2 metrics and were not used. A published device-wide median set separate from this live calibration was not used.',
        'per_seed': per_seed,
        'durations_s': durs,
        'logical_qubits': 6,
        'physical_qubits_used': 6,
        'device_qubits': 24,
        'busiest_qubit': {
            'phys': name(blob['busiest']),
            'logical': blob['il'].index(blob['busiest']) if blob['busiest'] in blob['il'] else None,
            'control_phys': name(blob['control']),
            'control_logical': 5,
        },
        'busiest_is_control_all_seeds': False,
    }
    return res

def stage_esp():
    blob = pickle.load(open(PKL, 'rb'))
    res = _base_res(blob)
    # plain: full evaluate minus DM (done in a later stage) — but evaluate() includes DM.
    # Compute ESP + counts + depth here; ideal-check and DM later.
    def cheap(ops, meas, il, label):
        n_cz = sum(1 for o in ops if o[0] == 'cz')
        n_mv = sum(1 for o in ops if o[0] == 'move')
        dep, dep2 = depth_of(ops)
        xe = lambda p: 1 - rows[name(p)]['prx_fid']
        prep = float(np.mean([np.prod([1 - xe(il[i]) for i in range(6) if ((v | (c << 5)) >> i) & 1]) for c, v in INPUTS]))
        e = esp(ops, meas, ero, lambda q, t: __import__('m_common').proc_fid_idle(t, *T12(q)), prep, resonators=(RES,))
        e2 = [o[3] for o in ops if len(o[1]) == 2]
        return {
            'variant': label, 'cz': n_cz, 'move': n_mv, 'n2q_total': n_cz + n_mv,
            'depth': dep, 'depth2q': dep2,
            'esp': e,
            'mean_2q_error_on_used_ops': float(np.mean(e2)) if e2 else None,
            'n2q': n_cz + n_mv,  # alias used by some tables
        }
    # Plain circuit qubits are the measure map, not Qiskit initial_layout (see plain_layout_note).
    il_plain = [blob['measA'][i] for i in range(6)]
    res['plain_qubits_used'] = il_plain
    res['plain'] = cheap(blob['opsA'], blob['measA'], il_plain, 'plain mapping (IQM transpile_to_IQM MOVE routing)')
    for who, hq in (('control', blob['control']), ('busiest', blob['busiest'])):
        for mode in ('hold_lazy', 'hold_strict'):
            k = f'{mode}_{who}'
            desc = f"{DESC[mode]} (held qubit = {who}, {name(hq)})"
            res[k] = cheap(blob['variants_ops'][k], blob['measF'], blob['il'], desc)
    bestk = min(
        [k for k in res if k.startswith('hold_')],
        key=lambda k: (res[k]['n2q_total'], res[k]['depth']),
    )
    res['best_hold_variant'] = bestk
    res['stage'] = 'esp'
    res['transpile_wall_s'] = blob['wall_s']
    save_partial(res)
    for k in ['plain'] + [k for k in res if k.startswith('hold_')]:
        v = res[k]
        print(k, {x: v.get(x) for x in ('cz', 'move', 'n2q_total', 'depth', 'depth2q')},
              'esp_total', round(v['esp']['esp_total'], 6))
    print('best_hold_variant', bestk)

def stage_ideal(which='all'):
    blob = pickle.load(open(PKL, 'rb'))
    res = load_partial()
    il_plain = [blob['measA'][i] for i in range(6)]
    items = [('plain', blob['opsA'], blob['measA'], il_plain)]
    for k in ('hold_lazy_control', 'hold_strict_control', 'hold_lazy_busiest', 'hold_strict_busiest'):
        items.append((k, blob['variants_ops'][k], blob['measF'], blob['il']))
    if which != 'all':
        items = [it for it in items if it[0] == which]
    t0 = time.time()
    for k, ops, meas, il in items:
        bad = ideal_check(ops, meas, il)
        res[k]['ideal_check_wrong_inputs'] = bad
        print(k, 'ideal_check_wrong_inputs', bad, flush=True)
    res['stage'] = 'ideal'
    res['ideal_wall_s'] = res.get('ideal_wall_s', 0) + round(time.time() - t0, 1)
    save_partial(res)

def stage_dm(which, include_idle, start=0, n=7):
    """Density-matrix success for 42 inputs, in slices. which='plain' or a hold key."""
    blob = pickle.load(open(PKL, 'rb'))
    res = load_partial()
    if which == 'plain':
        ops, meas, il = blob['opsA'], blob['measA'], [blob['measA'][i] for i in range(6)]
    else:
        ops, meas, il = blob['variants_ops'][which], blob['measF'], blob['il']
    xe = lambda p: 1 - rows[name(p)]['prx_fid']
    tag = 'dm_idle' if include_idle else 'dm_no_idle'
    key = f'_partial_{which}_{tag}'
    part = res.get(key, [])
    end = min(start + n, len(INPUTS))
    # only compute missing
    if len(part) < start:
        raise SystemExit(f'{key} has only {len(part)} entries, cannot start at {start}')
    t0 = time.time()
    # reuse dm_success but only for a slice by temporarily... just call on slice via a local loop
    from m_compile_estimate import _build
    from qiskit_aer import AerSimulator
    sim = AerSimulator(method='density_matrix')
    chunk = []
    for c, v in INPUTS[start:end]:
        x = v | (c << 5)
        qc, cmap, k = _build(ops, meas, il, x, xe, T12, include_idle, (RES,), True)
        p = np.asarray(sim.run(qc).result().data()['probabilities'])
        from m_common import expected
        want = expected(c, v)
        idx = np.arange(2 ** k)
        pr = np.ones(2 ** k)
        for cb in range(6):
            bit = (idx >> cmap[meas[cb]]) & 1
            wb = (want >> cb) & 1
            r = ero(meas[cb])
            p01, p10 = (r if isinstance(r, tuple) else (r, r))
            pr *= np.where(bit == 0, (1 - p01) if wb == 0 else p01, p10 if wb == 0 else (1 - p10))
        chunk.append(float((p * pr).sum()))
        print(f'  {which} idle={include_idle} input {start+len(chunk)-1} c={c} v={v} p={chunk[-1]:.6f}', flush=True)
    part = part[:start] + chunk
    res[key] = part
    print(f'{key} now {len(part)}/{len(INPUTS)} wall_s {round(time.time()-t0,1)}', flush=True)
    if len(part) == len(INPUTS):
        arr = np.array(part)
        if include_idle:
            res[which]['dm_success_by_input'] = part
            res[which]['dm_success_mean'] = float(arr.mean())
            res[which]['dm_success_min'] = float(arr.min())
            res[which]['dm_success_max'] = float(arr.max())
        else:
            res[which]['dm_success_no_idle_by_input'] = part
            res[which]['dm_success_no_idle_mean'] = float(arr.mean())
        print(which, tag, 'mean', float(arr.mean()), 'min', float(arr.min()), 'max', float(arr.max()))
    res['stage'] = f'dm:{which}:{tag}:{len(part)}'
    save_partial(res)

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=['transpile', 'esp', 'ideal', 'dm'])
    p.add_argument('--which', default='all')
    p.add_argument('--idle', default='1', choices=['0', '1'])
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--n', type=int, default=7)
    a = p.parse_args()
    if a.stage == 'transpile':
        stage_transpile()
    elif a.stage == 'esp':
        stage_esp()
    elif a.stage == 'ideal':
        stage_ideal(a.which)
    else:
        stage_dm(a.which, a.idle == '1', a.start, a.n)
