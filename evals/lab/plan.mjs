import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";

export const planSchema = {
  type: "object",
  properties: {
    cases: {
      type: "array",
      items: {
        type: "object",
        properties: {
          id: { type: "string" },
          actions: { type: "array", items: { type: "string" } },
          note: { type: "string" },
        },
        required: ["id", "actions", "note"],
        additionalProperties: false,
      },
    },
  },
  required: ["cases"],
  additionalProperties: false,
};

export function projectPlan(reply) {
  let plan;
  const text = reply.trim();
  const fenced = /^\x60\x60\x60(?:json)?\s*([\s\S]*?)\s*\x60\x60\x60$/.exec(text);
  try {
    plan = JSON.parse(fenced?.[1] ?? text);
  } catch (error) {
    if (!(error instanceof SyntaxError)) throw error;
  }
  const validCase = (item) => item !== null && typeof item === "object" && typeof item.id === "string"
    && Array.isArray(item.actions) && item.actions.every((action) => typeof action === "string")
    && typeof item.note === "string";
  if (!Array.isArray(plan?.cases) || !plan.cases.every(validCase)) {
    return { planCount: 0, actions: {}, duplicateCase: false, caseCount: 0, rawReply: reply };
  }
  const actions = Object.create(null);
  const notes = Object.create(null);
  let duplicateCase = false;
  for (const item of plan.cases) {
    duplicateCase ||= Object.hasOwn(actions, item.id);
    actions[item.id] = item.actions;
    notes[item.id] = item.note;
  }
  return { planCount: 1, actions, notes, duplicateCase, caseCount: Object.keys(actions).length };
}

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
