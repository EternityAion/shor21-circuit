"""Bottom-up exactly-k SAT search for the 42-point controlled x4-mod-21 spec.
TOTAL solver-process wall budget: 2 hours. One CaDiCaL process at a time.
Does not start a 40-Toffoli run as a special case; k increases 0,1,2,... until
the budget is gone, a step times out (status=unknown, not a lower bound), or a
SAT circuit is found and verified by simulation.

After every k, writes results/summary.json and results/kXXX.json so the work
survives interruption.

'At most K' is proven only when 0..K are all UNSAT with verified DRAT certificates.
"""
from __future__ import annotations
import os, sys, json, time, datetime, hashlib, signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from encode import encode, dump_meta_json, assignment_from_sat_line, decode, verify_decoded, spec_42
from solve import run_cadical, verify_drat, SEED_DEFAULT

ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
CNF=os.path.join(ROOT,'cnf')
PROOFS=os.path.join(ROOT,'proofs')
LOGS=os.path.join(ROOT,'logs')
RES=os.path.join(ROOT,'results')
for d in (CNF,PROOFS,LOGS,RES):
    os.makedirs(d,exist_ok=True)

BUDGET=7200.0
SEED=SEED_DEFAULT
PAIRS=spec_42()

def now_et():
    # box clock is America/New_York
    return datetime.datetime.now().astimezone().isoformat()

def sha(p):
    if not os.path.exists(p): return None
    return hashlib.sha256(open(p,'rb').read()).hexdigest()

def load_summary():
    p=os.path.join(RES,'summary.json')
    if os.path.exists(p):
        return json.load(open(p))
    return {
        'started_at_et':now_et(),
        'tag':'MEASURED (solver outcomes and certificates); the SAT model is exact for the stated gate set',
        'budget_s':BUDGET,'billed_s':0.0,'remaining_s':BUDGET,
        'seed':SEED,'spec':'42-point controlled x4 mod 21, 6 lines, no helpers, free Aff(6,2) layers',
        'at_most_encoding':'each k is EXACTLY k Toffoli slots; "at most K" = 0..K all verified UNSAT',
        'steps':[],
        'highest_proven_at_most':None,  # largest K with 0..K verified UNSAT
        'first_sat_k':None,
        'stopped':None,
        'pid':os.getpid(),
    }

def save_summary(S):
    S['updated_at_et']=now_et()
    S['remaining_s']=round(max(0.0, BUDGET-S['billed_s']),3)
    p=os.path.join(RES,'summary.json')
    tmp=p+'.tmp'
    json.dump(S, open(tmp,'w'), indent=1)
    os.replace(tmp,p)

def proven_at_most(steps):
    k= -1
    for st in steps:
        if st.get('status')=='unsat' and st.get('certificate_verified') is True:
            if st['k']==k+1:
                k=st['k']
            else:
                break
        else:
            break
    return None if k<0 else k

def run_one(k, remain):
    tag=f'k{k:03d}'
    C,meta=encode(k, pairs=PAIRS, tag=f'x4mod21_42_k{k}')
    cnf=os.path.join(CNF,f'{tag}.cnf')
    meta_p=os.path.join(CNF,f'{tag}.meta.json')
    proof=os.path.join(PROOFS,f'{tag}.drat')
    log=os.path.join(LOGS,f'{tag}.cadical.log')
    wit=os.path.join(PROOFS,f'{tag}.witness.txt')
    vlog=os.path.join(LOGS,f'{tag}.drat-trim.log')
    enc_t0=time.monotonic()
    C.write_dimacs(cnf, comment=f'exactly k={k} Toffolis, 42-point x4-mod-21, free Aff(6,2) layers, seed={SEED}')
    dump_meta_json(meta, meta_p)
    enc_s=time.monotonic()-enc_t0
    rec={'k':k,'status':None,'n_vars':meta['n_vars'],'n_clauses':meta['n_clauses'],
         'encode_s':round(enc_s,3),'cnf':os.path.relpath(cnf,ROOT),'cnf_sha256':sha(cnf),
         'meta':os.path.relpath(meta_p,ROOT),'proof':os.path.relpath(proof,ROOT),
         'log':os.path.relpath(log,ROOT),'seed':SEED,
         'started_at_et':now_et()}
    sol=run_cadical(cnf, proof, log, wit, timeout_s=max(1,int(remain)), seed=SEED)
    rec.update({kk:sol[kk] for kk in ('status','returncode','wall_s','process_s','billed_s','timeout_s')})
    rec['finished_at_et']=now_et()
    rec['proof_sha256']=sha(proof) if os.path.exists(proof) else None
    rec['proof_bytes']=os.path.getsize(proof) if os.path.exists(proof) else 0
    if rec['status']=='unsat':
        v=verify_drat(cnf, proof, vlog, timeout_s=min(1800, max(60,int(remain))))
        rec['certificate_verified']=v['verified']
        rec['verify_returncode']=v['returncode']
        rec['verify_wall_s']=v['wall_s']
        rec['verify_log']=os.path.relpath(vlog,ROOT)
        rec['claim']=('no circuit with exactly %d Toffolis exists in this model'%k
                      if v['verified'] else
                      'UNSAT reported but certificate was NOT verified — not a lower bound')
    elif rec['status']=='sat':
        val=assignment_from_sat_line(wit, meta['n_vars'])
        if len(val)<10:
            val=assignment_from_sat_line(log, meta['n_vars'])
        dec=decode(meta,val)
        chk=verify_decoded(dec, PAIRS, also_all_64=True)
        rec['decoded']={'toffolis':[list(t) for t in dec['toffolis']],
                        'n_layers':len(dec['layers'])}
        rec['sim_42_ok']=chk['pairs_ok']
        rec['sim_42_fail']=chk['pairs_fail']
        rec['layers_invertible']=chk['layers_invertible']
        rec['all64_is_permutation']=chk['all64_is_permutation']
        # also check 42-point control restored (implied) and write the circuit
        circ_p=os.path.join(RES,f'{tag}_circuit.json')
        json.dump({'k':k,'layers':dec['layers'],'toffolis':[list(t) for t in dec['toffolis']],
                   'sim_check':{kk:chk[kk] for kk in chk if kk!='all64'},
                   'all64_images':chk['all64']}, open(circ_p,'w'), indent=1)
        rec['circuit']=os.path.relpath(circ_p,ROOT)
        rec['circuit_sha256']=sha(circ_p)
        rec['decode_ok']=bool(chk['pairs_ok'] and chk['layers_invertible'])
        rec['certificate_verified']=None
        rec['claim']=('found a %d-Toffoli circuit in this model; simulation on 42 points %s; 64-state permutation %s'
                      %(k, 'OK' if chk['pairs_ok'] else 'FAILED',
                        'yes' if chk['all64_is_permutation'] else 'no/unknown'))
    elif rec['status']=='timeout':
        rec['certificate_verified']=False
        rec['claim']='unknown (hit the time cap without finishing); NOT a lower bound'
    else:
        rec['certificate_verified']=False
        rec['claim']='solver error; NOT a lower bound'
    json.dump(rec, open(os.path.join(RES,f'{tag}.json'),'w'), indent=1)
    return rec

def main():
    S=load_summary()
    S['pid']=os.getpid()
    if 'started_at_et' not in S or not S.get('steps'):
        S['started_at_et']=now_et()
        S['billed_s']=0.0
    open(os.path.join(RES,'driver.pid'),'w').write(str(os.getpid())+'\n')
    done={st['k'] for st in S.get('steps',[]) if st.get('status') in ('sat','unsat','timeout','error')}
    save_summary(S)
    k=0
    while True:
        remain=BUDGET-S['billed_s']
        if remain<1:
            S['stopped']='budget exhausted'
            break
        if k in done:
            k+=1
            continue
        if k>=40:
            # Explicitly do not start a 40-Toffoli (or larger) run in stage 1.
            S['stopped']='reached k=40 without a GO to start the 40-Toffoli run; smaller k are complete'
            break
        print(f'=== start k={k} remain={remain:.1f}s at {now_et()} ===', flush=True)
        rec=run_one(k, remain)
        S['billed_s']=round(S['billed_s']+rec['billed_s'],3)
        S['steps'].append(rec)
        S['highest_proven_at_most']=proven_at_most(S['steps'])
        if rec['status']=='sat' and rec.get('decode_ok'):
            S['first_sat_k']=k
            S['stopped']='SAT at k=%d (verified by simulation); exact minimum in this model is this k if all smaller k are verified UNSAT'%k
            save_summary(S)
            print(json.dumps({kk:rec[kk] for kk in rec if kk not in ('decoded',)}), flush=True)
            break
        if rec['status']=='timeout':
            S['stopped']='k=%d hit the cap without finishing (unknown, not a lower bound)'%k
            save_summary(S)
            print('timeout at k',k, flush=True)
            break
        if rec['status']=='error':
            S['stopped']='solver error at k=%d'%k
            save_summary(S)
            break
        save_summary(S)
        print(f"k={k} status={rec['status']} billed={rec['billed_s']} cert={rec.get('certificate_verified')} proven_at_most={S['highest_proven_at_most']}", flush=True)
        k+=1
    S['finished_at_et']=now_et()
    save_summary(S)
    print('DRIVER DONE', S.get('stopped'), 'proven_at_most', S.get('highest_proven_at_most'), flush=True)

if __name__=='__main__':
    main()
