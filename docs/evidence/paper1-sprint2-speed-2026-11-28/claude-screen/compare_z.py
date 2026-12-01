import glob, json, math, sys
from reduce import analyse
X = {}
for path in sorted(glob.glob('out/shard*.json')) + ['out/p387.json']:
    for k, r in json.load(open(path)).items():
        X[int(k)] = r
Z = {}
for path in sorted(glob.glob('out/zshard*.json')):
    for k, r in json.load(open(path)).items():
        Z[int(k)] = r
same_w = same_c = same_feat = 0
rows = []
for i in sorted(Z):
    z, x = Z[i], X.get(i)
    if x is None:
        continue
    ow = z['observed']
    eqw = ow['w'] == x['w']; eqc = ow['criterion'] == x['criterion']
    feat = all(ow[k] == z['archive'][k] for k in ('eligible', 'contacts', 'failures', 'membership', 'families'))
    same_w += eqw; same_c += eqc; same_feat += feat
    a = analyse(x)
    rows.append((i, a['cpu_local'], z['cpu'], a['cpu_local'] - a['V1_saved_s'] + x['screen_seconds'], z['criterion_stats'].get('mode_branch_screened_trial_rejections'), z['direct']['exact_site_evaluations'], eqw, eqc, feat))
print('probes compared', len(rows), 'W bitwise equal', same_w, 'criterion bitwise equal', same_c, 'features equal archive', same_feat)
for r in rows:
    print(r)
print('total exact site evaluations under Z:', sum(r[5] for r in rows))
