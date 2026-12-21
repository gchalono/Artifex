# Evaluation and benchmarks

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/evaluation-dark.svg">
  <img alt="Four evidence categories: offline regression tests, scripted controller replay, historical Fusion runs, and a protocol-only controlled comparison." src="assets/diagrams/evaluation-light.svg" width="100%">
</picture>

Historical results below come from pinned Fusion development reports and pull requests; they have not been independently rerun for Artifex. Separate standalone controller evidence is available below.

## Historical live cases

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/historical-dark.svg">
  <img alt="Fourteen historical live attempts across six tasks, with seven pipeline approvals shown per task." src="assets/diagrams/historical-light.svg" width="100%">
</picture>

| Task | Attempts | Pipeline outcome | Successful run duration | Estimated cost of successful run |
| --- | ---: | --- | ---: | ---: |
| Greenfield expense tracker CLI | 2 | 1 approved | 44.1 s | $0.0045 |
| Brownfield expense tracker extension | 5 | 3 approved | 133 s (final attempt) | $0.0188 |
| SQLite web application | 1 | 1 approved | 170 s | $0.0255 |
| humanize upstream bug | 1 | 1 approved to local fork | 66 s | $0.0106 |
| parse backtracking bug: original attempts | 3 | 0 approved | — | — |
| parse PR1: planner vs operator specification | 2 | 1 approved, 1 failed | — | — |

Seven of these 14 runs were pipeline successes, not seven independently verified correct solutions. They used different orchestrator revisions. In particular, the brownfield review initially missed behavior, the web app had UX limitations, and the planner-spec parse run approved despite 259 observed differences vs original (upstream had 21 on 3,600 inputs). A later PR3 parse sample is excluded from this denominator; it reported three differences beyond upstream and no escalation. No claim of superiority over commercial systems.

Historical costs describe those particular runs and rate assumptions, not current provider bills or promised prices. Failed attempts also consume time and cost.

## Offline regression tests

[PR8](https://github.com/gchalono/Fusion/pull/8) reports 211/211 autonomous-run tests and passing static checks. Scripted-model E2E verifies orchestration plumbing, not model intelligence. One browser-E2E scenario is quarantined. No CI check runs were recorded on the snapshot tip during the release-planning audit; this is not an independently certified result.

## Context ranking proxy

[PR5](https://github.com/gchalono/Fusion/pull/5) reports a retrospective 61-task offline repository-map experiment. Median first gold-file rank: alphabetical overview 103, faithful Aider port 10, adapted ranking 7. The adapted ranking had 8/61 first-place and 18/61 top-three hits, with ~1,002 median extra prompt tokens. Raw experiment scripts were not committed at the snapshot; task completion was not measured. This is not a full-product comparison with Aider.

## Scripted controller replay and standalone evidence

At candidate commit `fc99009721f1d4f94d7e55b017d5a65acc063f75`, the broad local suite reported 219 passed / 4 failed, excluding the inherited browser E2E quarantine. Hosted CI on that commit passed [222/223](https://github.com/gchalono/Artifex/actions/runs/50733573522), with only the compaction-event assertion failing. The corrected source-candidate commit `719da819424017febb4e230422b9ad8bf9dcd6a4` then passed [223/223 tests and 3/3 scripted replay scenarios in hosted CI](https://github.com/gchalono/Artifex/actions/runs/50735022896), with the inherited Chromium E2E still quarantined. See [standalone verification](standalone.md) for failure classes. The separate [scripted replay](../benchmarks/README.md) reports every replay attempted and an external calculator acceptance check; it is not a benchmark of live model ability.

## Proposed controlled comparison

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/protocol-dark.svg">
  <img alt="Eight tasks, two matched arms, three repetitions: 48 planned attempts, none of them run." src="assets/diagrams/protocol-light.svg" width="100%">
</picture>

The [controlled protocol](../benchmarks/protocol.md) adapts public research practice: frozen tasks and budgets, matched baseline, seeded paired repetitions, independently isolated grading, complete attempt accounting and contamination controls. The [offline scorer](../benchmarks/analyze.py) validates a frozen schedule and computes task-level acceptance, approval errors, cost and paired differences. Eight synthetic analysis tests cover the record contract and scoring; these are not model results. The proposed 48-attempt pilot remains unexecuted, and its live baseline, held-out tasks and runner are not yet available. New live inference requires separate authorization.

[Historical evidence in Fusion](https://github.com/gchalono/Fusion/tree/fcbaebe8fe94e84f68227d0e6b7b826265ab7245/docs/live-runs) · [Source handoff](https://github.com/gchalono/Fusion/blob/fcbaebe8fe94e84f68227d0e6b7b826265ab7245/AUTONOMOUS_RUN_HANDOFF.md)
