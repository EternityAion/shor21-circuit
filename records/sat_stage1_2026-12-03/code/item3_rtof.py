"""Item 3 (paper analysis + exact unitary check, no long compute).

Which of the 41 Toffolis in Gidney's x4 block (and, for comparison, the Dec 1 A1
block) can be replaced by a 3-CNOT relative-phase Toffoli while keeping the
block's phases exact on all 42 spec points?

A gate is counted only if one of these two cases holds, named per gate:
  (a) it is paired with its own undo (an RTOF and the inverse RTOF, with leftover
      phases canceling on the 42 points);
  (b) its leftover phase, if that one Toffoli is replaced and all others stay
      exact, falls only on basis states that the 42 trajectories never reach at
      that position. A leftover phase that differs between control-off and
      control-on trajectories is not allowed.

RTOF definition (the lab's Margolus 3-CNOT from s4_native_compile.py, sha
documented in the report): for Toffoli(a,b,t)
  Ry(pi/4) t, CNOT(b,t), Ry(pi/4) t, CNOT(a,t), Ry(-pi/4) t, CNOT(b,t), Ry(-pi/4) t
and the inverse is the reversed conjugate-transpose sequence. 3 CNOTs.

Gidney's post is quoted from the local copy of algassert.com/post/2500.
"""
from __future__ import annotations
import os, sys, json, hashlib, numpy as np

# Read-only import of the Nov 30 helpers (do not write there).
OLD='/workspace/eternity-qjr/research/shor21_plan_2026-11-30/code'
sys.path.insert(0,OLD)
os.chdir(OLD)
from s4_common import block_x4, counts, check_cmul

ROOT='/workspace/eternity-qjr/research/shor21_2026-12-01/sat_stage1_2026-12-03'
OUT=os.path.join(ROOT,'item3')
os.makedirs(OUT,exist_ok=True)
A1_PATH='/workspace/eternity-qjr/research/shor21_2026-12-01/data/s4_dontcare_search_run1.json'
POST='/workspace/eternity-qjr/research/shor21_plan_2026-11-30/sources/algassert_post_2500.html'
N=6; CTRL=5
SPEC=[(v|(c<<CTRL), (((4*v)%21) if c else v)|(c<<CTRL), c, v) for c in (0,1) for v in range(21)]

Xm=np.array([[0,1],[1,0]],complex)
def Ry(t):
    return np.array([[np.cos(t/2),-np.sin(t/2)],[np.sin(t/2),np.cos(t/2)]],complex)

# --- statevector batch, same axis convention as s4_native_compile (qubit q <-> bit q) ---
def apply1(psi,U,q,n=N):
    psi=psi.reshape((-1,)+(2,)*n); ax=n-q
    psi=np.moveaxis(psi,ax,-1); psi=psi@U.T; psi=np.moveaxis(psi,-1,ax)
    return psi.reshape(psi.shape[0],-1)
def apply_ctrl1(psi,U,c,q,n=N):
    psi=psi.reshape((-1,)+(2,)*n); axc=n-c; axq=n-q
    sl=[slice(None)]*(n+1); sl[axc]=1; sub=psi[tuple(sl)]
    axq2=axq if axq<axc else axq-1
    sub=np.moveaxis(sub,axq2,-1)@U.T; sub=np.moveaxis(sub,-1,axq2)
    psi=psi.copy(); psi[tuple(sl)]=sub
    return psi.reshape(psi.shape[0],-1)

def rtof_ops(a,b,t, inverse=False):
    seq=[('u1',Ry(np.pi/4),t),('cu',Xm,b,t),('u1',Ry(np.pi/4),t),('cu',Xm,a,t),
         ('u1',Ry(-np.pi/4),t),('cu',Xm,b,t),('u1',Ry(-np.pi/4),t)]
    if inverse:
        seq=[(o[0],o[1].conj().T)+o[2:] for o in reversed(seq)]
    return seq

def toffoli_exact_ops(a,b,t):
    """Textbook 6-CNOT Toffoli (Nielsen-Chuang), for leftover comparison only."""
    T=np.diag([1,np.exp(1j*np.pi/4)]); Td=T.conj().T
    H=np.array([[1,1],[1,-1]],complex)/np.sqrt(2)
    return [('u1',H,t),('cu',Xm,b,t),('u1',Td,t),('cu',Xm,a,t),('u1',T,t),('cu',Xm,b,t),
            ('u1',Td,t),('cu',Xm,a,t),('u1',T,b),('u1',T,t),('u1',H,t),('cu',Xm,a,b),
            ('u1',T,a),('u1',Td,b),('cu',Xm,a,b)]

def apply_ops(psi,ops):
    for o in ops:
        psi=apply1(psi,o[1],o[2]) if o[0]=='u1' else apply_ctrl1(psi,o[1],o[2],o[3])
    return psi

def apply_classical_gate(x,g):
    name,q=g
    if name=='x':
        return x^(1<<q[0])
    if name=='cx':
        return x^(((x>>q[0])&1)<<q[1])
    a,b,t=q
    return x^((((x>>a)&(x>>b))&1)<<t)

def trajectories(circ):
    """For each of the 42 inputs, the 6-bit state after each gate (and before gate 0)."""
    rows=[]
    for xin,xout,c,v in SPEC:
        states=[xin]; x=xin
        for g in circ:
            x=apply_classical_gate(x,g); states.append(x)
        rows.append({'xin':xin,'xout':xout,'c':c,'v':v,'states':states})
    return rows

def find_undo_pairs(circ):
    """Case (a) candidate pairs: Toffoli i with the next identical Toffoli j such that
    no intervening gate has its target in {a,b,t}. (Same rule as s4_native_compile.find_rp_pairs.)"""
    used=set(); pairs=[]
    for i,g in enumerate(circ):
        if g[0]!='ccx' or i in used: continue
        L=set(g[1])
        def tgt(h): return h[1][-1]
        for j in range(i+1,len(circ)):
            h=circ[j]
            if h==g and j not in used:
                pairs.append((i,j)); used|={i,j}; break
            if tgt(h) in L: break
    return pairs

def leftover_diagonal_rtof(a,b,t):
    """For all 64 basis states, phase of RTOF / phase of exact Toffoli, and support of the result."""
    psi=np.eye(2**N, dtype=complex)
    # apply RTOF and exact Toffoli separately to |x>
    r=apply_ops(psi.copy(), rtof_ops(a,b,t,False))
    e=apply_ops(psi.copy(), toffoli_exact_ops(a,b,t))
    # For a computational-basis input x, exact Toffoli sends |x> to |T(x)> with phase 1.
    # RTOF sends |x> to phase(x) |T(x)> (if it is Tof times a diagonal on the left or right).
    phases={}
    for x in range(64):
        # output amplitude location: same as exact Toffoli (target flipped iff both controls 1)
        y=x
        if ((x>>a)&1) and ((x>>b)&1):
            y^=(1<<t)
        amp_r=r[x,y]; amp_e=e[x,y]
        if abs(amp_e)<1e-12:
            phases[x]={'ok':False,'reason':'exact Toffoli missed expected basis bit'}
        else:
            # leftover = amp_r / amp_e at the expected output
            ph=amp_r/amp_e if abs(amp_e)>0 else amp_r
            phases[x]={'phase':complex(ph),'abs':float(abs(ph)),'angle':float(np.angle(ph))}
            # also check no leftover mass elsewhere
            mass_else=float(np.linalg.norm(r[x])**2 - abs(amp_r)**2)
            phases[x]['mass_elsewhere']=mass_else
    return phases

def check_42_unitary(circ, rtof_map):
    """rtof_map: index -> 'fwd' or 'inv' or None (exact). Return amplitude/phase report on 42 points."""
    psi=np.zeros((42, 2**N), complex)
    for r,(_,_,_,_) in enumerate(SPEC):
        psi[r, SPEC[r][0]]=1
    for i,g in enumerate(circ):
        if g[0]=='x':
            psi=apply1(psi,Xm,g[1][0])
        elif g[0]=='cx':
            psi=apply_ctrl1(psi,Xm,g[1][0],g[1][1])
        else:
            a,b,t=g[1]
            kind=rtof_map.get(i)
            if kind=='fwd':
                psi=apply_ops(psi, rtof_ops(a,b,t,False))
            elif kind=='inv':
                psi=apply_ops(psi, rtof_ops(a,b,t,True))
            else:
                # exact Toffoli as a permutation (phase 0): cheaper and exact
                # implement as controlled-controlled-X
                # CCX: if a and b, apply X on t. Use two nested ctrls via projection.
                # We'll apply the 6-CNOT exact decomposition to keep one code path.
                psi=apply_ops(psi, toffoli_exact_ops(a,b,t))
    worst_loss=0.0; phases=[]
    for r,(xin,xout,c,v) in enumerate(SPEC):
        amp=psi[r,xout]
        phases.append(complex(amp))
        worst_loss=max(worst_loss, 1-abs(amp))
        # mass elsewhere
    ph=np.array(phases)
    # relative phases vs the first (control-off v=0, which is identity)
    rel=float(np.max(np.abs(ph/ph[0]-1))) if abs(ph[0])>0 else 1.0
    # also split control
    ph0=ph[:21]; ph1=ph[21:]
    # phases should all match (one global phase); control off vs on must not differ
    def spread(a):
        if np.max(np.abs(a))==0: return 1.0
        return float(np.max(np.abs(a/a[np.argmax(np.abs(a))]-1)))
    return {
        'max_amplitude_loss':float(worst_loss),
        'max_relative_phase_dev_all42':rel,
        'phase_spread_control_off':spread(ph0),
        'phase_spread_control_on':spread(ph1),
        'mean_phase_off_minus_on': complex((ph0.mean()/ph1.mean()) if abs(ph1.mean())>0 else 0),
        'control_off_on_phase_disagree': bool(abs((ph0.mean()/ph0[np.argmax(np.abs(ph0))]) - (ph1.mean()/ph1[np.argmax(np.abs(ph1))]))>1e-8)
            if (np.max(np.abs(ph0))>0 and np.max(np.abs(ph1))>0) else False,
        'exact_on_42': bool(worst_loss<1e-9 and rel<1e-9),
        'amps':[ [float(z.real), float(z.imag)] for z in ph ],
    }

def analyze(circ, name):
    cc=counts(circ)
    assert cc['ccx']==41
    assert check_cmul(circ)
    traj=trajectories(circ)
    pairs=find_undo_pairs(circ)
    paired=set()
    for i,j in pairs:
        paired.add(i); paired.add(j)
    # Case (a): verify the pair substitution on the 42 points
    rtof_map_a={i:'fwd' for i,_ in pairs}
    rtof_map_a.update({j:'inv' for _,j in pairs})
    chk_a=check_42_unitary(circ, rtof_map_a) if pairs else None
    pair_rows=[]
    for i,j in pairs:
        pair_rows.append({
            'i':i,'j':j,'gate':list(circ[i][1]),
            'case':'a',
            'rule':'identical Toffolis with no intervening gate targeting {a,b,t}; second replaced by RTOF inverse',
        })
    # Case (b) on unpaired Toffolis, one at a time, exact others
    leftover_cache={}
    case_b=[]
    rejected=[]
    for i,g in enumerate(circ):
        if g[0]!='ccx' or i in paired:
            continue
        a,b,t=g[1]
        key=(a,b,t)
        if key not in leftover_cache:
            leftover_cache[key]=leftover_diagonal_rtof(a,b,t)
        phases=leftover_cache[key]
        # reachable states at this gate (the state JUST BEFORE gate i)
        reached=[]
        for row in traj:
            reached.append({'x':row['states'][i],'c':row['c'],'v':row['v']})
        reached_xs=sorted({r['x'] for r in reached})
        leftover_on_reached=[]
        bad=False; why=[]
        for rch in reached:
            x=rch['x']; info=phases[x]
            if info.get('ok') is False or info.get('mass_elsewhere',0)>1e-12 or abs(info['abs']-1)>1e-9:
                bad=True; why.append({'x':x,'reason':'RTOF is not Tof times a phase on this input','info':{k:info[k] for k in info if k!='phase'}})
                continue
            leftover_on_reached.append({'x':x,'c':rch['c'],'v':rch['v'],'angle':info['angle'],'phase':[info['phase'].real,info['phase'].imag]})
        # leftover phases on reached states must be a single value (global on the 42),
        # and must not differ by control.
        if leftover_on_reached and not bad:
            angs=np.array([z['angle'] for z in leftover_on_reached])
            # wrap to a reference
            ref=angs[0]
            rel=np.angle(np.exp(1j*(angs-ref)))
            if np.max(np.abs(rel))>1e-8:
                bad=True; why.append({'reason':'leftover phase is not constant on the 42 reachable states','angles':angs.tolist()})
            off=[z['angle'] for z in leftover_on_reached if z['c']==0]
            on=[z['angle'] for z in leftover_on_reached if z['c']==1]
            if off and on and abs(np.angle(np.exp(1j*(np.mean(off)-np.mean(on)))))>1e-8:
                bad=True; why.append({'reason':'leftover phase differs between control off and control on'})
        # verify by actually replacing only this gate and checking 42-point unitaries
        chk=check_42_unitary(circ, {i:'fwd'})
        if not chk['exact_on_42']:
            # still allow a global phase; exact_on_42 already allows one global phase (rel to first)
            bad=True
            why.append({'reason':'42-point unitary check failed for a lone RTOF substitution','check':{k:chk[k] for k in chk if k!='amps'}})
        if chk.get('control_off_on_phase_disagree'):
            bad=True
            why.append({'reason':'control off and control on phases disagree'})
        entry={'i':i,'gate':list(g[1]),'reached_states_before':reached_xs,
               'n_reached':len(reached_xs),'unitaries_42':{k:chk[k] for k in chk if k!='amps'}}
        if bad:
            entry['case']=None
            entry['rejected_why']=why
            rejected.append(entry)
        else:
            entry['case']='b'
            entry['rule']='lone RTOF; leftover phase is constant on the 42 reachable pre-states (and does not disagree by control); zero leftover on those states up to one global phase'
            case_b.append(entry)
    # Combined substitution: all (a) pairs + all accepted (b) singles
    rtof_map=dict(rtof_map_a)
    for e in case_b:
        rtof_map[e['i']]='fwd'
    chk_all=check_42_unitary(circ, rtof_map)
    n_rtof=len(rtof_map)
    n_exact=cc['ccx']-n_rtof
    n_cx=cc['cx']
    block_2q = n_cx + 3*n_rtof + 6*n_exact
    # full Shor-21: 2 CNOTs in the x2 block + 9 copies of this block (odd k = x4, even k = reverse = same counts)
    full_2q = 2 + 9*block_2q
    gidney_2405=2405
    cleanup_2387=2+9*(19+6*41)  # 2387, the A1 6-CNOT convention
    return {
        'name':name,
        'counts':cc,
        'n_toffoli':cc['ccx'],
        'case_a_pairs':pair_rows,
        'n_case_a_gates':len(paired),
        'case_a_42_check':({k:chk_a[k] for k in chk_a if k!='amps'} if chk_a else None),
        'case_b_accepted':[{k:e[k] for k in e if k!='unitaries_42' or True} for e in case_b],
        'case_b_rejected_count':len(rejected),
        'case_b_rejected':rejected,
        'n_case_b_gates':len(case_b),
        'n_rtof_total':n_rtof,
        'n_exact_toffoli_remaining':n_exact,
        'combined_42_check':{k:chk_all[k] for k in chk_all if k!='amps'},
        'block_2q_count':block_2q,
        'full_shor21_2q_count':full_2q,
        'vs_gidney_2405':{'full':full_2q,'saved':gidney_2405-full_2q},
        'vs_cleanup_2387_if_this_is_A1_or_same_cx':{'full':full_2q,'saved':cleanup_2387-full_2q,
                                                    'note':'2,387 is 2 + 9*(19 + 6*41), A1 with textbook 6-CNOT Toffolis'},
        'formula':'block_2q = cx + 3*RTOF + 6*exact_Toffoli; full = 2 + 9*block_2q',
    }

def gidney_post_quotes(path):
    raw=open(path,encoding='utf-8',errors='replace').read()
    # pull a few relevant sentences as text (strip tags later in report)
    import re
    def grab(snippet):
        i=raw.find(snippet)
        if i<0: return None
        # take a window, strip tags
        win=raw[max(0,i-80):i+len(snippet)+200]
        txt=re.sub(r'<[^>]+>','',win)
        txt=re.sub(r'\s+',' ',txt).strip()
        return txt
    return {
        'path':path,
        'sha256':hashlib.sha256(open(path,'rb').read()).hexdigest(),
        'windows':{
            'six_entangling_per_toffoli':grab('each decompose into 6 two-qubit entangling gates'),
            '191_and_369_imply_2405':grab('191 cnot gates and 369 Toffoli gates, implying a total of 2405 entangling gates'),
            'best_41_toffolis':grab('The best conditionally-multiply-by-4-mod-21 circuit that I know'),
        },
        'mentions_relative_phase_toffoli_or_margolus': bool(re.search(r'relative[- ]phase Toffoli|Margolus', raw, re.I)),
        'mentions_relative_phase_gates_in_factoring15': bool(re.search(r'Relative phase gates|CPHASE', raw, re.I)),
    }

def main():
    gid=block_x4()
    a1=[(g,tuple(q)) for g,q in json.load(open(A1_PATH))['best_circuit']]
    report={
        'tag':'MEASURED (exact unitary checks on 42 points); the 9-block lift of the 2Q count is arithmetic from the block count, MODELED as the same replacement in every x4/x16 block',
        'rtof_definition':'Margolus 3-CNOT as in research/shor21_plan_2026-11-30/code/s4_native_compile.py: Ry(pi/4) t, CNOT(b,t), Ry(pi/4) t, CNOT(a,t), Ry(-pi/4) t, CNOT(b,t), Ry(-pi/4) t; inverse = reversed conjugate-transpose',
        'gidney_block':analyze(gid,'gidney_x4_41T_21CX'),
        'A1_block':analyze(a1,'A1_dec1_41T_19CX'),
        'gidney_post':gidney_post_quotes(POST),
        'sources':{
            'A1':{'path':A1_PATH,'sha256':hashlib.sha256(open(A1_PATH,'rb').read()).hexdigest()},
            'post':{'path':POST,'sha256':hashlib.sha256(open(POST,'rb').read()).hexdigest()},
        }
    }
    out=os.path.join(OUT,'rtof_analysis.json')
    def jdefault(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, (np.complexfloating, complex)):
            return [float(o.real), float(o.imag)]
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(type(o).__name__)
    json.dump(report, open(out,'w'), indent=1, default=jdefault)
    # compact print
    def brief(b):
        return {'name':b['name'],'cx':b['counts']['cx'],'n_case_a':b['n_case_a_gates'],
                'n_case_b':b['n_case_b_gates'],'n_rtof':b['n_rtof_total'],
                'case_a_exact': (b['case_a_42_check'] or {}).get('exact_on_42'),
                'combined_exact':b['combined_42_check']['exact_on_42'],
                'block_2q':b['block_2q_count'],'full_2q':b['full_shor21_2q_count'],
                'saved_vs_2405':b['vs_gidney_2405']['saved'],
                'a_pairs':[(p['i'],p['j'],p['gate']) for p in b['case_a_pairs']],
                'b_gates':[(e['i'],e['gate']) for e in b['case_b_accepted']]}
    print(json.dumps({'gidney':brief(report['gidney_block']),'A1':brief(report['A1_block']),
                      'post_mentions_rtof':report['gidney_post']['mentions_relative_phase_toffoli_or_margolus'],
                      'quotes':report['gidney_post']['windows']}, indent=2))

if __name__=='__main__':
    main()
