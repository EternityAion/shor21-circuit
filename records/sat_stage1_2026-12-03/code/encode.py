"""SAT encoder for a controlled x4-mod-21 block (and other 6-bit specs) in the model:

  L0 , T1 , L1 , T2 , ... , Tk , Lk

where each Ti is a Toffoli with positive controls on any 3 distinct lines, and each
Li is a FREE affine-linear reversible map x |-> A x + b over GF(2)^6 (A invertible).

Equivalence (CNOT+X layers <-> Aff(6,2)), documented in MODEL.md and below:

  * X on line i is translation by the unit vector e_i.
  * CNOT(c -> t) is the transvection I + E_{t,c} (add row/column c into t).
    The transvections generate SL(n,2). Over GF(2), GL(n,2)=SL(n,2), because
    the only nonzero scalar is 1, so det is automatically 1.
  * Therefore CNOT+X generate the full affine group Aff(n,2) = {x |-> Ax+b :
    A in GL(n,2), b in GF(2)^n}. Every CNOT+X circuit is some affine map, and
    every affine invertible map is realized by some CNOT+X circuit.
  * We therefore encode each free layer as an unknown (A,b) with A invertible
    (witnessed by a right inverse), and do not cap CNOT or X counts.

'Exactly k' Toffolis are encoded as k Toffoli slots (each is a real Toffoli, not
an identity). 'At most K' is obtained by proving exactly 0,1,...,K all UNSAT
(bottom-up). This is monotone: a Toffoli is not affine, so it cannot be absorbed
into a neighboring free layer and dropped for free. A circuit with fewer than k
Toffolis is a solution of the smaller instance, not of the exactly-k instance.

Default spec: 42 points, 6 lines, no helpers, control on line 5 restored.
  control 0: identity on v=0..20
  control 1: v -> 4v mod 21 on v=0..20
  codes 21..31 are don't-cares (not constrained).
"""
from __future__ import annotations
import json, os
from cnfutil import Cnf

N=6
CTRL=5
TOFF_CFGS=[(c1,c2,t) for t in range(N) for c1 in range(N) for c2 in range(c1+1,N) if t!=c1 and t!=c2]
assert len(TOFF_CFGS)==60

def spec_42():
    """List of (xin, xout) integers in 0..63 for the 42-point controlled-x4-mod-21 spec."""
    pairs=[]
    for c in (0,1):
        for v in range(21):
            xin=v|(c<<CTRL)
            xout=(((4*v)%21) if c else v)|(c<<CTRL)
            pairs.append((xin,xout))
    return pairs

def bits(x,n=N):
    return [(x>>i)&1 for i in range(n)]

def encode(k, pairs=None, tag='x4mod21_42'):
    """Return (cnf, meta) for exactly k Toffolis and the given I/O pairs."""
    if k<0: raise ValueError(k)
    if pairs is None: pairs=spec_42()
    C=Cnf()
    # Affine layers i=0..k: A[i][r][c], b[i][r], Ainv[i][r][c]
    A=[]; b=[]; Ainv=[]
    for i in range(k+1):
        Ai=[[C.var() for c in range(N)] for r in range(N)]
        bi=[C.var() for r in range(N)]
        Ii=[[C.var() for c in range(N)] for r in range(N)]
        A.append(Ai); b.append(bi); Ainv.append(Ii)
        # A * Ainv = I
        for r in range(N):
            for c in range(N):
                ands=[C.AND(Ai[r][p], Ii[p][c]) for p in range(N)]
                C.XOR_eq_const(ands, 1 if r==c else 0)
    # Toffoli slots j=0..k-1, one-hot over 60 configs
    S=[]
    for j in range(k):
        sj=[C.var() for _ in TOFF_CFGS]
        C.onehot(sj)
        S.append(sj)

    def apply_affine(i, x_lits):
        """y = A_i x + b_i, x_lits is length N (literals)."""
        y=[]
        for r in range(N):
            terms=[C.AND(A[i][r][c], x_lits[c]) for c in range(N)]
            terms.append(b[i][r])
            yr=C.var(); C.XOR_eq(terms, yr); y.append(yr)
        return y

    def apply_toffoli(j, y):
        flip=[]
        for q in range(N):
            us=[]
            for ci,cfg in enumerate(TOFF_CFGS):
                c1,c2,t=cfg
                if t!=q: continue
                us.append(C.AND3(S[j][ci], y[c1], y[c2]))
            flip.append(C.OR_many(us))
        z=[C.XOR2(y[q], flip[q]) for q in range(N)]
        return z

    for xin,xout in pairs:
        # input constants as unit-forced vars (keeps apply_affine uniform)
        x=[C.var() for _ in range(N)]
        xb=bits(xin)
        for q in range(N):
            C.set_const(x[q], xb[q])
        cur=x
        for j in range(k):
            cur=apply_affine(j, cur)
            cur=apply_toffoli(j, cur)
        cur=apply_affine(k, cur)
        ob=bits(xout)
        for q in range(N):
            C.set_const(cur[q], ob[q])

    meta={
        'tag':tag,'k':k,'n':N,'ctrl':CTRL,'n_pairs':len(pairs),
        'n_vars':C.n,'n_clauses':len(C.clauses),
        'toff_cfgs':TOFF_CFGS,
        'var_A':A,'var_b':b,'var_Ainv':Ainv,'var_S':S,
        'model':'exactly k positive-control Toffolis with free Aff(6,2) layers between, before and after',
    }
    C._meta=meta
    return C, meta

def assignment_from_sat_line(sat_path, n_vars):
    """Parse a CaDiCaL SAT witness (v-lines or a file of lits). Return dict var->0/1."""
    val={}
    text=open(sat_path).read().split()
    for tok in text:
        if tok in ('v','s','SATISFIABLE','UNSATISFIABLE','c','sat','unsat'): 
            continue
        try:
            lit=int(tok)
        except ValueError:
            continue
        if lit==0: continue
        val[abs(lit)] = 1 if lit>0 else 0
    return val

def decode(meta, val):
    """Extract A,b (as 0/1 lists) and Toffoli configs from a variable assignment."""
    def gv(v):
        return int(val.get(v,0))
    k=meta['k']; N=meta['n']
    layers=[]
    for i in range(k+1):
        Ai=[[gv(meta['var_A'][i][r][c]) for c in range(N)] for r in range(N)]
        bi=[gv(meta['var_b'][i][r]) for r in range(N)]
        layers.append({'A':Ai,'b':bi})
    toffs=[]
    cfgs=meta['toff_cfgs'] if not isinstance(meta['toff_cfgs'][0],list) else [tuple(x) for x in meta['toff_cfgs']]
    for j in range(k):
        hits=[ci for ci,vid in enumerate(meta['var_S'][j]) if gv(vid)==1]
        if len(hits)!=1:
            raise ValueError(f'Toffoli slot {j} not one-hot in assignment: {hits}')
        toffs.append(tuple(cfgs[hits[0]]))
    return {'k':k,'layers':layers,'toffolis':toffs}

# --- GF(2) simulation of a decoded circuit ---
def matvec(A,x,b):
    n=len(b); y=[0]*n
    for r in range(n):
        s=b[r]
        for c in range(n):
            s ^= A[r][c] & x[c]
        y[r]=s
    return y

def matmul(A,B):
    n=len(A); C=[[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            s=0
            for p in range(n):
                s ^= A[i][p] & B[p][j]
            C[i][j]=s
    return C

def identity(n):
    return [[int(i==j) for j in range(n)] for i in range(n)]

def invertible(A):
    # Gaussian elimination
    n=len(A)
    M=[row[:] for row in A]
    inv=identity(n)
    for c in range(n):
        piv=None
        for r in range(c,n):
            if M[r][c]:
                piv=r; break
        if piv is None:
            return False
        M[c],M[piv]=M[piv],M[c]
        inv[c],inv[piv]=inv[piv],inv[c]
        for r in range(n):
            if r!=c and M[r][c]:
                for j in range(n):
                    M[r][j]^=M[c][j]
                    inv[r][j]^=inv[c][j]
    return True

def apply_circ(dec, xin, n=N):
    x=bits(xin,n)
    k=dec['k']
    for j in range(k):
        x=matvec(dec['layers'][j]['A'], x, dec['layers'][j]['b'])
        c1,c2,t=dec['toffolis'][j]
        x[t]^= x[c1] & x[c2]
    x=matvec(dec['layers'][k]['A'], x, dec['layers'][k]['b'])
    return sum(x[i]<<i for i in range(n))

def verify_decoded(dec, pairs, also_all_64=True):
    out={'pairs_ok':True,'pairs_fail':[],'all64_is_permutation':None,'all64':None,
         'layers_invertible':all(invertible(L['A']) for L in dec['layers'])}
    for xin,xout in pairs:
        got=apply_circ(dec,xin)
        if got!=xout:
            out['pairs_ok']=False
            out['pairs_fail'].append({'xin':xin,'want':xout,'got':got})
    if also_all_64:
        images=[apply_circ(dec,x) for x in range(64)]
        out['all64']=images
        out['all64_is_permutation']= (len(set(images))==64 and all(0<=y<64 for y in images))
    return out

def dump_meta_json(meta, path):
    """JSON-serializable copy of the variable map (ints only)."""
    def conv(o):
        if isinstance(o,list):
            return [conv(x) for x in o]
        if isinstance(o,tuple):
            return list(o)
        return o
    slim={k:conv(v) for k,v in meta.items()}
    json.dump(slim, open(path,'w'), indent=1)

if __name__=='__main__':
    import sys
    k=int(sys.argv[1]) if len(sys.argv)>1 else 0
    C,meta=encode(k)
    print(json.dumps({k2:meta[k2] for k2 in ('k','n_vars','n_clauses','n_pairs','tag')}))
