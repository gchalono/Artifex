# Evaluation protocol

There are three distinct evidence types. Do not combine them into a single success rate.

| Evidence | Inputs | Measures | Does not establish |
|---|---|---|---|
| Offline controller replay | Fixed scripted model responses, disposable local Git repository | Repair/review transitions, delivery boundary, external arithmetic acceptance, budget refusal | Live model ability or cost efficiency |
| Historical Fusion runs | Earlier revisions, live providers, different tasks and settings | Reported pipeline outcomes, selected timing/cost | Standalone performance or equivalent correctness |
| Prospective controlled comparison | Same model, frozen tasks, same caps, hidden external checks | End-to-end success, false approvals, cost, elapsed time | Results until actually run |

## Reproduce controller replay

From the repository root (Node 24+, Python 3, Git):

```sh
npm ci --ignore-scripts
node scripts/offline-eval.mjs
node scripts/offline-eval.mjs --json local-evaluation.json
```

Three scenarios run sequentially: repair plus reviewer revision and delivery, budget refusal before transport, and exhausted repair with no delivery. A fresh local clone of the delivered calculator branch is evaluated using [independent checks](../scripts/acceptance-calculator.py), outside the candidate repository. The failure scenarios require the remote branch set to remain unchanged. All attempted scenarios are reported, including script errors, and the command exits nonzero on a failed assertion. The driver does not use real inference; the result includes content hashes of runner, fixture, acceptance check and lockfile. The model is scripted, so these are controller contract checks, not unseen-task benchmarks.

[Example machine-readable observation](evidence/offline-example.json).

## Controlled live experiment (design only)

Freeze baseline and treatment implementations and model version. Baseline: one coding role with the same tool access, fixed budget, time cap and verification command. Treatment: Artifex planner, coder, controller test gates and independent review. Both receive identical task briefs but never see the external verifier. Use freshly pinned target commits, separate workspaces and actual provider usage. Repeat each task with the same sample size; alternate execution order; include timeouts and refusals in denominator. Ensure accepted outputs are evaluated on a fresh checkout by the external harness.

Primary endpoint: externally accepted tasks / all attempts. Secondary endpoints: false approval (approved but externally rejected), estimated inference spend including failed runs, wall time, tool calls, and failure class. Report per-task data, aggregate uncertainty, model configuration, costs and commit hashes. Separate feature ablations (review disabled, differential disabled, map disabled) only with explicit configuration and equivalent caps; never enable remote delivery without review.

No new live comparisons have been authorized or performed. Start with the checked-in result schema and empty CSV template; do not fill unmeasured values. The historical summary is [here](../docs/benchmarks.md).
