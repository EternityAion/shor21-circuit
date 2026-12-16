"""S4 small target: joins between multiplications, plus a generic Toffoli-merge pass inside the block.
Generic peephole rules only (never look at constants):
  R1 cancel identical adjacent gates (after legal commutations)
  R2 merge ccx(a,b,t)..ccx(a,c,t) (same target, one shared control, commutable together) -> cx(c,b) ccx(a,b,t) cx(c,b)
  R3 optimal 3-line window resynthesis (table from s4_window_search)
Section-1 test, made operational ('constant-swap test'): a join saving is allowed only if it survives when the
following block is replaced by a block for a different constant (forward x4 block again, i.e. constants 4,4),
so the saving cannot depend on 4*16 = 1 mod 21. MEASURED."""
import json, random
from s4_common import *
from s4_window_search import window_pass, cancel_pass, commute, rand_topo, cost
def merge_pass(c):
    c=list(c); changed=True; merges=0
    while changed:
        changed=False
        for i,g in enumerate(c):
            if g[0]!='ccx': continue
            a1,b1,t=g[1]
            for j in range(i+1,len(c)):
                h=c[j]
                if h[0]=='ccx' and h[1][2]==t and len(set(h[1][:2])&{a1,b1})==1:
                    if all(commute(c[k],h) for k in range(i+1,j)):
                        sh=(set(h[1][:2])&{a1,b1}).pop(); o1=({a1,b1}-{sh}).pop(); o2=(set(h[1][:2])-{sh}).pop()
                        if o2 in (t,) or o1==t: continue
                        new=[('cx',(o2,o1)),('ccx',(sh,o1,t)),('cx',(o2,o1))]
                        c=c[:i]+new+c[i+1:j]+c[j+1:]; changed=True; merges+=1; break
                if not commute(c[j],g): break
            if changed: break
    return c,merges
def optimise(c,seeds=200):
    best=list(c)
    for s in range(seeds):
        rng=random.Random(s); x=rand_topo(best,rng); x=cancel_pass(x); x,_=merge_pass(x); x=cancel_pass(x); x=window_pass(x)
        if cost(x)<cost(best): best=x
    return best
def relabel(b,ctrl_line): return [(g,tuple(ctrl_line if q==5 else q for q in qs)) for g,qs in b]
if __name__=='__main__':
    out={}
    b4=block_x4()
    m,k=merge_pass(b4); out['merge_inside_block']={'merges_applied':k,'counts_after':counts(m),'verified':check_cmul(m)}
    ob=optimise(b4,300); out['generic_optimise_block']={'counts':counts(ob),'verified':check_cmul(ob)}
    rev=list(reversed(b4))
    cases={'x4 then x16 (Gidney join, mirror)':(b4,rev),'x16 then x4 (Gidney join, mirror)':(rev,b4),
           'x4 then x4 (constant-swap test)':(b4,b4),'x16 then x16 (constant-swap test)':(rev,rev)}
    jres={}
    for name,(f,s) in cases.items():
        c=relabel(f,5)+relabel(s,6); base=counts(c); oc=optimise(c,300); opt=counts(oc)
        jres[name]={'before':base,'after_generic_optimisation':opt,'toffoli_saved':base['ccx']-opt['ccx'],'cnot_saved':base['cx']-opt['cx']}
    out['joins']=jres
    json.dump(out,open('../data/s4_joins.json','w'),indent=1); print(json.dumps(out,indent=1))
