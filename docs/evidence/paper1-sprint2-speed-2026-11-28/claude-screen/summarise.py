import glob, json, math, sys
from pathlib import Path
from collections import defaultdict
import numpy as np
sys.path.insert(0, '.')
from reduce import analyse, decide, EPS

plan = json.load(open(Path(__file__).resolve().parents[4] / 'artifacts/sprint2/speed-20261128/replay/plan.json'))
meta = {r['index']: r for r in plan['sample']}
rows = {}
gaps = []
samples = []
for path in sorted(glob.glob('out/shard*.json')) + ['out/p387.json']:
    for k, r in json.load(open(path)).items():
        a = analyse(r)
        rows[int(k)] = (a, r)
        for t in r['trials']:
            if not t['finite']:
                continue
            B = t['sumU'] - 0.5 * t['q']
            if decide(t, B):
                T = t['value'] + 1e-4 * t['predicted'] if t['predicted'] > 0 else -math.inf
                if math.isfinite(T):
                    gaps.append((T - B) / max(1.0, abs(t['value'])))
        samples += r['samples']

print('timing-eligible (wall/cpu <= 1.05):', sorted(i for i in rows if rows[i][0]['wall_over_cpu'] <= 1.05))
print(f"{'idx':>4} {'stage':45} {'hist':>7} {'local':>6} {'exact%':>6} {'trials':>6} {'scr':>5} {'saved%':>6} {'left_ex':>7} {'spdup':>5} {'viol':>4} {'dW':>9}")
tot = defaultdict(float)
for i in sorted(rows):
    a, r = rows[i]
    print(f"{'*' if a['wall_over_cpu'] > 1.05 else ' '}{i:>3} {a['stage'][:45]:45} {a['saved_kunanyi']:>7.0f} {a['cpu_local']:>6.1f} {100*r['raw_seconds']/a['cpu_local']:>6.1f} {a['trials']:>6} {a['V1_screened']:>5} {100*a['V1_saved_s']/a['cpu_local']:>6.1f} {a['left_exact_rejected_s']:>7.1f} {a['speedup_V1']:>5.2f} {a['soundness_violations']:>4} {a['dW']:>9.1e}")
    tot['local'] += a['cpu_local']; tot['saved'] += a['V1_saved_s']; tot['exact'] += r['raw_seconds']; tot['hist'] += a['saved_kunanyi']
    tot['viol'] += a['soundness_violations']; tot['trials'] += a['trials']; tot['screened'] += a['V1_screened']
    tot['bviol'] += a['bound_violations']
print(dict(tot))
print('min slack exact', min(rows[i][1]['min_slack_exact'] for i in rows), 'min slack series', min(rows[i][1]['min_slack_series'] for i in rows))
print('max |dW|', max(abs(rows[i][0]['dW']) for i in rows), 'max |dcrit|', max(abs(rows[i][0]['dcrit']) for i in rows))
S = np.array([s[:2] for s in samples]); eq = [s[2] for s in samples]
print('value-only samples', len(eq), 'bitwise equal', sum(eq), 'cost ratio value/full', S[:,1].sum()/S[:,0].sum())
g = np.array(gaps)
print('screened trials with finite threshold', len(g), 'min (T-B)/max(1,|value|)', g.min() if len(g) else None, 'quantiles', np.quantile(g, [0.001, 0.01, 0.1, 0.5]) if len(g) else None)

# registered-style weighted ratios (local CPU), strata = (regime, side, quartile)
strata = defaultdict(list)
for i, (a, r) in rows.items():
    if i not in meta or a['wall_over_cpu'] > 1.05:
        continue
    m = meta[i]
    strata[(m['regime'], m['side'], m['quartile'])].append((a['cpu_local'], a['cpu_local'] - a['V1_saved_s'] + r['screen_seconds'], m['population']))
def ratio(qs):
    X = Z = 0.0
    missing = [(reg, side, q) for reg in ('spatial.standard', 'spatial.tight') for side in ('left', 'right') for q in qs if (reg, side, q) not in strata]
    if missing:
        print('  strata without a timing-eligible probe:', missing)
    for (reg, side, q), v in strata.items():
        if q not in qs:
            continue
        pop = v[0][2]
        X += pop * np.mean([x for x, z, p in v]); Z += pop * np.mean([z for x, z, p in v])
    return X / Z
print('weighted X/Z upper two quartiles (local CPU):', ratio({3, 4}), ' all quartiles:', ratio({1, 2, 3, 4}))
