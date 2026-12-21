# Engineering case study: verification before delivery

**Question.** Can an orchestration layer make the outcomes of a coding agent more observable and reliably gate delivery, rather than trusting the model's declaration that work is finished?

This is a personal AI-assisted engineering research project directed by Gillan Chalono. The original Runfusion infrastructure, Pi runtime and adapted components are credited in [PROVENANCE.md](../PROVENANCE.md). Claude Code and Codex contributed implementation and review. The case study describes the project's design and actual observed evidence, not a claim of novel model research.

## Design decisions

| Failure mode | Mechanism under study | Remaining risk |
|---|---|---|
| Agent declares completion with failing tests | Controller executes verification; bounded repair | Agent-authored tests can be incomplete |
| Existing behavior silently changes | Baseline/candidate differential and allowed changes | Oracle and input coverage can miss regressions |
| Reviewer repeats findings or conflicts with specification | Fresh review, criterion-linked evidence, bounded escalation and operator decision | Reviewer is not an independent human or a formal proof |
| Requests exceed context or cost expectations | Budget reservation/settlement, compaction, persisted run cursor | Estimated costs depend on pricing and reported usage; context parity remains a gate |
| Interrupted or unapproved job is delivered | Commit/approval fingerprint and explicit opt-in delivery | Host and credentials are trusted, not isolated |

## Walkthrough: real controller, scripted model

The offline fixture begins with a tiny Python calculator and asks for subtraction, tests and documentation. The scripted coder deliberately adds instead of subtracting. The controller observes failed verification, the coder repairs the operator, and the reviewer flags missing documentation. Following revision, the reviewer approves and a final verification runs. The controller pushes to a **disposable local Git remote** (not GitHub). The new evaluation driver clones the delivered branch separately and runs frozen arithmetic and documentation assertions not supplied to the coder or reviewer.

This exercises real role sessions, filesystem operations, test processes and Git delivery. It does not demonstrate that a live LLM can solve an unseen task. Reproduce with `node scripts/offline-eval.mjs --demo`. See [evaluation protocol](../benchmarks/README.md).

## What the failures taught us

- Historical pipeline approval was an imperfect proxy for correctness. In the parse benchmark, planner-defined permitted behavior missed changes beyond the upstream fix. That prompted explicit differential criteria and operator escalation.
- A standalone extraction made Pi dependency compatibility visible: related packages needed coordinated version pins. The final production dependency audit found no known advisories at inspection time, not a security guarantee.
- Regression validation matters more than curated demos: the candidate's broad local run at that commit had a compaction-event assertion failure, a differential acceptance failure and two browser socket failures in the sandbox. The browser E2E quarantine already existed in Fusion. Hosted CI passed 222/223 (see [run](https://github.com/gchalono/Artifex/actions/runs/50733573522)); the compaction assertion was its only failure. The fake model was configured with a 64k context despite the compaction threshold scenario reporting 120k prompt tokens and documenting a 128k context. Correcting that fixture to 128k changes overflow into the intended threshold trigger; the unmodified targeted test passes. The corrected candidate subsequently passed [223/223 in hosted CI](https://github.com/gchalono/Artifex/actions/runs/50735022896), excluding the inherited Chromium E2E quarantine. These are release gates, not success claims.

## Next experiment

Compare one coder with the complete orchestration layer on frozen tasks and independent acceptance checks. Measure false approvals and cost per externally accepted task, not just the number of successful pipelines. See the prospective [evaluation plan](../benchmarks/README.md). No live inference experiment was started for this release preparation.
