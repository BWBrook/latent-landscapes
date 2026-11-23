"""Price the full fresh qualification packet from reconciled development evidence (3650)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent
PILOT = EVIDENCE.parents[1] / "artifacts/sprint2/pilot-20261107/operations"
VIEWS = ("spatial.standard", "spatial.tight", "exposure", "constant")
ROLES = {"dense": 207, "lean": 207, "independent_bank": 54, "exhaustive": 18}
PAIRS = {"dense_lean": 207, "bank": 54}
MAX_SECONDS = 17000 * 3600


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def wall(value):
    h, m, s = map(int, value.split(":"))
    return h * 3600 + m * 60 + s


def historical_fits():
    rejection = read(EVIDENCE / "paper1-sprint2-failure-2026-11-12/rejection-summary.json")
    path = PILOT / "qualification-fits-reconcile.json"
    require(digest(path) == rejection["final_reconciliation"]["sha256"], "old fit census changed")
    census = read(path)
    accepted = read(EVIDENCE / "paper1-sprint2-acceptance-2026-11-21/fit-outcomes.json")
    require(
        accepted["source_commit"] == read(HERE / "launch.json")["accepted_numerical_commit"],
        "accepted fit timings and rehearsal have different numerical sources",
    )
    roles = {}
    for role, target in ROLES.items():
        sample = [r for r in accepted["fit_outcomes"] if r["task"].rsplit("-", 1)[1] == role]
        counts = {
            k: sum(t.rsplit("-", 1)[1] == role for t in census[k])
            for k in ("resolved", "scientific_failure", "missing")
        }
        require(sum(counts.values()) == target, f"incorrect old fit-role census: {role}")
        times = defaultdict(list)
        for row in sample:
            group = row["group"]
            require(
                row["task"]
                in census["resolved" if group == "nonregression" else "scientific_failure"],
                f"unexpected rehearsal fit group: {row['task']}",
            )
            times[group].append(
                sum(row["allocation_seconds"][: row["terminal_pbs_segment"]])
                + row["earlier_wall_seconds_missing_from_pbs_at_least"]
            )
        ordinary, hard = mean(times["nonregression"]), mean(times["development_failed"])
        require(
            len(times["nonregression"]) == 6
            and len(times["development_failed"]) == counts["scientific_failure"],
            f"incomplete accepted timing sample: {role}",
        )
        roles[role] = {
            "old_counts": counts,
            "ordinary_mean_seconds": ordinary,
            "hard_mean_seconds": hard,
            "seconds": counts["resolved"] * ordinary + (target - counts["resolved"]) * hard,
            "if_missing_were_ordinary_seconds": (target - counts["scientific_failure"]) * ordinary
            + counts["scientific_failure"] * hard,
        }
    return roles


def pilot_allocation(name):
    text = (PILOT / name).read_text()

    def field(key):
        return re.search(rf"^\s*{re.escape(key)} = (\S+)", text, re.M)[1]

    require(field("job_state") == "F" and field("Exit_status") == "0", "pilot job incomplete")
    return wall(field("resources_used.walltime")) * int(field("Resource_List.ncpus"))


def input_costs():
    historical = read(EVIDENCE / "paper1-sprint2-pilot-2026-11-08/input-batch-summary.json")
    arrays = historical["completed_pbs_allocations"]
    slots = read(PILOT / "remaining-phase-plan.json")["phases"]
    seconds = {}
    for key in ("banks", "histories"):
        require(
            arrays[key]["all_exit_statuses_zero"] and slots[key]["workers"] == 4,
            "old input batch changed",
        )
        seconds[key] = sum(map(wall, arrays[key]["wall_times"])) * slots[key]["ncpus"]
    seconds["banks"] += pilot_allocation("bank-wakeup-status.txt")
    return seconds


def split_pair_slots(runs, productive_job):
    """Return priced jobs and later receipt checks in the native chain (slot, job, exit).

    >>> split_pair_slots([(1, 101, 0), (2, 102, 0), (3, 103, 0)], 101)
    ([101], [102, 103])
    >>> split_pair_slots([(1, 201, 271), (2, 202, 0), (3, 203, 0)], 202)
    ([201, 202], [203])
    """
    require(
        1 <= len(runs) <= 3 and [s for s, _, _ in runs] == list(range(1, len(runs) + 1)),
        "native task segment outside the three-slot sequence",
    )
    ids = [job for _, job, _ in runs]
    require(productive_job in ids, "scored receipt has no matching native task segment")
    stop = ids.index(productive_job)
    require(
        all(code != 0 for _, _, code in runs[:stop])
        and all(code == 0 for _, _, code in runs[stop:]),
        "expected prior failures, a productive success and only successful receipt checks",
    )
    return ids[: stop + 1], ids[stop + 1 :]


def rehearsal_jobs(score, native, launch, results=None):
    required = {}
    for i, row in enumerate(launch["workers"]):
        label, case = row["role"], row["dataset_id"]
        task = f"anchors-{case}-{label}" if label in PAIRS else f"{label}-{case}"
        required[task] = (i, row, case, label)
    case_ids = {row["dataset_id"] for row in launch["workers"]}
    require(
        score["all_required_evidence_complete"]
        and score["screen_with_completed_draw_level"]
        and score["packet_sha256"] == native["packet_sha256"] == launch["packet_sha256"]
        and score["harness_commit"] == launch["rehearsal_harness_commit"]
        and score["accepted_source"] == launch["accepted_numerical_commit"]
        and len(score["cases"]) == len(case_ids) == 9
        and {c["dataset_id"] for c in score["cases"] if c["complete"]} == case_ids
        and set(required) == set(score["jobs"]),
        "nine complete old-data verdicts and their 21 registered jobs are required",
    )
    prefix = "rehearsal-" + score["harness_commit"][:7]
    attempts = defaultdict(list)
    charged = {}
    for name, job in native["jobs"].items():
        identifier = int(job["job"])
        require(
            job["state"] == "F"
            and int(job["cores"]) == 1
            and int(job["run_count"]) == 1
            and identifier not in charged
            and job["status"] is not None
            and wall(job["walltime"]) > 0,
            f"missing unique terminal one-core PBS record: {name}",
        )
        charged[identifier] = wall(job["walltime"])
        match = re.fullmatch(rf"{prefix}-(\d+)-s(\d+)", name)
        if match:
            attempts[int(match[1])].append((int(match[2]), identifier, int(job["status"])))
        else:
            allowed = {
                f"{prefix}-score-s1": launch["completion_scorer"]["job"],
                f"rehearsal-bind-{score['harness_commit'][:7]}": launch["native_binder"]["job"],
            }
            require(
                allowed.get(name) == identifier and int(job["status"]) == 0,
                f"unrecognised or unsuccessful binder/scorer: {name}",
            )
    require(
        launch["native_binder"]["job"] in charged and launch["completion_scorer"]["job"] in charged,
        "terminal binder and successful final scorer required",
    )
    require(set(attempts) == set(range(len(required))), "native task positions differ from launch")
    measured, receipt_checks = [], {}
    for task, (position, row, case, label) in required.items():
        runs = sorted(attempts[position])
        final = score["jobs"][task]
        require(
            runs[0][1] == row["job"] and (label in PAIRS or len(runs) == 1),
            f"invalid slots for {task}",
        )
        productive = int(str(final["pbs_job"]).split(".")[0])
        priced, skipped = split_pair_slots(runs, productive)
        if skipped:
            attempt = final["attempt"]
            saved = Path(final["sidecar"]["path"])
            require(
                attempt in {f"attempt-{s:04d}" for s in range(1, len(priced) + 1)}
                and list(saved.parts[-4:]) == [task, attempt, "sidecar", "receipt.json"]
                and re.fullmatch("[0-9a-f]{64}", final["task_record_sha256"]),
                f"scorer did not retain the productive attempt and receipt: {task}",
            )
            if results is not None:
                directory = results / task
                require(
                    digest(directory / "_task.json")
                    == digest(directory / attempt / "_task.json")
                    == final["task_record_sha256"],
                    f"retained receipt differs after continuation: {task}",
                )
            receipt_checks.update({j: charged[j] for j in skipped})
        measured.append((case, label, final, sum(charged[j] for j in priced), charged[productive]))
    return measured, charged, receipt_checks


def pair_estimate(rows, grids, by_type=False):
    calls, seconds, overhead = Counter(), Counter(), defaultdict(list)
    for _, label, result, native_time, _ in rows:
        if label not in PAIRS:
            continue
        total = 0.0
        for view in VIEWS:
            timed = result["views"][view]["timing"]
            require(
                timed["left"]["calls"] == timed["right"]["calls"] > 0, "incomplete two-sided pair"
            )
            key = (label if by_type else "both", view)
            for side in ("left", "right"):
                value = timed[side]["seconds"]
                require(math.isfinite(value) and value > 0, "invalid pair timing")
                calls[key] += timed[side]["calls"]
                seconds[key] += value
                total += value
        require(total <= native_time + 2, "probe time exceeds its native allocations")
        overhead[label].append(max(0, native_time - total))
    costs = {}
    for label, target in PAIRS.items():
        old = grids[label]
        require(
            old["required_fresh_pairs"] == target
            and old["resolved_pairs"] == {"dense_lean": 168, "bank": 50}[label],
            "unexpected union census",
        )
        rates = {}
        view_costs = {}
        for view in VIEWS:
            key = (label if by_type else "both", view)
            rates[view] = seconds[key] / calls[key]
            view_costs[view] = (
                rates[view] * 2 * old["union_nodes_by_view"][view] * target / old["resolved_pairs"]
            )
        outside = mean(overhead[label]) * target
        costs[label] = {
            "seconds": sum(view_costs.values()) + outside,
            "projected_nonprobe_seconds": outside,
            "seconds_per_side_call": rates,
            "timed_side_calls": {v: calls[(label if by_type else "both", v)] for v in VIEWS},
            "projected_probe_seconds_by_view": view_costs,
        }
    return costs


def ledger_balance(ledger, charged, ceiling, projection, future_closeout):
    prior = list(ledger["jobs"].values())
    ids = {int(r["job"].split(".")[0]): r for r in prior if r.get("job")}
    require(
        len(prior) == len(ids) and set(charged) <= ids.keys(),
        "ledger differs from native rehearsal jobs",
    )
    require(
        {k for k, r in ids.items() if r["key"].startswith("aux:rehearsal-")} == set(charged),
        "rehearsal job missing from native census",
    )
    require(
        not ledger.get("accounting_fault") and not ledger["panel_freeze"],
        "expected pre-draw ledger without an accounting fault",
    )
    for job, native_seconds in charged.items():
        require(
            ids[job]["accounted_seconds"] >= native_seconds,
            f"rehearsal job not fully settled: {job}",
        )
    settled = sum(r["accounted_seconds"] for r in prior)
    external = ledger["earmarked_external_seconds"]
    room = ceiling - settled - external
    return {
        "prior_settled_ledger_seconds": settled,
        "of_which_rehearsal_native_seconds_before_ledger_rounding": sum(charged.values()),
        "prior_external_escrow_seconds": external,
        "future_closeout_envelope_seconds": future_closeout,
        "remaining_after_prior_charges_seconds": room,
        "remaining_excluding_closeout_seconds": room - future_closeout,
        "headroom_after_prior_charges_and_projected_fresh_work_seconds": room - projection,
        "remaining_covers_projected_fresh_work": room >= projection,
    }


def size(score, native, ledger, results=None):
    launch = read(HERE / "launch.json")
    rows, charged, receipt_checks = rehearsal_jobs(score, native, launch, results)
    fits = historical_fits()
    grids = read(EVIDENCE / "paper1-sprint2-fresh-qualification-2026-11-21/campaign-sizing.json")[
        "original_pairs"
    ]
    pairs = pair_estimate(rows, grids)
    gradients = [r for r in rows if r[1] == "gradient"]
    (screen,) = [r for r in rows if r[1] == "integration"]
    require(
        len(gradients) == 9 and screen[2]["draws_per_point_per_stream"],
        "incomplete gradient/screen timings",
    )
    components = input_costs()
    shell_seconds = mean(r[4] - r[2]["worker_wall_seconds"] for r in gradients)
    arm_counts = Counter(
        row["arm"]
        for row in read(EVIDENCE / "paper1-sprint1-2026-11-05/qualification-panel.json")["datasets"]
    )
    require(arm_counts == {"A": 72, "B": 72, "C": 63}, "old gradient target arm counts differ")
    gradient_arm_means = {
        arm: mean(r[3] for r in gradients if r[0].rsplit("-", 1)[1] == arm) for arm in arm_counts
    }
    future_closeout = ledger["closeout_seconds"] - sum(
        r["accounted_seconds"] for r in ledger["jobs"].values() if r["closeout"]
    )
    require(future_closeout > 0, "closeout envelope exhausted")
    # The old history array paid for seven starts on four slots each; fresh histories start singly.
    components["histories"] += (207 - 7 * 4) * max(0, shell_seconds)
    components.update(
        fits=sum(v["seconds"] for v in fits.values()),
        dense_lean_pairs=pairs["dense_lean"]["seconds"],
        bank_pairs=pairs["bank"]["seconds"],
        gradients=sum(arm_counts[arm] * seconds for arm, seconds in gradient_arm_means.items()),
        screens=9 * screen[3],
        freeze_and_five_phase_plans=6 * pilot_allocation("fit-plan-preparation-status.txt"),
        index_score_and_closeout=future_closeout,
    )
    projection = sum(components.values())
    requested = math.ceil(1.25 * projection)
    limit = min(requested, MAX_SECONDS)
    stratified = pair_estimate(rows, grids, by_type=True)
    leave_one_case_out = []
    for case in {r[0] for r in rows}:
        subset = pair_estimate([r for r in rows if r[0] != case], grids)
        leave_one_case_out.append(sum(v["seconds"] for v in subset.values()))
    return {
        "projected_fresh_core_seconds": projection,
        "projected_fresh_core_hours": projection / 3600,
        "requested_ceiling_core_seconds": requested,
        "requested_ceiling_core_hours": requested / 3600,
        "decision": "return_to_Barry" if requested > MAX_SECONDS else "within_authorised_maximum",
        "ledger_ceiling_core_seconds": None if requested > MAX_SECONDS else requested,
        "balance_at_authorised_maximum_if_exceeded_else_requested": ledger_balance(
            ledger, charged, limit, projection, future_closeout
        ),
        "rehearsal_only_receipt_checks_native_seconds_by_job": receipt_checks,
        "future_components_core_seconds": components,
        "fit_transfer_by_role": fits,
        "pair_transfer_by_role_and_view": pairs,
        "gradient_mean_native_seconds_by_arm": gradient_arm_means,
        "screen_levels_draws_per_point_per_stream": screen[2]["draws_per_point_per_stream"],
        "alternative_component_core_seconds": {
            "fits_if_all_unfinished_old_fits_ordinary": sum(
                v["if_missing_were_ordinary_seconds"] for v in fits.values()
            ),
            "pairs_with_role_specific_view_rates": sum(v["seconds"] for v in stratified.values()),
            "pairs_omitting_each_rehearsal_dataset_range": [
                min(leave_one_case_out),
                max(leave_one_case_out),
            ],
            "screens_if_each_uses_one_48_hour_segment": 9 * 48 * 3600,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("score", "native", "ledger"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument(
        "--results",
        type=Path,
        help="also match retained task and attempt receipt files after receipt-only continuations",
    )
    args = parser.parse_args()
    result = size(read(args.score), read(args.native), read(args.ledger), args.results)
    result["input_sha256"] = {k: digest(getattr(args, k)) for k in ("score", "native", "ledger")}
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
