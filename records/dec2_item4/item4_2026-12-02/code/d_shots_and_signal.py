"""Item 4 part D (MODELED).
D1: same-compilation comparison. Fired shots (5 sigma, B=50, Student t, rho=0.2, 90% power, formula of
    research/shor21_2026-12-01/code/s35_lab_standard_shots.py, unchanged) for A2 (1,910) and Gidney's own block compiled
    the same way (1,928), Helios central s=1/6. Gidney rp lobes from s5run/ (Dec 2), A2 from Nov 30 data.
D2: flower / no-flower signal model per platform: gate-only success P0 = prod(1-e_i); lobe = P0*0.31884 + (1-P0)*14/1024
    (white error branch; conservative vs the S5 Pauli model). Kept shots per arm, one run, 5 sigma one-sided vs 14/1024,
    90% power (matched controls need more; see S3)."""
import json, math
from scipy import stats
P0R=14/1024; ZP=1.2815515655446004; L_IDEAL=0.31883847986299596
def n_req(ms,mr,k,rho,B,crit):
    D=ms-mr
    if D<=0: return math.inf
    V=ms*(1-ms)+mr*(1-mr); tau2=rho**2*(ms**2+mr**2)/B; den=(D/(crit+ZP))**2-tau2
    return V/den if den>0 else math.inf
def fired(ms,m4,mc,pl,k=5,B=50,rho=0.2,runs=2):
    crit=stats.t.isf(stats.norm.sf(k),B-1)
    V=ms*(1-ms); tau2=rho**2*ms**2/B; den=((ms-P0R)/(crit+ZP))**2-tau2; a=V/den
    arm=max(a,n_req(ms,m4,k,rho,B,crit),n_req(ms,mc,k,rho,B,crit),B)
    return {'crit':crit,'kept_per_arm_per_run':arm,'fired_per_run':arm/pl*2+arm,'fired_total':runs*(arm/pl*2+arm)}
R='/workspace/eternity-qjr/research/shor21_plan_2026-11-30/data/'
a2b2=json.load(open(R+'s5_b2_rp_ws_central.json')); a2b4=json.load(open(R+'s5_b4_rp_ws_central.json'))
gb2=json.load(open('s5run/data/s5_b2_rp_g_central.json')); gb4=json.load(open('s5run/data/s5_b4_rp_g_central.json'))
MC=1.5e-6
out={'doc':__doc__,'D1':{}}
for nm,b2,b4 in (('A2 (1,910)',a2b2,a2b4),('Gidney same compile (1,928)',gb2,gb4)):
    pl=b2['params']['P_no_leak']
    out['D1'][nm]={'n2q':b2['params']['n2q_native'],'lobe_b2':b2['lobe_mass_noisy'],'lobe_b4':b4['lobe_mass_noisy'],'P_no_leak':pl,
       'two_runs':fired(b2['lobe_mass_noisy'],b4['lobe_mass_noisy'],MC,pl,runs=2),
       'one_run':fired(b2['lobe_mass_noisy'],b4['lobe_mass_noisy'],MC,pl,runs=1)}
def kept_one_sample(L,k=5):
    if L<=P0R: return math.inf
    return ((k*math.sqrt(P0R*(1-P0R))+ZP*math.sqrt(L*(1-L)))/(L-P0R))**2
def model(name,terms,note):
    lp=sum(n*math.log1p(-e) for n,e in terms); P0=math.exp(lp); L=P0*L_IDEAL+(1-P0)*P0R
    return {'platform':name,'terms':[{'count':n,'error':e} for n,e in terms],'P0_gate_only':P0,'lobe':L,
            'kept_per_arm_5sigma_vs_random':kept_one_sample(L),'note':note}
mc=json.load(open('data/c_mcx_costs.json'))['cx_per_k_control_not']
rows=[]
# superconducting (routed counts MEASURED Nov 30)
rows.append(model('IBM ibm_fez, no flower possible',[(4592,2.26e-3)],'routed CZ count (Nov 30, FakeFez); our recorded median CZ error'))
rows.append(model('IQM Garnet, no flower possible',[(4102,5.1e-3)],'routed CZ count (Nov 30); our recorded CZ error'))
# Helios: no native multi-qubit gate
rows.append(model('Quantinuum Helios, A2, no flower (no native multi-qubit gate)',[(1910,7.9e-4)],'2QRB avg infidelity 7.9e-4 (Table 2, arXiv:2511.05465); gates only, no transport/SPAM'))
rows.append(model('Quantinuum Helios, Gidney same compile',[(1928,7.9e-4)],'same'))
# AQT IBEX Q1: 12 qubits -> full Shor-21 (15 qubits) does not fit; one x4 block only
rows.append(model('AQT IBEX Q1, ONE x4 block only (full circuit needs 15 > 12 qubits)',[(212,1.3e-2)],'RXX count = A2 block compile; avg 2Q error 1.3e-2 (aqt.eu IBEX Q1 spec)'))
# neutral atoms, Evered et al. Nature 622, 268 (2023): CZ 99.5%, CCZ 97.9(2)% (GHZ-decay estimate, not RB)
rows.append(model('Neutral atoms (Evered 2023 params), no flower: Toffoli = 6 CZ',[(173+6*369,0.005)],'CZ error 0.005'))
rows.append(model('Neutral atoms (Evered 2023 params), FLOWER: Toffoli = 1 native CCZ',[(173,0.005),(369,0.021)],'CCZ error 0.021 (Evered 2023, Fig. 4d)'))
rows.append(model('Neutral atoms, flower with a CCZ as good as 1 CZ (hypothetical upper bound)',[(173,0.005),(369,0.005)],'hypothetical'))
# hypothetical trapped-ion with global MS (Maslov & Nam 2018): Toffoli = 3 GMS vs 5 local; assume GMS error = 2Q error (optimistic)
rows.append(model('Helios-class errors, hypothetical GMS flower: Toffoli = 3 GMS at 2Q error',[(173+3*369,7.9e-4)],'hypothetical: no cloud machine we know exposes GMS; GMS error assumed equal to 2Q error (optimistic)'))
out['D2']=rows
# break-even errors for a native flower Toffoli
out['break_even']={
 'neutral_atom_CCZ_vs_6CZ_at_0.005':1-(1-0.005)**6,
 'helios_native_toffoli_vs_SW5_at_7.9e-4':1-(1-7.9e-4)**5,
 'helios_native_toffoli_vs_rp_pair_avg':1-(1-7.9e-4)**(212/41),
 'ibm_toffoli_6cz_at_2.26e-3':1-(1-2.26e-3)**6}
# B2 MCT resynthesis: native cost if decomposed (Qiskit synthesis counts) vs 41 Toffolis
try:
    b=json.load(open('data/b_merges_seed11.json'))['B2_block_x4']; h=b['controls_histogram']
    cx=sum(int(v)*mc[str(k)] if str(k) in mc else 0 for k,v in h.items())
    out['B2_x4_MCT_decomposed_cx']={'mct_gates':b['gates'],'hist':h,'cx_if_decomposed':cx,'vs_A1_block_cx6':19+6*41}
except Exception as e: out['B2_x4_MCT_decomposed_cx']=str(e)
json.dump(out,open('data/d_shots_and_signal.json','w'),indent=1,default=str)
print(json.dumps({k:v for k,v in out.items() if k!='doc'},indent=1,default=str))
