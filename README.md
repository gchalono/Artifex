<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/brand/banner-dark.svg">
  <img alt="Artifex — verification before delivery. Plan, code, verify, review, deliver." src="docs/assets/brand/banner-light.svg" width="100%">
</picture>

Artifex is an autonomous software engineering orchestrator built on Pi. It turns development objectives into discrete coding tasks, coordinates separate implementation and review agents, and iterates through automated testing and independent review before submitting pull requests. Its focus is making AI-generated software more reliable with less human intervention.

Artifex takes a Git repository and a task, runs planning and implementation sessions, executes the tests itself rather than trusting the coder's report, and asks a fresh reviewer to judge every acceptance criterion before anything is delivered. Rejected changes get repaired within configured limits; approved ones can go to a Git remote, with the evidence retained either way.

The research question is whether those controls improve **externally verified task completion** at an acceptable inference cost, compared with a single coding agent. That comparison is designed and preregistered in this repository. It has not been run.

[![Standalone CI](https://github.com/gchalono/Artifex/actions/workflows/ci.yml/badge.svg?branch=release-prep%2Fstandalone)](https://github.com/gchalono/Artifex/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[Architecture](docs/architecture.md) · [Evaluation](docs/benchmarks.md) · [Case study](docs/case-study.md) · [Protocol](benchmarks/protocol.md) · [Provenance](PROVENANCE.md)

> [!NOTE]
> Experimental source-install candidate. The evidence here is an offline test suite and scripted replays — no stable distribution, and no live standalone benchmark yet. Run it only in a disposable environment with trusted repositories: Artifex executes commands with host permissions and isn't a security sandbox.

## See a run

The example extends a small Python calculator. Its scripted coder first implements subtraction incorrectly; verification fails, the coder repairs the bug, and the reviewer requests documentation before approving. The controller delivers to a local bare Git repository, and a separate fresh clone gets checked with external arithmetic and documentation assertions that neither the coder nor the reviewer ever saw.

![Recorded Artifex offline evaluation: repair, review, local delivery, and blocked delivery](docs/assets/offline-replay.gif)

*Time-compressed rendering of the [recorded output](benchmarks/evidence/offline-example.txt), not a screen capture. The controller, tools, tests, and Git operations run for real; the model responses are predefined. This tests the harness, not autonomous problem-solving ability.*

```text
> happy
Controller test gates: FAIL -> PASS -> PASS
Reviewer decisions: revise -> approve
Independent acceptance: 10 arithmetic checks + README passed
Delivery: verified fresh clone from local Git remote
PASS | 14 scripted requests | 6361 ms
```

## Quickstart

Requires Node.js 24+, npm, Git, and Python 3. No API key is needed for the scripted example, and nothing here calls a paid model.

```sh
git clone --branch release-prep/standalone https://github.com/gchalono/Artifex.git
cd Artifex
npm ci --ignore-scripts
node scripts/offline-eval.mjs --demo
```

That reproduces the run above. To run all three scenarios and save a machine-readable observation with input hashes:

```sh
node scripts/offline-eval.mjs --json local-evaluation.json
```

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/diagrams/lifecycle-dark.svg">
  <img alt="Plan, code, verify, review, deliver, with bounded repair and revision loops back to the coder." src="docs/assets/diagrams/lifecycle-light.svg" width="100%">
</picture>

One controller owns every lifecycle decision, and the model sessions supply proposals, edits, and assessments. The principal design decision is to separate the **model's assertion of completion** from the **controller's recorded disposition** — a coder saying "done" starts verification, it doesn't end the run.

- **Verification.** The controller executes the selected test command itself. An optional Python behavioral differential compares baseline and candidate on identical inputs, with vacuity checks on the spec and explicit permitted differences. A missing test command is recorded as absent verification, never as a pass.
- **Review.** Each round starts a fresh reviewer session, and the parser fails closed: approval requires a literal `true` for every criterion, and a failing differential overrides an approval into a revision. Confirmed requirement conflicts pause the run for an operator decision that no model can make on its own authority.
- **Bounded loops.** Up to three repairs per verification step, two nominal review rounds with a hard cap of four per sequence, and at most one redesign when findings stall. Exhaustion preserves the candidate patch and the reasons.
- **Cost and context.** Every model request, including context-compaction summaries, is estimated and reserved before transport, then settled on reported usage. Estimates aren't provider-enforced billing caps, and settlement can exceed a reservation.
- **Recovery and delivery.** A persisted cursor replays exactly the interrupted step, and the resume gate refuses anything that would weaken a check. Unapproved work is committed locally and never pushed; remote delivery needs an explicit flag, a recorded approval, and no failed latest test record.

The [controller](packages/engine/src/autonomous-run/pipeline.ts) coordinates the loop, the [Pi session adapter](packages/engine/src/agents/standalone-session.ts) connects model sessions, and [behavioral verification](packages/engine/src/autonomous-run/differential/) handles baseline/candidate comparison. The [architecture document](docs/architecture.md) has the full module map, the diagrams for each mechanism, and the trust boundaries.

## Evidence

Four kinds of evidence live in this repository, and they don't add up to one success rate. The last row is empty on purpose.

| Evidence | Scope | Result | Where |
| --- | --- | --- | --- |
| Offline regression tests | 12 files, typecheck, build, CLI smoke; one Chromium E2E quarantined by name | **223/223** at `719da81` | [CI run](https://github.com/gchalono/Artifex/actions/runs/50735022896) |
| Scripted controller replays | Repair and review, budget refusal, exhausted repair | **3/3**, fresh-clone acceptance passed | [Recorded observation](benchmarks/evidence/offline-example.json) |
| Historical Fusion runs | 14 live attempts, earlier revisions, different tasks | 7 pipeline approvals, not independent correctness | [Results and failure analysis](docs/benchmarks.md) |
| Controlled live comparison | 8 tasks × 2 arms × 3 repetitions, hidden verifiers | — protocol and scorer only | [Preregistered protocol](benchmarks/protocol.md) |

None of this establishes that Artifex solves unseen tasks better than a single coder. The scripted replays exercise real Git, Python, and controller transitions with predefined model responses; the historical runs used different orchestrator revisions and measured pipeline approval, which the parse case showed is an imperfect proxy for correctness. The [evaluation document](docs/benchmarks.md) keeps the four categories separate and says what each one can't prove.

### Scripted scenarios

Recorded run: Linux, Node 24.24.0, [source commit 719da81](https://github.com/gchalono/Artifex/commit/719da819424017febb4e230422b9ad8bf9dcd6a4). The four input hashes in the recorded evidence still match the current files.

| Scenario | Expected behavior | Observed | Scripted requests |
| --- | --- | --- | ---: |
| Repair and review | Deliver only after tests and review; external checks pass | Pass | 14 |
| Budget refusal | Refuse an unaffordable request before transport; no delivery | Pass | 1 |
| Repair exhausted | Stop after failed verification; no delivery | Pass | 5 |

[Raw observations and input hashes](benchmarks/evidence/offline-example.json) · [External acceptance check](scripts/acceptance-calculator.py) · [Evaluation protocol](benchmarks/README.md)

## Limitations

These are current properties of the code, not caveats added for modesty. Each one is documented where it applies in the [architecture document](docs/architecture.md).

- **Nothing is sandboxed.** The coder and the default probe reviewer hold shell tools with host permissions and an inherited environment. Tool allowlists, disposable copies, and a Python virtualenv are conventions.
- **Tests aren't an immutable oracle.** They live in the candidate repository and the coder can edit them. Controller execution is procedural independence — it changes who runs the checks, not who wrote them. A run with no test command at all can still be approved and pushed.
- **The approval fingerprint binds a truncated diff.** It hashes the last 20,000 characters of the textual diff, so it doesn't bind the candidate tree, and binary content isn't represented.
- **The budget guard isn't a billing cap.** It refuses unaffordable requests before transport, but settlement charges actuals without a post-check, one price table covers all three roles, and the shared ledger has no cross-process lock.
- **Browser review is code without packaging.** The broker and evidence rules are real and unit-tested, but `agent-browser` isn't a dependency, so a fresh install can't run it. The one Chromium end-to-end test is quarantined.
- **Live provider operation is unverified.** The standalone adapter has only been exercised against a scripted local server. Comprehensive licensing and security review also remain open in the [roadmap](ROADMAP.md).

## Build and run live

```sh
npm run typecheck
npm run build
npm run smoke:cli
node dist/cli/src/standalone.js run --help
```

Live operation requires an explicit provider and model for every role, plus a positive cost budget with user-supplied rates — the CLI refuses to guess. Remote delivery with review disabled is rejected outright. For the full regression suite, install the pinned Python dependency described in CI and run `npm test`.

[Provider configuration and a live-run example](docs/standalone.md) · [Security and trust model](SECURITY.md)

## Documentation

| Document | What it covers |
| --- | --- |
| [Architecture](docs/architecture.md) | Boundaries, lifecycle, verification contracts, budget, recovery, trust gaps |
| [Evaluation](docs/benchmarks.md) | The four evidence categories, historical runs, what each can't establish |
| [Controlled protocol](benchmarks/protocol.md) | The proposed paired experiment, endpoints, and gates before any run |
| [Case study](docs/case-study.md) | Design decisions, the scripted walkthrough, what the failures taught us |
| [Standalone candidate](docs/standalone.md) | Provider setup, live-run example, test coverage, release gates |
| [Offline walkthrough](docs/demo.md) | Reproducing the demo and regenerating the animation |
| [Roadmap](ROADMAP.md) · [Security](SECURITY.md) | Open release gates and the operational boundary |
| [Contributing](CONTRIBUTING.md) · [Figures](docs/assets/README.md) | How to change things, and how the diagrams are generated |

```text
packages/cli/        standalone CLI and its policy gates
packages/engine/     controller, roles, verification, budget, recovery
benchmarks/          protocol, offline scorer, recorded evidence
docs/                architecture, evaluation, case study, figures
scripts/             offline replay driver, acceptance checks, smoke tests
```

## Attribution and licensing

Project direction: **Gillan Chalono**. Implementation and evaluation were assisted by Codex and Claude Code, which [PROVENANCE.md](PROVENANCE.md) distinguishes area by area from inherited work.

Artifex is derived from [Runfusion/Fusion](https://github.com/Runfusion/Fusion) under the [MIT license](LICENSE) (copyright 2026 Runfusion), uses the Pi runtime, and includes an attributed Apache-2.0 adaptation of Aider's repository ranking. See [source provenance](PROVENANCE.md) for inherited versus project-specific components and [third-party notices](THIRD_PARTY_NOTICES.md) for the rest. A complete dependency license review and history secret scan are still open release gates, so nothing here should be read as licensing being finished.
