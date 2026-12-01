import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screenlib as S  # noqa: E402

indices = set(map(int, sys.argv[1].split(",")))
out = Path(sys.argv[2]).resolve()
sample_every = int(sys.argv[3]) if len(sys.argv) > 3 else 25
R, audit, both, rows, budgets = S.setup()
prior = {}
results = {}
for index, payload in rows:
    name, side, x = payload["stage"].split("/")
    if index in indices:
        rec = S.Recorder(sample_every)
        with tempfile.TemporaryDirectory() as temp:
            probe = R.new_probe(audit, both, side, Path(temp), prior, name)
            uninstall = S.instrument(rec)
            try:
                cpu0, w0 = time.process_time(), time.perf_counter()
                point = audit.probe_anchor(probe, name, float.fromhex(x), budgets[name], payload["stage"])
                cpu, wall = time.process_time() - cpu0, time.perf_counter() - w0
            finally:
                uninstall()
        archived = payload["point"]
        results[str(index)] = dict(
            stage=payload["stage"], cpu=cpu, wall=wall,
            probe_seconds=point.get("probe_seconds"), saved_seconds=archived["probe_seconds"],
            w=point.get("probe_w"), w_archived=archived["probe_w"],
            criterion=point.get("probe_criterion"), criterion_archived=archived["probe_criterion"],
            eligible=point.get("eligible"), eligible_archived=archived["eligible"],
            error=point.get("error"), direct=dict(probe.search.stats), **rec.report(),
        )
        out.write_text(json.dumps(results, allow_nan=True))
        print(index, payload["stage"], round(cpu, 1), flush=True)
    prior.setdefault((name, side), {})[float.fromhex(x)] = payload["state"]
    if index >= max(indices):
        break
