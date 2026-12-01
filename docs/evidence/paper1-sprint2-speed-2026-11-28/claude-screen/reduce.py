import json, math, sys
import numpy as np
EPS = np.finfo(np.float64).eps

def decide(t, B):
    value, predicted, damping, pd = t["value"], t["predicted"], t["damping"], t["pd"]
    resolution = 64.0 * EPS * max(1.0, abs(value))
    special = damping == 0.0 and pd and predicted <= resolution
    if not t["finite"]:
        return True
    if B == -math.inf:
        return True
    M = 1e-6 * (1.0 + abs(value) + abs(B) + 0.5 * abs(t["q"]))
    ratio_impossible = predicted <= 0.0 or B + M < value + 1e-4 * predicted
    special_impossible = (not special) or (B + M < value - resolution)
    return ratio_impossible and special_impossible

def analyse(r):
    T = r["trials"]
    out = {}
    n = len(T); acc = sum(t["accepted"] for t in T); inv = sum(t["invalid"] for t in T)
    t_eval = sum(t["t_eval"] for t in T); t_exact = sum(t["t_exact"] for t in T)
    t_exact_rej = sum(t["t_exact"] for t in T if not t["accepted"])
    v1 = v2 = 0; s1 = s2 = 0.0; extra2 = 0.0; viol = 0; s12 = 0.0; extra12 = 0.0; n12 = 0
    left_exact_rej = 0.0; left_n = 0
    for t in T:
        B1 = (t["sumU"] - 0.5 * t["q"]) if t["finite"] else -math.inf
        d1 = decide(t, B1)
        if t["finite"] and not t["invalid"] and "sum_ell_series" in t:
            B2 = t["sum_ell_series"] + t["sumU_exact"] - 0.5 * t["q"]
            d2 = decide(t, B2)
        else:
            d2 = d1
        if (d1 or d2) and t["accepted"]:
            viol += 1
        if d1:
            v1 += 1; s1 += t["t_eval"]
        if t.get("n_exact", 0) > 0 or not t["finite"]:
            if d2:
                v2 += 1; s2 += t["t_exact"]
            else:
                extra2 += t["t_eval"] - t["t_exact"]
        # cascade: V1 first (free), then V2 only if exact sites and not screened by V1
        if d1:
            s12 += t["t_eval"]
        elif t.get("n_exact", 0) > 0:
            if d2:
                s12 += t["t_exact"]; n12 += 1
            else:
                extra12 += t["t_eval"] - t["t_exact"]
                if not t["accepted"]:
                    left_exact_rej += t["t_exact"]; left_n += t.get("n_exact_evaluated", 0)
    cpu = r["cpu"]
    overhead = r["screen_seconds"] + r["sample_seconds"]
    base = r["wall"] - overhead  # every timing below is perf_counter wall time
    S = np.array([s[:2] for s in r["samples"]]) if r["samples"] else np.zeros((0, 2))
    same = [s[2] for s in r["samples"]]
    out.update(
        stage=r["stage"], saved_kunanyi=round(r["saved_seconds"], 1), cpu_local=round(base, 1),
        wall_over_cpu=r["wall"] / r["cpu"],
        dW=None if r["w"] is None else r["w"] - r["w_archived"],
        dcrit=None if r["criterion"] is None else r["criterion"] - r["criterion_archived"],
        trials=n, accepted=acc, invalid=inv,
        raw_calls=r["raw_calls"], raw_s=round(r["raw_seconds"], 1),
        exact_in_trials_s=round(t_exact, 1), exact_in_rejected_s=round(t_exact_rej, 1),
        trial_eval_s=round(t_eval, 1),
        V1_screened=v1, V1_saved_s=round(s1, 1),
        V2_screened=v2, V2_saved_s=round(s2, 1), V2_extra_series_s=round(extra2, 1),
        cascade_saved_s=round(s12 - extra12, 1), cascade_v2_hits=n12,
        left_exact_rejected_s=round(left_exact_rej, 1),
        soundness_violations=viol,
        bound_violations=len(r["bound_violations"]), min_slack_exact=r["min_slack_exact"],
        min_slack_series=r["min_slack_series"],
        samples=len(same), samples_bitwise_equal=sum(same),
        value_only_ratio=(float(np.sum(S[:, 1]) / np.sum(S[:, 0])) if len(S) else None),
    )
    out["speedup_V1"] = base / (base - s1 + r["screen_seconds"])
    out["speedup_cascade"] = base / (base - (s12 - extra12) + r["screen_seconds"])
    out["screen_s"] = round(r["screen_seconds"], 2)
    return out

if __name__ == "__main__":
    for path in sys.argv[1:]:
        data = json.load(open(path))
        for k, r in data.items():
            a = analyse(r)
            print(k, json.dumps(a, indent=None))
