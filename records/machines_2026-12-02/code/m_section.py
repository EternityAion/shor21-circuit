"""Write SECTION_machines.md from data/machines_all_numbers_2026-12-02.json (numbers only; MODELED)."""
import json, sys
sys.path.insert(0,'.')
from m_machines import SOURCES
B='/workspace/eternity-qjr/research/shor21_2026-12-01/machines_2026-12-02/'
J=json.load(open(B+'data/machines_all_numbers_2026-12-02.json'))
f3=lambda x: '—' if x is None else f'{x:.3f}'
def f4(x):
    if x is None: return '—'
    if 0 < abs(x) < 1e-3: return f'{x:.2e}'
    return f'{x:.4f}'
def cost_txt(k,c):
    if k.startswith('ibm_') and 'fireopal' not in k:
        return f"≈{c['ibm_seconds_model']} IBM s (plan as ≤30 s)", f"{c['left_after_mermin_and_this'][0]:,}–{c['left_after_mermin_and_this'][1]:,} s of {c['left_now']:,} (after Thu Mermin 67–120 s); GHZ-11 not on IBM"
    if k.startswith('nighthawk'):
        return f"≈{c.get('ibm_seconds_model','—')} IBM s if it were reachable", "not in our account"
    if k.startswith('iqm_'):
        return (f"{c['credits_low']}–{c['credits_high']} IQM credits ({c['credits_high_x1.25_cap_rule']} with ×1.25 cap rule)",
                f"balance {c['balance_left_after'][0]}–{c['balance_left_after'][1]} of {J['balances']['iqm_balance_credits']}; Dec cap room {c['december_cap_left_after_x1.25'][0]}–{c['december_cap_left_after_x1.25'][1]} of {J['balances']['iqm_december_cap']-J['balances']['iqm_december_used']}; GHZ-11 not on IQM")
    if 'spark_42_one_task_per_circuit' in c:
        return (f"{c['spark_42_one_task_per_circuit']:,} Spark (42 tasks; {c['spark_if_one_task_for_all_42']:,} if one task)",
                f"{c['spark_after_ghz11_and_this']:,} Spark (25 − GHZ-11 repeat 27 = −2 before this)")
    if k=='callisto': return "0 (free emulator; 5 batches of ≤10)", "n/a"
    if k.startswith('qi_'): return "0 (free; terms, check c)", "n/a"
    return '—','—'
L=[]; A=L.append
A("# Shor-21 status, Thursday Dec 3 2026: machine-by-machine section")
A("")
A(f"Prepared Wed Dec 2 2026 (ET). Everything below is **MODELED** (compile + published or read-only calibration rates). Nothing was submitted, no session was started, no credits were spent. Numbers only; no pass labels.")
A("")
A("## Circuit and method")
A("")
A("- **Circuit:** the A1 conditional ×4 mod 21 block, read from `research/shor21_2026-12-01/data/s4_dontcare_search_run1.json` (sha256 `0fd74ae8…09c7`, checked in code). 6 qubits (v0–v4 on lines 0–4, control on line 5); 41 Toffoli + 19 CNOT + 8 X = 265 CNOT at 6 per Toffoli (confirmed by an opt-0 transpile). The exact build was found; nothing was substituted.")
A("- **Fit:** the block needs 6 qubits, so it fits every machine here, Callisto (13) included. The full Shor-21 circuit needs 15 qubits, so it does **not** fit Callisto (13), Tuna-9 (9) or AQT IBEX Q1 (12).")
A("- **Compile:** Qiskit 2.5.2 `transpile(optimization_level=3)` against a noise-aware Target for each machine, seeds 1–8. The best seed is the lowest (2q count, 2q depth, depth). Every compiled circuit was checked on all 42 inputs without noise (0 wrong outputs everywhere).")
A("- **Success:** two MODELED numbers, both averaged over the 42 inputs.")
A("    - **ESP** = product of gate, readout and idle fidelities (idle from T1/T2, counted from each qubit's first operation).")
A("    - **DM** = Qiskit Aer density-matrix P(correct 6-bit output): depolarizing gate errors, thermal relaxation in idle gaps, readout confusion. \"DM no-idle\" turns idle decoherence off.")
A("    - The random-guess floor is 1/64 = 0.0156.")
A("- **Job size:** 42 circuits × 1,000 shots = 42,000 shots.")
A("")
A("## Ranked table (by DM success, MODELED)")
A("")
A("| # | Machine | Qubits used / device | 2q count | Depth (2q depth) | Best seed | DM success (no-idle) | ESP | Cost, 42 × 1,000 shots | Left after |")
A("|---|---|---|---|---|---|---|---|---|---|")
for x in J['ranked']:
    r=x['res']; c,left=cost_txt(x['key'],x['cost'])
    n2q=r['n2q'] if 'cz' not in r or 'move' not in r else f"{r['n2q']} ({r['cz']} CZ + {r['move']} MOVE)"
    seed=r.get('best_seed', 'all identical')
    esp=r['esp']['esp_total'] if isinstance(r.get('esp'),dict) else None
    A(f"| {x['rank']} | {x['label']} | {r['physical_qubits_used']} / {r['device_qubits']} | {n2q} | {r['depth']} ({r['depth2q']}) | {seed} | {f3(x['dm_success_mean'])} ({f3(r.get('dm_success_no_idle_mean'))}) | {f4(esp)} | {c} | {left} |")
A("")
A("**Not ranked (no success estimate possible):**")
A("")
A("| Machine | 2q count | Depth (2q depth) | Cost, 42 × 1,000 shots | Why not ranked |")
A("|---|---|---|---|---|")
for x in J['unranked']:
    r=x['res'] or {}; c,_=cost_txt(x['key'],x['cost']) if 'fireopal' not in x['key'] else (f"≈{x['cost'].get('ibm_seconds_model','—')} IBM s (×{x['cost'].get('ratio_used','—')} MEASURED Fire Opal overhead)" if 'ibm_seconds_model' in x['cost'] else 'n/a (not reachable)', '')
    A(f"| {x['label']} | {r.get('n2q','—')} | {str(r['depth'])+' ('+str(r['depth2q'])+')' if r else '—'} | {c} | {x['notes']} {x['access']} |")
A("")
A("**Access notes for ranked rows:**")
A("")
seen=set()
for x in J['ranked']:
    t=f"{x['access']} {x['notes']}"
    if t in seen: continue
    seen.add(t); A(f"- {x['label']}: {t}")
A("")
S=J['star24']
A("## IQM Star 24: holding a qubit in the resonator")
A("")
plain_names=S.get('plain_qubit_names') or S.get('plain_qubits_used')
A(f"- IQM's own router (`transpile_to_IQM`, MOVE routing) maps the block with {S['plain']['cz']} CZ + {S['plain']['move']} MOVE = {S['plain']['n2q_total']} two-qubit operations, depth {S['plain']['depth']} (2q depth {S['plain']['depth2q']}). All 8 seeds gave the same counts. MOVE is counted as a two-qubit operation in the 2q total and in the ESP and DM estimates.")
A(f"- Requested initial layout (top 6 by CZ × √MOVE × PRX × readout score): {', '.join(S['qubits_chosen_top6'])}. The fictional (no-MOVE-routing) circuit, and every hold variant, kept that layout. IQM's MOVE router did not: the compiled plain circuit runs on {', '.join(S['plain_qubit_names'])} (taken from the measure map). That is why the plain row has a higher mean 2q error ({S['plain']['mean_2q_error_on_used_ops']:.4f}) than hold_lazy_control ({S['hold_lazy_control']['mean_2q_error_on_used_ops']:.4f}), even with two fewer MOVEs.")
A(f"- The control (logical 5) maps to {S['busiest_qubit']['control_phys']} on the requested layout. The busiest qubit by CZ count is {S['busiest_qubit']['phys']} (logical {S['busiest_qubit']['logical']}), **not** the control.")
A("")
A("| Variant | CZ | MOVE | 2q total | Depth (2q depth) | ESP | DM success (no-idle) |")
A("|---|---|---|---|---|---|---|")
for k in ['plain','hold_lazy_control','hold_strict_control','hold_lazy_busiest','hold_strict_busiest']:
    v=S[k]; A(f"| {k.replace('_',' ')} | {v['cz']} | {v['move']} | {v['n2q_total']} | {v['depth']} ({v['depth2q']}) | {f4(v['esp']['esp_total'])} | {f3(v.get('dm_success_mean'))} ({f3(v.get('dm_success_no_idle_mean'))}) |")
A("")
pl=S['plain']['n2q_total']; best=S[S['best_hold_variant']]
A(f"- **Result:** no hold variant lowers the two-qubit count or depth. The best is `{S['best_hold_variant']}` at {best['n2q_total']} two-qubit operations (+{best['n2q_total']-pl} vs plain). This is a negative result. The plain mapping already uses fewer than 2 MOVEs per CZ ({S['plain']['move']}/{S['plain']['cz']}), so the router is already reusing a qubit that sits in the resonator; forcing a hold only adds MOVEs.")
A(f"- Both Star 24 DM means sit just above the random-guess floor (1/64 = 0.0156): plain {S['plain']['dm_success_mean']:.4f}, hold_lazy_control {S['hold_lazy_control']['dm_success_mean']:.4f}. The hold row's small DM edge comes from the better top-6 qubits, not from a lower gate count.")
A("- \"Lazy\" means the held qubit enters COMPR1 at its first CZ and stays until its own 1q gate or readout, or a CZ that doesn't involve it. \"Strict\" also puts it back after every foreign CZ.")
A(f"- Caveats: {S['resonator_idle']}. {S['move_error_model']}.")
A("")
A("## Three read-only checks")
A("")
A("**(a) Does the Resonance plan reach Star 24?** Yes, as far as access goes.")
A("")
A("- A read-only GET with our token (GSM `[removed]` v1) lists `emerald`, `garnet` and `sirius`, plus their `:mock` versions.")
A("- `sirius` has 24 qubits (16 calibrated today) and the resonator COMPR1. IQM's resource calculator (iqmacademy, read Dec 2) labels Sirius as \"Star 24\". The Resonance page lists IQM Star 24 as beta.")
A("- Not tested: whether a job would be accepted or billed. Our lab rule still says no Sirius on the direct account.")
A("")
A("**(b) Is Nighthawk in our IBM account?** No.")
A("")
A("- `QiskitRuntimeService.backends()` (read-only, Dec 2 ~7:12 PM ET) lists only ibm_fez, ibm_kingston and ibm_marrakesh, all Heron r2, 156 qubits.")
A("- Usage at 7:21 PM ET: 9,688 s left of 10,800, one instance, open plan, free pricing.")
A("- So both Nighthawk rows are modeled from a public snapshot and published medians and can't be run on our plan.")
A("")
A("**(c) What do Quantum Inspire's non-commercial terms say?** Quotes are from QI General Conditions of Use, version 6 Feb 2025, https://www.quantum-inspire.com/terms-and-conditions/ (fetched Dec 2 2026, `sources/qi_terms_text_2026-12-02.txt`).")
A("")
A("> \"QI is solely intended for non-commercial use. Commercial users are requested to contact [support address omitted]…\"")
A("")
A("> \"…solely used for non-profit purposes and/or scientific research. If you are a commercial user or have the intent to use the output of the system for later commercial purposes, you are NOT entitled to free use… Commercial use is: any use by organizations outside of QuTech (TU Delft) and TNO for own commercial purposes, contract research for third parties etc. It shall be solely up to QuTech (TU Delft) to decide what qualifies as commercial use. Commercial use must be notified to QI and requires prior written permission…\"")
A("")
A("> Uploaded content is \"(unconditionally) open to be used by QuTech… free irrevocable license… disseminate… open source\", and stays accessible after account termination.")
A("")
A("Open questions, not interpreted here:")
A("")
A("- Does research by a startup count as \"own commercial purposes\"? The terms leave that solely to QuTech.")
A("- Would the Shor-21 block count as \"intent to use the output… for later commercial purposes\"?")
A("- Is a written-permission route available, and on what terms?")
A("- The licence over uploaded circuits matters for any original circuit; our lab rule allows textbook circuits only on QI.")
A("")
A("## Rate sources (each tagged with its date)")
A("")
A("| Machine | Source and date |")
A("|---|---|")
for k,v in SOURCES.items(): A(f"| {k} | {v} |")
A("")
A("**Cost inputs:**")
A("")
b=J['balances']
A(f"- **IBM:** {b['ibm_source']}. Seconds MODELED from the MEASURED Nov 28 ibm_fez GHZ-18 job (88 s for 331,296 shots), plus 42,000 × compiled circuit time. Thursday Mermin package: estimate {b['ibm_mermin_thursday']['estimate_s']} s, cap {b['ibm_mermin_thursday']['cap_s']} s.")
A("- **Fire Opal:** ×1.17–1.19 on IBM seconds (MEASURED: GHZ-16 95/80 s, GHZ-18 103/88 s). Trial ends Sun Dec 13 2026.")
A(f"- **IQM:** balance {b['iqm_balance_credits']} credits read {b['iqm_balance_read_at']} ({b['iqm_source']}). December ledger {b['iqm_december_used']} of the {b['iqm_december_cap']} cap.")
A("    - Low estimate: the MEASURED Garnet billing of 15 s for 30,720 shots on Dec 2.")
A("    - High estimate: IQM's academy resource calculator (Garnet 0.5, Emerald 0.75, Sirius 0.3 credits/s).")
A("    - The lab applies ×1.25 per job against the cap.")
A(f"- **Open Quantum:** Spark {b['spark_balance']} read {b['spark_read_at']} ({b['spark_source']}). GHZ-11 repeat needs {b['ghz11_repeat_spark']} ({b['ghz11_repeat_source']}).")
A("    - Public Compute prices from openquantum.com/pricing (read Dec 2), per task + per shot: IonQ Forte $0.18 + $0.048; AQT $0.18 + $0.0141; Rigetti Cepheus-1-108Q $0.18 + $0.000255.")
A("    - 1 Spark ≈ $1, rounded up per job, is MODELED from two MEASURED charges. A quote is needed.")
A("")
A("## Gaps and negative results")
A("")
for g in [
 "Callisto: no published error rates (proprietary noise model; the fidelity table is an image), so only counts are given. It is an emulator, so any result belongs in a simulated section.",
 "Fire Opal (Heron and Nighthawk): success not modeled. Its compiler and suppression run server-side, and our GHZ gains don't transfer. Labelled error-suppressed; Sterling holds Fire Opal runs unless they serve a planned test.",
 "Nighthawk: not in our IBM account. r2 uses ibm_phoenix medians on the r1 (Miami) coupling map, an assumption. r1 uses an Apr 17 2026 snapshot.",
 "Tuna-17: only \"best\" CZ/readout/T1/T2 are published, so its row is optimistic by construction. Tuna-9 rates are undated averages, and QI flags Q8 with a spurious TLS.",
 "IonQ Forte: gate durations (135/600 µs) come from a Microsoft Learn table not tied to a named system. T1 uses the low end (10 s) of the 10–100 s range.",
 "AQT IBEX Q1: the compiled block has 992 gates (682 R + 224 RXX + 86 RZ). The vendor page says max 2,000 gates per circuit in one place and \"up to 1,000\" in another. With up to 6 input X gates the block reaches ~998, right at the lower limit. Needs a check with AQT before any run.",
 "IQM: idle uses Ramsey T2 (T2*), which makes the IQM rows pessimistic. Garnet QB12 had no metrics and got a 0.5 placeholder (layout avoids it). Star 24: resonator idle not modeled, and the MOVE IRB figure is read as a MOVE pair (MODELED interpretation).",
 "Rigetti Cepheus-108Q: DM success is at the random-guess floor (0.0167 vs 0.0156).",
 "Star 24 hold test: no reduction (negative). The busiest qubit isn't the control.",
 "Open Quantum: every OQ machine is unaffordable on the free Spark. 25 − GHZ-11 repeat (27) is already −2 before this block. The Spark/$ conversion is MODELED.",
 "Emerald and Star 24: reachable but excluded by the lab rule (no Emerald, no Sirius on the direct account).",
]: A(f"- {g}")
A("")
A("## Files")
A("")
A("All under `research/shor21_2026-12-01/machines_2026-12-02/`; sha256 for every file is in `MANIFEST.sha256`. Scripts are in `code/` and numbers in `data/` (`machines_all_numbers_2026-12-02.json`). Fetched sources are in `sources/`. Nothing was uploaded to Drive.")
open(B+'SECTION_machines.md','w').write('\n'.join(L)+'\n')
print('ok',len(L))
