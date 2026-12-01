import glob, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from reduce import analyse, decide

plan = json.load(open(sys.argv[1]))
meta = {r['index']: r for r in plan['sample']}
X, Z = {}, {}
files = sorted(glob.glob('out/shard*.json')) + ['out/p387.json']
for p in files:
    for k, r in json.load(open(p)).items():
        X[int(k)] = r
zfiles = sorted(glob.glob('out/zshard*.json'))
for p in zfiles:
    for k, r in json.load(open(p)).items():
        Z[int(k)] = r
probes, gaps = [], []
for i in sorted(X):
    r = X[i]; a = analyse(r)
    base = r['wall'] - r['screen_seconds'] - r['sample_seconds']
    f = (a['V1_saved_s'] - r['screen_seconds']) / base
    z = Z.get(i)
    for t in r['trials']:
        if t['finite']:
            B = t['sumU'] - 0.5 * t['q']
            if decide(t, B) and t['predicted'] > 0:
                gaps.append((t['value'] + 1e-4 * t['predicted'] - B) / max(1.0, abs(t['value'])))
    probes.append(dict(
        index=i, stage=r['stage'], quartile=meta.get(i, {}).get('quartile'), registered_sample=i in meta,
        historical_intel_seconds=round(r['saved_seconds'], 1), local_wall_seconds=round(base, 1),
        wall_over_cpu=round(r['wall'] / r['cpu'], 3), timing_eligible=r['wall'] / r['cpu'] <= 1.05,
        exact_share=round(r['raw_seconds'] / base, 4), trials=a['trials'], accepted=a['accepted'],
        screened=a['V1_screened'], screened_saving_fraction=round(f, 4), local_speedup=round(1 / (1 - f), 2),
        soundness_violations=a['soundness_violations'], min_relative_bound_slack=r.get('min_rel_slack'),
        delta_w_vs_archive=a['dW'], delta_criterion_vs_archive=a['dcrit'],
        value_only_samples=a['samples'], value_only_bitwise_equal=a['samples_bitwise_equal'],
        z=None if z is None else dict(
            w_equal_x=z['observed']['w'] == r['w'], criterion_equal_x=z['observed']['criterion'] == r['criterion'],
            features_equal_archive=all(z['observed'][k] == z['archive'][k] for k in ('eligible', 'contacts', 'failures', 'membership', 'families')),
            screened=z['criterion_stats'].get('mode_branch_screened_trial_rejections'),
            exact_site_evaluations=z['direct']['exact_site_evaluations'], cpu_seconds=round(z['cpu'], 1)),
    ))
strata = defaultdict(list)
for p in probes:
    if p['registered_sample']:
        m = meta[p['index']]
        strata[(m['regime'], m['side'], m['quartile'])].append((m['historical_seconds'], m['historical_seconds'] * (1 - p['screened_saving_fraction']), m['population']))
def ratio(qs):
    Xs = Zs = 0.0
    for (reg, side, q), v in strata.items():
        if q in qs:
            Xs += v[0][2] * np.mean([x for x, _, _ in v]); Zs += v[0][2] * np.mean([z for _, z, _ in v])
    return Xs / Zs
samples = [s for r in X.values() for s in r['samples']]
S = np.array([s[:2] for s in samples])
summary = dict(
    scope='Development review of board 4170 by Claude, 1 December 2026; not registered evidence.',
    source_x='453739428d75bf3a456aebf48b282b5ebbd870ee',
    probes=len(probes), trials=sum(p['trials'] for p in probes), screened=sum(p['screened'] for p in probes),
    soundness_violations=sum(p['soundness_violations'] for p in probes),
    min_relative_bound_slack_reruns=min((p['min_relative_bound_slack'] for p in probes if p['min_relative_bound_slack'] is not None), default=None),
    min_screened_gap_relative_to_value=min(gaps), screened_gap_quantiles={str(q): float(np.quantile(gaps, q)) for q in (0.001, 0.01, 0.1, 0.5)},
    value_only=dict(samples=len(samples), bitwise_equal=int(sum(s[2] for s in samples)), cost_ratio=float(S[:, 1].sum() / S[:, 0].sum())),
    max_abs_delta_w_vs_archive=max(abs(p['delta_w_vs_archive']) for p in probes),
    weighted_ratio_fraction_based=dict(upper_two_quartiles=ratio({3, 4}), all_quartiles=ratio({1, 2, 3, 4}), strata=len(strata),
        method='historical Intel seconds times (1 - locally measured screened fraction), registered population weights'),
    z_probes=sum(p['z'] is not None for p in probes),
    z_all_exact=all(p['z']['w_equal_x'] and p['z']['criterion_equal_x'] and p['z']['features_equal_archive'] for p in probes if p['z']),
    z_exact_site_evaluations=sum(p['z']['exact_site_evaluations'] for p in probes if p['z']),
    bulk_outputs={Path(f).name: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in files + zfiles},
    probe_rows=probes,
)
json.dump(summary, open(sys.argv[2], 'w'), indent=1, allow_nan=False)
print({k: v for k, v in summary.items() if k not in ('probe_rows', 'bulk_outputs')})
