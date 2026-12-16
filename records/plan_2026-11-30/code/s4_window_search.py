"""S4 bounded search: stochastic commutation reordering + OPTIMAL 3-line resynthesis of every 3-line window
(Dijkstra over all 8! = 40320 3-bit reversible functions, NCT library, cost = Toffoli first, then CNOT, then X).
Generic optimisation: uses only the circuit, never the constants. Start: Gidney's controlled x4 mod 21 block."""
import heapq, itertools, random, json, sys, time, pickle, os
from s4_common import *
def build_table():
    gates=[('x',(i,)) for i in range(3)]+[('cx',(i,j)) for i in range(3) for j in range(3) if i!=j]+[('ccx',(i,j,k)) for k in range(3) for i,j in [tuple(sorted(set(range(3))-{k}))]]
    def act(p,g):  # p: tuple image of 0..7 ; apply gate after p
        return tuple(sim_perm([g],v,3) for v in p)
    w={'x':1,'cx':100,'ccx':10000}
    start=tuple(range(8)); dist={start:0}; prev={start:None}; pq=[(0,start)]
    while pq:
        d,p=heapq.heappop(pq)
        if d>dist[p]: continue
        for g in gates:
            q=act(p,g); nd=d+w[g[0]]
            if nd<dist.get(q,1<<60): dist[q]=nd; prev[q]=(p,g); heapq.heappush(pq,(nd,q))
    return dist,prev
TBL='../data/opt3_table.pkl'
if os.path.exists(TBL): dist,prev=pickle.load(open(TBL,'rb'))
else:
    dist,prev=build_table(); pickle.dump((dist,prev),open(TBL,'wb'))
def synth(p):
    out=[]
    while prev[p] is not None:
        pp,g=prev[p]; out.append(g); p=pp
    return out[::-1]
def lines(g): return set(g[1])
def tgt(g): return g[1][-1]
def ctl(g): return set(g[1][:-1]) if g[0]!='x' else set()
def commute(a,b):
    return tgt(a) not in ctl(b) and tgt(b) not in ctl(a)
def rand_topo(c,rng):
    n=len(c); deps=[set() for _ in range(n)]
    for j in range(n):
        for i in range(j):
            if not commute(c[i],c[j]): deps[j].add(i)
    done=set(); out=[]; avail=[j for j in range(n) if not deps[j]]
    indeg=[len(d) for d in deps]; succ=[[] for _ in range(n)]
    for j in range(n):
        for i in deps[j]: succ[i].append(j)
    while avail:
        k=rng.randrange(len(avail)); j=avail.pop(k); out.append(c[j])
        for s in succ[j]:
            indeg[s]-=1
            if indeg[s]==0: avail.append(s)
    return out
def cost(c):
    k=counts(c); return k['ccx']*10000+k['cx']*100+k['x']
def window_pass(c):
    out=[]; i=0; n=len(c)
    while i<n:
        W=set(lines(c[i])); j=i+1
        while j<n and len(W|lines(c[j]))<=3: W|=lines(c[j]); j+=1
        win=c[i:j]
        if len(W)<3: W|=set(sorted(set(range(6))-W)[:3-len(W)])
        L=sorted(W); loc={l:k for k,l in enumerate(L)}
        lw=[(g,tuple(loc[q] for q in qs)) for g,qs in win]
        p=tuple(sim_perm(lw,v,3) for v in range(8))
        new=[(g,tuple(L[q] for q in qs)) for g,qs in synth(p)]
        out+= new if cost(new)<cost(win) else win
        i=j
    return out
def cancel_pass(c):
    changed=True
    while changed:
        changed=False
        for i in range(len(c)):
            for j in range(i+1,len(c)):
                if c[j]==c[i]:
                    del c[j]; del c[i]; changed=True; break
                if not commute(c[i],c[j]): break
            if changed: break
    return c
def search(seed,seconds):
    rng=random.Random(seed); base=block_x4(); best=list(base); cur=list(base); t0=time.time(); it=0
    while time.time()-t0<seconds:
        it+=1
        c=rand_topo(cur,rng); c=cancel_pass(c); c=window_pass(c)
        assert check_cmul(c)
        if cost(c)<=cost(cur) or rng.random()<0.02: cur=c
        if cost(c)<cost(best): best=c
        if rng.random()<0.01: cur=list(best)
    return seed,it,counts(best),best
if __name__=='__main__':
    secs=float(sys.argv[1]) if len(sys.argv)>1 else 60
    from multiprocessing import Pool
    with Pool(7) as P:
        res=P.starmap(search,[(s,secs) for s in range(7)])
    summ=[{'seed':s,'iterations':it,'best_counts':k} for s,it,k,_ in res]
    bestall=min(res,key=lambda r:cost(r[3]))
    json.dump({'method':'random commuting reorder + exact cancellation + optimal 3-line window resynthesis','seconds_per_worker':secs,
               'workers':summ,'start_counts':counts(block_x4()),'best_counts':bestall[2],'best_circuit':bestall[3],
               'best_verified_all_21_inputs_ctrl01':check_cmul(bestall[3])},open('../data/s4_window_search.json','w'),indent=1)
    print(json.dumps(summ,indent=1)); print('best',bestall[2])
