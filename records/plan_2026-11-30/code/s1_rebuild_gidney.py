"""S1: rebuild + verify Gidney's factoring-21 circuit (algassert.com/post/2500, factor21.qasm). MEASURED (our simulation)."""
import json, numpy as np, hashlib, sys
sys.path.insert(0,'.')
from revsim import *
SRC='../sources/factor21.qasm'
names,gates=parse_qasm(SRC)
VAL=[f'val{i}' for i in range(5)]; EXP=[f'exp{i}' for i in range(10)]
out={'source':'https://algassert.com/assets/2025-08-30-why-no-factor-21/factor21.qasm',
     'source_sha256':hashlib.sha256(open(SRC,'rb').read()).hexdigest()}
cnt={}
for g in gates: cnt[g[0]]=cnt.get(g[0],0)+1
out['gate_counts']=cnt
out['entangling_total_gidney_convention']=cnt['cx']+6*cnt['ccx']
out['qubits']=len(names)
# --- segment the arithmetic part (between the initial H layer and the first H of the QFT)
arith=[]; started=False
for i,g in enumerate(gates):
    if i==0: continue            # 'x val0' : accumulator initialised to 1
    if g[0]=='h' and not started: continue
    if g[0]=='h' and started: break
    started=True; arith.append(g)
pre=[g for g in gates if g[0]=='x' and False]
# first gate is 'x val0' before H layer
init=[g for g in gates[:1]]
def touches_exp(g): return [q for q in g[1] if q.startswith('exp')]
owner=[]
for g in arith:
    e=touches_exp(g); owner.append(int(e[0][3:]) if e else None)
# indices of exp-touching gates per k
first={};last={}
for i,o in enumerate(owner):
    if o is None: continue
    first.setdefault(o,i); last[o]=i
ks=sorted(first)
def table(seg,k,vals=range(32)):
    res={}
    for c in (0,1):
        for v in vals:
            bits={q:0 for q in names}
            for j in range(5): bits[f'val{j}']=(v>>j)&1
            bits[f'exp{k}']=c
            run_classical(seg,bits)
            ov=sum(bits[f'val{j}']<<j for j in range(5))
            other=[q for q in names if q.startswith('exp') and bits[q]!=(c if q==f'exp{k}' else 0)]
            res[(c,v)]=(ov,other)
    return res
def is_ok(seg,k,a):
    if k==0:   # first multiplication: input known to be 1
        t=table(seg,k,[1]); return t[(0,1)][0]==1 and t[(1,1)][0]==2 and not t[(1,1)][1]
    t=table(seg,k,range(21))
    return all(t[(c,v)][0]==((a*v)%21 if c else v) and not t[(c,v)][1] for c in (0,1) for v in range(21))
consts=[pow(2,2**k,21) for k in range(10)]
out['constants_base2']=consts
# choose split points between consecutive segments
bounds=[0]
for a,b in zip(ks[:-1],ks[1:]):
    lo,hi=last[a]+1,first[b]
    chosen=None
    for s in range(lo,hi+1):
        if is_ok(arith[bounds[-1]:s],a,consts[a]):
            chosen=s; break
    if chosen is None: raise SystemExit(f'no split for {a}')
    bounds.append(chosen)
bounds.append(len(arith))
segs=[arith[bounds[i]:bounds[i+1]] for i in range(len(ks))]
seginfo=[]
for k,seg in zip(ks,segs):
    a=consts[k]
    c={}
    for g in seg: c[g[0]]=c.get(g[0],0)+1
    full=table(seg,k,range(32))
    ok021=all(full[(cc,v)][0]==((a*v)%21 if cc else v) and not full[(cc,v)][1] for cc in (0,1) for v in range(21))
    okreach=all(full[(cc,v)][0]==((a*v)%21 if cc else v) for cc in (0,1) for v in [1,2,4,8,16,11])
    dc={str(v):[full[(0,v)][0],full[(1,v)][0]] for v in range(21,32)}
    seginfo.append({'k':k,'constant':a,'counts':c,'toffoli':c.get('ccx',0),'cnot':c.get('cx',0),'x':c.get('x',0),
                    'correct_on_all_0_20_ctrl01':ok021,'correct_on_reachable':okreach,
                    'control_restored':all(not full[(cc,v)][1] for cc in (0,1) for v in range(32)),
                    'action_on_21_31_ctrl0_ctrl1':dc})
out['segments']=seginfo
# first multiplication: is it correct only for input 1?
seg0=segs[0]; t0=table(seg0,0,range(21))
out['first_mult_correct_inputs']=[v for v in range(21) if t0[(1,v)][0]==(2*v)%21 and t0[(0,v)][0]==v]
# reverse relation: is the x16 block the exact gate-reverse of the x4 block (with control relabelled)?
def relabel(seg,k_from,k_to): return [(g,tuple(q.replace(f'exp{k_from}',f'exp{k_to}') for q in qs),p) for g,qs,p in seg]
rev=[]
for k in range(2,10):
    if consts[k]==16:
        r=list(reversed(relabel(segs[1],1,k)))
        rev.append({'k':k,'is_exact_reverse_of_k1_block':r==segs[k]})
    else:
        rev.append({'k':k,'is_identical_to_k1_block':relabel(segs[1],1,k)==segs[k]})
out['block_relations']=rev
# --- full state-vector run (deferred-measurement form of the semiclassical QFT)
sv=SV(names)
for g in gates: sv.apply(g)
P=sv.marginal(EXP)   # index = sum m_exp_k 2^k
# ideal Shor distribution
def ideal(g,N=21,t=10):
    M=2**t; vals={}
    for x in range(M): vals.setdefault(pow(g,x,N),[]).append(x)
    y=np.arange(M); P=np.zeros(M)
    for v,xs in vals.items():
        xs=np.array(xs); amp=np.exp(-2j*np.pi*np.outer(y,xs)/M).sum(1)/M
        P+=np.abs(amp)**2
    return P
Pi=ideal(2)
br=np.array([int(format(i,'010b')[::-1],2) for i in range(1024)])
tv={'direct':0.5*np.abs(P-Pi).sum(),'bit_reversed':0.5*np.abs(P[br]-Pi).sum(),
    'negated':0.5*np.abs(P[(-np.arange(1024))%1024]-Pi).sum()}
out['state_vector_TVD_vs_ideal_shor_g2']=tv
np.save('../data/gidney_sv_distribution.npy',P); np.save('../data/ideal_shor_g2_distribution.npy',Pi)
json.dump(out,open('../data/s1_gidney_rebuild.json','w'),indent=1)
print(json.dumps({k:v for k,v in out.items() if k!='segments'},indent=1))
for s in seginfo: print(s['k'],s['constant'],s['toffoli'],s['cnot'],s['x'],s['correct_on_all_0_20_ctrl01'],s['control_restored'],s['action_on_21_31_ctrl0_ctrl1'] if s['k']==1 else '')
