"""Check (a), READ-ONLY: which IQM Resonance quantum computers our token reaches, plus each one's
static/dynamic architecture and current calibration quality metrics (GET only; no job, no timeslot).
Token: Google Secret Manager [removed] / [removed] / version "1" (pinned, never 'latest').
The token is held in memory only and never printed or written; any error text is scrubbed."""
import json, datetime, re, traceback, os
os.environ.pop("IQM_TOKEN", None); os.environ.pop("IQM_TOKENS_FILE", None)  # use only the pinned GSM version 1
import shutil, subprocess
from iqm.iqm_client import IQMClient
OUT='/workspace/eternity-qjr/research/shor21_2026-12-01/machines_2026-12-02/data/'
URL='https://resonance.iqm.tech'
name="projects/[removed]/secrets/[removed]/versions/1"
try:
    from google.cloud import secretmanager
    resp=secretmanager.SecretManagerServiceClient().access_secret_version(request={"name":name},timeout=30)
    TOK=resp.payload.data.decode().strip(); VER=resp.name.rsplit('/',1)[-1]
except ImportError:
    gc=shutil.which("gcloud") or "/home/box/.local/bin/gcloud"
    r=subprocess.run([gc,"secrets","versions","access","1","--secret=[removed]","--project=[removed]"],capture_output=True,text=True,timeout=60)
    if r.returncode!=0: raise SystemExit("Secret Manager read failed (stderr withheld)")
    TOK=r.stdout.strip(); VER="1"
assert TOK, "empty token"
def scrub(s): return str(s).replace(TOK,'<redacted>')[:400]
def dump(m):
    try: return json.loads(m.model_dump_json())
    except Exception:
        try: return m.model_dump(mode='json')
        except Exception: return str(m)[:20000]
rep={'mode':'read-only GET','checked_at_et':datetime.datetime.now().astimezone().isoformat(),'secret_version_used':VER,'url':URL,'quantum_computers':[],'details':{}}
try:
    base=IQMClient(URL,token=TOK)
    qcs=base._iqm_server_client.get_quantum_computers()
    rep['quantum_computers']=[dump(q) for q in qcs]
except Exception as e:
    rep['list_error']=scrub(f'{type(e).__name__}: {e}')
    m=re.search(r'Available quantum computers are: (.*)$',str(e))
    names=[x.strip() for x in m.group(1).split(',')] if m else []
    rep['available_aliases_from_server']=names
    class Q: pass
    qcs=[]
    for n in names:
        if ':mock' in n: continue
        q=Q(); q.alias=n; qcs.append(q)
for q in qcs:
    alias=getattr(q,'alias',None); d={}
    try:
        c=IQMClient(URL,quantum_computer=alias,token=TOK)
        for k,f in [('static_architecture',c.get_static_quantum_architecture),('dynamic_architecture',c.get_dynamic_quantum_architecture),('quality_metric_set',c.get_quality_metric_set)]:
            try: d[k]=dump(f())
            except Exception as e: d[k+'_error']=scrub(f'{type(e).__name__}: {e}')
    except Exception as e: d['client_error']=scrub(f'{type(e).__name__}: {e}')
    rep['details'][alias]=d
s=json.dumps(rep,indent=1,default=str)
assert TOK not in s
open(OUT+'iqm_backends_readonly_2026-12-02.json','w').write(s)
print(json.dumps(rep['quantum_computers'],indent=1,default=str)[:4000])
for a,d in rep['details'].items(): print(a,{k:(v if 'error' in k else 'ok') for k,v in d.items()})
