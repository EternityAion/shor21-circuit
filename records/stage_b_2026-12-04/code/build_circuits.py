"""Stage B (MODELED): build circuit variants from the v1.1 package file (read-only copy in ../sources).
Variants: mcm (file as is: semiclassical IQFT, 10 mid-circuit measurements + 45 classically controlled phases),
deferred (the 45 feed-forward phases become controlled-phase gates, all measurements at the end),
and the matched base-4 control (same blocks, swapped x4/x16 slots, first xor 1^4) for both versions."""
import re, hashlib, os
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(HERE,'..','sources','shor21_rtof_full_decomposed.qasm')
SHA_EXPECT='64096bb56bc5d6a1784e6566300d193ef9c062fd3864507b25a1ddb17a962f99'
def src_text():
    t=open(SRC).read(); h=hashlib.sha256(t.encode()).hexdigest(); assert h==SHA_EXPECT,h; return t
def split(t):
    L=t.split('\n'); head=[]; blocks={}; iqft=[]; cur=None
    for ln in L:
        m=re.match(r'// BLOCK k=(\d+)',ln)
        if m: cur=int(m.group(1)); blocks[cur]=[ln]; continue
        if ln.startswith('// SECTION iqft'): cur='iqft'
        if cur is None: head.append(ln)
        elif cur=='iqft': iqft.append(ln)
        else: blocks[cur].append(ln)
    return head,blocks,iqft
def deferred_iqft(iqft):
    out=[]; meas=[]
    for ln in iqft:
        m=re.match(r'if \((m_exp\d) == 1\) U\(0, 0, ([^)]+)\) (exp\d);',ln)
        if m: out.append(f'cp({m.group(2)}) {m.group(1)[2:]}, {m.group(3)};'); continue
        m=re.match(r'measure (exp\d) -> (m_exp\d);',ln)
        if m: meas.append(ln); continue
        out.append(ln)
    return out+['// deferred: all measurements at the end']+meas
def base4(blocks):
    nb={0:['// BLOCK k=0 const=4 (base-4 control) xor 1^4=5','cx exp0, val0;','cx exp0, val2;']}
    for k in range(1,10):
        donor=k+1 if k%2==1 else k-1   # k odd needs x16 (const 16): take an even block; k even needs x4
        if donor>9: donor=k-1
        body=[re.sub(rf'\bexp{donor}\b',f'exp{k}',ln) for ln in blocks[donor]]
        body[0]=f'// BLOCK k={k} base-4 control: body of block k={donor} re-controlled on exp{k}'
        nb[k]=body
    return nb
def assemble(head,blocks,iqft):
    L=list(head)
    for k in sorted(blocks): L+=blocks[k]
    return '\n'.join(L+iqft)
def variants():
    t=src_text(); head,blocks,iqft=split(t)
    # head ends with the k=0 section comment + its two cx lines live in blocks[0]
    v={'base2_mcm':t,'base2_deferred':assemble(head,blocks,deferred_iqft(iqft))}
    b4=base4(blocks)
    v['base4_mcm']=assemble(head,b4,iqft); v['base4_deferred']=assemble(head,b4,deferred_iqft(iqft))
    return v
if __name__=='__main__':
    os.makedirs(os.path.join(HERE,'..','data','qasm_variants'),exist_ok=True)
    for k,s in variants().items():
        p=os.path.join(HERE,'..','data','qasm_variants',f'{k}.qasm'); open(p,'w').write(s)
        n2=len(re.findall(r'^(cx|cp)',s,re.M)); print(k,'2q(cx+cp)=',n2,hashlib.sha256(s.encode()).hexdigest())
