"""READ-ONLY (GET): pull each IQM QPU's current default calibration set and keep only gate/readout
DURATION fields (needed for the idle-error model). Same pinned token handling as check_a (GSM v1, never printed)."""
import json, datetime, re, os, shutil, subprocess, collections
os.environ.pop("IQM_TOKEN", None); os.environ.pop("IQM_TOKENS_FILE", None)
from iqm.iqm_client import IQMClient
OUT='/workspace/eternity-qjr/research/shor21_2026-12-01/machines_2026-12-02/data/'
gc=shutil.which("gcloud") or "/home/box/.local/bin/gcloud"
r=subprocess.run([gc,"secrets","versions","access","1","--secret=[removed]","--project=[removed]"],capture_output=True,text=True,timeout=60)
if r.returncode!=0: raise SystemExit("Secret Manager read failed (stderr withheld)")
TOK=r.stdout.strip(); assert TOK
rep={'mode':'read-only GET','checked_at_et':datetime.datetime.now().astimezone().isoformat(),'secret_version_used':'1','qpus':{}}
for a in ['garnet','emerald','sirius']:
    try:
        c=IQMClient('https://resonance.iqm.tech',quantum_computer=a,token=TOK)
        cs=c.get_calibration_set()
        obs=json.loads(cs.model_dump_json())
        o=obs.get('observations',[])
        keep=[{'f':x['dut_field'],'v':x['value']} for x in o if re.search(r'duration',x['dut_field']) and re.search(r'(^|\.)(cz|prx|move|measure|readout)\.',x['dut_field'])]
        pat=collections.defaultdict(list)
        for x in keep: pat[re.sub(r'QB\d+|COMPR\d+','X',x['f'])].append(x['v'])
        rep['qpus'][a]={'calibration_set_id':obs.get('observation_set_id'),'created':obs.get('created_timestamp'),'n_duration_fields':len(keep),
            'duration_patterns':{k:{'n':len(v),'values_unique':sorted(set(map(float,v)))[:10]} for k,v in pat.items()}}
    except Exception as e:
        rep['qpus'][a]={'error':str(e).replace(TOK,'<redacted>')[:300]}
s=json.dumps(rep,indent=1,default=str); assert TOK not in s
open(OUT+'iqm_gate_durations_readonly_2026-12-02.json','w').write(s); print(s[:6000])
