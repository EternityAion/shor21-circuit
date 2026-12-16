"""S4 general construction: textbook controlled modular multiplier (Vedral-Barenco-Ekert / Beauregard structure,
Cuccaro ripple-carry adders, Toffoli-based), built gate by gate and verified on all 21 inputs x control 0/1 with
clean ancillas. Generic: the generator takes only (a, N) and computes a^-1 mod N by extended Euclid. MEASURED."""
import json
from s4_common import sim_perm
def build(a,N,n=5):
    W=n+1
    L={}; idx=0
    def reg(name,k):
        nonlocal idx
        L[name]=list(range(idx,idx+k)); idx+=k
    reg('c',1); reg('x',n); reg('y',W); reg('t',W); reg('z',1); reg('e',1); reg('f',1)
    C=[]
    def X(q): C.append(('x',(q,)))
    def CX(a_,b): C.append(('cx',(a_,b)))
    def CCX(a_,b,t): C.append(('ccx',(a_,b,t)))
    def maj(c,b,a_): CX(a_,b); CX(a_,c); CCX(c,b,a_)
    def uma(c,b,a_): CCX(c,b,a_); CX(a_,c); CX(c,b)
    def add(A,B,z):          # B += A mod 2^W (Cuccaro, 2W Toffolis)
        seq=[z]+A
        for i in range(W): maj(seq[i],B[i],A[i])
        for i in reversed(range(W)): uma(seq[i],B[i],A[i])
    def sub(A,B,z):          # B -= A : reverse of add
        start=len(C); add(A,B,z); blk=C[start:]; del C[start:]; C.extend(reversed(blk))
    def load(k,ctrl):        # t ^= ctrl*k  (ctrl None -> uncontrolled)
        for j in range(W):
            if (k>>j)&1: (X(L['t'][j]) if ctrl is None else CX(ctrl,L['t'][j]))
    def cadd_const(k,ctrl): load(k,ctrl); add(L['t'],L['y'],L['z'][0]); load(k,ctrl)
    def csub_const(k,ctrl): load(k,ctrl); sub(L['t'],L['y'],L['z'][0]); load(k,ctrl)
    def modadd(k,e):         # y = y + e*k mod N, y<N
        y5=L['y'][W-1]; f=L['f'][0]
        cadd_const(k,e); csub_const(N,None); CX(y5,f); cadd_const(N,f)
        csub_const(k,e); X(y5); CX(y5,f); X(y5); cadd_const(k,e)
    def mul_out(m):          # y += c*m*x mod N
        c=L['c'][0]; e=L['e'][0]
        for i in range(n):
            CCX(c,L['x'][i],e); modadd((m<<i)%N,e); CCX(c,L['x'][i],e)
    ainv=pow(a,-1,N)
    mul_out(a)
    for i in range(n):       # controlled swap x <-> y[0..n-1]
        c=L['c'][0]; CX(L['y'][i],L['x'][i]); CCX(c,L['x'][i],L['y'][i]); CX(L['y'][i],L['x'][i])
    start=len(C); mul_out(ainv); blk=C[start:]; del C[start:]; C.extend(reversed(blk))
    return C,L,idx
def verify(C,L,nl,a,N):
    ok=True
    for c in (0,1):
        for v in range(N):
            s=(c<<L['c'][0])|sum(((v>>i)&1)<<L['x'][i] for i in range(5))
            o=sim_perm(C,s,nl)
            w=(c<<L['c'][0])|sum(((((a*v)%N if c else v)>>i)&1)<<L['x'][i] for i in range(5))
            ok&= (o==w)
    return ok
if __name__=='__main__':
    res={}
    for a in (4,16,2,5):
        C,L,nl=build(a,21)
        k={'x':0,'cx':0,'ccx':0}
        for g,_ in C: k[g]+=1
        res[a]={'counts':k,'lines':nl,'ancillas_clean':nl-6,'verified_all_21_inputs_ctrl01_clean_ancillas':verify(C,L,nl,a,21)}
    json.dump({'construction':'textbook controlled modular multiplier: out-of-place y+=c*a*x mod N via 5 controlled modular constant additions (each 5 Cuccaro adders), controlled swap, uncompute with a^-1 (extended Euclid)','results':res},open('../data/s4_textbook_multiplier.json','w'),indent=1)
    print(json.dumps(res,indent=1))
