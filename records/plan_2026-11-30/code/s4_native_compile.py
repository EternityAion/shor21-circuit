"""S4/S5: Helios-native compilation of a controlled-multiplier block, verified by unitary simulation including phases.
Options per Toffoli: 'cx6' (Nielsen-Chuang 6 CNOT), 'sw5' (Sleator-Weinfurter: 3 controlled-sqrt(X) + 2 CNOT = 5 native RZZ-class gates),
'rp' (Margolus relative-phase Toffoli, 3 CNOT) used only in matched compute/uncompute pairs whose phases provably cancel. MEASURED."""
import numpy as np, json
from s4_common import *
def tgt(g): return g[1][-1]
def find_rp_pairs(circ):
    """Greedy: pair Toffoli i with the next identical Toffoli j such that no gate strictly between targets a,b or t."""
    used=set(); pairs=[]
    for i,g in enumerate(circ):
        if g[0]!='ccx' or i in used: continue
        L=set(g[1])
        for j in range(i+1,len(circ)):
            h=circ[j]
            if h==g and j not in used:
                pairs.append((i,j)); used|={i,j}; break
            if tgt(h) in L: break
    return pairs
# --- gate-level unitary simulation on n qubits (statevector batch over all basis inputs)
def apply1(psi,U,q,n):
    psi=psi.reshape((-1,)+(2,)*n); ax=n-q  # qubit q <-> bit q, axis ordering: last axis is qubit 0
    psi=np.moveaxis(psi,ax,-1); psi=psi@U.T; psi=np.moveaxis(psi,-1,ax); return psi.reshape(psi.shape[0],-1)
def apply_ctrl1(psi,U,c,q,n):
    psi=psi.reshape((-1,)+(2,)*n); axc=n-c; axq=n-q
    sl=[slice(None)]*(n+1); sl[axc]=1; sub=psi[tuple(sl)]
    axq2=axq if axq<axc else axq-1
    sub=np.moveaxis(sub,axq2,-1)@U.T; sub=np.moveaxis(sub,-1,axq2)
    psi=psi.copy(); psi[tuple(sl)]=sub; return psi.reshape(psi.shape[0],-1)
Xm=np.array([[0,1],[1,0]],complex); H=np.array([[1,1],[1,-1]],complex)/np.sqrt(2)
def Ry(t): return np.array([[np.cos(t/2),-np.sin(t/2)],[np.sin(t/2),np.cos(t/2)]],complex)
V=np.array([[1+1j,1-1j],[1-1j,1+1j]],complex)/2; Vd=V.conj().T
def expand(circ,mode):
    """Return list of primitive ops: ('u1',U,q) ('cu',U,c,q). Counts native 2Q gates."""
    pairs=find_rp_pairs(circ) if mode=='rp' else []
    first={i for i,j in pairs}; second={j for i,j in pairs}
    ops=[]
    for i,(g,q) in enumerate(circ):
        if g=='x': ops.append(('u1',Xm,q[0]))
        elif g=='cx': ops.append(('cu',Xm,q[0],q[1]))
        else:
            a,b,t=q
            if i in first or i in second:
                seq=[('u1',Ry(np.pi/4),t),('cu',Xm,b,t),('u1',Ry(np.pi/4),t),('cu',Xm,a,t),('u1',Ry(-np.pi/4),t),('cu',Xm,b,t),('u1',Ry(-np.pi/4),t)]
                if i in second:   # inverse
                    seq=[(o[0],o[1].conj().T)+o[2:] for o in reversed(seq)]
                ops+=seq
            elif mode in('sw5','rp'):
                ops+=[('cu',V,b,t),('cu',Xm,a,b),('cu',Vd,b,t),('cu',Xm,a,b),('cu',V,a,t)]
            else:  # cx6 textbook
                T=np.diag([1,np.exp(1j*np.pi/4)]); Td=T.conj().T
                ops+=[('u1',H,t),('cu',Xm,b,t),('u1',Td,t),('cu',Xm,a,t),('u1',T,t),('cu',Xm,b,t),('u1',Td,t),('cu',Xm,a,t),
                      ('u1',T,b),('u1',T,t),('u1',H,t),('cu',Xm,a,b),('u1',T,a),('u1',Td,b),('cu',Xm,a,b)]
    return ops,len(pairs)
def native2q(ops): return sum(1 for o in ops if o[0]=='cu')
def unitary_check(circ,mode,n=6,a=4,N=21,ctrl=5):
    ops,np_=expand(circ,mode)
    ins=[v|(c<<ctrl) for c in (0,1) for v in range(N)]
    psi=np.zeros((len(ins),2**n),complex)
    for r,s in enumerate(ins): psi[r,s]=1
    for o in ops:
        psi=apply1(psi,o[1],o[2],n) if o[0]=='u1' else apply_ctrl1(psi,o[1],o[2],o[3],n)
    phases=[]; err=0
    for r,s in enumerate(ins):
        c=s>>ctrl; v=s&31; w=(((a*v)%N) if c else v)|(c<<ctrl)
        amp=psi[r,w]; phases.append(amp); err=max(err,1-abs(amp))
    ph=np.array(phases); rel=np.max(np.abs(ph/ph[0]-1))
    return {'mode':mode,'native_2q':native2q(ops),'rp_pairs':np_,'max_amplitude_loss':float(err),'max_relative_phase_deviation':float(rel),
            'exact_including_phases':bool(err<1e-9 and rel<1e-9)}
if __name__=='__main__':
    out={}
    blocks={'gidney_x4_41T_21CX':block_x4()}
    try:
        d=json.load(open('../data/s4_window_search.json')); blocks['window_search_best']=[(g,tuple(q)) for g,q in d['best_circuit']]
    except Exception as e: print('no search file',e)
    for name,b in blocks.items():
        out[name]={'counts':counts(b),'perm_check':check_cmul(b),'compilations':[unitary_check(b,m) for m in ('cx6','sw5','rp')]}
    json.dump(out,open('../data/s4_native_compile.json','w'),indent=1)
    print(json.dumps(out,indent=1))
