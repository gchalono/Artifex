/** Artifex's standalone Pi adapter: no Fusion daemon, registry, or loaded project extensions. */
import { existsSync, mkdirSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { createAgentSession, DefaultResourceLoader, ModelRuntime, SessionManager, SettingsManager, type CreateAgentSessionOptions } from "@earendil-works/pi-coding-agent";
import type { CreateRoleAgentOptions } from "../autonomous-run/agents.js";

interface ProviderFile {
  customProviders?: Array<{ id: string; name?: string; baseUrl: string; apiKeyEnv: string; models: Array<{ id: string; name?: string; contextWindow: number; maxTokens: number; reasoning?: boolean }> }>;
}

export async function createStandaloneSession(options: CreateRoleAgentOptions) {
  if (!options.model) throw new Error("Artifex requires an explicit provider/model for each role (--model or role-specific flags)");
  const dir = join(homedir(), ".artifex");
  mkdirSync(dir, { recursive: true, mode: 0o700 });
  const configPath = process.env.ARTIFEX_PROVIDERS_FILE ?? join(dir, "providers.json");
  const config: ProviderFile = existsSync(configPath) ? JSON.parse(readFileSync(configPath, "utf8")) : {};
  const runtime = await ModelRuntime.create({ authPath: join(dir, "auth.json"), modelsPath: null, allowModelNetwork: false, refreshOnCreate: false });
  const custom = config.customProviders?.find((p) => p.id === options.model!.provider);
  if (custom) {
    const url = new URL(custom.baseUrl);
    if (url.protocol !== "https:" && !(url.protocol === "http:" && ["localhost", "127.0.0.1", "[::1]"].includes(url.hostname))) throw new Error("Custom provider requires HTTPS or loopback HTTP");
    if (url.username || url.password) throw new Error("Do not include credentials in provider URLs");
    if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(custom.apiKeyEnv)) throw new Error("Invalid provider API-key environment variable");
    const key = process.env[custom.apiKeyEnv];
    if (!key) throw new Error("Custom provider credential environment variable is unset");
    runtime.registerProvider(custom.id, { name: custom.name ?? custom.id, api: "openai-completions", baseUrl: custom.baseUrl, apiKey: key,
      models: custom.models.map((m) => ({ id: m.id, name: m.name ?? m.id, reasoning: m.reasoning ?? false, input: ["text"], cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 }, contextWindow: m.contextWindow, maxTokens: m.maxTokens })) });
  }
  const model = runtime.getModel(options.model.provider, options.model.modelId);
  if (!model) throw new Error(`Unknown model: ${options.model.provider}/${options.model.modelId}`);
  const settingsManager = SettingsManager.inMemory();
  const loader = new DefaultResourceLoader({ cwd: options.cwd, agentDir: dir, settingsManager, noExtensions: true, noSkills: true, noPromptTemplates: true, noThemes: true, noContextFiles: true, systemPrompt: options.systemPrompt });
  await loader.reload();
  const tools = options.tools ?? (options.role === "coder" ? "coding" : "readonly");
  return createAgentSession({
    cwd: options.cwd, agentDir: dir, modelRuntime: runtime, model,
    thinkingLevel: (options.thinkingLevel ?? "off") as CreateAgentSessionOptions["thinkingLevel"],
    sessionManager: SessionManager.inMemory(options.cwd), settingsManager, resourceLoader: loader,
    tools: tools === "coding" ? ["read", "bash", "edit", "write", "find", "grep", "ls"] : ["read", "find", "grep", "ls"],
  });
}
