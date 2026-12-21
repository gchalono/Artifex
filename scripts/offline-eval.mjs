/** Replay real controller paths using a scripted local model; no provider credentials. */
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { performance } from "node:perf_hooks";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const fixture = "packages/engine/src/autonomous-run/__tests__/fixtures/e2e-driver.ts";
const acceptance = "scripts/acceptance-calculator.py";
const sha = (p) => createHash("sha256").update(readFileSync(join(root, p))).digest("hex");
const modes = ["happy", "budget", "repair-exhausted"];
const args = process.argv.slice(2);
const scenarios = args.includes("--demo") ? ["happy"] : modes;
const outputIndex = args.indexOf("--json");
if (args.some((a, i) => a !== "--demo" && a !== "--json" && (outputIndex === -1 || i !== outputIndex + 1))
    || (outputIndex !== -1 && !args[outputIndex + 1])) {
  throw new Error("Usage: node scripts/offline-eval.mjs [--demo] [--json FILE]");
}
const failures = [];
const results = [];
const note = (line) => console.log(line);
function run(cmd, argv, env, cwd = root) {
  const r = spawnSync(cmd, argv, { cwd, env, encoding: "utf8", timeout: 240_000, maxBuffer: 16 * 1024 * 1024 });
  if (r.error || r.status !== 0) throw new Error(`${cmd} failed: ${r.error?.code ?? r.status ?? r.signal}`);
  return r.stdout;
}
function assert(ok, label) {
  if (!ok) throw new Error(label);
}
note("ARTIFEX / OFFLINE EVALUATION");
note("Scripted local model | real Git, Python and Pi runtime | no paid inference");
for (const scenario of scenarios) {
  const scratch = mkdtempSync(join(tmpdir(), "artifex-eval-"));
  const home = join(scratch, "home");
  mkdirSync(home);
  // Explicit allowlist: no provider keys, Git tokens, personal config, or proxies.
  const env = { PATH: process.env.PATH, HOME: home, USERPROFILE: home,
    LANG: "C.UTF-8", GIT_CONFIG_NOSYSTEM: "1", GIT_CONFIG_GLOBAL: join(home, ".gitconfig"),
    GIT_TERMINAL_PROMPT: "0", FUSION_QUIET: "1", PI_SKIP_VERSION_CHECK: "1", PI_TELEMETRY: "0" };
  const start = performance.now();
  let record = { scenario, status: "fail", outcome: null, requestCount: null, verification: [], review: [], externalAcceptance: "not_run", delivered: false, elapsedMs: null };
  note(`\n> ${scenario}`);
  try {
    const stdout = run(process.execPath, ["--import", "tsx", join(root, fixture), scenario, scratch], env, join(root, "packages/engine"));
    const line = stdout.split("\n").find((l) => l.startsWith("E2E_RESULT "));
    assert(line, "missing scripted result");
    const r = JSON.parse(line.slice("E2E_RESULT ".length));
    record = { ...record, outcome: r.state.outcome, requestCount: r.requestCount,
      verification: r.state.verifications.map(v => Boolean(v.passed)),
      review: r.state.reviews.map(v => v.verdict), delivered: Boolean(r.state.pushed) };
    if (scenario === "happy") {
      note(`Controller test gates: ${record.verification.map(v => v ? "PASS" : "FAIL").join(" -> ")}`);
      note(`Reviewer decisions: ${record.review.join(" -> ")}`);
      assert(record.outcome === "success" && record.delivered, "delivery expected");
      assert(JSON.stringify(record.verification) === "[false,true,true]", "repair sequence changed");
      assert(JSON.stringify(record.review) === '["revise","approve"]', "review sequence changed");
      assert(r.state.budget.reservations === r.requestCount && r.state.budget.settled === r.requestCount && r.state.budget.pendingUsd === 0, "budget not settled");
      const fresh = join(scratch, "independent");
      run("git", ["clone", "-q", "--branch", r.state.workspace.branch, join(scratch, "remote.git"), fresh], env);
      const files = run("git", ["ls-files"], env, fresh).trim().split("\n").sort();
      assert(JSON.stringify(files) === '["README.md","calc.py","test_calc.py"]', "unexpected delivered file");
      const independent = run("python3", ["-I", "-B", join(root, acceptance), fresh], env).trim();
      record.externalAcceptance = "pass";
      note(independent);
      note("Delivery: verified fresh clone from local Git remote");
    } else {
      assert(record.outcome === (scenario === "budget" ? "budget_exhausted" : "failed"), "unexpected terminal outcome");
      assert(!record.delivered && JSON.stringify(r.remoteBranches) === '["main"]', "unexpected delivery");
      if (scenario === "budget") assert(r.requestCount === 1 && r.state.budget.refused === 1, "budget refusal transport invariant failed");
      note(`Controller outcome: ${record.outcome}; remote branch unchanged`);
    }
    record.status = "pass";
  } catch (error) {
    failures.push(scenario);
    record.failure = String(error.message).slice(0, 200);
    note(`FAIL: ${record.failure}`);
  } finally {
    record.elapsedMs = Math.round(performance.now() - start);
    results.push(record);
    note(`${record.status.toUpperCase()} | ${record.requestCount ?? "unknown"} scripted requests | ${record.elapsedMs} ms`);
    rmSync(scratch, { recursive: true, force: true });
  }
}
const summary = { schemaVersion: 1, kind: "scripted-controller-evaluation", node: process.version,
  platform: process.platform, inputHashes: { fixture: sha(fixture), acceptance: sha(acceptance), lockfile: sha("package-lock.json"), runner: sha("scripts/offline-eval.mjs") },
  realInferenceCostUsd: 0, results };
note(`\n${results.length - failures.length}/${results.length} scenarios passed (not a live-model benchmark).`);
if (outputIndex >= 0) writeFileSync(resolve(args[outputIndex + 1]), JSON.stringify(summary, null, 2) + "\n");
if (failures.length) process.exitCode = 1;
