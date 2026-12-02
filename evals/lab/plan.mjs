import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";

export function assemblePrompt(runnerPrompt) {
  const root = resolve("skills/coordinate");
  const sourceFiles = [
    "SKILL.md", "references/planning.md", "references/runtimes.md", "references/recovery.md",
    "references/delivery.md", "../../profiles/default.toml",
  ];
  const source = sourceFiles.map((name) => `<artifact path="${name}">\n${readFileSync(join(root, name), "utf8")}\n</artifact>`).join("\n");
  const separator = "\n----- request -----\n";
  const requestStart = runnerPrompt.indexOf(separator);
  if (requestStart < 0) throw new Error("Expected the skill runner's request separator");
  const request = runnerPrompt.slice(requestStart + separator.length);
  return [
    "Follow the supplied skill and references. The lab provides their exact current bytes.",
    source,
    request,
  ].join("\n\n");
}
