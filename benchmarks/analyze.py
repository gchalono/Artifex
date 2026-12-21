#!/usr/bin/env python3
"""Schedule and score a preregistered paired experiment. No execution/network/model code."""
import argparse
import hashlib
import json
import math
import random
import statistics
import re
from pathlib import Path

CONFIGS = ("single_coder", "artifex")
STATUSES = {"completed", "failed", "blocked", "timed_out", "budget_exhausted", "infra_error", "not_started"}
GRADES = {"pass", "fail", "not_run", "error"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def is_hex(value, lengths):
    return isinstance(value, str) and len(value) in lengths and re.fullmatch("[a-f0-9]+", value) is not None


def nonnegative(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def token(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", value) is not None


def manifest_check(m):
    require(type(m.get("schema_version")) is int and m["schema_version"] == 1, "unsupported manifest version")
    require(token(m.get("experiment_id")), "experiment_id required")
    require(type(m.get("seed")) is int, "integer seed required")
    require(type(m.get("repetitions")) is int and m["repetitions"] >= 1, "positive repetitions required")
    require(nonnegative(m.get("budget_usd")) and m["budget_usd"] > 0, "positive budget required")
    require(type(m.get("timeout_seconds")) is int and m["timeout_seconds"] > 0, "positive timeout required")
    for field in ("provider", "model_version", "reasoning_policy"):
        require(isinstance(m.get(field), str) and bool(m[field].strip()), f"{field} required")
    for field in ("environment_sha256", "pricing_sha256", "tool_policy_sha256"):
        require(is_hex(m.get(field), (64,)), f"{field} required")
    require(isinstance(m.get("configurations"), dict) and set(m["configurations"]) == set(CONFIGS), "two named configurations required")
    for name, c in m["configurations"].items():
        require(isinstance(c, dict) and is_hex(c.get("agent_commit"), (40, 64)), f"{name} agent_commit required")
        require(is_hex(c.get("config_sha256"), (64,)), f"{name} config_sha256 required")
    tasks = m.get("tasks")
    require(isinstance(tasks, list) and len(tasks) > 0, "at least one frozen task required")
    seen = set()
    for task in tasks:
        require(isinstance(task, dict) and token(task.get("task_id")), "task_id required")
        require(task["task_id"] not in seen, "duplicate task id")
        seen.add(task["task_id"])
        require(is_hex(task.get("target_commit"), (40, 64)), "target_commit required")
        for field in ("brief_sha256", "verifier_sha256"):
            require(is_hex(task.get(field), (64,)), f"{field} required")
    return m


def schedule(m):
    manifest_check(m)
    rng = random.Random(m["seed"])
    pairs = [(t["task_id"], r) for t in sorted(m["tasks"], key=lambda x: x["task_id"]) for r in range(1, m["repetitions"] + 1)]
    rng.shuffle(pairs)
    slots = []
    for task_id, repetition in pairs:
        order = list(CONFIGS)
        rng.shuffle(order)
        for arm in order:
            slots.append({"attempt_id": f"{task_id}:{repetition}:{arm}", "task_id": task_id,
                          "repetition": repetition, "configuration": arm, "order": len(slots) + 1})
    return {"manifest_sha256": digest(m), "slots": slots}


def validate_rows(plan, rows):
    expected = {s["attempt_id"]: s for s in plan["slots"]}
    by_id = {}
    for r in rows:
        require(isinstance(r, dict), "attempt must be an object")
        key = r.get("attempt_id")
        require(isinstance(key, str) and key in expected, f"unexpected attempt: {key}")
        require(key not in by_id, f"duplicate attempt: {key}")
        require(r.get("manifest_sha256") == plan["manifest_sha256"], f"{key}: manifest hash mismatch")
        require(r.get("status") in STATUSES, f"{key}: invalid status")
        require(r.get("external_grade") in GRADES, f"{key}: invalid grade")
        require("approved" in r and (r["approved"] is None or type(r["approved"]) is bool), f"{key}: approval required (boolean or null)")
        for field in ("estimated_cost_usd", "elapsed_seconds", "model_calls"):
            require(field in r and (r[field] is None or nonnegative(r[field])), f"{key}: bad/missing {field}")
        require(r["model_calls"] is None or type(r["model_calls"]) is int, f"{key}: integer calls required")
        if r["status"] == "not_started":
            require(r["external_grade"] == "not_run" and r["approved"] is None and r.get("candidate_commit") is None,
                    f"{key}: not_started must have no outcome")
            require(all(r[f] is None for f in ("estimated_cost_usd", "elapsed_seconds", "model_calls")), f"{key}: not_started usage must be null")
        elif r["status"] not in {"completed"}:
            require(isinstance(r.get("failure_class"), str) and r["failure_class"].strip(), f"{key}: failure class required")
        if r["external_grade"] in {"pass", "fail"}:
            require(is_hex(r.get("candidate_commit"), (40, 64)), f"{key}: graded candidate needs commit")
            require(is_hex(r.get("grade_evidence_sha256"), (64,)), f"{key}: grade evidence hash required")
        if r["approved"] is True:
            require(is_hex(r.get("candidate_commit"), (40, 64)), f"{key}: approved candidate needs commit")
        by_id[key] = r
    missing = set(expected) - set(by_id)
    require(not missing, f"missing {len(missing)} planned attempts; record not_started instead of deleting slots")
    return [{**by_id[s["attempt_id"]], **s} for s in plan["slots"]]


def ratio(n, d):
    return n / d if d else None


def aggregate(rows):
    n = len(rows)
    attempted = [r for r in rows if r["status"] != "not_started"]
    passed = sum(r["external_grade"] == "pass" for r in rows)
    ready = [r for r in rows if r["approved"] is True]
    ready_pass = sum(r["external_grade"] == "pass" for r in ready)
    false_approval = sum(r["external_grade"] == "fail" for r in ready)
    unknown_approved = len(ready) - ready_pass - false_approval
    grade_unknown = sum(r["external_grade"] in {"not_run", "error"} for r in rows)
    known_cost = sum(r["estimated_cost_usd"] for r in attempted if r["estimated_cost_usd"] is not None)
    missing_cost = sum(r["estimated_cost_usd"] is None for r in attempted)
    times = [r["elapsed_seconds"] for r in attempted if r["elapsed_seconds"] is not None]
    known_time = sum(times)
    missing_time = len(attempted) - len(times)
    calls = [r["model_calls"] for r in attempted if r["model_calls"] is not None]
    return {"planned": n, "attempted": len(attempted), "not_started": n - len(attempted),
            "externally_passing": passed, "external_pass_rate_all_planned": ratio(passed, n),
            "external_pass_rate_attempted": ratio(passed, len(attempted)),
            "grade_unknown": grade_unknown, "external_pass_rate_upper_if_unknown_pass": ratio(passed + grade_unknown, n),
            "approved": len(ready), "approved_and_passing": ready_pass,
            "approved_and_passing_rate_all_planned": ratio(ready_pass, n),
            "false_approvals": false_approval, "approved_grade_unknown": unknown_approved,
            "false_approval_rate_among_graded_approvals": ratio(false_approval, len(ready) - unknown_approved),
            "false_approval_rate_all_planned": ratio(false_approval, n),
            "externally_passing_not_approved": sum(r["external_grade"] == "pass" and r["approved"] is not True for r in rows),
            "known_estimated_cost_usd": known_cost, "attempted_cost_missing": missing_cost,
            "total_estimated_cost_usd": None if missing_cost else known_cost,
            "cost_per_externally_passing_usd": None if missing_cost else ratio(known_cost, passed),
            "attempted_time_missing": missing_time,
            "total_elapsed_seconds": None if missing_time else known_time,
            "elapsed_seconds_median_measured": statistics.median(times) if times else None,
            "elapsed_seconds_max_measured": max(times) if times else None,
            "attempted_model_calls_missing": len(attempted) - len(calls),
            "total_model_calls": sum(calls) if len(calls) == len(attempted) else None,
            "status_counts": {s: sum(r["status"] == s for r in rows) for s in sorted(STATUSES)},
            "external_grade_counts": {g: sum(r["external_grade"] == g for r in rows) for g in sorted(GRADES)}}


def analyze(m, rows):
    plan = schedule(m)
    rows = validate_rows(plan, rows)
    arms = {a: aggregate([r for r in rows if r["configuration"] == a]) for a in CONFIGS}
    task_ids = sorted({r["task_id"] for r in rows})
    per_task = {t: {a: aggregate([r for r in rows if r["task_id"] == t and r["configuration"] == a]) for a in CONFIGS} for t in task_ids}
    deltas = [per_task[t]["artifex"]["external_pass_rate_all_planned"] -
              per_task[t]["single_coder"]["external_pass_rate_all_planned"] for t in task_ids]
    rng = random.Random(m["seed"])
    ci = None
    if len(deltas) >= 2:
        sampled = sorted(sum(rng.choices(deltas, k=len(deltas))) / len(deltas) for _ in range(5000))
        ci = [sampled[124], sampled[4874]]
    return {"schema_version": 1, "experiment_id": m["experiment_id"], "manifest_sha256": plan["manifest_sha256"],
            "attempts_complete": all(r["status"] != "not_started" for r in rows),
            "arms": arms, "per_task": per_task,
            "paired_task_mean_pass_rate_difference_artifex_minus_single": sum(deltas) / len(deltas),
            "exploratory_task_cluster_bootstrap_95pct": ci, "bootstrap_resamples": 5000 if ci else 0,
            "warning": "Exploratory paired estimate; unknown grades count as non-success, not proved incorrect. No generalization beyond frozen tasks."}


def read_json(path):
    return json.loads(Path(path).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("schedule")
    p.add_argument("manifest")
    p = sub.add_parser("score")
    p.add_argument("manifest")
    p.add_argument("attempts")
    args = parser.parse_args()
    try:
        m = read_json(args.manifest)
        result = schedule(m) if args.command == "schedule" else analyze(m, [json.loads(line) for line in Path(args.attempts).read_text().splitlines() if line.strip()])
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
