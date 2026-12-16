
import re, os, hashlib
SRC="/workspace/eternity-qjr/weekly/2026-12-11/x4_echo_run"
V3="/workspace/eternity-qjr/research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11"
PRED={"ibm_kingston":("X4_ECHO_PREDICTION_IBM_KINGSTON_2026-12-11.md","edc10c212a263e7a95a2bc3bb70474eb1b1554730aaee293bfc0b804905b22ea",(0.077,0.152),(0.069,0.166),(-0.014,0.020)),
      "ibm_marrakesh":("X4_ECHO_PREDICTION_IBM_MARRAKESH_2026-12-11.md","f1b4e312517b97e2c9a520bcf9fc8b5bce85d7626824e5342f9b5822c955cbc0",(0.031,0.064),(0.029,0.072),(-0.007,0.010))}
def rep(s,a,b):
    assert s.count(a)>=1,(a[:60]); return s.replace(a,b)
for m,(pf,ps,on,off,df) in PRED.items():
    short=m[4:]; OUT=f"/workspace/eternity-qjr/weekly/2026-12-11/x4_echo_run_{short}"
    os.makedirs(OUT); 
    L=open(SRC+"/echo_lib.py").read()
    L=rep(L,'"""x4 then x16 echo test on ibm_fez, run per PLAN v2 (sha 178c5daa...). Authority: Sterling t1238u, Fri Dec 11 2026 5:20 PM ET.',f'"""x4 then x16 echo test on {m}, run per PLAN v3 (sha 59fba14f...). Authority: Sterling t1246u, Fri Dec 11 2026 8:49 PM ET. Adapted from weekly/2026-12-11/x4_echo_run/echo_lib.py: only paths, machine, seal refs and estimate changed.')
    L=rep(L,'OUT=QJR/"weekly/2026-12-11/x4_echo_run"',f'OUT=QJR/"weekly/2026-12-11/x4_echo_run_{short}"')
    L=rep(L,'PLANDIR=QJR/"research/shor21_2026-12-01/x4_echo_plan_2026-12-11"','PLANDIR=QJR/"research/shor21_2026-12-01/x4_echo_plan_v3_2026-12-11"; P2DIR=QJR/"research/shor21_2026-12-01/x4_echo_plan_2026-12-11"')
    L=rep(L,'PLAN=PLANDIR/"PLAN_X4_ECHO_IBM_FEZ_2026-12-11_v2.md"; PLAN_SHA="178c5daad0a4b079fceccfad5f4cbc54501f115e11b29c38ca8054f5bcddfbf4"','PLAN=PLANDIR/"PLAN_X4_ECHO_KINGSTON_MARRAKESH_2026-12-11_v3.md"; PLAN_SHA="59fba14f29a3ccdc80dbe4427a10be26e5a7a6c8a34db8856d0a6f5d0d0c1dbd"\nV2=P2DIR/"PLAN_X4_ECHO_IBM_FEZ_2026-12-11_v2.md"; V2_SHA="178c5daad0a4b079fceccfad5f4cbc54501f115e11b29c38ca8054f5bcddfbf4"')
    L=rep(L,'SEALF=PLANDIR/"PLAN_SEAL_v2.sha256"','SEALF=PLANDIR/"PLAN_SEAL_v3.sha256"')
    L=rep(L,'PRED=SB/"X4_ECHO_PREDICTION_2026-12-04.md"; PRED_SHA=',f'PRED=PLANDIR/"{pf}"; PRED_SHA="{ps}"\nPRED0=SB/"X4_ECHO_PREDICTION_2026-12-04.md"; PRED0_SHA=')
    L=rep(L,'V1=PLANDIR/"PLAN_X4_ECHO_IBM_FEZ_2026-12-11.md"','V1=P2DIR/"PLAN_X4_ECHO_IBM_FEZ_2026-12-11.md"')
    L=rep(L,'BACK="ibm_fez"; SHOTS=2048; EST_S=61;',f'BACK="{m}"; SHOTS=2048; EST_S=62;')
    L=re.sub(r'AUTH=".*?"\n',f'AUTH="Sterling t1246u, Fri Dec 11 2026 8:49 PM ET: GO. Run plan v3 (sha256 59fba14f...) exactly as written: ibm_kingston first, then ibm_marrakesh, one job each..."\n',L,count=1)
    L=rep(L,'    assert sha(PLAN)==PLAN_SHA, "STOP: plan v2 changed"','    assert sha(PLAN)==PLAN_SHA, "STOP: plan v3 changed"\n    assert sha(V2)==V2_SHA, "STOP: v2 changed"\n    assert sha(PRED0)==PRED0_SHA, "STOP: Dec 4 prediction changed"')
    open(OUT+"/echo_lib.py","w").write(L)
    for fn in ("prepare.py","run.py","score.py"):
        s=open(SRC+"/"+fn).read()
        s=rep(s,'sys.path.insert(0,"/workspace/eternity-qjr/weekly/2026-12-11/x4_echo_run")',f'sys.path.insert(0,"{OUT}")')
        s=s.replace('"x4_echo_ibm_fez_2026-12-11"',f'"x4_echo_{m}_2026-12-11"').replace("full ibm_fez calibration",f"full {m} calibration").replace("ISA on ibm_fez",f"ISA on {m}").replace('"ibm_fez not operational"',f'"{m} not operational"').replace("plan v2","plan v3").replace("coupling_map=ibm_fez",f"coupling_map={m}")
        if fn=="run.py": s=s.replace('ok("seals: plan v3, prediction, v1, ceilings.json, PLAN_SEAL_v2 entries")','ok("seals: plan v3, own prediction, Dec 4 prediction, v1, v2, ceilings.json, PLAN_SEAL_v3 entries")')
        if fn=="score.py":
            s=rep(s,'bands=dict(on=(0.038,0.082),off=(0.036,0.092))',f'bands=dict(on={on},off={off})')
            s=rep(s,'elif -0.010<=d<=0.010: dl="pass"\nelif d>0.010:',f'elif {df[0]}<=d<={df[1]}: dl="pass"\nelif d>{df[1]}:')
            s=rep(s,'band=[-0.010,0.010]',f'band=[{df[0]},{df[1]}]').replace('for L in (-0.010,0.010)',f'for L in ({df[0]},{df[1]})')
        open(OUT+"/"+fn,"w").write(s)
    print(m,"ok")
