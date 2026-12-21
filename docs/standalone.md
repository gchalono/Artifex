# Standalone release candidate
This is a source-install candidate, not a published npm package. Requires Node 24, npm, Git, and Python 3 for Python targets. macOS/Linux are intended; only Linux has been exercised in preparation. Windows is not validated.

```sh
npm ci --ignore-scripts
npm run build
npm run smoke:cli
node dist/cli/src/standalone.js run --help
```

The standalone CLI uses Pi directly; no Fusion dashboard, daemon, PostgreSQL, or upstream CLI is required. It disables project extension, skill, prompt-template and context-file loading, and uses in-memory Pi session state. It requires explicit models and a positive budget even on resume. The SDK's model registry and environment credentials are used for built-in providers; custom OpenAI-compatible providers use the `ARTIFEX_PROVIDERS_FILE` environment variable (see examples/providers.example.json). Keys are referenced by environment variable, not stored in the provider file. Remote custom endpoints require HTTPS, with loopback HTTP allowed for local tests. Provider-specific live operation is unverified.

To use live inference (only after reviewing the code, provider availability and pricing):
```sh
node dist/cli/src/standalone.js run \
  --repo ./trusted-local-git-repo \
  --task-file assignment.md \
  --model "$ARTIFEX_MODEL" \
  --verify 'python -m unittest discover -s tests -v' \
  --max-cost-usd "$ARTIFEX_BUDGET" \
  --price-input "$ARTIFEX_INPUT_PRICE" \
  --price-output "$ARTIFEX_OUTPUT_PRICE" \
  --max-output-tokens 4000 \
  --max-duration-minutes 10 \
  --no-browser-review
```

Configure the provider credential beforehand. Costs are estimates, not guaranteed provider ceilings; supply accurate prices including cache/long-context rates when relevant. No remote git operation without --push or --pr. Remote delivery with review disabled is rejected by the standalone entry point. Artifex executes shell commands with host privileges; use a disposable trusted environment, not a production machine. Resume with the original models and explicit budget; preserve ~/.artifex/runs (override ARTIFEX_RUNS_DIR).

## Test coverage
The checked-in engine tests use scripted local OpenAI-compatible servers, real Git and Python. No paid inference needed. The historical Chromium E2E remains quarantined by name, and full browser support is not included in the standalone install. Browser broker tests are still enabled in CI on Linux. Hypothesis tests require the separate Python dependency. Source manifest records original blob hashes, not modified candidate blobs. See [provenance](../PROVENANCE.md).

## Release gates and observed evidence

On Linux during release preparation, a clean locked install, TypeScript typecheck/build, five CLI smoke assertions, 147 non-browser unit tests and two selected real-runtime offline scenarios passed. The two scenarios cover repair/review/delivery to a local Git remote and request-level budget protection. The final pinned production dependency audit reported zero known vulnerabilities at the time of inspection; this is not a security certification.

An earlier broad test pass found six failures in reasoning and compaction assertions; the fake model now explicitly declares reasoning capability and the suite must be rerun before release. Two Unix-domain browser broker tests require sockets unavailable in the local execution environment. No browser support or full-suite success is claimed. The existing Chromium E2E quarantine is preserved; do not exclude additional failing tests to obtain a green result.

Before tagging: verify all offline tests in CI, investigate compaction/reasoning and recovery parity, complete dependency license review and history secret scan, independently review the adapter and delivery boundary, and document any remaining limitations. No new live benchmark has been run. Generate a dependency inventory locally with `npm sbom --sbom-format cyclonedx --omit=dev`; retain the applicable license notices if distributing dependencies.
