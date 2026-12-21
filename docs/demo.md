# Offline walkthrough

Run this in a disposable trusted environment. This is a deterministic scripted-model demonstration, **not** a recording of live autonomous LLM performance.

```sh
npm ci --ignore-scripts
node scripts/offline-eval.mjs --demo
```

The replay shows controller verification failing, subsequent repair, reviewer revision then approval, and delivery to a local Git remote. A separate clone is tested with a frozen acceptance script. No API key or paid inference is required. To exercise failure behavior as well, omit `--demo`.

The README animation is a time-compressed rendering of the [recorded console transcript](../benchmarks/evidence/offline-example.txt), not a fabricated terminal session. To regenerate it, use the optional Pillow dependency and DejaVu Sans Mono font: `python scripts/render-demo.py benchmarks/evidence/offline-example.txt docs/assets/offline-replay.gif`.

[Machine-readable evaluation](../benchmarks/evidence/offline-example.json) · [Case study](case-study.md)
