// Turns a stored plan + content into the entry module. Validation happens here so a bad plan fails before any build.
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { RenderError } from "./errors.js";
import { assertSafeContent } from "./href.js";
import { injectImages, loadManifest } from "./stock.js";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SUPPORTED = new Set(JSON.parse(readFileSync(join(root, "src/components/sections/supported.json"), "utf8")));
const SURFACES = new Set(["base", "elevated", "inverse", "accent"]);

export function planSections(plan, content) {
  if (!plan?.pages?.length) throw new RenderError("plan has no pages");
  if (plan.pages.length > 1) throw new RenderError("this renderer build supports single-page plans only");
  const sections = [{ key: "nav", id: plan.nav?.id, surface: "base" }];
  for (const s of plan.pages[0].sections) sections.push({ key: s.key, id: s.id, surface: s.surface ?? "base" });
  sections.push({ key: "footer", id: plan.footer?.id, surface: "base" });
  for (const s of sections) {
    if (!SUPPORTED.has(s.id)) throw new RenderError(`${s.key}: component ${s.id} is not available in this renderer build`);
    if (!SURFACES.has(s.surface)) throw new RenderError(`${s.key}: unknown surface ${s.surface}`);
    if (content?.[s.key] == null) throw new RenderError(`${s.key}: no content`);
  }
  return sections;
}

const EM = /\*([^*\n]+)\*/g;
const unmark = (v) =>
  typeof v === "string" ? v.replace(EM, "$1") : Array.isArray(v) ? v.map(unmark) : v && typeof v === "object" ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, unmark(x)])) : v;

/**
 * `*em*` markup is only parsed by components in a section's own top-level fields (headline, intro, ...), never inside
 * nested list items, nor in `eyebrow`. The copywriter sometimes uses it there anyway, which would print literal asterisks, so
 * strip it from nested values and eyebrows. (The Python copy QA should also flag it; this is the safety net.)
 */
export function stripNestedEmphasis(section) {
  if (!section || typeof section !== "object" || Array.isArray(section)) return section;
  return Object.fromEntries(Object.entries(section).map(([k, v]) => [k, typeof v === "string" ? (k === "eyebrow" ? unmark(v) : v) : unmark(v)]));
}

/** Returns the generated entry.tsx source, the content.json text and the stock files the page uses. */
export function buildEntry({ plan, content, fontImports, stockDir }) {
  const sections = planSections(plan, content);
  assertSafeContent(content);
  const cleaned = Object.fromEntries(sections.map((s) => [s.key, stripNestedEmphasis(content[s.key])]));
  // After validation, so the injected local paths are our own and never reach the href/scheme checks or Python QA.
  const { content: used, used: images } = injectImages({
    content: cleaned,
    order: sections.map((s) => s.key),
    mode: plan.theme?.mode,
    manifest: loadManifest(stockDir),
  });
  const source = `${fontImports}
import "./fonts.css";
import "./styles.css";
import "./tokens.css";
import { createRoot } from "react-dom/client";
import { MotionConfig } from "framer-motion";
import { registry } from "@/components/sections/registry";
import content from "./content.json";
import { startSmoothScroll } from "@/runtime/smoothScroll";

startSmoothScroll();

const sections = ${JSON.stringify(sections)};
const nav = sections[0];
const footer = sections[sections.length - 1];
const body = sections.slice(1, -1);

function Block({ s }) {
  const Component = registry[s.id];
  return <Component content={content[s.key]} surface={s.surface} />;
}

createRoot(document.getElementById("root")).render(
  <MotionConfig reducedMotion="user">
    <Block s={nav} />
    <main className={footer.id === "FOOTER-03" ? "relative z-10 bg-bg" : undefined}>{body.map((s) => <Block key={s.key} s={s} />)}</main>
    <Block s={footer} />
  </MotionConfig>,
);
`;
  return { source, contentJson: JSON.stringify(used), images };
}
