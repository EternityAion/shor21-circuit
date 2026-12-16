"""S4 (Dec 1, variant): SAME search with one extra CLEAN ANCILLA line 6 (must start and end at 0; 16 qubits in the full circuit).
Window padding picks random extra lines so windows can use the ancilla. Original doc:
S4 (Dec 1): don't-care-aware search for a cheaper controlled x4 mod 21 (6 lines: val0..4 = 0..4, control = 5).
Spec = 42 points only: c=0 -> identity on v in 0..20; c=1 -> v -> 4v mod 21 on v in 0..20. Values 21..31 never occur.
Moves (all generic, none uses 4*16 = 1 mod 21; only the ×4 block's own spec):
  1. random commuting reorder + exact cancellation (as Nov 30)
  2. 3-line window resynthesis with LOCAL don't-cares: a window only has to match the original on the local
     3-bit patterns that actually reach it from the 42 spec inputs; choose the cheapest 3-bit NCT circuit
     (exact optimal table, cost Toffoli > CNOT > X) consistent on those patterns.
  3. gate deletion / control removal, accepted only if the 42-point spec still holds.
Every accepted circuit is re-verified on all 42 points. NCT circuits are classical permutations: no phases, no ancillas."""
import sys, os, json, time, random, pickle
import numpy as np
OLD='/workspace/eternity-qjr/research/shor21_plan_2026-11-30/code'
sys.path.insert(0,OLD); os.chdir(OLD)   # read-only use of Nov 30 helpers and data
from s4_common import block_x4, sim_perm, check_cmul, counts
dist,prev=pickle.load(open('../data/opt3_table.pkl','rb'))
PERMS=np.array(list(dist.keys()),dtype=np.int8)            # 40320 x 8
COST=np.array([dist[tuple(p)] for p in PERMS.tolist()],dtype=np.int64)
ORDER=np.argsort(COST,kind='stable'); PERMS=PERMS[ORDER]; COST=COST[ORDER]
def synth(p):
    out=[]; p=tuple(p)
    while prev[p] is not None:
        pp,g=prev[p]; out.append(g); p=pp
    return out[::-1]
SPEC_IN=[v|(c<<5) for c in (0,1) for v in range(21)]
SPEC_OUT=[(((4*v)%21) if c else v)|(c<<5) for c in (0,1) for v in range(21)]
NL=7
def ok(c): return all(sim_perm(c,x,NL)==y for x,y in zip(SPEC_IN,SPEC_OUT))
def cost(c):
    k=counts(c); return k['ccx']*10000+k['cx']*100+k['x']
def tgt(g): return g[1][-1]
def ctl(g): return set(g[1][:-1]) if g[0]!='x' else set()
def commute(a,b): return tgt(a) not in ctl(b) and tgt(b) not in ctl(a)
def rand_topo(c,rng):
    n=len(c); indeg=[0]*n; succ=[[] for _ in range(n)]
    for j in range(n):
        for i in range(j):
            if not commute(c[i],c[j]): succ[i].append(j); indeg[j]+=1
    avail=[j for j in range(n) if indeg[j]==0]; out=[]
    while avail:
        j=avail.pop(rng.randrange(len(avail))); out.append(c[j])
        for s in succ[j]:
            indeg[s]-=1
            if indeg[s]==0: avail.append(s)
    return out
def cancel(c):
    c=list(c); ch=True
    while ch:
        ch=False
        for i in range(len(c)):
            for j in range(i+1,len(c)):
                if c[j]==c[i]: del c[j]; del c[i]; ch=True; break
                if not commute(c[i],c[j]): break
            if ch: break
    return c
def apply(g,s):
    q=g[1]
    if g[0]=='x': return s^(1<<q[0])
    if g[0]=='cx': return s^(((s>>q[0])&1)<<q[1])
    return s^((((s>>q[0])&(s>>q[1]))&1)<<q[2])
def window_dc(c,rng):
    """one pass of window resynthesis with local don't-cares"""
    states=list(SPEC_IN); out=[]; i=0; n=len(c)
    while i<n:
        W=set(c[i][1]); j=i+1
        lim=rng.choice([j,n])  # sometimes stop early to vary windows
        while j<n and len(W|set(c[j][1]))<=3: W|=set(c[j][1]); j+=1
        if rng.random()<0.3 and j-i>1: j=rng.randrange(i+1,j+1)
        win=c[i:j]; W=set(); [W.update(g[1]) for g in win]
        if len(W)<3: W|=set(rng.sample(sorted(set(range(NL))-W),3-len(W)))
        L=sorted(W)
        # local spec from reachable states
        req={}
        after=[]
        for s in states:
            t=s
            for g in win: t=apply(g,t)
            after.append(t)
            loc=sum(((s>>L[k])&1)<<k for k in range(3)); lo=sum(((t>>L[k])&1)<<k for k in range(3))
            req[loc]=lo
        mask=np.ones(len(PERMS),bool)
        for a,b in req.items(): mask&=PERMS[:,a]==b
        k=int(np.argmax(mask))  # cheapest consistent (sorted by cost)
        new=[(g,tuple(L[q] for q in qs)) for g,qs in synth(PERMS[k].tolist())]
        if cost(new)<cost(win): out+=new
        else: out+=win
        states=after; i=j
    return out
def delete_moves(c,rng):
    idx=list(range(len(c))); rng.shuffle(idx)
    for i in idx[:12]:
        g=c[i]
        cands=[c[:i]+c[i+1:]]
        if g[0]=='ccx':
            a,b,t=g[1]; cands+= [c[:i]+[('cx',(a,t))]+c[i+1:], c[:i]+[('cx',(b,t))]+c[i+1:]]
        if g[0]=='cx': cands.append(c[:i]+[('x',(g[1][1],))]+c[i+1:])
        for d in cands:
            if ok(d): return d
    return c
def search(seed,seconds):
    rng=random.Random(2000+seed); base=block_x4(); assert ok(base)
    cur=list(base); best=list(base); t0=time.time(); it=0; hist=[]
    while time.time()-t0<seconds:
        it+=1
        c=cancel(rand_topo(cur,rng)); c=window_dc(c,rng)
        if rng.random()<0.2: c=delete_moves(c,rng)
        assert ok(c)
        if cost(c)<=cost(cur) or rng.random()<0.03: cur=c
        if cost(c)<cost(best): best=c; hist.append((round(time.time()-t0,1),counts(best)))
        if rng.random()<0.005: cur=list(best)
    return seed,it,counts(best),best,hist
if __name__=='__main__':
    secs=float(sys.argv[1]); W=int(sys.argv[2]); tag=sys.argv[3]
    from multiprocessing import Pool
    with Pool(W) as P: res=P.starmap(search,[(s,secs) for s in range(W)])
    b=min(res,key=lambda r:cost(r[3]))
    bc=b[3]
    rep={'method':__doc__,'seconds_per_worker':secs,'workers':[{'seed':s,'iterations':it,'best_counts':k,'improvements':h} for s,it,k,_,h in res],
         'start_counts':counts(block_x4()),'best_counts':b[2],'best_circuit':bc,
         'verified_42_spec_points':ok(bc),
         'ancilla_used':any(6 in g[1] for g in bc),
         'ctrl0_identity_on_all_32_anc0':all(sim_perm(bc,v,NL)==v for v in range(32)),
         'reverse_is_x16_on_0_20':all(sim_perm(bc[::-1],v|32,NL)==((16*v)%21)|32 for v in range(21))}
    out=f'/workspace/eternity-qjr/research/shor21_2026-12-01/data/s4_dontcare_search_anc_{tag}.json'
    json.dump(rep,open(out,'w'),indent=1); print(json.dumps({k:rep[k] for k in ['best_counts','verified_42_spec_points','ancilla_used','reverse_is_x16_on_0_20']}))
