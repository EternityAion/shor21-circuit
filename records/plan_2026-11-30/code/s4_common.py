import sys; sys.path.insert(0,'.')
from revsim import parse_qasm, run_classical
import json
def gidney_blocks():
    names,gates=parse_qasm('../sources/factor21.qasm')
    arith=[]; started=False
    for i,g in enumerate(gates):
        if i==0: continue
        if g[0]=='h' and not started: continue
        if g[0]=='h' and started: break
        started=True; arith.append(g)
    return names,gates,arith
def block_x4():
    """Gidney's controlled x4 mod 21 (multiplication k=1), lines: 0..4 = val0..val4, 5 = control."""
    names,gates,arith=gidney_blocks()
    d=json.load(open('../data/s1_gidney_rebuild.json'))
    # recover from segmentation in s1: take gates of k=1 using counts
    seg=[];
    # find first index of exp1, take 41 ccx+21 cx+8 x worth of gates starting after the k=0 block (2 cx)
    blk=arith[2:2+41+21+8]
    m={f'val{i}':i for i in range(5)}; m['exp1']=5
    out=[]
    for g,qs,_ in blk:
        out.append((g,tuple(m[q] for q in qs)))
    return out
def sim_perm(circ,x,nl=6):
    b=[(x>>i)&1 for i in range(nl)]
    for g,q in circ:
        if g=='x': b[q[0]]^=1
        elif g=='cx': b[q[1]]^=b[q[0]]
        elif g=='ccx': b[q[2]]^=b[q[0]]&b[q[1]]
    return sum(v<<i for i,v in enumerate(b))
def check_cmul(circ,a=4,N=21,nl=6,ctrl=5,anc_lines=()):
    """True iff circ maps (c,v,anc=0) -> (c, c?a*v%N:v, anc=0) for all v in 0..N-1, c in 0,1."""
    for c in (0,1):
        for v in range(N):
            x=v|(c<<ctrl)
            y=sim_perm(circ,x,nl)
            want=((a*v)%N if c else v)|(c<<ctrl)
            if y!=want: return False
    return True
def counts(circ):
    c={'x':0,'cx':0,'ccx':0}
    for g,_ in circ: c[g]+=1
    return c
