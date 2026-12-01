import argparse, json, os, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import screenlib as S  # noqa: E402

indices = set(map(int, sys.argv[1].split(",")))
out = Path(sys.argv[2]).resolve()
candidate = Path(sys.argv[3]).resolve()
sys.path.insert(0, str(S.REPLAY)); os.chdir(S.ROOT)
import replay as R  # noqa: E402
from make_plan import X  # noqa: E402
import subprocess
sha = subprocess.check_output(["git", "-C", str(candidate), "rev-parse", "HEAD"], text=True).strip()
role = "X" if sha == X else "Y"
ns = argparse.Namespace(candidate=candidate, candidate_sha=sha, role=role, audit=S.REPLAY / "frozen_pair.py")
audit = R.candidate_audit(ns)
identity = json.loads((S.JOURNAL / "identity.json").read_bytes())["identity"]
override = json.loads((S.REPLAY / "local-inputs.json").read_bytes())
paths = {"left": Path(str(S.FITS) + "-dense/attempt-0002/fit/receipt.json"),
         "right": Path(str(S.FITS) + "-lean/attempt-0002/fit/receipt.json")}
both = {s: R.evidence(audit, identity, s, override, paths[s]) for s in ("left", "right")}
rows, budgets = R.traversal(audit, both, S.JOURNAL, identity)
R.validated_data(audit, both, override)
prior, results = {}, {}
for index, payload in rows:
    name, side, x = payload["stage"].split("/")
    if index in indices:
        with tempfile.TemporaryDirectory() as temp:
            probe = R.new_probe(audit, both, side, Path(temp), prior, name)
            cpu0 = time.process_time()
            point = audit.probe_anchor(probe, name, float.fromhex(x), budgets[name], payload["stage"])
            cpu = time.process_time() - cpu0
            state = probe.warm_points(name)[float.fromhex(x)]
        results[str(index)] = dict(
            stage=payload["stage"], role=role, source=sha, cpu=cpu,
            observed=R.features(state, point), archive=R.features(payload["state"], payload["point"]),
            direct=dict(probe.search.stats), criterion_stats={k: v for k, v in probe.search.criterion.stats.items() if isinstance(v, (int, float))},
        )
        out.write_text(json.dumps(results, allow_nan=True))
        print(index, payload["stage"], round(cpu, 1), flush=True)
    prior.setdefault((name, side), {})[float.fromhex(x)] = payload["state"]
    if index >= max(indices):
        break
