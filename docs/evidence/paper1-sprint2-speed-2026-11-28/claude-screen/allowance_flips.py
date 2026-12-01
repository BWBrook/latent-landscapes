import glob
import json
import math
import sys

EPS = 2.0**-52
TAU = 2.0**-36
SITES = 300


def skip(t, extra):
    value, predicted = t["value"], t["predicted"]
    resolution = 64.0 * EPS * max(1.0, abs(value))
    near = t["damping"] == 0.0 and t["pd"] and predicted <= resolution
    if predicted <= 0.0 and not near:
        return True, math.inf
    if not t["finite"]:
        return False, None
    q = t["q"]
    objective = t["sumU"] + extra - 0.5 * q
    margin = 1e-6 * (1.0 + abs(value) + abs(t["sumU"]) + extra + abs(q))
    if not (math.isfinite(objective) and math.isfinite(margin)):
        return False, None
    ceiling = objective + margin
    gaps = []
    if predicted > 0.0:
        gaps.append(value + 1e-4 * predicted - ceiling)
    if near:
        gaps.append(value - resolution - ceiling)
    gap = min(gaps) if gaps else math.inf
    return gap > 0.0, gap


def main(directory):
    trials = skipped = flips = 0
    closest = (math.inf, None)
    files = [*sorted(glob.glob(f"{directory}/shard*.json")), f"{directory}/p387.json"]
    for path in files:
        with open(path) as stream:
            records = json.load(stream)
        for call, record in records.items():
            for t in record["trials"]:
                allowance = TAU * (SITES + abs(t["sumU"])) if "sumU" in t else 0.0
                before, gap = skip(t, 0.0)
                after, _ = skip(t, allowance)
                trials += 1
                skipped += before
                flips += before != after
                if before and gap is not None and math.isfinite(gap):
                    closest = min(closest, (gap / allowance, call))
    print(json.dumps({
        "trials": trials,
        "z_rule_skips": skipped,
        "flips_with_allowance": flips,
        "closest_gap_over_total_allowance": closest[0],
        "closest_call": closest[1],
    }, indent=2))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "artifacts/sprint2/speed-20261128/claude-screen")
