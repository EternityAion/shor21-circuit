"""Item 1 encoder validation. MEASURED. Writes data/validation.json.
Toys:
  (V1) k=0, identity on 8 points: must be SAT; decode and simulate.
  (V2) a single Toffoli (controls 0,1, target 2) as a 8-point (or 64-point) spec:
       k=0 must be UNSAT with a verified DRAT certificate (Toffoli is not affine);
       k=1 must be SAT, decoded circuit must match the spec by simulation.
  (V3) the real 42-point controlled-x4-mod-21 spec at k=0 must be UNSAT with a
       verified certificate. Independently, a linear-algebra check shows the
       42-point map is not affine (MEASURED).
"""
from __future__ import annotations
import os, sys, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from encode import (encode, dump_meta_json, assignment_from_sat_line, decode,
                    verify_decoded, spec_42, bits, N, CTRL, invertible, matvec, identity)
from solve import run_cadical, verify_drat

ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
DATA=os.path.join(ROOT,'data')
CNF=os.path.join(ROOT,'cnf')
PROOFS=os.path.join(ROOT,'proofs')
LOGS=os.path.join(ROOT,'logs')
os.makedirs(DATA,exist_ok=True)

def sha(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()

def solve_instance(tag, k, pairs, timeout=30, also_64=False):
    C,meta=encode(k, pairs=pairs, tag=tag)
    cnf=os.path.join(CNF,f'val_{tag}_k{k}.cnf')
    meta_p=os.path.join(CNF,f'val_{tag}_k{k}.meta.json')
    proof=os.path.join(PROOFS,f'val_{tag}_k{k}.drat')
    log=os.path.join(LOGS,f'val_{tag}_k{k}.cadical.log')
    wit=os.path.join(PROOFS,f'val_{tag}_k{k}.witness.txt')
    vlog=os.path.join(LOGS,f'val_{tag}_k{k}.drat-trim.log')
    C.write_dimacs(cnf, comment=f'validation {tag} k={k} pairs={len(pairs)}')
    dump_meta_json(meta, meta_p)
    rec=run_cadical(cnf, proof, log, wit, timeout_s=timeout, seed=20261203)
    rec.update({'tag':tag,'k':k,'n_vars':meta['n_vars'],'n_clauses':meta['n_clauses'],
                'cnf':cnf,'cnf_sha256':sha(cnf),'proof':proof,'log':log})
    if rec['status']=='unsat':
        v=verify_drat(cnf, proof, vlog)
        rec['certificate_verified']=v['verified']
        rec['verify']=v
        rec['verify_log']=vlog
    elif rec['status']=='sat':
        val=assignment_from_sat_line(wit, meta['n_vars'])
        # also parse from the cadical log in case witness is short
        if len(val)<10:
            val=assignment_from_sat_line(log, meta['n_vars'])
        dec=decode(meta,val)
        chk=verify_decoded(dec, pairs, also_all_64=also_64)
        rec['decoded']={'layers':dec['layers'],'toffolis':dec['toffolis']}
        rec['sim_check']=chk
        rec['decode_ok']=bool(chk['pairs_ok'] and chk['layers_invertible'])
    return rec

def affine_fit_possible(pairs, n=N):
    """Try to solve A,b over GF(2) for y = A x + b on the given pairs.
    Returns (possible, reason). MEASURED linear algebra, not SAT."""
    # Variables: 36 A bits + 6 b bits. Each pair gives n linear equations.
    # Build a system M u = rhs over GF(2).
    rows=[]
    for xin,xout in pairs:
        x=bits(xin,n); y=bits(xout,n)
        for r in range(n):
            # A[r][c] * x[c] xor b[r] = y[r]
            eq=[0]*(n*n+n)
            for c in range(n):
                if x[c]:
                    eq[r*n+c]=1
            eq[n*n+r]=1  # b[r]
            rows.append((eq,y[r]))
    # Gauss-Jordan
    m=n*n+n
    M=[r[0]+[r[1]] for r in rows]
    R=len(M); lead=-1
    used=[False]*R
    for col in range(m):
        piv=None
        for i in range(R):
            if not used[i] and M[i][col]:
                piv=i; break
        if piv is None:
            continue
        used[piv]=True
        for i in range(R):
            if i!=piv and M[i][col]:
                for j in range(m+1):
                    M[i][j]^=M[piv][j]
    for i in range(R):
        if all(M[i][j]==0 for j in range(m)) and M[i][m]==1:
            return False, 'inconsistent linear system over GF(2) (the map is not affine on these points)'
    return True, 'consistent linear system (an affine map fits these points, invertibility of A not yet required)'

def not_affine_x4_argument():
    """Direct argument that the 42-point controlled-x4 map is not affine. MEASURED."""
    pairs=spec_42()
    possible, reason=affine_fit_possible(pairs)
    # also the constructive argument in the note: identity on a 5-bit basis when c=0
    # f(0)=0, f(v)=v for v in {1,2,4,8,16} (and c=0), so if affine then b=0 and
    # A is identity on the bit5=0 subspace. Then A e_5 would have to equal
    # (4v mod 21) XOR v XOR e_5, independent of v, which it is not.
    diffs={}
    for v in range(21):
        xin=v|(1<<CTRL)
        xout=((4*v)%21)|(1<<CTRL)
        # If b=0 and A|_(bit5=0)=I, then A(v+e5)+b = v + A e5, so A e5 = xout XOR xin
        # (xin = v xor e5, xout = (4v%21) xor e5, so xout xor xin = (4v%21) xor v)
        diffs[v]= ((4*v)%21) ^ v
    unique=sorted(set(diffs.values()))
    return {
        'affine_fit_possible':possible,
        'affine_fit_reason':reason,
        'basis_argument_Ae5_would_have_to_equal_4v_xor_v_for_all_v':diffs,
        'those_values_are_not_constant': unique,
        'not_affine': (not possible) or (len(unique)>1),
    }

def main():
    report={'tag':'MEASURED (encoder validation)','seed':20261203,'steps':{}}
    # V1: identity, k=0
    id_pairs=[(x,x) for x in range(8)]  # a small set of identity points; still forces A=I,b=0 on a subspace
    # use all 64 to make the toy obviously identity
    id_pairs=[(x,x) for x in range(64)]
    report['steps']['V1_identity_k0']=solve_instance('identity64',0,id_pairs,timeout=30,also_64=True)
    # V2: single Toffoli on (0,1,2)
    def tof(x):
        t=x
        if (x&1) and ((x>>1)&1):
            t^=(1<<2)
        return t
    tof_pairs=[(x,tof(x)) for x in range(64)]
    report['steps']['V2_toffoli_k0_should_unsat']=solve_instance('toffoli64',0,tof_pairs,timeout=30)
    report['steps']['V2_toffoli_k1_should_sat']=solve_instance('toffoli64',1,tof_pairs,timeout=60,also_64=True)
    # V3: real spec k=0
    report['x4_not_affine_linear_algebra']=not_affine_x4_argument()
    report['steps']['V3_x4mod21_k0_should_unsat']=solve_instance('x4mod21_42',0,spec_42(),timeout=60)
    # verdicts
    v1=report['steps']['V1_identity_k0']
    v2u=report['steps']['V2_toffoli_k0_should_unsat']
    v2s=report['steps']['V2_toffoli_k1_should_sat']
    v3=report['steps']['V3_x4mod21_k0_should_unsat']
    report['pass']={
        'V1_sat_and_sim_ok': v1.get('status')=='sat' and v1.get('decode_ok') and v1.get('sim_check',{}).get('pairs_ok'),
        'V2_k0_unsat_cert_verified': v2u.get('status')=='unsat' and v2u.get('certificate_verified') is True,
        'V2_k1_sat_and_sim_ok': v2s.get('status')=='sat' and v2s.get('decode_ok') and v2s.get('sim_check',{}).get('pairs_ok'),
        'V3_k0_unsat_cert_verified': v3.get('status')=='unsat' and v3.get('certificate_verified') is True,
        'V3_linear_algebra_not_affine': report['x4_not_affine_linear_algebra']['not_affine'],
    }
    report['all_passed']=all(report['pass'].values())
    out=os.path.join(DATA,'validation.json')
    json.dump(report, open(out,'w'), indent=1)
    print(json.dumps({'all_passed':report['all_passed'],'pass':report['pass'],
                      'sizes':{n:{'status':report['steps'][n]['status'],
                                  'vars':report['steps'][n]['n_vars'],
                                  'clauses':report['steps'][n]['n_clauses'],
                                  'wall_s':report['steps'][n]['wall_s'],
                                  'cert':report['steps'][n].get('certificate_verified'),
                                  'decode_ok':report['steps'][n].get('decode_ok')}
                               for n in report['steps']}}, indent=2))
    return 0 if report['all_passed'] else 1

if __name__=='__main__':
    sys.exit(main())
