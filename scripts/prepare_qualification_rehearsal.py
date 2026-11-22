"""Bind the nine development cases in 3634 to old native fits, then score their sidecars."""

from __future__ import annotations

import argparse
import hashlib
import json
import runpy
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "docs/evidence/paper1-sprint2-rehearsal-2026-11-22/registration.md"
REGISTER_SHA = "2e0ae27f2d4d7d575d9f1edafc56d7309498edc0cb9ddbc4dc35258267d72533"
ACCEPTED = "432bb6e56e672f9e57f2f7bc369546023b07662e"
ORIGINAL = "99af5206b6a4e53f5b8e9d71cbf348f95e9ae574"
SUMMARY_SHA = "bb195b4e6d29705168db904c503ff88741f1f7606f09e312856f893ee5ba71d5"
SIF_SHA = "e71239ad4246ba7a1037d3dd3bc3d29667b7c3081992d95ab33d5d979e3f12ce"
GROUPS = {
    "pairs": "sprint2-common-anchors-v1",
    "gradients": "sprint2-free-gradient-v1",
    "screen": "sprint2-integration-screen-v1",
}
Json = dict[str, Any]


def read(path: Path) -> Json:
    return json.loads(path.read_text())


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def reference(path: Path, expected: str) -> Json:
    if digest(path) != expected:
        raise ValueError(f"rehearsal evidence digest differs: {path}")
    return {"path": str(path.resolve()), "sha256": expected}


def write(path: Path, value: Any) -> None:
    with path.open("x") as handle:
        json.dump(value, handle, sort_keys=True, indent=2, allow_nan=False)
        handle.write("\n")


def selected_cases(rows: list[Json], summary: Json) -> list[Json]:
    from prepare_sprint2_campaign import fit_id, fit_roles

    fits = {r["original_task_id"]: r for r in summary["fit_replays"]}
    if summary["source_commit"] != ACCEPTED or len(fits) != 51:
        raise ValueError("expected the 51-role accepted development replay")
    selected = [
        row
        for row in rows
        if all(
            fits.get(fit_id(row, role), {}).get("execution_status") == "resolved"
            for role in fit_roles(row)
        )
    ]
    if (
        len(selected),
        sum(r["independent_bank"] for r in selected),
        sum(r["exhaustive_audit"] for r in selected),
        sum(r["integration_screen"] for r in selected),
    ) != (9, 2, 1, 1):
        raise ValueError("selected roles differ from the nine registered rehearsal cases")
    return selected


def original_output(results: Path, key: str, member: str) -> Json:
    from pbs import campaign

    directory = results / key
    r = read(directory / "_task.json")
    if (
        r["task_id"] != key
        or r["task"]["task_id"] != key
        or r["status"] != "completed"
        or r["exit_code"] != 0
        or r["task_sha256"] != campaign.task_digest(r["task"])
        or r["source"] != {"commit": ORIGINAL, "tracked_changes": []}
    ):
        raise ValueError(f"invalid old development input record: {key}")
    return reference(directory / r["attempt"] / member, r["output_sha256"][member])


def accepted_fit(work: Path, label: Json, observation: Json) -> tuple[Json, Json, Json]:
    from pbs import campaign

    key = "repair-" + label["original_task_id"]
    directory = work / "fit-results" / key
    old_task = reference(directory / "_task.json", label["task_record_sha256"])
    r = read(Path(old_task["path"]))
    task = r["task"]
    if (
        r["task_id"] != key
        or task["original_task_id"] != label["original_task_id"]
        or r["task_sha256"] != campaign.task_digest(task)
        or r["status"] != "resolved"
        or r["exit_code"] != 0
        or r["source"] != {"commit": ACCEPTED, "tracked_changes": []}
    ):
        raise ValueError(f"invalid accepted replay record: {key}")
    attempt = directory / r["attempt"]
    fit_path = attempt / "fit/receipt.json"
    fit_ref = reference(fit_path, label["receipt_sha256"])
    fit = read(fit_path)
    if (
        r["output_sha256"]["fit/receipt.json"] != fit_ref["sha256"]
        or fit["source"] != {"commit": ACCEPTED, "working_tree_changes": []}
        or fit["failure_class"] != "resolved"
        or fit["inputs"]["observations"] != observation["path"]
        or fit["input_sha256"][observation["path"]] != observation["sha256"]
    ):
        raise ValueError(f"fit is bound to different development inputs: {key}")
    files = dict(fit["input_sha256"])
    files[old_task["path"]] = old_task["sha256"]
    files[fit_ref["path"]] = fit_ref["sha256"]
    search = reference(
        attempt / "fit/search_receipt.json", r["output_sha256"]["fit/search_receipt.json"]
    )
    stream = reference(
        attempt / "fit/search/evaluations.jsonl", r["output_sha256"]["fit/search/evaluations.jsonl"]
    )
    expected = fit["search"]
    if (search["path"], search["sha256"]) != (expected["receipt"], expected["receipt_sha256"]):
        raise ValueError(f"nested search binding differs: {key}")
    expected_stream = read(Path(search["path"]))["evaluation_stream"]
    if any(stream[field] != expected_stream[field] for field in ("path", "sha256")):
        raise ValueError(f"event stream binding differs: {key}")
    files.update({search["path"]: search["sha256"], stream["path"]: stream["sha256"]})
    return fit_ref, files, task


def bind(args: argparse.Namespace) -> str:
    from pbs import campaign
    from prepare_sprint2_campaign import PANEL, PANEL_SHA256, fit_id, fit_roles

    campaign.verify_source({"source_commit": args.harness_commit})
    work = args.accepted_work.resolve()
    sources = [
        reference(REGISTER, REGISTER_SHA),
        reference(PANEL, PANEL_SHA256),
        reference(work / "replay-summary.json", SUMMARY_SHA),
    ]
    common = {ref["path"]: ref["sha256"] for ref in sources}
    summary = read(work / "replay-summary.json")
    rows = selected_cases(read(PANEL)["datasets"], summary)
    replay = {r["original_task_id"]: r for r in summary["fit_replays"]}
    tasks: dict[str, list[Json]] = {group: [] for group in GROUPS}
    index: Json = {}
    dest = args.packet.resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        stage = Path(temp) / "packet"
        stage.mkdir()
        for row in rows:
            case = row["dataset_id"]
            obs = original_output(
                args.original_results, "history-" + case, "history/observations.npz"
            )
            entry = index[case] = {"observation_sha256": obs["sha256"], "anchors": {}}
            bound: dict[str, Json] = {}
            fit_tasks = []
            for role in fit_roles(row):
                entry[role], bound[role], task = accepted_fit(work, replay[fit_id(row, role)], obs)
                fit_tasks.append(task)
            runtime = fit_tasks[0]["runtime"]
            candidate = fit_tasks[0]["candidate_import_root"]
            if runtime["sif_sha256"] != SIF_SHA or any(
                t["runtime"] != runtime or t["candidate_import_root"] != candidate
                for t in fit_tasks
            ):
                raise ValueError("paired fit runtime or source checkout differs")
            campaign.verify_runtime(fit_tasks[0])
            jobs = [
                ("pairs", "anchors-" + case + "-dense_lean", ("dense", "lean"), "dense_lean"),
                ("gradients", "gradient-" + case, ("dense", "lean"), "gradient"),
            ]
            if row["independent_bank"]:
                jobs.append(
                    ("pairs", "anchors-" + case + "-bank", ("lean", "independent_bank"), "bank")
                )
                a, b = [
                    original_output(
                        args.original_results, f"bank-{row['map']}-r{rep}", "bank/manifest.json"
                    )
                    for rep in (0, 1)
                ]
                file = stage / f"bank-identity-{case}.json"
                write(
                    file,
                    {
                        "schema": "sprint2-bank-identity-v1",
                        "primary_manifest": a,
                        "independent_manifest": b,
                        "primary_receipt_sha256": entry["lean"]["sha256"],
                        "independent_receipt_sha256": entry["independent_bank"]["sha256"],
                    },
                )
                entry["bank_identity"] = {"path": str(dest / file.name), "sha256": digest(file)}
            if row["integration_screen"]:
                jobs.append(("screen", "integration-" + case, ("lean",), "integration"))
            for group, key, roles, label in jobs:
                if group == "pairs":
                    kind = "dense_lean" if label == "dense_lean" else "independent_bank"
                    args_for_job = [
                        "anchors",
                        "--kind",
                        kind,
                        "--left-receipt",
                        entry[roles[0]]["path"],
                        "--right-receipt",
                        entry[roles[1]]["path"],
                        "--checkpoint-dir",
                        "{checkpoint_dir}",
                    ]
                elif group == "gradients":
                    args_for_job = [
                        "gradients",
                        "--dense-receipt",
                        entry["dense"]["path"],
                        "--lean-receipt",
                        entry["lean"]["path"],
                    ]
                else:
                    args_for_job = ["--receipt", entry["lean"]["path"], "--identity", case]
                files = {**common, runtime["sif"]: runtime["sif_sha256"]}
                for role in roles:
                    for path, sha in bound[role].items():
                        if files.setdefault(path, sha) != sha:
                            raise ValueError(f"the two roles disagree on input hash: {path}")
                code = "screen" if group == "screen" else "audit"
                task = {
                    "task_id": key,
                    "case": case,
                    "label": label,
                    "source_commit": args.harness_commit,
                    "runtime": runtime,
                    "input_sha256": files,
                    "result_path": "sidecar/receipt.json",
                    "result_schema": GROUPS[group],
                    "argv": [
                        runtime["python"],
                        str(Path(__file__).resolve()),
                        "run",
                        "--candidate",
                        candidate,
                        "--producer",
                        code,
                        "--",
                        *args_for_job,
                        "--output-dir",
                        "{attempt_dir}/sidecar",
                    ],
                }
                if group == "pairs":
                    task["max_segments"] = 3
                tasks[group].append(task)
        write(stage / "index.json", index)
        for name, entries in [
            ("tasks", [task for group in tasks.values() for task in group]),
            *((f"tasks-{group}", rows) for group, rows in tasks.items()),
        ]:
            path = stage / f"{name}.jsonl"
            path.write_text("".join(json.dumps(t, sort_keys=True) + "\n" for t in entries))
            campaign.load_tasks(path)
        packet = {
            "registration_sha256": REGISTER_SHA,
            "accepted_source": ACCEPTED,
            "harness_commit": args.harness_commit,
            "cases": [r["dataset_id"] for r in rows],
            "files": {p.name: digest(p) for p in sorted(stage.iterdir())},
        }
        write(stage / "packet.json", packet)
        checksum = digest(stage / "packet.json")
        if dest.exists():
            reference(dest / "packet.json", checksum)
            for name, sha in packet["files"].items():
                reference(dest / name, sha)
        else:
            stage.rename(dest)
    return checksum


def run(args: argparse.Namespace) -> None:
    from run_interrupted_twin import pinned_modules

    candidate = args.candidate.resolve()
    pinned_modules(candidate, ACCEPTED)
    if not args.arguments or args.arguments[0] != "--":
        raise ValueError("expected frozen producer arguments after --")
    script = (
        candidate / "scripts/screen_sprint2_importance.py"
        if args.producer == "screen"
        else ROOT / "scripts/audit_sprint2_pair.py"
    )
    sys.argv = [str(script), *args.arguments[1:]]
    runpy.run_path(str(script), run_name="__main__")


def summarize_pair(receipt: Json) -> Json:
    views = {}
    for name, view in receipt.get("views", {}).items():
        counts: Counter[str] = Counter()
        if name in ("constant", "exposure"):
            for row in view["rows"]:
                for side in ("left", "right"):
                    for check in row.get(side, {}).get("membership_checks", []):
                        counts["checked"] += 1
                        counts["old_failed"] += not check["old_rule_passed"]
                        counts["new_failed"] += not check["passed"]
        views[name] = {"timing": view.get("timing"), "reduced_root_checks": dict(counts)}
    return views


def completed_job(results: Path, task: Json) -> tuple[Json, Json]:
    from pbs import campaign

    directory = results / task["task_id"]
    record = read(directory / "_task.json")
    campaign.verify_record(task, directory, record)
    if (
        record["task"] != task
        or record["task_id"] != task["task_id"]
        or record["status"] != "completed"
        or record["source"] != {"commit": task["source_commit"], "tracked_changes": []}
    ):
        raise ValueError(f"missing terminal native receipt: {task['task_id']}")
    path = directory / record["attempt"] / task["result_path"]
    ref = reference(path, record["output_sha256"][task["result_path"]])
    receipt = read(path)
    measurements = {
        "sidecar": ref,
        "task_record_sha256": digest(directory / "_task.json"),
        "pbs_job": record["pbs_job_id"],
        "attempt": record["attempt"],
        "worker_wall_seconds": record["wall_seconds"],
        "status": receipt["status"],
        "failures": receipt.get("failures", []),
        "errors": receipt.get("errors", []),
    }
    if task["label"] == "integration":
        if receipt["identity"] != task["case"]:
            raise ValueError("screen namespace differs from the registered dataset")
        measurements["reason"] = receipt.get("reason")
        measurements["draws_per_point_per_stream"] = [
            level["draws_per_point_per_stream"] for level in receipt["history"]
        ]
    else:
        producer = receipt["producer"]
        if (
            producer["source"] != {"commit": task["source_commit"], "working_tree_changes": []}
            or producer["numerical_source"] != {"commit": ACCEPTED, "working_tree_changes": []}
            or producer["sha256"] != digest(ROOT / "scripts/audit_sprint2_pair.py")
        ):
            raise ValueError("paired-audit harness or numerical source differs")
        if task["label"] == "gradient":
            measurements["raw_stencils"] = receipt.get("checks", [])
        else:
            views = summarize_pair(receipt)
            measurements["views"] = views
            prior_status = receipt["status"]
            if prior_status == "available" and any(
                view["reduced_root_checks"].get("old_failed", 0) for view in views.values()
            ):
                prior_status = "scientific_failure"
            measurements["old_root_rule_probe_status"] = prior_status
    return ref, measurements


def score(args: argparse.Namespace) -> Json:
    from pbs import campaign
    from prepare_sprint2_campaign import PANEL, PANEL_SHA256
    from summarise_sprint2_qualification import Evidence, assess_case

    dest = args.packet.resolve()
    reference(dest / "packet.json", args.packet_sha256)
    packet = read(dest / "packet.json")
    if packet["registration_sha256"] != REGISTER_SHA or packet["accepted_source"] != ACCEPTED:
        raise ValueError("unexpected rehearsal registration or accepted source")
    campaign.verify_source({"source_commit": packet["harness_commit"]})
    for name, sha in packet["files"].items():
        reference(dest / name, sha)
    reference(PANEL, PANEL_SHA256)
    index = read(dest / "index.json")
    evidence = Evidence(dest)
    jobs = {}
    for task in campaign.load_tasks(dest / "tasks.jsonl"):
        campaign.verify_runtime(task)
        try:
            ref, measurements = completed_job(args.results, task)
        except (FileNotFoundError, ValueError, KeyError, TypeError) as error:
            jobs[task["task_id"]] = {"status": "missing_or_invalid", "reason": str(error)}
            continue
        label = task["label"]
        case = index[task["case"]]
        if label in ("dense_lean", "bank"):
            case["anchors"][label] = ref
        else:
            case[label] = ref
        jobs[task["task_id"]] = measurements
    rows = {r["dataset_id"]: r for r in read(PANEL)["datasets"]}
    assessed = [assess_case(rows[c], index[c], evidence, ACCEPTED) for c in packet["cases"]]
    all_jobs_present = all(job["status"] != "missing_or_invalid" for job in jobs.values())
    screen_case = next(c for c in packet["cases"] if rows[c]["integration_screen"])
    screen_attempted = bool(jobs["integration-" + screen_case].get("draws_per_point_per_stream"))
    complete = (
        all_jobs_present
        and screen_attempted
        and all(
            c["complete"]
            and c["integration"]["complete"]
            and (
                not rows[c["dataset_id"]]["integration_screen"]
                or c["integration"]["status"] != "not_selected"
            )
            and all(g["status"] == "available" for g in c["anchor_guard_evidence"].values())
            for c in assessed
        )
    )
    report = {
        "scope": "nine old development datasets",
        "harness_commit": packet["harness_commit"],
        "accepted_source": ACCEPTED,
        "packet_sha256": args.packet_sha256,
        "screen_with_completed_draw_level": screen_attempted,
        "all_required_evidence_complete": complete,
        "jobs": jobs,
        "cases": assessed,
    }
    write(args.output, report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="command", required=True)
    prepare = modes.add_parser("bind")
    for arg in ("accepted-work", "original-results", "packet"):
        prepare.add_argument("--" + arg, type=Path, required=True)
    prepare.add_argument("--harness-commit", required=True)
    launch = modes.add_parser("run")
    launch.add_argument("--candidate", type=Path, required=True)
    launch.add_argument("--producer", choices=("audit", "screen"), required=True)
    launch.add_argument("arguments", nargs=argparse.REMAINDER)
    reduce = modes.add_parser("score")
    for arg in ("packet", "results", "output"):
        reduce.add_argument("--" + arg, type=Path, required=True)
    reduce.add_argument("--packet-sha256", required=True)
    args = parser.parse_args()
    if args.command == "bind":
        print(bind(args))
    elif args.command == "run":
        run(args)
    else:
        print(
            json.dumps(
                {"all_required_evidence_complete": score(args)["all_required_evidence_complete"]}
            )
        )


if __name__ == "__main__":
    main()
