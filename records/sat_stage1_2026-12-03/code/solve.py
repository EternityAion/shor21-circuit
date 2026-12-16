"""Run CaDiCaL on a DIMACS file, optionally verifying a DRAT proof with drat-trim."""
from __future__ import annotations
import os, subprocess, time, re, shutil

ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
CADICAL=os.path.join(ROOT,'tools','cadical','build','cadical')
DRATTRIM=os.path.join(ROOT,'tools','drat-trim','drat-trim')
SEED_DEFAULT=20261203

def run_cadical(cnf_path, proof_path, log_path, witness_path, timeout_s, seed=SEED_DEFAULT):
    """One solver process. timeout_s is a hard wall-clock cap for the solver.
    Returns dict with status in {sat, unsat, timeout, error}, times, returncode."""
    timeout_s=max(1, int(timeout_s))
    # Binary DRAT (CaDiCaL default). Equivalent to ASCII DRAT; much smaller on long runs.
    # drat-trim auto-detects binary (do not pass -I, which forces ASCII).
    cmd=[CADICAL, f'--seed={int(seed)}', '-t', str(timeout_s),
         cnf_path, proof_path]
    t0=time.monotonic()
    # extra guard: OS timeout slightly above cadical's -t
    try:
        proc=subprocess.run(['timeout','--signal=KILL',str(timeout_s+30), *cmd],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True)
        wall=time.monotonic()-t0
        log=proc.stdout
        open(log_path,'w').write(log)
        # parse
        status='error'
        if re.search(r'^s SATISFIABLE', log, re.M):
            status='sat'
        elif re.search(r'^s UNSATISFIABLE', log, re.M):
            status='unsat'
        elif proc.returncode in (0,10,20):
            # cadical: 10 SAT, 20 UNSAT, 0 maybe timeout/unknown
            if proc.returncode==10: status='sat'
            elif proc.returncode==20: status='unsat'
            else: status='timeout'
        elif proc.returncode in (124,137,9):  # timeout / kill
            status='timeout'
        # process time from cadical if present
        proc_s=None
        m=re.search(r'total process time since initialization:\s*([0-9.]+)\s*seconds', log)
        if m: proc_s=float(m.group(1))
        m2=re.search(r'^c total process time since initialization\s+([0-9.]+)\s+seconds', log, re.M)
        if proc_s is None and m2: proc_s=float(m2.group(1))
        # more forgiving
        if proc_s is None:
            m3=re.search(r'process time[^\n]*?([0-9.]+)\s+seconds', log)
            if m3: proc_s=float(m3.group(1))
        # witness
        if status=='sat':
            lits=[]
            for line in log.splitlines():
                if line.startswith('v '):
                    lits.extend(line.split()[1:])
            open(witness_path,'w').write(' '.join(lits)+'\n')
        billed=wall  # wall clock of this solver process, as required
        return {'status':status,'returncode':proc.returncode,'wall_s':round(wall,3),
                'process_s':None if proc_s is None else round(proc_s,3),
                'billed_s':round(billed,3),'cmd':cmd,'seed':seed,'timeout_s':timeout_s}
    except Exception as e:
        wall=time.monotonic()-t0
        open(log_path,'w').write(f'runner exception: {type(e).__name__}: {e}\n')
        return {'status':'error','returncode':None,'wall_s':round(wall,3),'process_s':None,
                'billed_s':round(wall,3),'error':str(e),'cmd':cmd,'seed':seed,'timeout_s':timeout_s}

def verify_drat(cnf_path, proof_path, verify_log_path, timeout_s=600):
    """Run drat-trim. Return {verified: bool, output excerpt}."""
    if not os.path.exists(proof_path) or os.path.getsize(proof_path)==0:
        open(verify_log_path,'w').write('no proof file or empty\n')
        return {'verified':False,'reason':'missing or empty proof'}
    cmd=[DRATTRIM, cnf_path, proof_path]  # binary or ASCII; tool auto-detects
    t0=time.monotonic()
    proc=subprocess.run(['timeout','--signal=KILL',str(int(timeout_s)), *cmd],
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    wall=time.monotonic()-t0
    out=proc.stdout
    open(verify_log_path,'w').write(out)
    # drat-trim prints 's VERIFIED' or 's NOT VERIFIED' typically
    verified=bool(re.search(r'\bVERIFIED\b', out) and not re.search(r'NOT VERIFIED', out))
    if not verified and re.search(r'implied.*unsatisfiable|s VERIFIED', out, re.I):
        verified=True
    return {'verified':verified,'returncode':proc.returncode,'wall_s':round(wall,3),'cmd':cmd}
