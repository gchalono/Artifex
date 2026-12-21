# Architecture

Artifex documents the standalone one-shot fn run path, distinct from the inherited long-lived dashboard/PostgreSQL task orchestrator. The source-install candidate uses a direct Pi SDK adapter, with the inherited orchestrator remaining in the pinned Fusion workspace. No upstream dashboard or daemon is required.

## Standalone integration boundary

The [CLI entry](../packages/cli/src/standalone.ts) validates explicit provider/model, positive budget, and reviewed remote delivery. The [SDK adapter](../packages/engine/src/agents/standalone-session.ts) resolves the configured model and creates an in-memory session with role-specific tools and no project extension loading. The controller retains the inherited lifecycle; the process supervisor and logger are inherited from Fusion. Browser packaging and full runtime parity are pending.

## Module map

| Module (under packages/engine/src/autonomous-run) | Responsibility |
| --- | --- |
| pipeline.ts | Lifecycle, verification and repair loops, review and delivery, recovery cursor |
| agents.ts / prompts.ts | Agent session configuration and role-specific task contracts |
| inspect.ts / repomap.ts | File discovery and ranked definition context (Aider adaptation) |
| workspace.ts / process.ts / python-env.ts | Per-run git clone, bounded host process execution and Python venv |
| differential/ | Base/candidate Python workers and behavioral comparison |
| browser.ts / browser-review.ts | Browser broker, smoke evidence and review guard (experimental) |
| reasoning.ts / tradeoff.ts | Bounded escalation and operator conflict resolution |
| budget.ts / network.ts | Cost reservations, usage settlement and proxy compatibility |
| report.ts / github.ts | Structured outcome records and opt-in delivery |

## Execution contract

1. Clone into a per-run workspace and establish base commit.
2. Inspect and rank repository context. Planner supplies steps and numbered acceptance criteria.
3. Coder implements through the inherited runtime. Controller, not the coder's assertion, runs tests.
4. Optional Python differential compares baseline and candidate; detected differences drive repair or conflict handling.
5. Fresh reviewer session probes a disposable copy, maps evidence to criteria, and revises or approves. Model judgments remain fallible.
6. Approval fingerprint and verification gate delivery in normal reviewed mode. A confirmed conflict pauses for operator decision; failure preserves artifacts. Explicit delivery flags control remote actions. Review bypass exists in development CLI and is not recommended.

## Persistence and cost

The run directory contains state, events, plan, verification and review evidence. Recovery replays an interrupted step in a new session, not the whole conversational context. The spending guard reserves estimated worst-case cost before guarded transport and settles against usage; interrupted reservations are conservatively closed. It is not a provider hard billing cap. Guarded Pi compactions are counted and re-anchor the coder.

## Trust boundaries

A separate workspace is not a hostile-code sandbox. Host shell processes inherit privileges and environment, a venv is not a security control, and model review evidence is not adversarially tamper-proof. See [Security](../SECURITY.md). Use external frozen acceptance criteria and independently reproduced tests for high-assurance work.

[Source snapshot](../packages/engine/src/autonomous-run/) · [Pinned full source guide](https://github.com/gchalono/Fusion/blob/fcbaebe8fe94e84f68227d0e6b7b826265ab7245/docs/autonomous-run.md)
