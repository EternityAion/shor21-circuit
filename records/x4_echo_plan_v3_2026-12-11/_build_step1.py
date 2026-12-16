
import json, hashlib, numpy as np, datetime, os, math
from zoneinfo import ZoneInfo
ET=ZoneInfo("America/New_York")
D="/workspace/eternity-qjr/research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11"; SB="/workspace/eternity-qjr/research/shor21_2026-12-01/stage_b_2026-12-04"; REV="/workspace/eternity-qjr/reviews"
sha=lambda p: hashlib.sha256(open(p,'rb').read()).hexdigest()
LR="live_read_v3_readonly_2026-12-11_181936ET.json"; DR="echo_dryrun_compile_v3_readonly_2026-12-11_182506ET.json"
lr=json.load(open(f"{D}/{LR}")); dr=json.load(open(f"{D}/{DR}"))
CAL="/workspace/eternity-qjr/weekly/2026-12-11/x4_echo_run/calibration_pre_submit_2026-12-11_172346ET.json"; cal=json.load(open(CAL))
dec4=json.load(open(f"{SB}/sources/heron_properties_fetched_2026-12-04.json"))
fezmap=sorted(tuple(sorted(e)) for e in dec4['ibm_fez']['coupling_map'])
f6=lambda x: f"{x:.6g}"
# ---------- fez table from saved calibration ----------
Q=cal['qubits']; fq=[101,116,120,121,122,123]
fmed={k:float(np.median([v[k] for v in Q.values() if v[k] is not None])) for k in ['t1_us','t2_us','readout_error']}
fcz=[v for v in cal['edges_cz_error'].values() if v is not None and v<1]
fez_cz_med=float(np.median(fcz)); fez_chipmed_score=(1-fez_cz_med)**918*(1-fmed['readout_error'])**6
out=dict(note="v2 comparison (Sterling t1244u). Replaces nothing; v1 comparison files untouched. GHZ chain scores and the calibration-stability line are dropped.",
  written_ET=datetime.datetime.now(ET).strftime("%Y-%m-%d %I:%M:%S %p ET"),
  sources={"fez_saved_calibration":dict(path=CAL,sha256=sha(CAL),read_ET=cal['read_ET'],last_update_date=cal['last_update_date']),
           "live_read":dict(path=f"{D}/{LR}",sha256=sha(f"{D}/{LR}"),read_ET={m:lr[m]['read_ET'] for m in ['ibm_kingston','ibm_marrakesh','ibm_fez']})},
  fez_run_qubits=dict(qubits={str(q):{k:Q[str(q)][k] for k in ['t1_us','t2_us','readout_error']} for q in fq},chip_medians=fmed,
     note="from saved 4:07:18 PM ET calibration (read 5:23:46 PM ET); p(1|0)/p(0|1) not stored in that file; live 6:19:43 PM ET values for these qubits are identical and include them",
     live_p01_p10={q:{k:lr['ibm_fez']['picked_qubits'][q][k] for k in ['p01','p10']} for q in lr['ibm_fez']['picked_qubits']},
     live_chip_p01_p10={k:lr['ibm_fez']['chip_medians'][k] for k in ['p01','p10']}),
  ruleB_picks={}, cz_error_dates={})
for m in ['ibm_kingston','ibm_marrakesh']:
    r=lr[m]; out['ruleB_picks'][m]=dict(read_ET=r['read_ET'],last_update_ET=r['last_update_ET'],pick=r['ruleB']['pick'],score=r['ruleB']['score'],
       qubits=r['picked_qubits'],chip_medians=r['chip_medians'])
def date_summary(m):
    r=lr[m]; c=r['cz_dates']; E=c['edges']; lu=r['last_update_date']
    per_edge={e:sorted({x['date'] for x in ent.values()}) for e,ent in E.items()}
    edge_date={e:max(v) for e,v in per_edge.items()}
    dec11=[e for e,d in edge_date.items() if d[:10]=='2026-12-11' and d<=lu]
    after=[e for e,d in edge_date.items() if d>lu]; old=[e for e,d in edge_date.items() if d[:10]!='2026-12-11']
    d11=sorted(edge_date[e] for e in dec11)
    def et(s): return datetime.datetime.fromisoformat(s).astimezone(ET).strftime("%b %d %I:%M:%S %p ET")
    return dict(machine=m,read_ET=r['read_ET'],last_update_date=lu,last_update_ET=r['last_update_ET'],n_edges=c['n_edges'],n_entries=c['n_entries'],distinct_timestamps=c['distinct'],
       earliest_ET=et(c['earliest']),latest_ET=et(c['latest']),
       edges_dated_dec11_before_last_update=len(dec11),dec11_window_ET=[et(d11[0]),et(d11[-1])],
       edges_dated_after_last_update=[dict(edge=e,date_ET=et(edge_date[e]),value=list(E[e].values())[0]['value']) for e in after],
       edges_older_than_dec11=[dict(edge=e,date_ET=et(edge_date[e]),value=list(E[e].values())[0]['value']) for e in old],
       edges_directions_with_different_dates=sum(1 for v in per_edge.values() if len(v)>1),
       picked_edges=[dict(edge=e,n_cz=v['n_cz'],cz_error=v['cz_error'],date_ET=et(list(v['dates'].values())[0]['date']),predates_last_update=v['predates_last_update']) for e,v in r['ruleB']['picked_edges'].items()])
for m in ['ibm_fez','ibm_kingston','ibm_marrakesh']: out['cz_error_dates'][m]=date_summary(m)
out['fez_cz_values_saved_5_23PM_vs_live_6_19PM_identical']=all(abs(cal['edges_cz_error'][e]-list(lr['ibm_fez']['cz_dates']['edges'][e].values())[0]['value'])<1e-15 for e in cal['edges_cz_error'])
out['fez_ruleB_chip_median_from_saved_cal']=dict(cz_median_176_lt1=fez_cz_med,readout_median=fmed['readout_error'],score=fez_chipmed_score,picked_score=lr['ibm_fez']['ruleB']['score'])
json.dump(out,open(f"{D}/_cmp_v2_build.json","w"),indent=1,default=str)
# ---------- predictions ----------
def r3(x): return float(f"{x:.3f}")
P={}
for short,m in [('kingston','ibm_kingston'),('marrakesh','ibm_marrakesh')]:
    res=json.load(open(f"{D}/echo_model_results_ibm_{short}_2026-12-11.json")); S=res['scenarios']; g=lambda f,dd,t: S[f"p2x{f}_DD{dd}_T2x{t}"]
    on=[g(f,'on',1.0)['mean_return_all42'] for f in (0.75,1.0,1.5)]
    off=[g(f,'off',t)['mean_return_all42'] for f in (0.75,1.0,1.5) for t in (1.0,0.5)]
    diffs=[g(f,'on',1.0)['mean_return_all42']-g(f,'off',t)['mean_return_all42'] for f in (0.75,1.0,1.5) for t in (1.0,0.5)]
    cmap=sorted(tuple(sorted(e)) for e in json.load(open(f"{D}/{short}_properties_stageB_fields_readonly_2026-12-11_181936ET.json"))[m]['coupling_map'])
    P[m]=dict(short=short,res=res,on_c=g(1.0,'on',1.0)['mean_return_all42'],off_c=[g(1.0,'off',0.5)['mean_return_all42'],g(1.0,'off',1.0)['mean_return_all42']],
      on_band=[min(on),max(on)],off_band=[min(off),max(off)],diff_band=[min(diffs),max(diffs)],diffs=diffs,map_same_as_dec4_fez=(sorted(set(cmap))==sorted(set(fezmap))),
      results_sha=sha(f"{D}/echo_model_results_ibm_{short}_2026-12-11.json"),props=f"{short}_properties_stageB_fields_readonly_2026-12-11_181936ET.json",durs=f"{short}_durations_readonly_2026-12-11_181936ET.json")
json.dump({m:{k:v for k,v in p.items() if k!='res'} for m,p in P.items()},open(f"{D}/_pred_build.json","w"),indent=1)
for m,p in P.items(): print(m,{k:v for k,v in p.items() if k not in('res',)})
print(json.dumps(out['cz_error_dates'],indent=0,default=str)[:6000]); print(out['fez_ruleB_chip_median_from_saved_cal'],out['fez_cz_values_saved_5_23PM_vs_live_6_19PM_identical'])
