import numpy as np, math, json
from fractions import Fraction
exec(open('s3_stats.py').read().split('# --- post-processing')[0])
M=1024;N=21
def fac_from_r(r,g=2):
    if r is None or r%2: return False
    h=pow(g,r//2,N); return any(1<math.gcd(h+s,N)<N for s in (-1,1))
def V(y,mode):
    if y==0: return []
    if mode=='limit_den_N': return [Fraction(y,M).limit_denominator(N).denominator]
    if mode=='limit_den_N-1': return [Fraction(y,M).limit_denominator(N-1).denominator]
    if mode=='limit_den_N_with_order_check':
        r=Fraction(y,M).limit_denominator(N).denominator; return [r] 
    if mode=='all_convergents':
        from s3_stats import convergents
def convergents(y):
    num,den=y,M; terms=[]
    while den:
        q=num//den; terms.append(q); num,den=den,num-q*den
    out=[]
    for i in range(len(terms)):
        fr=Fraction(terms[i])
        for t in reversed(terms[:i]): fr=t+1/fr
        out.append(fr)
    return out
def cands(y,mode):
    if y==0: return []
    if mode.startswith('limit_den_'):
        L=N if mode.endswith('_N') else N-1
        return [Fraction(y,M).limit_denominator(L).denominator]
    if mode=='all_convergents_lt_N':
        return [c.denominator for c in convergents(y) if 0<c.denominator<N]
    if mode=='all_convergents_le_N':
        return [c.denominator for c in convergents(y) if 0<c.denominator<=N]
out={}
for mode in ('limit_den_N','limit_den_N-1','all_convergents_lt_N','all_convergents_le_N'):
    out[mode]={}
    for lab,P in (('random',U),('perfect_qc_base2',P2),('base4_ideal',P4)):
        f=o=0
        for y in range(M):
            cs=cands(y,mode)
            f+=P[y]*any(fac_from_r(r) for r in cs)
            o+=P[y]*(6 in cs[-1:] )
        out[mode][lab]=(round(f,4),round(o,4))
print(json.dumps(out,indent=1))
print('--- order definitions, all_convergents_lt_N')
for lab,P in (('random',U),('perfect_qc_base2',P2),('base4_ideal',P4)):
    a=b=c=0
    for y in range(M):
        cs=cands(y,'all_convergents_lt_N')
        a+=P[y]*(6 in cs)
        b+=P[y]*any(pow(2,r,N)==1 for r in cs)
        c+=P[y]*(len(cs)>0 and cs[-1]==6)
    print(lab,'any_denominator==6:',round(a,4),' any_r_with_2^r=1:',round(b,4),' last==6:',round(c,4))
# ---- save canonical reproduction (definitions that match the brief's numbers)
res={'definition_factors':'CF expansion of y/1024; every convergent denominator r<21 is tried; success if any even r gives a nontrivial gcd(2^(r/2)+-1,21)',
     'definition_order_brief':'some convergent denominator r<21 satisfies 2^r = 1 mod 21 (r in {6,12,18}: a verified multiple of the order)',
     'definition_order_strict':'some convergent denominator equals exactly 6'}
for lab,P in (('random',U),('perfect_qc_base2',P2),('base4_ideal',P4)):
    f=a=b=0
    for y in range(M):
        cs=cands(y,'all_convergents_lt_N')
        f+=P[y]*any(fac_from_r(r) for r in cs); a+=P[y]*any(pow(2,r,N)==1 for r in cs); b+=P[y]*(6 in cs)
    res[lab]={'factors_found':float(f),'order_multiple_verified':float(a),'order_exactly_6':float(b)}
json.dump(res,open('../data/s3_postprocessing_reproduction.json','w'),indent=1)
print(json.dumps(res,indent=1))
