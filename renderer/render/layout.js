// Fonts and the HTML shell. The font pair index was already chosen by the Python pipeline; this only maps it to packages.
import { existsSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { RenderError } from "./errors.js";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const fontPairs = JSON.parse(readFileSync(join(root, "src/lib/fontpairs.json"), "utf8"));

// Families that fontsource only ships as static files (no variable package). They need explicit weight imports.
const STATIC_ONLY = new Set(["Anton", "Archivo_Black", "Instrument_Serif"]);

/** pack font id -> fontsource package, CSS family and the CSS files to import. `weights` only matters for static fonts. */
function toPackage(id, weights = ["400"], italic = false) {
  const slug = id.toLowerCase().replaceAll("_", "-");
  if (STATIC_ONLY.has(id)) {
    const pkg = `@fontsource/${slug}`;
    const files = weights.flatMap((w) => (italic ? [`${w}.css`, `${w}-italic.css`] : [`${w}.css`]));
    return { pkg, family: id.replaceAll("_", " "), imports: files.map((f) => `${pkg}/${f}`) };
  }
  const pkg = `@fontsource-variable/${slug}`;
  return { pkg, family: `${id.replaceAll("_", " ")} Variable`, imports: [pkg] };
}

export function fontsFor(archetype, fontPair) {
  const pair = fontPairs[archetype]?.[fontPair];
  if (!pair) throw new RenderError(`no font pair ${fontPair} for archetype ${archetype}`);
  const picked = {
    display: toPackage(pair.display, pair.displayWeights),
    body: toPackage(pair.body),
    mono: toPackage(pair.mono),
    ...(pair.serif ? { serif: toPackage(pair.serif, ["400"], true) } : {}),
  };
  for (const f of Object.values(picked)) {
    if (!existsSync(join(root, "node_modules", f.pkg))) throw new RenderError(`font package ${f.pkg} is not installed`);
  }
  const imports = [...new Set(Object.values(picked).flatMap((f) => f.imports))].map((p) => `import "${p}";`).join("\n");
  const vars = Object.entries(picked).map(([role, f]) => `  --ff-${role}: "${f.family}";`).join("\n");
  return { imports, css: `:root {\n${vars}\n}\n` };
}

const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

export function indexHtml(title) {
  return `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>${escapeHtml(title).slice(0, 120)}</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./entry.tsx"></script>
  </body>
</html>
`;
}
