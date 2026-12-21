# Artifex

**Verification-first autonomous coding orchestration.**

Artifex is an experimental extension of [Runfusion/Fusion](https://github.com/Runfusion/Fusion) that transforms a repository-level assignment into a tested, reviewed change. It explores how structured acceptance criteria, independent reviewer sessions, behavioral regression checks, and persistent execution controls improve the reliability of AI-assisted software development.

[Architecture](docs/architecture.md) · [Benchmarks](docs/benchmarks.md) · [Source & provenance](PROVENANCE.md) · [Security model](SECURITY.md)

> **Research preview · December 2026.** This branch prepares an independently buildable source-install candidate for the orchestration layer. It is not a tagged release; full regression and CI gates are pending. The full runnable development workspace remains in [Fusion at the pinned revision](https://github.com/gchalono/Fusion/tree/fcbaebe8fe94e84f68227d0e6b7b826265ab7245). No production-readiness or coding-correctness guarantee is made.

## How it works

```mermaid
flowchart TD
    A[Repository + assignment] --> B[Inspect + rank repository context]
    B --> P[Planner: steps and acceptance criteria]
    P --> C[Coder: implement]
    C --> V[Controller: tests + optional differential]
    V -->|Repair| C
    V -->|Pass| R[Reviewer: probe + evaluate criteria]
    R -->|Revise| C
    R -->|Confirmed conflict| H[Operator decision]
    H --> C
    R -->|Approve| D[Commit + optional pull request]
    V -->|Exhausted| F[Preserve failure evidence]
    R -->|Unapproved| F
    S[Spending guard + checkpoints] -.-> C
    S -.-> R
```

## Engineering focus

| Capability | Design |
| --- | --- |
| Acceptance-driven review | A fresh reviewer evaluates each planned criterion with evidence; the controller runs the verification command. |
| Behavioral differential tests | Compare Python behavior before and after a change using explicit allowed differences and optional property-based inputs. |
| Tradeoff escalation | Pause for an operator decision when a reviewer confirms conflicting requirements. |
| Adaptive reasoning | Escalate the coder's reasoning effort on review stalls, persistent regressions, or conflict claims. |
| Repository intelligence | An attributed Aider-derived ranking port identifies relevant definitions before planning. |
| Execution reliability | Request-level cost reservations, guarded context summarization, persisted step recovery, and approval fingerprints. |

Browser-enabled review is experimental; its main browser evidence end-to-end scenario is quarantined at this snapshot.

## Historical evidence

| Live assignment | Successful run | Estimated inference cost |
| --- | ---: | ---: |
| [Greenfield expense CLI](https://github.com/gchalono/test-app/pull/1) | 44s | $0.0045 |
| [Brownfield feature extension](https://github.com/gchalono/test-app/pull/4) | 133s | $0.0188 |
| [SQLite-backed web app](https://github.com/gchalono/test-app/pull/5) | 170s | $0.0255 |

These are **selected historical attempts**, reported by the development supervisor, not current-version performance guarantees. Across 14 historical runs, seven were pipeline successes; pipeline approval did not always establish correctness. The latest stacked PR reports 211 passing offline autonomous-run tests, excluding a quarantined browser scenario. That count belongs to Fusion, not this candidate; see the standalone verification notes for current evidence. [Full evaluation context](docs/benchmarks.md).

## Explore the implementation

The source retains original paths with targeted standalone integration changes:

- [Controller and runtime integration](packages/engine/src/autonomous-run/)
- [Standalone CLI entry](packages/cli/src/commands/run.ts)
- [Offline tests and fixtures](packages/engine/src/autonomous-run/__tests__/)

## Build the standalone candidate

Requires Node.js 24+, npm, Git and Python 3 for Python targets. No model credentials are needed for build or scripted tests.

```sh
npm ci --ignore-scripts
npm run build
npm run smoke:cli
node dist/cli/src/standalone.js run --help
```

See [standalone installation, provider configuration and verification](docs/standalone.md). Browser packaging and live provider validation remain pending. Use only trusted repositories in a disposable, low-privilege environment. The tool is not a sandbox.

## Origin and license

Project direction: Gillan Chalono. Development and evaluation have been assisted by Codex and Claude Code. Artifex builds on Runfusion's MIT-licensed infrastructure and uses the existing Pi runtime. Portions of the repository map are adapted from Aider under Apache-2.0. See [provenance](PROVENANCE.md), [MIT license](LICENSE), and [third-party notices](THIRD_PARTY_NOTICES.md). Artifex is not affiliated with or endorsed by these upstream projects.
