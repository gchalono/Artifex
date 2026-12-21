import { defineConfig } from "vitest/config";
export default defineConfig({
  test: {
    include: ["packages/**/*.test.ts"],
    exclude: ["**/node_modules/**", "**/dist/**", "**/autonomous-run-browser.e2e.slow.test.ts"],
    testTimeout: 240_000,
    maxWorkers: 2,
    env: { PI_SKIP_VERSION_CHECK: "1", PI_TELEMETRY: "0" },
  },
});
