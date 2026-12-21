# Security policy and limitations

**Experimental research preview, not a sandbox or production service.** Do not execute untrusted repositories with personal, production or broad GitHub credentials present. Source files and planner-supplied commands may lead to shell execution with host permissions. Browser localhost restrictions and virtualenvs are not host isolation. Use a disposable low-privilege VM/container, narrow scoped credentials, no personal home mounts, and explicit remote-delivery opt-in.

Guarded cost reservations depend on caller-supplied price assumptions and provider usage. They are not a provider-enforced billing ceiling. Agent approval is not a security or correctness guarantee.

The snapshot intentionally excludes private run directories, ledger artifacts, raw logs, screenshots and inherited automated release workflows. Selected public source files were checked for common credential patterns before export. This limited pattern check is not a comprehensive secret scan, vulnerability audit, or third-party license certification. The candidate adds a read-only CI workflow with no provider credentials or publishing step. Hosted CI has since passed the enabled offline suite (223/223 tests, with the inherited Chromium end-to-end test quarantined by name) at the commit recorded in [docs/benchmarks.md](docs/benchmarks.md). Full-history scanning and license review remain release gates.

For suspected security issues, use GitHub's private vulnerability reporting if enabled or contact the project maintainer privately via a channel listed on their GitHub profile. Do not post credentials or exploitation details publicly. Rotate exposed credentials promptly.
