"""S3: reproduce lobe masses and post-processing success rates. MEASURED (exact enumeration of our simulated/ideal distributions)."""
import numpy as np, json, math
from fractions import Fraction
M=1024; N=21
def ideal(g,N=21,t=10):
    M=2**t; vals={}
    for x in range(M): vals.setdefault(pow(g,x,N),[]).append(x)
    y=np.arange(M); P=np.zeros(M)
    for v,xs in vals.items():
        xs=np.array(xs); amp=np.exp(-2j*np.pi*np.outer(y,xs)/M).sum(1)/M
        P+=np.abs(amp)**2
    return P
P2=ideal(2); P4=ideal(4); Pctl=np.zeros(M); Pctl[0]=1.0
U=np.ones(M)/M
def lobe_bins(half=3):
    c1=round(M/6); c5=round(5*M/6)
    return sorted(set(list(range(c1-half,c1+half+1))+list(range(c5-half,c5+half+1))))
res={}
for half in (2,3,4):
    b=lobe_bins(half)
    res[f'{len(b)}_bins']={'bins':b,'ideal_base2':P2[b].sum(),'random':len(b)/M,'ideal_base4':P4[b].sum(),'control_no_mult':Pctl[b].sum()}
B=lobe_bins(3)
# --- post-processing
def convergents(y):
    f=Fraction(y,M); cf=[]; a=f
    # continued fraction expansion
    num,den=y,M; terms=[]
    while den:
        q=num//den; terms.append(q); num,den=den,num-q*den
    convs=[]
    for i in range(1,len(terms)+1):
        fr=Fraction(0)
        for t in reversed(terms[:i]): fr = t + (1/fr if fr else 0) if True else 0
        convs.append(fr)
    out=[]
    for i in range(len(terms)):
        fr=Fraction(terms[i])
        for t in reversed(terms[:i]): fr=t+1/fr
        out.append(fr)
    return out
def pp_typical(y,g=2):
    """Typical textbook post-processor: CF expansion of y/2^t, take the last convergent with denominator < N as r.
    If r even: try gcd(g^(r/2) +- 1, N). Success = a nontrivial factor (gives 3 and 7). No check that g^r = 1."""
    if y==0: return None,False
    cs=[c for c in convergents(y) if 0<c.denominator<N]
    r=cs[-1].denominator
    if r%2: return r,False
    h=pow(g,r//2,N)
    f={math.gcd(h-1,N),math.gcd(h+1,N)}
    return r, any(1<d<N for d in f)
def pp_checked(y,g=2):
    """Variant: also try every convergent denominator and small multiples (<N), keep the first r with g^r=1 mod N."""
    if y==0: return None,False
    for c in convergents(y):
        d=c.denominator
        if not 0<d<N: continue
        for m in range(1,N):
            r=d*m
            if r>=N: break
            if pow(g,r,N)==1:
                if r%2: return r,False
                h=pow(g,r//2,N); fs={math.gcd(h-1,N),math.gcd(h+1,N)}
                return r, any(1<x<N for x in fs)
    return None,False
def rates(P,pp):
    fac=0; order=0
    for y in range(M):
        r,ok=pp(y)
        fac+=P[y]*ok; order+=P[y]*(r==6)
    return fac,order
pp_res={}
for name,pp in (('typical_last_convergent',pp_typical),('checked_order_multiples',pp_checked)):
    pp_res[name]={}
    for lab,P in (('random',U),('perfect_qc_base2',P2),('control_no_mult',Pctl),('base4_ideal',P4)):
        f,o=rates(P,pp); pp_res[name][lab]={'factors_found':f,'exact_order_6':o}
res['post_processing']=pp_res
np.save('../data/ideal_shor_g4_distribution.npy',P4)
json.dump(res,open('../data/s3_stats_reproduction.json','w'),indent=1,default=float)
print(json.dumps(res,indent=1,default=lambda x: round(float(x),6)))
