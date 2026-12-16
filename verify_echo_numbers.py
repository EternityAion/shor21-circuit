#!/usr/bin/env python3
"""Recompute every published number of the three Dec 11, 2026 echo tests
(x4 block then its inverse x16 block, Shor-21 RTOF circuits) from the raw counts
shipped in this package. Raw counts only: no mitigation, no post-selection,
no hash checks, no other files.

Run from the package root:  python3 verify_echo_numbers.py
Needs Python 3.8+ and numpy (numpy is used only for the bootstrap check).

Scoring rule (as written in the sealed run plans, section 4):
  For each of the 42 inputs x (control c in {0,1}, value v in 0..20; recorded
  6-bit integer x = v + 32*c), p_own(x) = share of the 2,048 shots that return x.
  p_other41(x) = share of shots landing on the other 41 valid inputs, divided by 41.
  Mean return p_own_mean = mean over the 42 inputs; SE = sqrt(sum p(1-p)/N)/42.
  Check (a): p_own_mean >= 1/64 + 3 SE.  Check (b): delta_sig = p_own_mean - p_other41_mean > 3 SE_delta.
  Signal = (a) and (b). Label against the sealed band: pass / miss below / miss above.
  DD difference = mean(DD on) - mean(DD off), SE = sqrt(SE_on^2 + SE_off^2).
  Bootstrap check: 400 resamples, numpy default_rng(42), multinomial per circuit.
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = [
    # machine, raw counts file, sealed bands (DD on, DD off, DD on minus DD off), source of the bands
    ("ibm_fez", "records/hardware_2026-12-11/x4_echo_run/raw_counts_84.json",
     (0.038, 0.082), (0.036, 0.092), (-0.010, 0.010),
     "records/stage_b_2026-12-04/X4_ECHO_PREDICTION_2026-12-04.md"),
    ("ibm_kingston", "records/hardware_2026-12-11/x4_echo_run_kingston/raw_counts_84.json",
     (0.077, 0.152), (0.069, 0.166), (-0.014, 0.02),
     "records/x4_echo_plan_v3_2026-12-11/X4_ECHO_PREDICTION_IBM_KINGSTON_2026-12-11.md"),
    ("ibm_marrakesh", "records/hardware_2026-12-11/x4_echo_run_marrakesh/raw_counts_84.json",
     (0.031, 0.064), (0.029, 0.072), (-0.007, 0.01),
     "records/x4_echo_plan_v3_2026-12-11/X4_ECHO_PREDICTION_IBM_MARRAKESH_2026-12-11.md"),
]
S = [v | (c << 5) for c in (0, 1) for v in range(21)]   # the 42 valid inputs
key = lambda x: format(x, "06b")

def label(signal, m, lo, hi):
    if not signal: return "no signal"
    if lo <= m <= hi: return "pass"
    return "miss above the prediction" if m > hi else "miss below the prediction"

def score(path, bands_on, bands_off, band_diff):
    C = json.load(open(os.path.join(HERE, path)))
    N = int(C["shots"]); cnt = C["counts"]
    out = {"job_id": C["job_id"], "shots": N, "arms": {}}
    for arm in ("on", "off"):
        q, r, var, cs = [], [], [], []
        for i in S:
            d = cnt[f"echo_x{i:02d}_dd{arm}"]
            assert sum(d.values()) == N
            qi = d.get(key(i), 0) / N
            ri = sum(d.get(key(j), 0) for j in S if j != i) / N
            q.append(qi); r.append(ri); cs.append(i >> 5)
            var.append((qi*(1-qi) + ri*(1-ri)/41**2 + 2*qi*ri/41) / N)
        m = sum(q)/42; se = math.sqrt(sum(x*(1-x)/N for x in q))/42
        po = sum(x/41 for x in r)/42; ds = m - po; seds = math.sqrt(sum(var))/42
        a = m >= 1/64 + 3*se; b = ds > 3*seds
        lo, hi = bands_on if arm == "on" else bands_off
        out["arms"][arm] = dict(
            p_own_mean=m, SE=se, ci95=(m-1.96*se, m+1.96*se), check_a_line=1/64+3*se,
            check_a=a, p_other41_mean=po, delta_sig=ds, SE_delta_sig=seds, z_sig=ds/seds,
            check_b=b, signal=a and b,
            subset_c1=sum(x for x, c in zip(q, cs) if c == 1)/21,
            subset_c0=sum(x for x, c in zip(q, cs) if c == 0)/21,
            min_input=min(q), max_input=max(q), band=(lo, hi), label=label(a and b, m, lo, hi))
    A, B = out["arms"]["on"], out["arms"]["off"]
    d = A["p_own_mean"] - B["p_own_mean"]; sed = math.sqrt(A["SE"]**2 + B["SE"]**2)
    lo, hi = band_diff
    if not (A["signal"] and B["signal"]): dl = "not judged (no signal in an arm)"
    elif lo <= d <= hi: dl = "pass"
    elif d > hi: dl = "miss above the prediction"
    else: dl = "miss below the prediction"
    out["dd_diff"] = dict(delta=d, SE=sed, ci95=(d-1.96*sed, d+1.96*sed), band=band_diff, label=dl)
    out["overall"] = "pass" if (A["label"], B["label"], dl) == ("pass",)*3 else "not a full pass"
    try:
        import numpy as np
        rng = np.random.default_rng(42); bs = {"on": [], "off": [], "diff": []}
        P = {arm: [np.array([cnt[f"echo_x{i:02d}_dd{arm}"].get(k, 0) for k in sorted(cnt[f"echo_x{i:02d}_dd{arm}"])])/N for i in S] for arm in ("on", "off")}
        IX = {arm: [sorted(cnt[f"echo_x{i:02d}_dd{arm}"]).index(key(i)) if key(i) in cnt[f"echo_x{i:02d}_dd{arm}"] else None for i in S] for arm in ("on", "off")}
        for _ in range(400):
            mm = {}
            for arm in ("on", "off"):
                mm[arm] = float(np.mean([0.0 if ix is None else rng.multinomial(N, p)[ix]/N for p, ix in zip(P[arm], IX[arm])]))
            bs["on"].append(mm["on"]); bs["off"].append(mm["off"]); bs["diff"].append(mm["on"]-mm["off"])
        out["bootstrap_se"] = {k: float(np.std(v, ddof=1)) for k, v in bs.items()}
    except ImportError:
        out["bootstrap_se"] = None
    return out

def main():
    print("Echo test numbers recomputed from raw counts only (HARDWARE runs, Fri Dec 11, 2026)")
    for machine, path, bon, boff, bdiff, src in RUNS:
        o = score(path, bon, boff, bdiff)
        print(f"\n== {machine}  job {o['job_id']}  84 circuits x {o['shots']} shots  ({path})")
        print(f"   sealed bands from {src}")
        for arm in ("on", "off"):
            A = o["arms"][arm]
            print(f"   DD {arm:3s}: mean return {A['p_own_mean']:.6f}  SE {A['SE']:.6f}  95% CI [{A['ci95'][0]:.6f}, {A['ci95'][1]:.6f}]")
            print(f"            check (a) line {A['check_a_line']:.6f} -> {'passed' if A['check_a'] else 'failed'}; "
                  f"p_other41 {A['p_other41_mean']:.6f}; delta_sig {A['delta_sig']:.6f}, SE {A['SE_delta_sig']:.6f}, z {A['z_sig']:.2f} -> check (b) {'passed' if A['check_b'] else 'failed'}")
            print(f"            c=1 / c=0 subsets {A['subset_c1']:.5f} / {A['subset_c0']:.5f}; per-input range {A['min_input']:.4f} to {A['max_input']:.4f}")
            print(f"            sealed band {A['band'][0]} to {A['band'][1]} -> {A['label']}")
        D = o["dd_diff"]
        print(f"   DD on - DD off: {D['delta']:+.6f}  SE {D['SE']:.6f}  95% CI [{D['ci95'][0]:+.6f}, {D['ci95'][1]:+.6f}]  sealed {D['band'][0]} to {D['band'][1]} -> {D['label']}")
        b = o["bootstrap_se"]
        print("   bootstrap SE (400, seed 42): " + ("numpy not installed" if b is None else f"{b['on']:.6f} / {b['off']:.6f} / {b['diff']:.6f}"))
        print(f"   whole test: {o['overall']}")

if __name__ == "__main__":
    main()
