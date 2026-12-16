"""S4: compact numeric extract from don't-care search JSONs. Run when the JSONs exist. MEASURED."""
import json, sys, os, hashlib
D='/workspace/eternity-qjr/research/shor21_2026-12-01/data/'
OUT=D+'s4_search_extract.json'

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda: f.read(1<<16), b''):
            h.update(chunk)
    return h.hexdigest()

def extract(path, label):
    d=json.load(open(path))
    workers=d.get('workers',[])
    return {
        'file': os.path.basename(path),
        'sha256': sha(path),
        'label': label,
        'seconds_per_worker': d.get('seconds_per_worker'),
        'n_workers': len(workers),
        'iterations_per_worker': [w.get('iterations') for w in workers],
        'iterations_total': sum(w.get('iterations') or 0 for w in workers),
        'start_counts': d.get('start_counts'),
        'best_counts': d.get('best_counts'),
        'per_worker_best': [w.get('best_counts') for w in workers],
        'improvements': [w.get('improvements') for w in workers],
        'verified_42_spec_points': d.get('verified_42_spec_points'),
        'ctrl0_identity_on_all_32': d.get('ctrl0_identity_on_all_32'),
        'reverse_is_x16_on_0_20': d.get('reverse_is_x16_on_0_20'),
        'action_on_21_31_ctrl1': d.get('action_on_21_31_ctrl1'),
        'keys': sorted(d.keys()),
    }

items=[]
for fn,label in (('s4_dontcare_search_run1.json','no_ancilla'),
                 ('s4_dontcare_search_anc_run1.json','one_clean_ancilla')):
    p=D+fn
    if os.path.exists(p) and os.path.getsize(p)>100:
        items.append(extract(p,label))
        print(label, items[-1]['best_counts'], 'verified', items[-1]['verified_42_spec_points'],
              'iters', items[-1]['iterations_total'])
    else:
        print(label, 'NOT_READY')
rep={'doc':__doc__,'items':items}
if items:
    json.dump(rep,open(OUT,'w'),indent=1)
    print('wrote', OUT)
