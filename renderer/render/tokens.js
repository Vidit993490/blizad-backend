// Writes wb_versions.tokens out verbatim as a :root block. No colour or seed logic lives here:
// api/app/pipeline/tokens.py is the only owner of those rules.
import { RenderError } from "./errors.js";

const KEY = /^[a-z][a-z0-9-]*$/;
// Token values are hex, lengths, numbers, clamp()/var() expressions. Nothing that can close a rule or a <style> tag.
const VALUE = /^[A-Za-z0-9#%.,()\s+\-*/_"']*$/;

export function tokensToCss(tokens) {
  if (!tokens || typeof tokens !== "object" || Array.isArray(tokens)) throw new RenderError("tokens: expected an object");
  const lines = Object.entries(tokens).map(([key, value]) => {
    if (!KEY.test(key)) throw new RenderError(`tokens: bad name "${key}"`);
    if (typeof value !== "string" || !VALUE.test(value) || value.length > 120) throw new RenderError(`tokens: bad value for "${key}"`);
    return `  --${key}: ${value};`;
  });
  return `:root {\n${lines.join("\n")}\n}\n`;
}
