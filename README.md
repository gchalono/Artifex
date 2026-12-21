# Artifex

A coding-agent harness for evaluating software changes before delivery.

Artifex takes a Git repository and a task, runs planning and implementation sessions, executes tests outside the coder's conversation, and asks a fresh reviewer to evaluate the result. It retains verification evidence, repairs rejected changes within configured limits, and can deliver approved changes to a Git remote.

The research question is whether these controls improve **externally verified task completion** at an acceptable inference cost, compared with a single coding agent. That comparison is planned, not yet established.

[![Standalone CI](https://github.com/gchalono/Artifex/actions/workflows/ci.yml/badge.svg?branch=release-prep%2Fstandalone)](https://github.com/gchalono/Artifex/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[Architecture](docs/architecture.md) · [Evaluation](docs/benchmarks.md) · [Case study](docs/case-study.md) · [Provenance](PROVENANCE.md)

> [!NOTE]
> Experimental source-install candidate. No stable distribution or live standalone model benchmark yet. Run only in a disposable environment with trusted repositories; Artifex executes commands with host permissions and is not a security sandbox.

## Quickstart

Requires Node.js 24+, npm, Git and Python 3. No API key is needed for the scripted example.

```sh
git clone --branch release-prep/standalone https://github.com/gchalono/Artifex.git
cd Artifex
npm ci --ignore-scripts
node scripts/offline-eval.mjs --demo
```

The example extends a small Python calculator. Its scripted coder first implements subtraction incorrectly; verification fails, the coder repairs the bug, and the reviewer requests documentation before approving the change. The controller delivers to a local bare Git repository. A separate fresh clone is checked with external arithmetic and documentation assertions.

![Recorded Artifex offline evaluation: repair, review, local delivery and blocked delivery](docs/assets/offline-replay.gif)

*Time-compressed replay of the [recorded output](benchmarks/evidence/offline-example.txt). The controller, tools, tests and Git operations run for real; model responses are predefined. It tests the harness, not autonomous problem-solving ability.*

## Execution model

```mermaid
flowchart TD
    A[Repository and task] --> P[Inspect and plan]
    P --> C[Coder]
    C --> V[Controller verification]
    V -->|Fail| C
    V -->|Pass| R[Fresh reviewer]
    R -->|Revise| C
    R -->|Confirmed conflict| H[Operator decision]
    H --> C
    R -->|Approve| D[Delivery gate]
    D --> O[Commit and optional remote delivery]
    V -->|Exhausted| F[Preserve failure evidence]
    R -->|Unapproved| F
    S[Budget and persisted run state] -.-> C
    S -.-> R
```

- **Verification:** controller-run tests and optional Python behavioral differentials compare baseline and candidate behavior against explicitly permitted differences.
- **Review:** a separate session evaluates acceptance criteria and can request another revision. Conflicting requirements can pause for an operator decision.
- **Control:** request-level estimated cost reservations, context compaction, bounded reasoning escalation and persisted step recovery. Estimates are not provider-enforced billing caps.
- **Delivery:** approval fingerprints and verification gate the reviewed path; the standalone CLI requires explicit opt-in and enabled review for remote delivery.

The [controller](packages/engine/src/autonomous-run/pipeline.ts) coordinates the loop. The [Pi session adapter](packages/engine/src/agents/standalone-session.ts) connects model sessions, and [behavioral verification](packages/engine/src/autonomous-run/differential/) provides baseline/candidate comparison. See the [architecture document](docs/architecture.md) for the full module map and trust boundaries.

## Evaluation

### Scripted controller checks

Run all three scenarios and save an observation:

```sh
node scripts/offline-eval.mjs --json local-evaluation.json
```

Recorded run: Linux, Node 24.24.0, [source commit 719da81](https://github.com/gchalono/Artifex/commit/719da819424017febb4e230422b9ad8bf9dcd6a4).

| Scenario | Expected behavior | Observed | Model requests |
| --- | --- | --- | ---: |
| Repair and review | Deliver only after tests and review; external checks pass | Pass | 14 |
| Budget refusal | Refuse unaffordable request before transport; no delivery | Pass | 1 |
| Repair exhausted | Stop after failed verification; no delivery | Pass | 5 |

[Raw observations and input hashes](benchmarks/evidence/offline-example.json) · [External acceptance check](scripts/acceptance-calculator.py) · [Evaluation protocol](benchmarks/README.md)

### Regression and live results

The [hosted source-candidate CI](https://github.com/gchalono/Artifex/actions/runs/50735022896) passed **223/223 tests**, all three scripted replay scenarios, typecheck, build, CLI smoke and the production dependency audit (zero known vulnerabilities at inspection time). The inherited quarantined Chromium end-to-end case was not executed. This is not a live-model benchmark or security certification.

Earlier Fusion development runs recorded 7 pipeline approvals across 14 live attempts. They used different revisions and do not establish independent correctness or the performance of this standalone candidate. See the [historical results and failure analysis](docs/benchmarks.md).

The next experiment is a preregistered, paired comparison against a matched single coder, measuring independent task acceptance, false approvals, cost and elapsed time over all planned attempts. The [protocol and offline scorer](benchmarks/README.md) are available; the proposed 48-attempt pilot is not yet executed.

## Build and run

```sh
npm run typecheck
npm run build
npm run smoke:cli
node dist/cli/src/standalone.js run --help
```

[Provider configuration and live-run example](docs/standalone.md) · [Security and trust model](SECURITY.md) · [Release gates](ROADMAP.md)

Live operation requires an explicit provider/model and cost budget with user-supplied rates. Browser packaging, live provider validation, comprehensive licensing and security review remain open. For the full regression suite, install the pinned Python dependency described in CI and run `npm test`.

## Attribution

Project direction: **Gillan Chalono**. Implementation and evaluation were assisted by Codex and Claude Code. Artifex is derived from [Runfusion/Fusion](https://github.com/Runfusion/Fusion), uses the Pi runtime, and includes an attributed adaptation of Aider's repository ranking. See [source provenance](PROVENANCE.md) for the inherited and project-specific components, the [MIT license](LICENSE), and [third-party notices](THIRD_PARTY_NOTICES.md).
