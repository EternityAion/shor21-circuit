"""Assemble all Dec 2 machine numbers (compile + success + cost) into data/machines_all_numbers_2026-12-02.json.
Costs use ONLY balances already on file or read read-only today; nothing is quoted, submitted or spent. MODELED."""
import json, math, datetime, glob, os
D='/workspace/eternity-qjr/research/shor21_2026-12-01/machines_2026-12-02/data/'
R=lambda k: json.load(open(D+f'm_results_{k}.json'))
N_CIRC=42; SHOTS=1000; TOT=N_CIRC*SHOTS
FLOOR=1/64

# ---- balances on file (sources in 'balances') ----
ibm_now=json.load(open(D+'ibm_usage_readonly_2026-12-02.json'))['usage']['usage_remaining_seconds']
spark_line=[json.loads(l) for l in open('/workspace/eternity-qjr/openquantum/spark_balance_log.jsonl') if l.strip()]
spark_ok=[x for x in spark_line if x.get('ok')][-1]
iqm_bal=json.load(open('/workspace/eternity-qjr/iqm/2026-12-02/balance_check_ghz_14_phases.json'))
iqm_led=json.load(open('/workspace/eternity-qjr/iqm/2026-12/credit_ledger.json'))
balances={
 'ibm_open_plan_seconds_remaining':ibm_now,'ibm_source':'usage() read-only, Wed Dec 2 2026 7:21 PM ET (data/ibm_usage_readonly_2026-12-02.json); 180-min grant, ends Oct 25 2027 9:54 AM ET',
 'ibm_mermin_thursday':{'estimate_s':67,'cap_s':120,'source':'research/ibm_week_2026-12-01/IBM_WEEK_PROPOSAL.md section 4 (identity + Mermin-3 + Mermin-5)'},
 'iqm_balance_credits':iqm_bal['balance'],'iqm_balance_read_at':iqm_bal['read_at'],'iqm_source':'browser read of resonance.iqm.tech/account/credits after the GHZ-14 phase job (iqm/2026-12-02/balance_check_ghz_14_phases.json); the API does not return a balance',
 'iqm_december_cap':iqm_led['cap_credits'],'iqm_december_used':iqm_led['total'],
 'spark_balance':spark_ok['spark_credits'],'spark_read_at':spark_ok['checked_at'],'spark_source':'openquantum/spark_balance_log.jsonl (last GET-only read)',
 'ghz11_repeat_spark':27,'ghz11_repeat_source':'routine_changes/2026-12-01/spark_expiry_and_proposal.md: Design B, 27 one-circuit 55-shot jobs at the verified 1 Spark/job (AQT IBEX Q1 via Open Quantum, Public/Standard)',
}
spark_after_ghz11=balances['spark_balance']-balances['ghz11_repeat_spark']

# ---- cost models ----
def ibm_seconds(circ_time_s):
    per_shot=88/331296   # MEASURED Nov 28 ibm_fez GHZ-18 plain job: 88 s, 39 circuits, 20,000 + 38x8,192 shots
    return TOT*per_shot + TOT*circ_time_s
def oq_spark(task, shot):
    per=task+SHOTS*shot
    return {'usd_equiv_per_circuit':round(per,4),'spark_per_circuit_rounded_up':math.ceil(per-1e-9),'spark_42_one_task_per_circuit':N_CIRC*math.ceil(per-1e-9),
            'usd_equiv_42_unrounded':round(N_CIRC*per,2),'spark_if_one_task_for_all_42':math.ceil(task+TOT*shot-1e-9)}
iqm_measured_ms_per_shot=15.0/30720*1000   # MEASURED Dec 2 Garnet phase job: 15 billed s for 30 x 1024 shots
def iqm_calc(kind):
    S,v,s=1,N_CIRC,SHOTS
    if kind in('garnet','emerald'): return 0.948749148221405**min(S,10)*S*v*(0.022+41e-5*s+301e-6*s)+3.8
    return S*(5.3+53e-5*v*s)
def iqm_cost(alias, rate):
    sec_meas=TOT*iqm_measured_ms_per_shot/1000; sec_calc=iqm_calc(alias)
    lo,hi=sorted([sec_meas*rate, sec_calc*rate])
    return {'credits_per_second':rate,'seconds_model_measured_rate':round(sec_meas,1),'seconds_iqm_calculator':round(sec_calc,1),
            'credits_low':round(lo,1),'credits_high':round(hi,1),'credits_high_x1.25_cap_rule':round(hi*1.25,1),
            'balance_left_after':[round(balances['iqm_balance_credits']-hi,1),round(balances['iqm_balance_credits']-lo,1)],
            'december_cap_left_after_x1.25':[round(balances['iqm_december_cap']-balances['iqm_december_used']-hi*1.25,1),round(balances['iqm_december_cap']-balances['iqm_december_used']-lo*1.25,1)]}

rows=[]
def add(key,label,res,cost,access,notes,suppressed=False):
    rows.append({'key':key,'label':label,'res':res,'cost':cost,'access':access,'notes':notes,'error_suppressed':suppressed})

# IBM Heron (best of three live by DM success)
heron={k:R(k) for k in ('ibm_fez','ibm_kingston','ibm_marrakesh')}
for k,r in heron.items():
    s=ibm_seconds(r['esp']['circuit_time_s'])
    c={'ibm_seconds_model':round(s,1),'ibm_seconds_plan_cap':30,'left_now':ibm_now,'left_after_mermin_and_this':[round(ibm_now-120-30),round(ibm_now-67-s)],
       'ghz11_repeat_shares_credits':False}
    add(k,r['label'],r,c,'In our IBM account (Open Plan).','Raw (no error suppression).')
fo_ratio=[95/80,103/88]
for k in ('ibm_fez','ibm_kingston','ibm_marrakesh'):
    s=ibm_seconds(heron[k]['esp']['circuit_time_s'])*max(fo_ratio)
    add(k+'_fireopal',f'IBM Heron {k} via Q-CTRL Fire Opal (error-suppressed)',None,
        {'ibm_seconds_model':round(s,1),'ratio_used':round(max(fo_ratio),3),'ratio_source':'MEASURED IBM seconds Fire Opal vs plain: GHZ-16 95/80, GHZ-18 103/88 (job_record.week5/6 aggregates)',
         'fire_opal_trial':'10 workloads/day, trial ends Sun Dec 13 2026','left_after_mermin_and_this':[round(ibm_now-120-40),round(ibm_now-67-s)],'ghz11_repeat_shares_credits':False},
        'Fire Opal lists ibm_fez/kingston/marrakesh as supported (Q-CTRL docs).',
        'Counts and success NOT modeled: Fire Opal compiles and suppresses errors server-side; there is no published error model to apply locally. Our only Fire Opal data are GHZ fidelity gains (GHZ-16 0.6046 -> 0.6382, GHZ-18 0.5742 -> 0.5900, ibm_fez), which do not transfer to this arithmetic block. Sterling holds Fire Opal runs unless they serve a planned test.',suppressed=True)
for k in ('nighthawk_r1_miami_apr17','nighthawk_r2_phoenix_medians'):
    r=R(k); add(k,r['label'],r,{'ibm_seconds_model':round(ibm_seconds(r['esp']['circuit_time_s']),1),'available_to_us':False},
               'NOT in our IBM account (check b: only ibm_fez, ibm_kingston, ibm_marrakesh are listed).','Not runnable on our plan today.')
add('nighthawk_fireopal','IBM Nighthawk via Fire Opal (error-suppressed)',None,{'available_to_us':False},'Fire Opal supports ibm_miami/ibm_phoenix (Q-CTRL, Sep 2026) but our IBM account does not list Nighthawk.','Not runnable on our plan today; not modeled.',suppressed=True)
for a,rate,rule in (('garnet',0.5,'Allowed (Garnet, on-demand). December cap 40 applies.'),('emerald',0.75,'Lab rule: no Emerald on the direct account (register, Nov 30).')):
    r=R('iqm_'+a); add('iqm_'+a,r['label'],r,{**iqm_cost(a,rate),'ghz11_repeat_shares_credits':False},'Reached by our Resonance token (check a).',rule)
star=R('iqm_star24')
bestk=star['best_hold_variant']
for v,lab in (('plain','IQM Star 24 (sirius), plain MOVE mapping'),(bestk,f'IQM Star 24, best "hold" variant ({bestk})')):
    s=star[v]; res={'n2q':s['n2q_total'],'cz':s['cz'],'move':s['move'],'depth':s['depth'],'depth2q':s['depth2q'],'esp':s['esp'],
                  'dm_success_mean':s.get('dm_success_mean'),'dm_success_no_idle_mean':s.get('dm_success_no_idle_mean'),'dm_success_min':s.get('dm_success_min'),'dm_success_max':s.get('dm_success_max'),
                  'physical_qubits_used':6,'device_qubits':24,'logical_qubits':6,'ideal_check_wrong_inputs':s['ideal_check_wrong_inputs'],'label':lab,'tag':'MODELED','seeds':star['seeds']}
    add('iqm_star24_'+v,lab,res,{**iqm_cost('sirius',0.3),'ghz11_repeat_shares_credits':False},
        'Reached by our Resonance token as alias "sirius" (24 qubits, 16 calibrated, resonator COMPR1); IQM labels Sirius as "Star 24".','Lab rule: no Sirius on the direct account (register, Nov 30). Star 24 is listed as beta.')
oq={'ionq_forte':(0.18,0.048),'aqt_ibex_q1':(0.18,0.0141),'rigetti_cepheus_108q':(0.18,0.000255)}
for k,(t,sh) in oq.items():
    r=R(k); c=oq_spark(t,sh); c.update({'spark_balance':balances['spark_balance'],'spark_after_ghz11_repeat':spark_after_ghz11,
        'spark_after_ghz11_and_this':spark_after_ghz11-c['spark_42_one_task_per_circuit'],'ghz11_repeat_shares_credits':True,
        'price_source':'openquantum.com/pricing (read Dec 2 2026), Public Compute; 1 Spark ~ $1 USD-equiv rounded up per job is MODELED from MEASURED charges (AQT 55-shot job $0.96 -> 1 Spark; Garnet-via-OQ 1024-shot job $1.07 -> 2 Spark). A quote is needed.'})
    add(k,r['label'],r,c,'Through Open Quantum (Spark, Public Compute only).','Spark only runs on Public Compute ("anonymized runs help advance the industry"): Sterling to review before any original-research GO.')
for k in ('qi_tuna9','qi_tuna17'):
    r=R(k); add(k,r['label'],r,{'credits':0,'note':'free, no credit system; access needs an approved QI account; see check (c)'},'Quantum Inspire (no account in use for research).','Lab rule: textbook circuits only on QI (clause 14 licence). Non-commercial terms: check (c).')
r=R('callisto'); add('callisto',r['label'],r,{'credits':0,'usd':0,'batches_needed':5,'note':'free emulator; max 10 circuits per batch; web builder only (no API token on the box)'},'C12 web builder (signed-in session by Sterling, as for jobs 9/10).','Emulator: simulated section only. Block (6 qubits) fits 13; the full 15-qubit Shor-21 circuit does not.')

def succ(r):
    return None if r['res'] is None or r['res'].get('dm_success_mean') is None else r['res']['dm_success_mean']
ranked=sorted([x for x in rows if succ(x) is not None], key=lambda x:-succ(x))
unranked=[x for x in rows if succ(x) is None]
out={'generated_at_et':datetime.datetime.now().astimezone().isoformat(),'tag':'MODELED (all predictions and costs); balances are figures on file',
     'circuit':{'name':'A1 conditional x4 mod 21 block','source':'research/shor21_2026-12-01/data/s4_dontcare_search_run1.json best_circuit','source_sha256':'0fd74ae8fbbd88b981df155eab92ee145431cdf17641174cd60947db6d6709c7',
                'logical':{'ccx':41,'cx':19,'x':8,'cx_equiv_at_6_per_toffoli':265},'logical_qubits':6,'full_shor21_qubits':15},
     'job':{'circuits':N_CIRC,'shots_each':SHOTS,'total_shots':TOT},'random_guess_floor':FLOOR,'balances':balances,
     'ranked':[{'rank':i+1,'key':x['key'],'label':x['label'],'dm_success_mean':succ(x),'res':x['res'],'cost':x['cost'],'access':x['access'],'notes':x['notes']} for i,x in enumerate(ranked)],
     'unranked':[{'key':x['key'],'label':x['label'],'res':x['res'],'cost':x['cost'],'access':x['access'],'notes':x['notes'],'error_suppressed':x['error_suppressed']} for x in unranked],
     'star24':star}
json.dump(out,open(D+'machines_all_numbers_2026-12-02.json','w'),indent=1,default=float)
for x in out['ranked']:
    print(x['rank'],x['key'],round(x['dm_success_mean'],4),x['res'].get('n2q'),x['res'].get('depth'))
