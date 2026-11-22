"""Project serial two-sided pair times from the frozen old-panel census and replay timings."""

import argparse
import json
import math
import statistics
from collections import Counter
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[3]
PRIOR = ROOT / "docs/evidence/paper1-sprint2-fresh-qualification-2026-11-21"
ARCHIVES = ROOT / "artifacts/sprint2"
SIZING = run_path(str(PRIOR / "campaign-sizing.py"))
read = SIZING["read"]


def worker_time_ratios(probes, rates, expected):
    """Describe worker heterogeneity after accounting for their different view mixtures."""
    ratios, walls = [], []
    counts = Counter()
    for path in sorted(probes.glob("*/_task.json")):
        task = read(path)
        receipt = SIZING["result"](path, task, SIZING["ACCEPTED"])
        anchors = receipt["anchors"]
        if (
            task["status"] != "completed"
            or receipt["checkpoint_hits"]
            or receipt["errors"]
            or len(anchors) != receipt["required_anchor_count"]
        ):
            raise ValueError(f"incomplete historical replay: {path}")
        mix = Counter(a["view"] for a in anchors)
        counts.update(mix)
        walls.append(task["wall_seconds"])
        ratios.append(task["wall_seconds"] / sum(n * rates[v] for v, n in mix.items()))
    if (
        len(walls) != expected["replays"]
        or counts != expected["calls_by_view"]
        or not math.isclose(sum(walls), expected["worker_wall_seconds"], abs_tol=1e-6)
    ):
        raise ValueError("historical replay sample differs from the frozen sizing evidence")
    deciles = statistics.quantiles(ratios, n=10, method="inclusive")
    return {
        "minimum": min(ratios),
        "p10": deciles[0],
        "median": statistics.median(ratios),
        "p90": deciles[-1],
        "maximum": max(ratios),
    }


def summarize(rows, field):
    longest = max(rows, key=lambda row: row[field])
    return {
        "over_40_hours": sum(r[field] > 40 for r in rows),
        "over_48_hours": sum(r[field] > 48 for r in rows),
        "maximum_hours": longest[field],
        "longest_dataset": longest["dataset_id"],
    }


def pair_times(cases, rates, pooled):
    rows = {"dense_lean": [], "bank": []}
    for dataset, case in cases.items():
        for kind, views in case["registered_pair_fit_record_diagnostics"].items():
            counts = {v: views[v]["required_exact_union"] for v in rates}
            rows[kind].append(
                {
                    "dataset_id": dataset,
                    "union_nodes_by_view": counts,
                    "pooled_hours": 2 * sum(counts.values()) * pooled / 3600,
                    "by_view_hours": 2 * sum(n * rates[v] for v, n in counts.items()) / 3600,
                }
            )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--census",
        type=Path,
        default=ARCHIVES / "fresh-qualification-20261121/old-panel/reconciliation.json",
    )
    parser.add_argument(
        "--accepted-probes",
        type=Path,
        default=ARCHIVES / "boundary-resume-20261121/raw/probe-results",
    )
    parser.add_argument(
        "--include-pairs", action="store_true", help="also emit all 218 per-pair rows"
    )
    args = parser.parse_args()
    freeze = read(PRIOR / "candidate-freeze.json")
    analyses = read(args.census, freeze["old_case_census_sha256"])["analyses"]
    original = analyses["original"]
    sizing = read(PRIOR / "campaign-sizing.json")
    times = read(PRIOR / "campaign-probe-timing.json")["views"]
    rates = {v: times[v]["seconds_per_location"] for v in SIZING["VIEWS"]}
    accepted = sizing["accepted_rate"]
    pooled = accepted["worker_wall_seconds_per_call"]
    rows = pair_times(original["cases"], rates, pooled)
    projections = {}
    for kind, group in rows.items():
        expected = sizing["original_pairs"][kind]
        totals = {v: sum(r["union_nodes_by_view"][v] for r in group) for v in rates}
        if len(group) != expected["resolved_pairs"] or totals != expected["union_nodes_by_view"]:
            raise ValueError(
                f"{kind} inventory differs from the independently reconstructed fit grids"
            )
        projections[kind] = {
            "pairs": len(group),
            **{f: summarize(group, f) for f in ("pooled_hours", "by_view_hours")},
        }
    rehearsal_cases = {
        k: c
        for k, c in analyses["nov21"]["cases"].items()
        if c["fit_status"] == "all_required_fits_resolved"
    }
    rehearsal = pair_times(rehearsal_cases, rates, pooled)
    if (len(rehearsal_cases), len(rehearsal["dense_lean"]), len(rehearsal["bank"])) != (9, 9, 2):
        raise ValueError("unexpected rehearsal population in accepted fit census")
    selected = rehearsal["dense_lean"] + rehearsal["bank"]
    output = {
        "grid_source": original["source_commit"],
        "timing_source": SIZING["ACCEPTED"],
        "one_sided_replays": {
            "archives": accepted["replays"],
            "calls": accepted["one_side_calls"],
            "pooled_seconds_per_call": pooled,
            "seconds_per_call_by_view": rates,
            "individual_worker_actual_to_view_predicted_time_ratio": worker_time_ratios(
                args.accepted_probes, rates, accepted
            ),
        },
        "projections": projections,
        "rehearsal_pair_jobs_only": {
            "grid_source": analyses["nov21"]["source_commit"],
            "pairs": len(selected),
            **{
                f: {"total_hours": sum(r[f] for r in selected), **summarize(selected, f)}
                for f in ("pooled_hours", "by_view_hours")
            },
        },
    }
    if args.include_pairs:
        output["pairs"] = rows
        output["rehearsal_pairs"] = rehearsal
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
