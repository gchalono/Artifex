# Controlled evaluation protocol — proposed v1

**Status:** protocol and offline analysis implemented; matched baseline, held-out tasks, grader infrastructure and live execution pending. No comparative results.

## Methodological precedents

| Public work | Practice adopted | Boundary |
|---|---|---|
| [Karpathy: autoresearch](https://github.com/karpathy/autoresearch) / [nanochat](https://github.com/karpathy/nanochat) | Fixed metric and resource envelope; exact commands, commit references and retained experiment history | Training speed is not coding-agent correctness. |
| [Anthropic: Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | Outcome-based graders, multiple trials, separate traces from ground truth | A reviewer verdict is a signal, not an independent test. |
| [Meta: E2E-SWE](https://github.com/facebookresearch/E2E-SWE) | Hidden acceptance tests in fresh isolated environments; independently evaluate final artifacts | Artifex has not run E2E-SWE. |
| [Meta: GAIA2](https://huggingface.co/datasets/meta-agents-research-environments/gaia2) | Separate validation and held-out sets; retain traces and resource measurements | These are design references, not comparable scores. |
| [OpenAI: SWE-bench Verified limitations](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) | Audit test validity and contamination; do not treat public tasks as unseen | No SWE-bench Verified or Pro score is claimed. |

## Question and experimental units

Does the complete orchestrator improve externally verified task achievement relative to a single coder using the same model, tools and resource ceiling? Measure the total system, including planner/reviewer overhead. Unit: one independently initialized attempt on one task by one configuration. Pair configurations by task and repetition.

Pilot proposal: eight independent tasks × two arms × three repetitions = 48 planned attempts; use the pilot to check feasibility and refine the next protocol, not establish broad superiority. A later separately frozen evaluation should target 20–50 or more independent tasks, with repetitions and sample size justified before evaluation. Do not reuse pilot tasks as confirmatory holdouts.

Candidate strata: small greenfield service, brownfield behavioral extension, regression fix, parser edge case, concurrency, persistence, CLI compatibility, and an additional integration task. Browser tasks are eligible only after the browser environment is reliably isolated. Avoid duplicate or near-duplicate tasks and previous development examples. Public tasks can calibrate the development harness; contamination status of any public example is unknown.

## Freeze before executing

1. Pin task ID, starting Git commit, exact brief, external verifier, test environment image or reproducible dependency lock, permitted paths/tools, and resource limits. Hash immutable artifacts. Archive the actual files in evaluator-controlled storage, not only their hashes.
2. Independently validate each verifier: a known-good reference solution passes, the original defect or missing feature fails, and targeted incorrect variants fail. Check that alternate correct implementations are accepted. Document the oracle and exclusions before model exposure; invalidate a flawed task symmetrically with an auditable amendment, never silently remove it.
3. Freeze both implementations, model provider/version (actual identifier if exposed), tool policy, effective reasoning and sampling parameters, pricing assumptions, time and dollar limits. Pin runtime and dependencies. Use the same user-facing brief and available visible test commands. Log provider drift and actual configuration. Model nondeterminism is expected.
4. Generate seeded paired randomized order with the schedule command. Preserve every planned slot. Run from fresh clones, without conversational history, prior generated patches or shared writable state. Avoid concurrent trials if resource contention would distort latency.
5. Preregister analysis and report path. Obtain separate approval for total inference reservations before executing. At a per-attempt cap B, the pilot can reserve up to 48 × B, plus explicitly authorized overhead if any; this is not provider-enforced and is not an approval.

## Matched arms

- **Single coder:** one coding role using the same underlying runtime, model, tool policy, visible verification command, budget and time limit; no Artifex planner, reviewer or differential gate. Implement this runner independently. Artifex with review disabled is not this baseline because other orchestration remains.
- **Artifex:** planner, coder, controller gates, independent review and normal convergence. Charge all roles, summaries, retries, failures and provider requests to the same cap. Fix effective reasoning policy for the primary comparison; changing escalation or model is a separate experiment.

Both arms are evaluated on candidate artifacts, not on PR delivery. Remote pushes/PR creation are disabled for benchmark runs. Test separately that each arm has comparable access, cancellation and resource accounting. Component ablations (review, differential checks, repository mapping) are separate predeclared comparisons, not interchangeable baselines.

## Independent grading and isolation

Candidate workspaces contain the task brief and permitted visible tests, but never private fixtures, verifier source, reference patches, test secrets or traces from other trials. The independent runner captures the final immutable candidate commit or snapshot even for failed, rejected or timed-out runs, if one exists. Grade it in a fresh isolated, credential-free environment using the frozen external verifier. Do not use candidate-controlled dependencies or test commands unless the verifier validates them; bound execution, deny network and prevent candidate writes to evaluator assets. The model-facing environment may need a narrowly allowed inference endpoint, not evaluator access. Harden and test these boundaries before any live run.

Grade pass/fail only when the independent verifier actually completes; otherwise record not_run/error. A pipeline approval, code diff or persuasive reviewer transcript is never enough. Save grader logs, verifier version, candidate hash and evidence hash. The scorer checks record consistency, not the truth of the submitted logs or actual isolation. Independently audit artifacts before publishing.

## Endpoints and analysis

Primary endpoint: fraction of **all planned attempts** with an externally passing candidate, averaged over tasks with equal repetitions. The comparison is the mean paired per-task difference (Artifex minus single coder). Report actual counts and an attempted-only rate as context; unknown grades and unstarted slots are non-successes in the primary denominator, not proof of defective code. Include the upper bound if all unknowns passed. An incomplete experiment is descriptive only, not evidence of superiority.

Secondary: pipeline-approved and externally passing fraction; false approvals among graded approvals and per all planned slots; unknown approval grades; externally passing candidates not approved; termination/failure class; estimated cost including failed runs; elapsed time and model calls. Report raw per-attempt values and summaries, including missing data. Never impute missing cost to zero; cost per external pass is undefined if there are no passes or any attempted cost is missing. Report latency distribution for attempted runs with missing counts, not only successes. Distinguish estimates from actual bills.

The offline scorer computes a seeded 5,000-resample task-cluster bootstrap interval over paired task differences when at least two tasks exist; it is descriptive, especially with few tasks, and cannot establish population representativeness. No best-of-k selection or pass@k claim. A later reliability measure (all k repetitions pass) must be preregistered separately.

## Report and release

Publish the manifest, planned schedule, complete attempt ledger, score output, exact code/runtime revisions, commands, acceptance evidence and redacted traces (or explain any withheld artifact). Keep hidden tests private until that benchmark is retired; disclose hashes and independent review now. Include failure taxonomy, incomplete attempts, model/date/pricing, task-level paired outcomes and cost/latency tradeoffs. Do not compare results across different models, graders or task suites as if interchangeable. Distinguish scripted regression, retrospective Fusion evidence and live Artifex outcomes. No leaderboard claim without an appropriate common protocol.

Execution gates: validated baseline and external harness; reference/mutant checks; benchmark isolation and credential audit; clean source candidate/offline verification; explicit paid-run approval. None is waived by the presence of the analyzer.
