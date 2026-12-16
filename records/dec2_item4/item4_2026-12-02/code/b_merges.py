"""Item 4 (Dec 2, 2026) part B: honest gate-merge assessment inside the controlled x4 mod 21 block. MEASURED counts.
B1  'blooming' merges: Toffolis (or CNOTs) with the SAME controls and different targets that can be made adjacent by
    legal commutations -> one multi-target gate C^2X^m (or CX^m fan-out).
B2  'pollination' merges: resynthesise the block's truth table (42 specified points, 22 don't-cares) with
    multiple-control Toffoli (MCT) gates, transformation-based synthesis (Miller-Maslov-Dueck 2003, bidirectional),
    random don't-care fills, fixed seed. Generic: the only input is the x4 mod 21 table, computed from N=21 and the constant.
B3  join check (Section 1 any-other-constants test): synthesise the TWO-block composite table for x4|x16 (Gidney's join)
    and for the constant-swap controls x4|x4 and x16|x16 with the same method/seeds; a saving that appears only for
    x4|x16 comes from 4*16=1 (mod 21) and is banned.
Usage: python b_merges.py SECONDS SEED"""
import sys, json, time, random, hashlib
A1F='/workspace/eternity-qjr/research/shor21_2026-12-01/data/s4_dontcare_search_run1.json'
a1=[(g,tuple(q)) for g,q in json.load(open(A1F))['best_circuit']]
def tgt(g): return g[1][-1]
def ctl(g): return set(g[1][:-1])
def commute(a,b): return tgt(a) not in ctl(b) and tgt(b) not in ctl(a)
# ---------- B1
def bloom_groups(c,kind):
    c=list(c); groups=[]; used=[False]*len(c)
    for i,g in enumerate(c):
        if used[i] or g[0]!=kind: continue
        grp=[i]; used[i]=True; between=[]
        for j in range(i+1,len(c)):
            h=c[j]
            if used[j]: continue
            if h[0]==kind and ctl(h)==ctl(g) and tgt(h) not in {tgt(c[k]) for k in grp} \
               and all(commute(h,c[k]) for k in between):
                grp.append(j); used[j]=True; continue
            between.append(j)
            # stop if a gate between disturbs the shared controls or targets in a way h can't pass
            if tgt(h) in ctl(g): break
        groups.append([c[k] for k in grp])
    return groups
b1={}
for kind in ('ccx','cx'):
    gs=bloom_groups(a1,kind)
    b1[kind]={'gates':sum(len(x) for x in gs),'after_merge':len(gs),
              'group_sizes':sorted([len(x) for x in gs],reverse=True)}
# ---------- B2 / B3: MMD bidirectional synthesis
def mmd(f,n):
    """f: list, permutation of 2^n. Returns MCT gate list [(controls_mask, target_bit)] realising f (input side + output side)."""
    f=list(f); N=1<<n; inv=[0]*N
    for i,v in enumerate(f): inv[v]=i
    out_gates=[]; in_gates=[]
    def apply_out(mask,t):   # gate applied after f (on outputs)
        for i in range(N):
            v=f[i]
            if v&mask==mask: f[i]=v^(1<<t)
        for i,v in enumerate(f): inv[v]=i
    def apply_in(mask,t):    # gate applied before f (on inputs): f <- f o g
        g=lambda x: x^(1<<t) if x&mask==mask else x
        nf=[f[g(i)] for i in range(N)]
        f[:]=nf
        for i,v in enumerate(f): inv[v]=i
    def gates_to(a,b):       # MCT list mapping a -> b without disturbing smaller values (classic MMD rule)
        gs=[]; x=a
        for t in range(n):   # set bits that b has and x lacks: control on bits of x
            if (b>>t)&1 and not (x>>t)&1: gs.append((x,t)); x|=1<<t
        for t in range(n):
            if not (b>>t)&1 and (x>>t)&1: m=b; gs.append((m,t)); x&=~(1<<t)
        return gs
    for i in range(N):
        if f[i]==i: continue
        go=gates_to(f[i],i); gi=gates_to(inv[i],i)
        if sum(bin(m).count('1') for m,_ in gi) < sum(bin(m).count('1') for m,_ in go):
            for m,t in gi: apply_in(m&~(1<<t),t); in_gates.append((m&~(1<<t),t))
        else:
            for m,t in go: apply_out(m&~(1<<t),t); out_gates.append((m&~(1<<t),t))
    assert all(f[i]==i for i in range(N))
    return in_gates+out_gates[::-1]
def check(gates,f,n):
    for x in range(1<<n):
        y=x
        for m,t in gates:
            if y&m==m: y^=1<<t
        if y!=f[x]: return False
    return True
def spec_block(a,n=6,ctrl=5):
    S={}
    for c in (0,1):
        for v in range(21): S[v|(c<<ctrl)]=((a*v)%21 if c else v)|(c<<ctrl)
    return S
def spec_join(a,b):   # lines 0..4 value, 5 = control of first block, 6 = control of second block
    S={}
    for c1 in (0,1):
        for c2 in (0,1):
            for v in range(21):
                w=(a*v)%21 if c1 else v; w=(b*w)%21 if c2 else w
                S[v|(c1<<5)|(c2<<6)]=w|(c1<<5)|(c2<<6)
    return S
def fill(S,n,rng,mode):
    N=1<<n; f=[None]*N
    for x,y in S.items(): f[x]=y
    free_in=[x for x in range(N) if f[x] is None]; used=set(S.values()); free_out=[y for y in range(N) if y not in used]
    if mode=='identity_first':
        for x in list(free_in):
            if x in free_out: f[x]=x; free_out.remove(x); free_in.remove(x)
    rng.shuffle(free_out)
    for x,y in zip(free_in,free_out): f[x]=y
    return f
# native two-qubit cost of a k-control NOT (ancilla-free, all-to-all); MEASURED from Qiskit synthesis, filled in by part C
def search(S,n,seconds,seed):
    rng=random.Random(seed); best=None; t0=time.time(); trials=0
    while time.time()-t0<seconds:
        trials+=1
        f=fill(S,n,rng,'identity_first' if trials%2 else 'random')
        g=mmd(f,n)
        key=(sum(1 for m,_ in g if bin(m).count('1')>=2), len(g))
        if best is None or key<best[0]:
            assert check(g,f,n); best=(key,g,f)
    hist={}
    for m,_ in best[1]: k=bin(m).count('1'); hist[k]=hist.get(k,0)+1
    return {'trials':trials,'gates':len(best[1]),'controls_histogram':dict(sorted(hist.items())),'circuit':best[1],'filled_function':best[2]}
if __name__=='__main__':
    secs=float(sys.argv[1]); seed=int(sys.argv[2])
    out={'doc':__doc__,'seed':seed,'seconds_per_target':secs,'a1_source_sha256':hashlib.sha256(open(A1F,'rb').read()).hexdigest(),'B1':b1}
    out['B2_block_x4']=search(spec_block(4),6,secs,seed)
    out['B2_block_x16']=search(spec_block(16),6,secs,seed)
    for nm,(a,b) in {'x4|x16 (Gidney join)':(4,16),'x16|x4 (Gidney join)':(16,4),'x4|x4 (swap test)':(4,4),'x16|x16 (swap test)':(16,16)}.items():
        out['B3_join '+nm]=search(spec_join(a,b),7,secs,seed)
    json.dump(out,open(f'data/b_merges_seed{seed}.json','w'),indent=1)
    print(json.dumps({k:(v if not isinstance(v,dict) or 'circuit' not in v else {kk:vv for kk,vv in v.items() if kk not in('circuit','filled_function')}) for k,v in out.items() if k!='doc'},indent=1))
