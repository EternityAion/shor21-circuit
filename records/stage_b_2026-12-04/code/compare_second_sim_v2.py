"""Pre-registered second-simulator comparison (amendment 1): v2 pipeline point a2a p2=1e-3 base2 mcm
vs Aer native mid-circuit runs seed 777 and seed 914253 (seed 778 excluded: duplicate of 777 per amendment 1). MODELED."""
import sys, os, json, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
D=os.path.join(HERE,'..','data')
z=np.load(os.path.join(D,'runs_v2','a2a_pre_base2_p2_0.001.npz'),allow_pickle=False)
P=z['mcm']; meta=json.loads(str(z['meta']))
L=P[:,LOBE].sum(1); r6=P[:,R6].sum(1)
pm=lambda x:(float(x.mean()),float(x.std(ddof=1)/math.sqrt(len(x))))
out={'pipeline_v2':{'trajectories':meta['batches']*meta['shots_per_batch'],'seeds':meta['seeds'],'lobe':pm(L),'r6':pm(r6)},'native':{},'comparison':{}}
for s,fn in (('777','validation_aer_native.json'),('914253','validation_aer_native_seed914253.json')):
    v=json.load(open(os.path.join(D,fn))); out['native'][s]={'shots':v['shots'],'lobe':(v['lobe'],v['lobe_se']),'r6':(v['r6'],v['r6_se'])}
# pooled native (independent seeds; 6,000 shots)
nl=[out['native'][s]['lobe'] for s in out['native']]; nr=[out['native'][s]['r6'] for s in out['native']]
def pool(a):
    w=[1/se**2 for _,se in a]; m=sum(x*wi for (x,_),wi in zip(a,w))/sum(w); return (m,math.sqrt(1/sum(w)))
out['native']['pooled']={'shots':6000,'lobe':pool(nl),'r6':pool(nr)}
for s in ('777','914253','pooled'):
    c={}
    for st in ('lobe','r6'):
        a,sa=out['pipeline_v2'][st]; b,sb=out['native'][s][st]
        c[st]={'diff':a-b,'combined_se':math.sqrt(sa**2+sb**2),'z':(a-b)/math.sqrt(sa**2+sb**2)}
    out['comparison'][s]=c
json.dump(out,open(os.path.join(D,'second_sim_comparison_v2.json'),'w'),indent=1)
print(json.dumps(out['comparison'],indent=1)); print(out['pipeline_v2']['lobe'],out['pipeline_v2']['r6'])
