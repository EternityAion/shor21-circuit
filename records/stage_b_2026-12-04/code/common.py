import numpy as np, math, sys, os
from fractions import Fraction
HERE=os.path.dirname(os.path.abspath(__file__))
M=1024; N=21
def ideal(g,t=10):
    vals={}
    for x in range(M): vals.setdefault(pow(g,x,N),[]).append(x)
    y=np.arange(M); P=np.zeros(M)
    for v,xs in vals.items():
        amp=np.exp(-2j*np.pi*np.outer(y,np.array(xs))/M).sum(1)/M; P+=np.abs(amp)**2
    return P
LOBE=sorted(set(list(range(168,175))+list(range(850,857))))   # S3 pre-registered 14 bins
P_RAND=len(LOBE)/M
def cf_denominators(y):
    num,den=y,M; terms=[]
    while den:
        q=num//den; terms.append(q); num,den=den,num-q*den
    out=[]
    for i in range(len(terms)):
        fr=Fraction(terms[i])
        for t in reversed(terms[:i]): fr=t+1/fr
        out.append(fr.denominator)
    return out
R6=np.array([ (y>0 and 6 in [d for d in cf_denominators(y) if 0<d<N]) for y in range(M)],bool)
LOBEMASK=np.zeros(M,bool); LOBEMASK[LOBE]=True
BR=np.array([int(format(i,'010b')[::-1],2) for i in range(M)])
def counts_to_hist(counts,bitrev):
    h=np.zeros(M)
    for k,c in counts.items():
        y=int(k.replace(' ',''),2)
        h[BR[y] if bitrev else y]+=c
    return h
def n_one(p1,p0,z=5.0,zb=1.2816):
    if p1<=p0: return float('inf')
    return ((z*math.sqrt(p0*(1-p0))+zb*math.sqrt(p1*(1-p1)))/(p1-p0))**2
def n_two(p1,p2,z=5.0,zb=1.2816):
    """per-arm shots, equal allocation, one-sided two-proportion z test"""
    if p1<=p2: return float('inf')
    pb=(p1+p2)/2
    return ((z*math.sqrt(2*pb*(1-pb))+zb*math.sqrt(p1*(1-p1)+p2*(1-p2)))/(p1-p2))**2
def wilson(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-h,c+h
