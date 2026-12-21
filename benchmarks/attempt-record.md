# Manifest and attempt record contract

The template is intentionally invalid until completed. Freeze one manifest object with an experiment ID, integer seed, positive repetitions, provider/model/reasoning policy, positive budget in USD and timeout seconds, SHA-256 hashes of environment/pricing/tool-policy artifacts, both agent commits and configuration hashes. Each task is an object with task_id, target_commit, brief_sha256 and verifier_sha256. IDs use letters, digits, dots, underscores and hyphens; hashes are lowercase hexadecimal. Git object IDs may be 40 or 64 characters. Manifest digest is SHA-256 of its Python JSON serialization with sorted keys, compact separators and default ASCII escaping. Pin Python 3.12 for scheduling and scoring.

Schedule outputs one slot per task/repetition/configuration. The executor must preserve its order and record one JSON object per line for every slot, including unstarted slots. Required fields:

| Field | Meaning |
|---|---|
| manifest_sha256, attempt_id | Exact schedule identifiers |
| status | completed, failed, blocked, timed_out, budget_exhausted, infra_error, not_started |
| external_grade | pass, fail, not_run, error |
| approved | Boolean controller decision, or null when unavailable |
| estimated_cost_usd | Nonnegative number or null when unavailable |
| elapsed_seconds | Nonnegative number or null |
| model_calls | Nonnegative integer or null |
| failure_class | Nonempty string for started, non-completed status |
| candidate_commit | Required for graded or approved candidates; Git commit ID |
| grade_evidence_sha256 | Required for pass/fail grade; hash of independent grader evidence |

Not-started slots must have null approval, cost, time and calls, no candidate, and grade not_run. Use null for unknown; zero is a measured value. Preserve additional raw evidence (provider usage, tool calls, wall time, logs, actual configuration, attempts to verify) separately or as extra record fields. The CSV template is a convenience for manual review only; the scorer takes JSONL, not CSV.

Output includes arm-level and task-level counts, planned/attempted rates, unknown-grade sensitivity, approval errors, cost totals and paired task differences. It rejects mismatched manifests, missing/duplicate/unexpected slots and malformed required records. It does not authenticate evidence, execute the grade, enforce timing/caps or certify the benchmark. Never substitute synthetic unit-test data for live observations.
