from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import prepare_qualification_rehearsal as rehearsal
import prepare_sprint2_campaign as panel
from pbs import campaign


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))
    return {"path": str(path), "sha256": rehearsal.digest(path)}


@pytest.fixture
def old_inputs(tmp_path, monkeypatch):
    work = tmp_path / "accepted"
    original = tmp_path / "original"
    image = save(tmp_path / "runtime.sif", "image")
    runtime = {
        "context": "apptainer",
        "python": sys.executable,
        "sif": image["path"],
        "sif_sha256": image["sha256"],
    }
    monkeypatch.setattr(rehearsal, "SIF_SHA", image["sha256"])
    monkeypatch.setenv("LL_EXECUTION_CONTEXT", "apptainer")
    monkeypatch.setenv("LL_RUNTIME_SIF_SHA256", image["sha256"])
    monkeypatch.setattr(campaign, "verify_source", lambda task: None)
    rows, replays = [], []

    def original_member(key, path):
        directory = original / key
        member = save(directory / "attempt-0001" / path, key)
        task = {"task_id": key}
        save(
            directory / "_task.json",
            {
                "task_id": key,
                "task": task,
                "status": "completed",
                "exit_code": 0,
                "task_sha256": campaign.task_digest(task),
                "attempt": "attempt-0001",
                "source": {"commit": rehearsal.ORIGINAL, "tracked_changes": []},
                "output_sha256": {path: member["sha256"]},
            },
        )
        return member

    for rep in (0, 1):
        original_member(f"bank-demo-r{rep}", "bank/manifest.json")
    for i in range(10):
        case = f"case-{i}"
        row = {
            "dataset_id": case,
            "map": "demo",
            "archetype": "barrier",
            "arm": "A",
            "stratum": "base",
            "independent_bank": i in (0, 1, 9),
            "exhaustive_audit": i == 0,
            "integration_screen": i == 0,
        }
        rows.append(row)
        obs = original_member("history-" + case, "history/observations.npz")
        for role in panel.fit_roles(row):
            if i == 9 and role == "independent_bank":
                continue
            original_id = panel.fit_id(row, role)
            key = "repair-" + original_id
            directory = work / "fit-results" / key
            attempt = directory / "attempt-0001"
            events = save(attempt / "fit/search/evaluations.jsonl", {"kind": "fit"})
            search = save(attempt / "fit/search_receipt.json", {"evaluation_stream": events})
            fit = save(
                attempt / "fit/receipt.json",
                {
                    "source": {"commit": rehearsal.ACCEPTED, "working_tree_changes": []},
                    "failure_class": "resolved",
                    "inputs": {"observations": obs["path"]},
                    "input_sha256": {obs["path"]: obs["sha256"]},
                    "search": {"receipt": search["path"], "receipt_sha256": search["sha256"]},
                },
            )
            task = {
                "task_id": key,
                "original_task_id": original_id,
                "runtime": runtime,
                "candidate_import_root": str(work / "repo"),
            }
            ref = save(
                directory / "_task.json",
                {
                    "task_id": key,
                    "task": task,
                    "status": "resolved",
                    "task_sha256": campaign.task_digest(task),
                    "exit_code": 0,
                    "attempt": attempt.name,
                    "source": {"commit": rehearsal.ACCEPTED, "tracked_changes": []},
                    "output_sha256": {
                        str(Path(item["path"]).relative_to(attempt)): item["sha256"]
                        for item in (fit, search, events)
                    },
                },
            )
            replays.append(
                {
                    "original_task_id": original_id,
                    "execution_status": "resolved",
                    "task_record_sha256": ref["sha256"],
                    "receipt_sha256": fit["sha256"],
                }
            )
    while len(replays) < 51:
        replays.append(
            {"original_task_id": f"missing-{len(replays)}", "execution_status": "missing"}
        )
    manifest = save(tmp_path / "panel.json", {"datasets": rows})
    monkeypatch.setattr(panel, "PANEL", Path(manifest["path"]))
    monkeypatch.setattr(panel, "PANEL_SHA256", manifest["sha256"])
    summary = save(
        work / "replay-summary.json", {"source_commit": rehearsal.ACCEPTED, "fit_replays": replays}
    )
    monkeypatch.setattr(rehearsal, "SUMMARY_SHA", summary["sha256"])
    return SimpleNamespace(
        accepted_work=work,
        original_results=original,
        packet=tmp_path / "packet",
        harness_commit="a" * 40,
    )


def test_native_bind_selects_complete_old_cases_and_binds_the_screen(old_inputs):
    args = old_inputs
    sha = rehearsal.bind(args)
    packet = rehearsal.read(args.packet / "packet.json")
    assert packet["accepted_source"] == rehearsal.ACCEPTED
    assert packet["cases"] == [f"case-{i}" for i in range(9)]
    assert sha == rehearsal.bind(args)
    groups = {k: campaign.load_tasks(args.packet / f"tasks-{k}.jsonl") for k in rehearsal.GROUPS}
    assert {k: len(v) for k, v in groups.items()} == {"pairs": 11, "gradients": 9, "screen": 1}
    assert all("{checkpoint_dir}" in t["argv"] and t["max_segments"] == 3 for t in groups["pairs"])
    screen = groups["screen"][0]
    assert screen["argv"][screen["argv"].index("--identity") + 1] == "case-0"
    assert screen["source_commit"] == args.harness_commit
    for task in campaign.load_tasks(args.packet / "tasks.jsonl"):
        campaign.verify_inputs(task)
    index = rehearsal.read(args.packet / "index.json")
    bank = rehearsal.read(Path(index["case-0"]["bank_identity"]["path"]))
    assert bank["independent_receipt_sha256"] == index["case-0"]["independent_bank"]["sha256"]
    (args.packet / "tasks.jsonl").write_text("[]")
    with pytest.raises(ValueError, match="digest differs"):
        rehearsal.bind(args)


def test_missing_jobs_leave_explicit_incomplete_report(old_inputs, tmp_path):
    sha = rehearsal.bind(old_inputs)
    report = rehearsal.score(
        SimpleNamespace(
            packet=old_inputs.packet,
            packet_sha256=sha,
            results=tmp_path / "empty-results",
            output=tmp_path / "score.json",
        )
    )
    assert (
        not report["all_required_evidence_complete"]
        and not report["screen_with_completed_draw_level"]
    )
    assert len(report["cases"]) == 9 and len(report["jobs"]) == 21
    assert all(v["status"] == "missing_or_invalid" for v in report["jobs"].values())


def test_completed_job_checks_numerical_source_even_with_valid_file_hash(old_inputs, tmp_path):
    rehearsal.bind(old_inputs)
    task = campaign.load_tasks(old_inputs.packet / "tasks-gradients.jsonl")[0]
    results = tmp_path / "result"
    directory = results / task["task_id"]
    output = directory / "attempt-0001" / task["result_path"]
    side = {
        "schema": task["result_schema"],
        "status": "available",
        "producer": {
            "sha256": rehearsal.digest(rehearsal.ROOT / "scripts/audit_sprint2_pair.py"),
            "source": {"commit": task["source_commit"], "working_tree_changes": []},
            "numerical_source": {"commit": rehearsal.ORIGINAL, "working_tree_changes": []},
        },
    }
    ref = save(output, side)
    record = {
        "task": task,
        "task_sha256": campaign.task_digest(task),
        "task_id": task["task_id"],
        "source": {"commit": task["source_commit"], "tracked_changes": []},
        "status": "completed",
        "failure_class": None,
        "exit_code": 0,
        "attempt": "attempt-0001",
        "pbs_job_id": "fixture",
        "wall_seconds": 2.0,
        "output_sha256": {task["result_path"]: ref["sha256"]},
    }
    save(directory / "_task.json", record)
    with pytest.raises(ValueError, match="numerical source differs"):
        rehearsal.completed_job(results, task)
