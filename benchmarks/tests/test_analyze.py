"""Synthetic scoring unit tests only; these are not live performance data."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze import analyze, schedule  # noqa: E402

H = "a" * 64
C = "b" * 40


def manifest():
    return {"schema_version": 1, "experiment_id": "synthetic-unit-test", "seed": 22,
            "repetitions": 2, "budget_usd": 1.0, "timeout_seconds": 30, "provider": "fake",
            "model_version": "fake", "reasoning_policy": "fixed",
            "environment_sha256": H, "pricing_sha256": H, "tool_policy_sha256": H,
            "configurations": {a: {"agent_commit": C, "config_sha256": H} for a in ("single_coder", "artifex")},
            "tasks": [{"task_id": t, "target_commit": C, "brief_sha256": H, "verifier_sha256": H} for t in ("t1", "t2")]}


def rows(m):
    plan = schedule(m)
    out = []
    for s in plan["slots"]:
        passed = s["configuration"] == "artifex"
        out.append({"attempt_id": s["attempt_id"], "manifest_sha256": plan["manifest_sha256"],
                    "status": "completed", "external_grade": "pass" if passed else "fail", "approved": True,
                    "estimated_cost_usd": 0.2, "elapsed_seconds": 2, "model_calls": 1,
                    "candidate_commit": C, "grade_evidence_sha256": H})
    return out


class ScoreTests(unittest.TestCase):
    def test_schedule_is_complete_paired_repeatable(self):
        m = manifest()
        p = schedule(m)
        self.assertEqual(p, schedule(m))
        self.assertEqual(len(p["slots"]), 8)
        for i in range(0, 8, 2):
            x, y = p["slots"][i:i+2]
            self.assertEqual((x["task_id"], x["repetition"]), (y["task_id"], y["repetition"]))
            self.assertNotEqual(x["configuration"], y["configuration"])

    def test_paired_delta_and_false_approval(self):
        m = manifest()
        report = analyze(m, rows(m))
        self.assertEqual(report["arms"]["artifex"]["external_pass_rate_all_planned"], 1.0)
        self.assertEqual(report["arms"]["single_coder"]["false_approval_rate_among_graded_approvals"], 1.0)
        self.assertEqual(report["paired_task_mean_pass_rate_difference_artifex_minus_single"], 1.0)
        self.assertEqual(report["exploratory_task_cluster_bootstrap_95pct"], [1.0, 1.0])
        self.assertIsNone(report["arms"]["single_coder"]["cost_per_externally_passing_usd"])

    def test_missing_and_duplicate_attempt_rejected(self):
        m = manifest()
        rs = rows(m)
        with self.assertRaisesRegex(ValueError, "missing"):
            analyze(m, rs[:-1])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            analyze(m, rs + [rs[0]])

    def test_unknown_grades_and_costs_not_silent_success(self):
        m = manifest()
        rs = rows(m)
        r = next(r for r in rs if r["attempt_id"].endswith(":artifex"))
        r.update(external_grade="error", estimated_cost_usd=None)
        out = analyze(m, rs)["arms"]["artifex"]
        self.assertEqual(out["external_pass_rate_all_planned"], 0.75)
        self.assertEqual(out["approved_grade_unknown"], 1)
        self.assertIsNone(out["total_estimated_cost_usd"])
        self.assertEqual(out["external_pass_rate_upper_if_unknown_pass"], 1.0)

    def test_not_started_kept_in_denominator(self):
        m = manifest()
        rs = rows(m)
        r = next(r for r in rs if r["attempt_id"].endswith(":artifex"))
        r.update(status="not_started", external_grade="not_run", approved=None, candidate_commit=None,
                 estimated_cost_usd=None, elapsed_seconds=None, model_calls=None, grade_evidence_sha256=None)
        report = analyze(m, rs)
        self.assertFalse(report["attempts_complete"])
        self.assertEqual(report["arms"]["artifex"]["external_pass_rate_all_planned"], 0.75)
        self.assertEqual(report["arms"]["artifex"]["external_pass_rate_attempted"], 1.0)

    def test_manifest_mismatch_and_unverifiable_grade_rejected(self):
        m = manifest()
        rs = rows(m)
        rs[0]["manifest_sha256"] = H
        with self.assertRaisesRegex(ValueError, "manifest hash"):
            analyze(m, rs)
        rs = rows(m)
        rs[0]["grade_evidence_sha256"] = None
        with self.assertRaisesRegex(ValueError, "grade evidence"):
            analyze(m, rs)

    def test_false_approval_distinct_from_unknown_and_false_reject(self):
        m = manifest()
        rs = rows(m)
        a = [r for r in rs if r["attempt_id"].endswith(":artifex")]
        a[0].update(approved=False)
        a[1].update(external_grade="fail")
        a[2].update(external_grade="not_run")
        score = analyze(m, rs)["arms"]["artifex"]
        self.assertEqual(score["externally_passing_not_approved"], 1)
        self.assertEqual(score["false_approvals"], 1)
        self.assertEqual(score["approved_grade_unknown"], 1)
        self.assertEqual(score["false_approval_rate_among_graded_approvals"], 0.5)

    def test_invalid_numeric_rejected(self):
        m = manifest()
        rs = rows(m)
        rs[0]["estimated_cost_usd"] = float("inf")
        with self.assertRaisesRegex(ValueError, "estimated_cost"):
            analyze(m, rs)


if __name__ == "__main__":
    unittest.main()
