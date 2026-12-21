#!/usr/bin/env node
// Disable optional SDK telemetry and update checks before importing the runtime.
process.env.PI_SKIP_VERSION_CHECK = "1";
process.env.PI_TELEMETRY = "0";
const [command, ...args] = process.argv.slice(2);
if (command === "--version" || command === "-v") {
  console.log("Artifex 0.1.0-alpha.1");
} else if (!command || command === "--help" || command === "-h") {
  console.log("Artifex — verification-first coding orchestration\nUsage: artifex run [options]\nSee artifex run --help for details. Trusted repositories only; host commands execute with your permissions.");
} else if (command === "run") {
  try {
    const { parseRunArgs, runRunCommand } = await import("./commands/run.js");
    const parsed = parseRunArgs(args);
    if (parsed.options && !parsed.error && !parsed.help) {
      const { models, budget, push, pr, skipReview, maxReviewRounds } = parsed.options;
      if (!models?.planner || !models?.coder || !models?.reviewer) throw new Error("Specify --model or all three role models (also on resume).");
      if (!budget || budget.maxCostUsd <= 0) throw new Error("An explicit positive --max-cost-usd and input/output prices are required.");
      if ((push || pr) && (skipReview || maxReviewRounds === 0)) throw new Error("Remote delivery requires an enabled review gate.");
      console.error("Trusted repositories only: commands execute with your host permissions.");
    }
    process.exitCode = await runRunCommand(args);
  } catch (error) {
    console.error(error instanceof Error ? error.message : String(error));
    process.exitCode = 1;
  }
} else {
  console.error("Unknown command. Run artifex --help.");
  process.exitCode = 2;
}
