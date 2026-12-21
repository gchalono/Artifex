# Source provenance

This repository is a curated research snapshot, not a replacement for the full Runfusion/Fusion fork.

- Development repository: [gchalono/Fusion](https://github.com/gchalono/Fusion)
- Pinned source: [fcbaebe8fe94e84f68227d0e6b7b826265ab7245](https://github.com/gchalono/Fusion/tree/fcbaebe8fe94e84f68227d0e6b7b826265ab7245)
- Comparison baseline: [main at eb7eef49](https://github.com/gchalono/Fusion/tree/eb7eef49d5a0fe3e84e99be30e8ed9622a694e35). This is a comparison point, not a verified merge base.
- Original upstream: [Runfusion/Fusion](https://github.com/Runfusion/Fusion), MIT, copyright 2026 Runfusion.
- Project lead: Gillan Chalono; AI-assisted implementation and review through Codex and Claude Code. The live target application outputs are distinct from infrastructure developed by supervising agents.

| Area | Origin |
| --- | --- |
| Agent providers, tools, Pi session runtime, dashboard and upstream orchestrator | Inherited, not a new Artifex invention; full workspace is not distributed here. |
| Standalone CLI and pipeline | Project extension integrating inherited runtime; see the pinned source paths. |
| Behavioral verification | [PR 1](https://github.com/gchalono/Fusion/pull/1); Python differential checks, third-party parse fixture and Hypothesis. |
| Operator tradeoffs | [PR 2](https://github.com/gchalono/Fusion/pull/2); LangGraph-inspired control pattern. |
| Adaptive reasoning | [PR 3](https://github.com/gchalono/Fusion/pull/3). |
| Browser review | [PR 4](https://github.com/gchalono/Fusion/pull/4); existing agent-browser/Chromium, OpenHands-inspired pattern. |
| Repository map | [PR 5](https://github.com/gchalono/Fusion/pull/5); Aider Apache-2.0 port, with project-specific adaptation. |
| Compaction integration | [PR 6](https://github.com/gchalono/Fusion/pull/6); leverages Pi's existing compactor. |
| Crash recovery | [PR 7](https://github.com/gchalono/Fusion/pull/7); step replay and spending state. |
| Budget refusal retry | [PR 8](https://github.com/gchalono/Fusion/pull/8); classifier compatibility fix. |

The original snapshot preserved Git blob hashes and paths. The standalone candidate modifies a subset of those files; the manifest is the historical baseline, not an integrity checksum for this branch. See [snapshot manifest](SOURCE_MANIFEST.json). Original authorship and commit history remain available in Fusion. This repository deliberately excludes full upstream history, unrelated services and packaging, raw run logs, credentials, and experimental ledger artifacts. The standalone candidate adds a direct Pi SDK adapter, explicit CLI entry point, locked dependency closure, provider example, CI and smoke checks. These are new AI-assisted integration work, not upstream Fusion features. The process supervisor and logger are inherited verbatim from the pinned Fusion revision, under the existing MIT notice. The root MIT and third-party notices are preserved from the pinned source; the parse fixture license remains with the fixture. Dependency license metadata is recorded in the lockfile; a complete license obligation review and historic secret audit remain release gates.

The presentation follow-up adds a new standalone replay driver, separate calculator acceptance checks, a captured scripted transcript and a time-compressed GIF renderer. These are Artifex integration/evaluation additions developed with Codex, using the pre-existing Fusion scenario fixture; they are not new model research. The fixture's threshold-compaction context size is corrected to match its documented test intent. No upstream code was copied from the reference repositories reviewed for presentation (Karpathy's autoresearch/nanochat, OpenAI Symphony, Boris Cherny's json-schema-to-typescript, CodexBar, and Meta's evaluation repositories).

The benchmark-methodology follow-up adds the proposed paired experiment protocol, manifest and record contract, and a dependency-free offline schedule/scoring tool with synthetic tests. These are new AI-assisted Artifex evaluation infrastructure; methodological references are linked in the protocol, and no benchmark source code was copied. No new live benchmark observations were produced.
