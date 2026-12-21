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

On Linux during release preparation, a clean locked install, TypeScript typecheck/build, five CLI smoke assertions, 147 non-browser unit tests and two selected real-runtime offline scenarios passed. The two scenarios cover repair/review/delivery to a local Git remote and request-level budget protection. A manual inspection of the pinned production dependencies found zero known vulnerabilities at that time; the CI step itself only fails on high or critical advisories, so a green step does not by itself prove zero. Neither is a security certification.

A final broad local run at source-install candidate commit `fc99009721f1d4f94d7e55b017d5a65acc063f75` reported **219 passed, 4 failed (223 executed)**. The four failures were a compaction-event assertion, a permitted-difference parse acceptance assertion, and two browser broker tests with local Unix-domain socket EPERM. The existing Chromium E2E quarantine is excluded from that count. Earlier reasoning failures no longer appeared after declaring reasoning capability on the fake model; do not interpret the latest run as green. No additional tests were excluded to achieve these counts. The [hosted GitHub Actions run](https://github.com/gchalono/Artifex/actions/runs/50733573522) for that same commit passed 222/223 tests, including both socket tests and the parse differential; only the compaction-event assertion failed.

The follow-up presentation commit corrects the threshold-compaction fixture to advertise the documented 128,000-token context window (previously 64,000, producing an overflow event instead). The original assertion and all spending/anchor checks remain intact; the targeted test passed after this change. The [follow-up hosted CI](https://github.com/gchalono/Artifex/actions/runs/50735022896) at commit `719da819424017febb4e230422b9ad8bf9dcd6a4` passed all 223 tests (12 files, existing Chromium E2E quarantine excluded), all three scripted replay scenarios, typecheck, build, CLI smoke and the production dependency audit.

The enabled offline suite has since passed in hosted CI (223/223, one quarantine excluded). Before tagging: investigate compaction/reasoning and recovery parity, complete dependency license review and history secret scan, independently review the adapter and delivery boundary, and document any remaining limitations. No new live benchmark has been run. Generate a dependency inventory locally with `npm sbom --sbom-format cyclonedx --omit=dev`; retain the applicable license notices if distributing dependencies.
