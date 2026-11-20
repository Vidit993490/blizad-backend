// design-library-v2 · font loading for Style DNA plans. Integration: in render/build.js use
//   const fonts = plan?.style?.type ? fontsForTypePair(plan.style.type) : fontsFor(plan?.archetype, plan?.theme?.font_pair);
// and copy design-library-v2/library/typepairs.json to src/lib/typepairs.json.
import { existsSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { RenderError } from "./errors.js";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const typePairs = JSON.parse(readFileSync(join(root, "src/lib/typepairs.json"), "utf8"));

/** One font role -> { family, imports[] }. Variable packages import the package root; static ones import per-weight CSS files that exist. */
function role(font, weights, italic) {
  const dir = join(root, "node_modules", font.pkg);
  if (!existsSync(dir)) throw new RenderError(`font package ${font.pkg} is not installed (see design-library-v2/library/font-packages.txt)`);
  if (font.pkg.startsWith("@fontsource-variable/")) return { family: `${font.family} Variable`, imports: [font.pkg] };
  const files = [...new Set(["400", ...weights])].flatMap((w) => [`${w}.css`, ...(italic ? [`${w}-italic.css`] : [])]);
  const imports = files.filter((f) => existsSync(join(dir, f))).map((f) => `${font.pkg}/${f}`);
  if (!imports.length) throw new RenderError(`font package ${font.pkg} has none of ${files.join(", ")}`);
  return { family: font.family, imports };
}

export function fontsForTypePair(id) {
  const t = typePairs[id];
  if (!t) throw new RenderError(`unknown type pair ${id}`);
  const picked = {
    display: role(t.display, t.display.weights ?? [], false),
    body: role(t.body, ["500", "700"], false),
    mono: role(t.mono, [], false),
    serif: role(t.serif, [], true),
  };
  const imports = [...new Set(Object.values(picked).flatMap((f) => f.imports))].map((p) => `import "${p}";`).join("\n");
  const vars = Object.entries(picked).map(([r, f]) => `  --ff-${r}: "${f.family}";`).join("\n");
  return { imports, css: `:root {\n${vars}\n}\n` };
}
