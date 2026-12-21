# Artifex

**Verification-first autonomous coding orchestration.**

Artifex investigates how independent agent review, behavioral regression checks, and persistent execution controls can improve the reliability of AI-generated software. Given a repository and assignment, it plans the change, implements it, runs controller-owned verification, and requests review before optional delivery.

[Architecture](docs/architecture.md) · [Offline demo](docs/demo.md) · [Evaluation](docs/benchmarks.md) · [Engineering case study](docs/case-study.md) · [Provenance](PROVENANCE.md)

[![Standalone checks](https://github.com/gchalono/Artifex/actions/workflows/ci.yml/badge.svg?branch=release-prep%2Fstandalone)](https://github.com/gchalono/Artifex/actions/workflows/ci.yml) [![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

> **Research preview — source-install candidate.** Not a tagged release. Full regression and security gates remain open. Browser integration and live standalone provider compatibility are not yet validated. Use only trusted repositories in disposable, low-privilege environments; Artifex is not a sandbox.

## See it work

![Recorded offline evaluation replay](docs/assets/offline-replay.gif)

*Replay of actual terminal output from scripted-model evaluation. Git, Python tests, controller execution and delivery are real; the model responses are fixed. No paid inference; no remote GitHub push. Not a demonstration of live model intelligence.*

Reproduce the walkthrough locally:

```sh
# Node.js 24+, npm, Git, Python 3
npm ci --ignore-scripts
node scripts/offline-eval.mjs --demo
```

The demo deliberately implements subtraction incorrectly, observes a verification failure, repairs it, revises documentation after reviewer feedback, and delivers to a local Git remote. A separate fresh checkout then passes independent calculator assertions. Run without `--demo` to include budget refusal and exhausted-repair tests.

## How it works

```mermaid
flowchart TD
    A[Repository + assignment] --> P[Inspect and plan]
    P --> C[Coder implements]
    C --> V[Controller verification]
    V -->|Fail| C
    V -->|Pass| R[Independent reviewer session]
    R -->|Revise| C
    R -->|Confirmed conflict| H[Operator decision]
    H --> C
    R -->|Approve| D[Final checks and optional delivery]
    V -->|Exhausted| F[Preserve failure evidence]
    R -->|Unapproved| F
    S[Budget guard and persisted state] -.-> C
    S -.-> R
```

- **Acceptance-driven review.** Fresh review sessions evaluate planned criteria; test outcomes are recorded by the controller.
- **Behavioral differential testing.** Compare Python behavior before and after changes, with explicit allowed differences and optional property-based inputs.
- **Bounded execution.** Budget reservations, reasoning escalation, context compaction and step recovery aim to keep runs observable and recoverable. Cost caps are estimates, not provider guarantees.
- **Human decisions.** Confirmed conflicts can pause for operator resolution; remote delivery requires explicit opt-in and review in the standalone CLI.

## Evidence

| Evaluation | Result | Interpretation |
| --- | ---: | --- |
| Scripted controller replay | 3/3 scenarios passed | Repair, independent calculator acceptance and refused delivery |
| Standalone GitHub Actions regression | [222/223 tests passed](https://github.com/gchalono/Artifex/actions/runs/50733573522) | Compaction-event assertion failed; earlier candidate, inherited browser E2E quarantine excluded |
| Broad standalone local regression | 219/223 tests passed | Four failures; three also passed in hosted CI |
| Historical Fusion live runs | 7/14 pipeline successes | Different revisions; not independent correctness or standalone performance |

The remaining hosted CI failure was traced to a fixture context-window mismatch; its unchanged targeted regression passes after correction. Full CI for the updated branch is pending. See [all evaluation context](docs/benchmarks.md), [sample replay data](benchmarks/evidence/offline-example.json), [reproduction protocol](benchmarks/README.md) and [release limitations](docs/standalone.md). The planned single-coder versus orchestrator experiment has **not** been executed. No comparative superiority claim.

## Build and explore

```sh
npm run typecheck
npm run build
npm run smoke:cli
node dist/cli/src/standalone.js run --help
```

[Standalone configuration](docs/standalone.md) covers provider setup and live usage (explicit model, budget and rates required). For evaluation requiring Hypothesis, install the pinned Python dependency listed in CI. Full tests: `npm test`. No npm package is published.

| Start here | Purpose |
| --- | --- |
| [Controller](packages/engine/src/autonomous-run/pipeline.ts) | Run lifecycle, review, verification and delivery |
| [Pi adapter](packages/engine/src/agents/standalone-session.ts) | Direct SDK integration |
| [Behavioral checks](packages/engine/src/autonomous-run/differential/) | Baseline/candidate comparison |
| [Offline evaluation](benchmarks/README.md) | Reproduce evidence and inspect the proposed experiment |
| [Roadmap](ROADMAP.md) · [Security](SECURITY.md) | Known limitations and release gates |

## Origin and license

Project direction: Gillan Chalono. AI-assisted implementation and review: Codex and Claude Code. Artifex extends [Runfusion/Fusion](https://github.com/Runfusion/Fusion) (MIT), uses the Pi runtime, and contains an attributed Apache-2.0 adaptation of Aider's repository ranking. Original and inherited components are distinguished in [PROVENANCE.md](PROVENANCE.md); see [third-party notices](THIRD_PARTY_NOTICES.md). Not affiliated with or endorsed by these projects or AI labs.
