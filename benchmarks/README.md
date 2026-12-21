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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/assets/diagrams/protocol-dark.svg">
  <img alt="Eight tasks, two matched arms, three repetitions: 48 planned attempts, none of them run." src="../docs/assets/diagrams/protocol-light.svg" width="100%">
</picture>

The scientific question is whether orchestration improves externally verified coding outcomes relative to a matched single coder, at equal resource limits. See the [preregistered protocol](protocol.md) for controls, task isolation, endpoints, reporting and precedents.

The proposed pilot is eight independently authored tasks, two configurations and three repetitions (48 planned attempts). The held-out suite, matched single-coder runner and live executor are not yet implemented. No live comparison has been run.

The offline tools prepare and analyze evidence without calling a model:

```sh
# Fill and freeze manifest.template.json as frozen-manifest.json first.
python3 benchmarks/analyze.py schedule frozen-manifest.json > schedule.json
# After an independently executed experiment, supply one record per slot.
python3 benchmarks/analyze.py score frozen-manifest.json attempts.jsonl > report.json
python3 -m unittest discover -s benchmarks/tests -v
```

- [Manifest template](manifest.template.json) — deliberately incomplete.
- [Attempt format and scoring contract](attempt-record.md) — JSON Lines is authoritative.
- [Historical evidence](../docs/benchmarks.md) — not comparable live results.

No new paid inference has been authorized or performed as part of this methodology.
