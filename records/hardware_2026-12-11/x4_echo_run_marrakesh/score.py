"""Score per plan v3 section 4 from raw counts only. No mitigation, no post-selection."""
import sys, json, math
sys.path.insert(0,"/workspace/eternity-qjr/weekly/2026-12-11/x4_echo_run_marrakesh")
from echo_lib import *
import numpy as np
C=json.loads((OUT/"raw_counts_84.json").read_text()); N=SHOTS; cnt=C["counts"]
S=[v|(c<<5) for c in (0,1) for v in range(21)]
def key(x): return format(x,"06b")
out=dict(job_id=C["job_id"],shots=N,scored_ET=nowet(),arms={})
per={}
for arm in ("on","off"):
    q=[];r=[];var=[];rows=[]
    for i in S:
        d=cnt[f"echo_x{i:02d}_dd{arm}"]; assert sum(d.values())==N
        qi=d.get(key(i),0)/N; ri=sum(d.get(key(j),0) for j in S if j!=i)/N
        q.append(qi); r.append(ri); var.append((qi*(1-qi)+ri*(1-ri)/41**2+2*qi*ri/41)/N)
        rows.append(dict(xin=i,c=i>>5,v=i&31,p_own=qi,p_other41=ri/41))
    q=np.array(q); r=np.array(r)
    m=q.mean(); se=math.sqrt(np.sum(q*(1-q)/N))/42
    po=(r/41).mean(); ds=m-po; seds=math.sqrt(np.sum(var))/42
    a=m>=1/64+3*se; b=ds>3*seds
    c1=np.mean([x["p_own"] for x in rows if x["c"]==1]); c0=np.mean([x["p_own"] for x in rows if x["c"]==0])
    per[arm]=(q,se)
    out["arms"][arm]=dict(p_own_mean=m,SE=se,ci95=[m-1.96*se,m+1.96*se],p_other41_mean=po,delta_sig=ds,SE_delta_sig=seds,z_sig=ds/seds,
      check_a_line=1/64+3*se,check_a=bool(a),check_b=bool(b),signal=bool(a and b),subset_c1=c1,subset_c0=c0,min_input=float(q.min()),max_input=float(q.max()),per_input=rows)
bands=dict(on=(0.031, 0.064),off=(0.029, 0.072))
for arm in ("on","off"):
    A=out["arms"][arm]; lo,hi=bands[arm]; m=A["p_own_mean"]
    if not A["signal"]: lab="no signal"
    elif lo<=m<=hi: lab="pass"
    elif m>hi: lab="miss above the prediction"
    else: lab="miss below the prediction"
    near=any(A["ci95"][0]<=L<=A["ci95"][1] for L in (lo,hi,A["check_a_line"]))
    A.update(band=[lo,hi],label=lab,within_shot_noise_of_a_line=bool(near))
d=out["arms"]["on"]["p_own_mean"]-out["arms"]["off"]["p_own_mean"]; sed=math.sqrt(per["on"][1]**2+per["off"][1]**2)
if not (out["arms"]["on"]["signal"] and out["arms"]["off"]["signal"]): dl="not judged (no signal in an arm)"
elif -0.007<=d<=0.01: dl="pass"
elif d>0.01: dl="miss above the prediction (DD gain beyond model)"
else: dl="miss below the prediction"
out["dd_diff"]=dict(delta=d,SE=sed,ci95=[d-1.96*sed,d+1.96*sed],band=[-0.007,0.01],label=dl,within_shot_noise_of_a_line=bool(any(d-1.96*sed<=L<=d+1.96*sed for L in (-0.007,0.01))))
# bootstrap check: 400 resamples, seed 42, multinomial per circuit
rng=np.random.default_rng(42); bs={"on":[],"off":[],"diff":[]}
P={arm:[np.array([cnt[f"echo_x{i:02d}_dd{arm}"].get(k,0) for k in sorted(cnt[f"echo_x{i:02d}_dd{arm}"])])/N for i in S] for arm in ("on","off")}
IDX={arm:[sorted(cnt[f"echo_x{i:02d}_dd{arm}"]).index(key(i)) if key(i) in cnt[f"echo_x{i:02d}_dd{arm}"] else None for i in S] for arm in ("on","off")}
for _ in range(400):
    mm={}
    for arm in ("on","off"):
        vals=[]
        for p,ix in zip(P[arm],IDX[arm]):
            vals.append(0.0 if ix is None else rng.multinomial(N,p)[ix]/N)
        mm[arm]=np.mean(vals)
    bs["on"].append(mm["on"]); bs["off"].append(mm["off"]); bs["diff"].append(mm["on"]-mm["off"])
out["bootstrap_check"]={k:dict(se=float(np.std(v,ddof=1))) for k,v in bs.items()}
overall="pass" if all(x=="pass" for x in (out["arms"]["on"]["label"],out["arms"]["off"]["label"],out["dd_diff"]["label"])) else "not a full pass"
out["overall"]=overall
f=OUT/"score.json"; h=save_new(f,out)
print(json.dumps({k:{kk:vv for kk,vv in v.items() if kk!="per_input"} for k,v in out["arms"].items()},indent=1,default=float)); print(json.dumps(out["dd_diff"],default=float)); print(out["bootstrap_check"],overall,h)
