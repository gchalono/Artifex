# Contributing

Artifex is an experimental research candidate, not a maintained product with a support
commitment. The most useful contributions right now are the ones that make its claims
easier to check.

## Before you change anything

Run the offline suite first, so you know what green looks like on your machine. Nothing
here needs an API key or paid inference, and no contribution should add a test that does.

```sh
npm ci --ignore-scripts
python -m pip install hypothesis==6.177.1
npm run typecheck && npm run build && npm test
node scripts/offline-eval.mjs
```

One Chromium end-to-end test is quarantined by name in `vitest.config.ts`. Please don't
quietly widen that exclusion to get a green run — if a test fails for you, say so in the
pull request, with the failure.

## What good changes look like here

- **Negative-path tests.** Changes to verdict parsing, checkpoints, budget accounting, or
  delivery should come with a test proving the failure can't silently become an approval.
- **Honest boundaries.** If a mechanism is optional, per-step rather than per-run,
  estimated rather than enforced, or scripted rather than live, the documentation and any
  figure should say so in the same place the mechanism is described.
- **No new live results without the protocol.** The controlled comparison in
  [benchmarks/protocol.md](benchmarks/protocol.md) has gates that come before execution,
  including explicit approval for paid inference. Ad hoc live runs don't belong in the
  evidence tables.
- **Provenance stays intact.** Inherited Fusion code, the Aider adaptation, and AI-assisted
  integration are distinguished in [PROVENANCE.md](PROVENANCE.md). New third-party code
  needs its license and a notice before it lands.

## Safety

Artifex executes shell commands with host permissions and isn't a sandbox. Develop and test
in a disposable environment with trusted repositories and narrowly scoped credentials, and
read [SECURITY.md](SECURITY.md) before running anything live. Report suspected security
issues privately, as that document describes, rather than in a public issue.

## Figures

Diagrams are generated, not drawn by hand in an editor. See
[docs/assets/README.md](docs/assets/README.md) for the design system and how to regenerate
them in both themes.
