#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, realpathSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { assemblePrompt, planSchema, projectPlan } from "./plan.mjs";

const model = "claude-sonnet-5-5";
const sandbox = "/usr/bin/sandbox-exec";
const config = JSON.parse(readFileSync(new URL("claude-host.json", import.meta.url), "utf8"));

function subpaths(paths) {
  return [...new Set(paths)].map((path) => `(subpath ${JSON.stringify(path)})`).join(" ");
}

// The request names a response schema, and this CLI has no other way to receive it.
function planPrompt(runnerPrompt) {
  return [
    assemblePrompt(runnerPrompt),
    "Reply with one JSON object matching this response schema and no other text:",
    JSON.stringify(planSchema),
  ].join("\n\n");
}

function run() {
  const scratch = mkdtempSync(join(tmpdir(), "coordinate-claude-"));
  try {
    // Keychain login requires the real macOS user. The outer runtime records its
    // opt-out; this inner profile protects the repository, held-out inputs,
    // assistant state, and host writes while the no-tools CLI is running.
    const profile = [
      "(version 1)",
      "(allow default)",
      `(deny file-read* file-write* ${subpaths(config.withheld)})`,
      "(deny file-write*)",
      `(allow file-write* ${subpaths([scratch, realpathSync(scratch)])})`,
    ].join("\n");
    const environment = Object.fromEntries(Object.entries(process.env).filter(([key]) =>
      !key.startsWith("ANTHROPIC_") && !key.startsWith("CLAUDE_CODE_USE_") && key !== "CLAUDECODE"));
    environment.HOME = config.home;
    environment.TMPDIR = scratch;
    delete environment.CLAUDE_CONFIG_DIR;
    const verifyLogin = process.argv.includes("--verify-login");
    const input = verifyLogin ? "" : planPrompt(readFileSync(0, "utf8"));
    const args = verifyLogin ? ["auth", "status", "--json"] : [
      "--print", "--output-format", "json", "--model", model, "--effort", "medium",
      "--safe-mode", "--restricted", "--tools", "", "--strict-mcp-config",
      "--setting-sources", "", "--no-session-persistence",
      "--json-schema", JSON.stringify(planSchema),
    ];
    const child = spawnSync(sandbox, ["-p", profile, config.claude, ...args], {
      cwd: scratch,
      env: environment,
      input,
      encoding: "utf8",
      maxBuffer: 4 * 1024 * 1024,
      killSignal: "SIGKILL",
      timeout: verifyLogin ? 10000 : 174000,
    });
    if (child.error) throw child.error;
    if (child.stderr) process.stderr.write(child.stderr);
    const reply = JSON.parse(child.stdout);
    if (verifyLogin) {
      if (child.status !== 0 || !reply.loggedIn || reply.authMethod !== "claude.ai") {
        throw new Error("Claude subscription login is unavailable inside the lab sandbox");
      }
      process.stdout.write("Claude subscription login available.\n");
      return;
    }
    if (child.status !== 0 || reply.is_error) {
      if (typeof reply.result === "string") process.stderr.write(`${reply.result}\n`);
      throw new Error(`Claude planning exited with status ${child.status}`);
    }
    if (typeof reply.result !== "string" || !Object.hasOwn(reply.modelUsage ?? {}, model)) {
      throw new Error("Claude did not return a response with the pinned Sonnet model");
    }
    // The CLI validates structured output against the schema; free text stays the fallback.
    const text = reply.structured_output === undefined ? reply.result : JSON.stringify(reply.structured_output);
    reply.result = JSON.stringify({ ...projectPlan(text), transportAttempts: 1 });
    process.stdout.write(`${JSON.stringify(reply)}\n`);
  } finally {
    rmSync(scratch, { recursive: true, force: true });
  }
}

run();
