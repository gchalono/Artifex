# Artifex architecture

**Scope:** standalone source-install candidate. This is a description of the implemented single-run controller, not a specification for a production autonomous coding service. Source references point to the files that implement each contract. The inherited Fusion dashboard, database, long-lived task scheduler and broader provider integration are outside this distribution.

[Run locally](standalone.md) · [Evaluation protocol](../benchmarks/README.md) · [Security](../SECURITY.md) · [Provenance](../PROVENANCE.md)

## 1. Objectives and non-goals

Artifex experiments with whether a controller that combines model-mediated work, explicit verification and separate review improves externally accepted coding outcomes at comparable cost. Its principal design decision is to distinguish the **model's assertion of completion** from the **controller's recorded disposition**.

- One assignment and one repository per run, with a dedicated Git branch and local run directory.
- Reuse a model runtime rather than implement a provider protocol or tool loop from scratch.
- Preserve reasons for failure and checkpoint enough information to retry an interrupted step.
- Gate normal reviewed remote delivery on recorded approval and the candidate change.

Non-goals for this candidate: distributed scheduling, multi-tenant isolation, exact provider billing enforcement, adversarially secure evidence, exactly-once external effects, full formal equivalence checking, and guaranteed correctness of model-generated code. The live single-agent comparison is a proposed experiment, not a proven benefit.

## 2. System boundaries

```mermaid
flowchart TB
    O[Operator / task and policy] --> CLI[Standalone CLI]
    CLI --> C[Run controller]
    C --> W[Workspace and Git]
    C --> P[Planner session]
    C --> A[Coder session]
    C --> R[Fresh reviewer session]
    C --> V[Verification and differential driver]
    C --> S[(Run state and evidence)]
    C --> D[Commit and delivery]
    P --> SDK[Role adapter and Pi runtime]
    A --> SDK
    R --> SDK
    SDK --> B[Request budget guard]
    B --> M[Configured model provider]
    A --> W
    V --> W
    R --> Q[Disposable review checkout or static read]
    D --> G[Git remote / optional GitHub PR]
```

The controller owns lifecycle decisions; the model sessions supply proposals, edits and assessments. The controller runs verification itself, rather than accepting the coder's report of its test execution. That independence is procedural: commands and code may still be produced by the same agents and execute on the same trusted host.

### 2.1 Module map

Paths below are relative to the repository. Follow the links to the actual implementation rather than treating the diagram as a deployment manifest.

| Layer | Source | Responsibility |
| --- | --- | --- |
| CLI | [standalone.ts](../packages/cli/src/standalone.ts), [run.ts](../packages/cli/src/commands/run.ts) | Argument parsing, task input, resume, explicit model/budget requirements and reviewed remote delivery |
| Controller | [pipeline.ts](../packages/engine/src/autonomous-run/pipeline.ts) | Run state, phase sequencing, repair and review loop, decisions, commit and delivery |
| Runtime | [standalone-session.ts](../packages/engine/src/agents/standalone-session.ts), [agents.ts](../packages/engine/src/autonomous-run/agents.ts) | Pi SDK session configuration, tools, turn limits, usage and model hooks |
| Role contract | [prompts.ts](../packages/engine/src/autonomous-run/prompts.ts) | Plan, coder status, criterion-linked review and parser fallback rules |
| Repository context | [inspect.ts](../packages/engine/src/autonomous-run/inspect.ts), [repomap.ts](../packages/engine/src/autonomous-run/repomap.ts) | Repository classification and task-personalized ranking; attributed Aider adaptation |
| Workspace | [workspace.ts](../packages/engine/src/autonomous-run/workspace.ts), [process.ts](../packages/engine/src/autonomous-run/process.ts), [python-env.ts](../packages/engine/src/autonomous-run/python-env.ts) | Git clone, base reference, bounded process output and per-run Python environment |
| Behavior oracle | [differential/runner.ts](../packages/engine/src/autonomous-run/differential/runner.ts), [driver-source.ts](../packages/engine/src/autonomous-run/differential/driver-source.ts) | Spec normalization, Python driver and baseline/candidate workers |
| Cost and reasoning | [budget.ts](../packages/engine/src/autonomous-run/budget.ts), [reasoning.ts](../packages/engine/src/autonomous-run/reasoning.ts) | Reservations, settlement, recovery accounting and reasoning policy |
| Human decisions | [tradeoff.ts](../packages/engine/src/autonomous-run/tradeoff.ts) | Conflict and alternative validation, decision envelope and amended criteria |
| Browser review | [browser.ts](../packages/engine/src/autonomous-run/browser.ts), [browser-review.ts](../packages/engine/src/autonomous-run/browser-review.ts) | Experimental browser process lifecycle, evidence broker and criteria enforcement |
| Delivery and evidence | [github.ts](../packages/engine/src/autonomous-run/github.ts), [report.ts](../packages/engine/src/autonomous-run/report.ts) | GitHub PR command integration and structured human-readable reports |

## 3. Interfaces and domain data

The central entry point is `runAutonomousTask(options: AutonomousRunOptions): Promise<AutonomousRunResult>` in [pipeline.ts](../packages/engine/src/autonomous-run/pipeline.ts). The table summarizes the TypeScript interfaces, not a new public wire protocol. Optional fields are omitted for clarity.

| Contract | Fields / behavior |
| --- | --- |
| `AutonomousRunOptions` | Repository, task, base/feature branch, optional run ID/root; role model refs; test/install commands; time, repair, review and budget policies; differential and browser options; push/PR flags |
| `RunState` (version 1) | Run ID, task/repo, phase, completed phases, workspace, plan, verification/review records, model usage, budget snapshot, outcome, approval, commit/delivery and optional cursor/interrupt/resume records |
| `Workspace` | Clone path, normalized repo, base branch, feature branch, pinned base commit and empty-remote flag |
| `RoleAgentFactory` | Receives role, cwd, system prompt, optional model ref, tools, limits, budget and events; returns a `RoleAgent` |
| `RoleAgent` | Async prompt and dispose, usage totals, optional reasoning-level and compaction accessors |
| `Plan` | Title, summary, steps, candidate files, acceptance criteria, optional verification/install commands and differential/frontend declarations |
| `ReviewVerdict` | Approve, revise or tradeoff; summary, issues, criterion IDs (1-based) with met flags and evidence; optional conflict assessment |
| `DifferentialSpec / DifferentialReport` | Python calls and input generators/examples, comparison semantics and permitted changes; result, checked count, counterexamples and infrastructure evidence |
| `PendingInterrupt / OperatorDecision` | Identified conflict, alternatives and candidate evidence; validated operator choice and any permitted changes |
| `AutonomousRunResult` | Final or paused state and report path |

### 3.1 Standalone runtime adapter

The CLI requires a model for every role and an explicit positive run budget with pricing; reviewed remote delivery cannot be requested with review disabled. The underlying programmatic options and inherited engine are more permissive, so this is a CLI boundary, not a universal restriction on all callers.

The standalone adapter resolves a `provider/model` reference through Pi's model runtime. Optional custom OpenAI-compatible provider definitions use HTTPS (or loopback HTTP for tests) and environment-variable key references. Pi sessions and settings are in memory. Project extensions, prompt templates, skills, themes and extra context files are disabled. The [provider example](../examples/providers.example.json) documents shape. Live standalone provider compatibility remains unverified.

Tool policy:

| Role | Default working directory | Tool policy |
| --- | --- | --- |
| Planner | Candidate repo | Read, find, grep, ls |
| Coder | Candidate repo | Read/write/edit, shell, find, grep, ls |
| Reviewer (probe, default) | Disposable copy | Coding tools, including shell for empirical probes |
| Reviewer (static) | Candidate repo | Read-only tool list |

These are tool registrations and prompt conventions, not an OS capability system. In particular, shell-capable agents inherit host permissions and can act outside their working directory.

## 4. Lifecycle and transition contract

```mermaid
stateDiagram-v2
    [*] --> preparing
    preparing --> planning
    planning --> coding
    coding --> verifying
    verifying --> coding: failed check, repair allowed
    verifying --> reviewing: checks pass or eligible conflict
    reviewing --> coding: revise
    reviewing --> waiting: validated conflict, no other unmet criteria
    waiting --> coding: accepted operator alternative
    reviewing --> committing: approve or round limit
    verifying --> committing: review disabled locally
    committing --> delivering: remote requested and gate satisfied
    committing --> done: local result
    delivering --> done
    done --> [*]
```

Diagram notes: `waiting` is explanatory, not a literal RunPhase; a pause is represented by `outcome = tradeoff_required` plus an interrupt. Failures may exit from any phase and preserve the current state rather than enter `done`. An unapproved candidate may be committed locally; delivery then skips it.

| Phase | Controller behavior / transition |
| --- | --- |
| preparing | Clone into run directory, choose base and feature branch, record base commit. For an empty remote, create a local root commit. Generated-artifact exclusions are local Git exclude rules. |
| planning | Inspect repository; build one ranked context map if enabled. Parse planner output and append standard testing and maintainability criteria. Operator command overrides planner command, which overrides deterministic detection. |
| coding | One live coder session implements or revises. The controller consumes a status marker; missing status is nudged, blocked or malformed conflict can stop. Output truncation can trigger bounded continuation. |
| verifying | Run selected command (if available), capture exit status, timeout and output tail; run differential if configured and applicable. Failures feed bounded repair prompts. |
| reviewing | Start a fresh reviewer with task, plan, diff, recorded checks and prior findings. Revise until accepted or allowed rounds are exhausted; validated requirement conflict can pause the run. |
| committing | Record a patch and create a local commit; compare the approval fingerprint when present. On resume, recognize a completed final commit with the run marker under documented conditions. |
| delivering | If explicit push/PR, require approval, no unapproved outcome and no failed latest test record; check fingerprint again and, on resume, verify branch head. Normal Git push, not force-push; optional GitHub PR, not auto-merge. |
| done | Terminal successful or unapproved execution completion; write report. Earlier failure/paused phases retain their state and outcome. |

Defaults in the engine: up to 3 repairs per verification step, 2 nominal review rounds with at most 2 grace rounds when findings converge or a single redesign is warranted by a stall. Counts survive interruption as recorded by the cursor and reviews. Planner and reviewer stay at the first reasoning ladder rung; only coder effort escalates on repeated failures, review stalls or conflict claims. Adaptive reasoning is policy/model-dependent, not an accuracy guarantee.

## 5. Verification and review contracts

```mermaid
sequenceDiagram
    participant C as Controller
    participant A as Coder
    participant T as Test process
    participant V as Differential driver
    participant R as Fresh reviewer
    C->>A: Assignment + plan or revision
    A-->>C: Status and working tree
    C->>T: Execute selected verification
    T-->>C: Exit status and output
    opt Differential configured and tests not failing
        C->>V: Compare same inputs
        V-->>C: Report + counterexamples
    end
    alt Failed check and repair available
        C->>A: Failure evidence, repair
    else Ready for review
        C->>R: Criteria, diff, verification evidence
        R-->>C: Criterion-level verdict
        alt Revision required
            C->>A: Findings
        else Approved
            C->>C: Record change fingerprint
        end
    end
```

### 5.1 Test gate

The controller chooses the command from operator input, planner proposal or repository inspection; if unavailable, it tries detection again after coding. A verification record passes only for zero exit status without timeout. A missing command is represented as absent verification, **not** a passing test; the reviewer is told that no automated command exists. The current engine can still approve and deliver such a run. Tests inside the candidate repo may be modified by the coder; the prompt forbids weakening them, but this is not an immutable oracle. For assurance, supply external acceptance checks and independently verify the delivered revision.

Install commands run as host subprocesses and can be proposed by the planner. Installation failure is logged; subsequent verification decides whether the candidate passes. Run duration clamps selected operations, but some separate Git/install operations use their own timeouts, so the overall deadline is not a hard process-wide kill switch.

### 5.2 Behavioral differential

The operator spec takes precedence; otherwise the planner may propose a Python differential before seeing a candidate. The controller normalizes the spec, creates a separate detached baseline checkout and self-checks base against base for stability and vacuity. An unusable operator spec fails the run. A planner spec gets one correction turn and may then be visibly disabled.

An illustrative spec (valid only for a Python repository containing the named function):

```json
{
  "language": "python",
  "setup": "import calc",
  "importCheck": "calc",
  "call": "calc.add(a, b)",
  "examples": [{"a": 2, "b": 3}, {"a": -1, "b": 1}],
  "exceptions": "type",
  "permitted": []
}
```

The driver executes identical input examples and optional seeded Hypothesis-generated inputs in baseline and candidate workers; compares value/exception/timeout outcomes using selected equivalence and explicit allowed differences; and emits counts, rule hits, a counterexample or error. The baseline HEAD and dirty status are checked before comparison; this is not a filesystem sandbox. Candidate import failure can trigger repair, while driver failures are classified as infrastructure problems rather than proof of changed behavior. A reviewer cannot override a failing active differential by simply approving.

Limits: Python only, finite input coverage, model-selected specs and optional projections/allowed predicates can be incomplete or too broad. These checks do not prove equivalence. Hypothesis provisioning may require dependency installation; see the pinned offline test configuration.

### 5.3 Criterion-level review

Planner criteria are normalized and supplemented with standard tests and maintainability criteria. A malformed plan can fall back to standard criteria rather than fail closed; complete coverage of the original task is therefore not guaranteed.

The reviewer parser accepts approval only when each planned criterion has a reported literal boolean true. Missing/unmet criteria become revision findings. The evidence text can be empty or mistaken, and this is not a proof of correctness. The probe reviewer works in a disposable copy of the candidate and may examine a base checkout; probe writes are discarded. Frontend-marked criteria, when browser review is active, require broker-observed evidence and may be downgraded by controller smoke results. Browser packaging and the quarantined browser E2E remain open in standalone distribution.

The operator tradeoff path is available when a valid conflict is confirmed and other criteria are met. The controller preserves the candidate patch/commit and interrupt; a validated decision amends criteria and starts a new review sequence. Rejection can end the run without push. Models cannot resolve this pause by their own authority.

## 6. Cost, context and persistence

```mermaid
sequenceDiagram
    participant P as Pi session
    participant B as BudgetGuard
    participant L as budget.json
    participant M as Provider
    P->>B: Estimate capped request
    alt Fits budget
        B->>L: Persist reservation
        B-->>P: Capped payload
        P->>M: Transport
        M-->>P: Response / usage
        P->>B: Settle
        B->>L: Persist counters
    else Insufficient remaining amount
        B->>L: Record refusal
        B-->>P: Budget exhausted error
    end
```

Reservation estimate is `ceil(serialized payload bytes / 3)` input tokens at the higher applicable input/cache-write price, plus capped output tokens at the configured output price (USD per million). The guard subtracts pending reservations and committed spend from the effective ceiling. It writes the provider payload limit, rejects requests whose estimate does not fit, then settles at the greater of computed or reported cost. Missing usage is charged the full reservation. This relies on valid pricing, token estimates, runtime hooks and provider usage; settlement can exceed a reservation. It is not a hard billing cap.

Pi's normal request hook and separate compaction stream hook share the guard. Summary requests settle by reservation ID; background cache warming is disabled for budgeted sessions. The next coder prompt after successful compaction reasserts task and criteria. This re-anchor is coder-only. On interruption, persisted in-flight reservations are conservatively closed; prior spend carries into the resumed run. A shared ledger can account for sequential attempts, but current read-modify-write has no cross-process lock. Do not share it among concurrent runs expecting enforcement of a global cap.

### 6.1 Run directory

Default `~/.artifex/runs` (override `ARTIFEX_RUNS_DIR`). These files are operator-local, **not** safe-to-publish artifacts by default.

| Path (conditional where applicable) | Contents |
| --- | --- |
| `repo/` | Candidate Git clone |
| `state.json` | Versioned phase, plan, observations, cursor, approval and outcome |
| `budget.json` | Per-run reservation/settlement counters, persisted through atomic replacement |
| `events.jsonl` | Timestamp, phase, event type, message, optional role |
| `plan.json`, `repo-map.txt` | Plan and ranked context |
| `verify-N.log`, `differential/report-N.json` | Bounded output and behavioral reports |
| `tradeoff.json`, `tradeoff.md`, `tradeoff-*.patch` | Pending decision and preserved candidate |
| `changes.patch`, `candidate.patch`, `report.md` | Change, failure evidence and final/paused human-readable report |

The controller writes state at checkpoints and appends events best-effort. State JSON is not atomically replaced, events and state are not transactional, and interrupted writes may require manual recovery. Budget JSON uses separate atomic file replacement, because state may lag an interrupted model turn. The Pi conversation is not persisted in the standalone adapter.

### 6.2 Recovery and delivery invariants

| Interrupted point / outcome | Resume rule |
| --- | --- |
| Preparing incomplete | Remove partial clone and recreate; missing previously completed workspace fails instead of silently losing work |
| Coding cursor | Replay saved instruction in a fresh coder session with original task and criteria; retain working files |
| Verification cursor | Rerun checks, preserve recorded repair count |
| Review cursor | Reverify candidate, then obtain a fresh review; partial verdict not reused |
| Commit / PR creation | Recover matching final marked commit or existing open PR matching branch/head when found; do not claim exactly-once effects |
| Budget exhausted or timed out | Resume allowed subject to explicit constraints; prior budget spend counts |
| Terminal failure or blocked | New assignment/run needed rather than granting extra chances; recoverable infrastructure failures distinguished in state |
| Unapproved | No push; only narrow local-commit recovery possible when review already completed |
| Operator pause | Validate choice against persisted interrupt before resuming |

Approval currently hashes the textual Git diff against base and compares the hash at commit/delivery where approval is present. **Important limitation:** Git output goes through a bounded process-output collector, and textual diffs need not encode full binary contents. This is an integrity check for the recorded representation, not a cryptographic binding to the complete candidate tree. A hardened implementation should fingerprint exact Git tree/blob identities and bind verification, review and delivery to that immutable tree. No force-push or automatic PR merge is implemented. Empty remotes may also receive a base branch when the operator explicitly requests delivery.

## 7. Trust boundaries and known gaps

| Boundary / failure | Implemented mitigation | Remaining gap |
| --- | --- | --- |
| Agent-generated shell and install commands | Tool allowlists by role, disposable repo and subprocess time/size caps | Host permissions, network and inherited environment; no host-level sandbox |
| Mutable repository under test | Separate verification process, differential baseline integrity check, review copy | Tests/config editable, shared dependencies and filesystem not adversarially isolated |
| Provider accounting | Capped requests, persisted reservations and usage settlement | Estimates, provider variance and unsupported runtime pathways; no concurrent ledger lock |
| Crash/restart | Cursor and commit/PR reconciliation, carry-forward budget | Nontransactional state and external effects, no multi-run coordinator |
| Delivery | Explicit flags, approval check, latest verification check if present | Missing test command may still allow delivery; bounded diff fingerprint, no host credential isolation |
| Logs and reports | Local files and limited process output | Task text, source, commands and model output can include sensitive content; no comprehensive automatic redaction |

The [security policy](../SECURITY.md) is the operational boundary. Run only trusted tasks in low-privilege disposable environments with narrowly scoped credentials. Do not present this as secure against adversarial repositories or as production-grade isolation.

## 8. Validation matrix and extension seams

These are coverage pointers, not claims that every case passes. Current results and pending checks are in [evaluation](benchmarks.md) and [CI](https://github.com/gchalono/Artifex/actions/workflows/ci.yml).

| Contract | Test / evidence |
| --- | --- |
| Plan/review parsing, controller flow and conflict | [autonomous-run.test.ts](../packages/engine/src/autonomous-run/__tests__/autonomous-run.test.ts), [offline E2E](../packages/engine/src/autonomous-run/__tests__/autonomous-run.e2e.slow.test.ts) |
| Reservation accounting, refusal and SDK classifier | [budget.test.ts](../packages/engine/src/autonomous-run/__tests__/budget.test.ts), [budget-refusal-retry.test.ts](../packages/engine/src/autonomous-run/__tests__/budget-refusal-retry.test.ts) |
| Summary request settlement and context anchor | [compaction.test.ts](../packages/engine/src/autonomous-run/__tests__/compaction.test.ts), scripted compaction E2E |
| Baseline comparison and property-based inputs | [differential.slow.test.ts](../packages/engine/src/autonomous-run/__tests__/differential.slow.test.ts) |
| Replay and guarded delivery after interruptions | [recovery.test.ts](../packages/engine/src/autonomous-run/__tests__/recovery.test.ts), [recovery E2E](../packages/engine/src/autonomous-run/__tests__/autonomous-run-recovery.e2e.slow.test.ts) |
| Ranking and browser evidence | [repomap.test.ts](../packages/engine/src/autonomous-run/__tests__/repomap.test.ts), [browser.test.ts](../packages/engine/src/autonomous-run/__tests__/browser.test.ts) (Chromium E2E quarantined) |
| CLI and fresh checkout acceptance | [CLI tests](../packages/cli/src/commands/__tests__/run.test.ts), [scripted replay](../scripts/offline-eval.mjs), [external acceptance](../scripts/acceptance-calculator.py) |

**Extension seams:** `agentFactory` swaps the role session for tests or adapters, `onEvent` exposes observations, `differentialDriverPython` permits a controlled Hypothesis interpreter, explicit verify/install commands define repository execution, and toggles support baseline evaluation. Changes to verdict parsing, checkpoints or delivery should add negative-path tests proving failure cannot silently become approval. Live provider and browser validation are separate from the credential-free scripted suite. The controlled live comparator is [designed, not executed](../benchmarks/README.md).

## 9. Design tradeoffs and next architecture work

| Design choice | Alternative | Why this candidate uses it / cost |
| --- | --- | --- |
| Direct Pi SDK with a thin role adapter | Build a new agent runtime or retain full Fusion service | Narrow dependency closure and reusable tool loop; compatibility still depends on Pi APIs |
| One controller and local run state | Distributed queue/scheduler and database | Easier to reproduce and inspect the execution path; no concurrency guarantees, transactionality or worker leasing |
| Fresh reviewer and disposable probe directory | Same coder judging its own output | Separates session history and discards probe edits; model judgments remain correlated, copies cost I/O and are not sandboxed |
| Differential before review | Rely only on existing tests or formal equivalence | Additional observable regression evidence, but finite inputs and operator/model spec quality limit assurance |
| Persisted cursor instead of complete transcript | Replay all conversations or checkpoint model internals | Smaller explicit recovery boundary, at the cost of fresh-session behavior and no exactly-once execution guarantee |

Priorities before broader distribution (not implemented in this documentation change):

1. Bind approval to the complete candidate tree; require an explicit external test gate for high-assurance delivery.
2. Strengthen durable checkpoints and delivery reconciliation; specify single-writer enforcement and ledger locking for concurrency.
3. Enforce a real host isolation boundary and scoped credential policy; redact sensitive run evidence before export.
4. Confirm live SDK/provider and browser parity with separately authorized integration checks; make the controlled comparison reproducible.

## 10. Architectural references and provenance

The document borrows documentation practices, not source implementations, from the following references:

- [OpenAI Symphony specification](https://github.com/openai/symphony/blob/main/SPEC.md): explicit orchestration states, failure classes and validation profiles.
- [Boris Cherny's json-schema-to-typescript architecture](https://github.com/bcherny/json-schema-to-typescript/blob/master/ARCHITECTURE.md): phase decomposition and intermediate representations.
- [Karpathy autoresearch program](https://github.com/karpathy/autoresearch/blob/master/program.md): experiment boundaries and recorded outcomes.
- [Anthropic autonomous coding quickstart](https://github.com/anthropics/claude-quickstarts/tree/main/autonomous-coding): explicit session handoff and security model.
- [Meta Agents Research Environments scenario docs](https://github.com/facebookresearch/meta-agents-research-environments/blob/main/docs/foundations/scenarios.rst): distinction between initial state and evaluated behavior.

Artifex is not a conforming Symphony implementation or equivalent to Anthropic's sandboxed demo. Original/inherited code, AI-assisted integration, Aider port and other inspirations are distinguished in [PROVENANCE.md](../PROVENANCE.md). The pinned Fusion development revision remains the reference for the original full workspace.
