// Fills empty image slots with pre-downloaded stock images chosen by aesthetic. Runs after validation and QA, on the
// Node side, so the Python pipeline (which flags image URLs it did not ask for) never sees these.
//
// Rule of thumb: a wrong photo is worse than a gradient. A slot only gets an image when the words in its alt and
// image_prompt match the image's tags with enough EVIDENCE. Evidence is weighted by rarity across the library:
// a word that is tagged on one or two images ("sourdough", "dentist") is strong; a word tagged on many ("office",
// "design", "modern") is weak and can only help in combination. Below the threshold the slot keeps its gradient.
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
export const STOCK_DIR = join(root, "stock");
export const STOCK_URL_BASE = "./assets/stock";

const SAFE_FILE = /^[a-z0-9][a-z0-9._-]*\.webp$/;
const MODES = new Set(["dark", "light", "any"]);
// Words that describe how a photo is shot or composed, or that say nothing about the subject. Never evidence.
const STOP = new Set((
  "the and with for from into that this your their over under high low near beside behind front back side top bottom " +
  "soft natural clean light dark mood style editorial photo image shot view close closeup up premium refined calm warm cool " +
  "bright sunlit sunlight daylight morning evening soft smooth subtle modern minimal casual playful focused smiling happy " +
  "table tables wooden counter small large people person group team friends staff outdoor indoor outside inside background " +
  "scene setting shallow depth field detail details arranged placed neatly rustic cozy elegant simple fresh real genuine " +
  "composition angle overhead aerial wide frame lighting colour color palette tone texture surface hand hands holding " +
  // colours and vague tech words describe a look, not a subject (they used to match paper for "white bottles", code for "mobile app")
  "white black blue green red pink purple orange yellow brown grey gray teal beige golden gold silver " +
  "tech technology digital app apps design designed new updated look looks branded branding " +
  // mood and vague-category words: they said "dentist" gets a spa for "care", a wedding for "cinematic"
  "care business cinematic romantic candid"
).split(/\s+/));
/** Total evidence must reach this fraction of ln(library size): roughly two moderately rare words, or one very rare. */
const MIN_SCORE_FACTOR = 0.6;
/** ...and at least this many DIFFERENT slot words must match. One coincidental word ("hands", "glass") is not evidence. */
const MIN_MATCHING_WORDS = 2;
/** ...and at least one of them must be SPECIFIC: tagged on only a handful of images (about 6% of the library, at least 2).
 * Generic words ("white", "design", "app") can corroborate a match but can never be the reason for one. */
const SPECIFIC_SHARE = 0.06;

export function loadManifest(dir = STOCK_DIR) {
  const file = join(dir, "manifest.json");
  if (!existsSync(file)) return { images: [] };
  const manifest = JSON.parse(readFileSync(file, "utf8"));
  if (!Array.isArray(manifest.images)) throw new Error("stock manifest: `images` must be an array");
  for (const img of manifest.images) {
    if (!SAFE_FILE.test(img.file ?? "")) throw new Error(`stock manifest: unsafe or non-webp file name ${JSON.stringify(img.file)}`);
    if (!Array.isArray(img.tags) || !img.tags.length) throw new Error(`stock manifest: ${img.file} has no tags`);
    if (!MODES.has(img.mode ?? "any")) throw new Error(`stock manifest: ${img.file} has bad mode ${img.mode}`);
  }
  return manifest;
}

const words = (text) => String(text ?? "").toLowerCase().split(/[^a-z0-9]+/).filter((w) => w.length > 2 && !STOP.has(w));
/** Simple inflections of a word, so "bottles" meets "bottle", "pastries" meets "pastry", "boxes" meets "box". */
function forms(word) {
  const f = new Set([word]);
  if (word.length > 4) {
    if (word.endsWith("ies")) f.add(`${word.slice(0, -3)}y`);
    if (word.endsWith("es")) f.add(word.slice(0, -2));
    if (word.endsWith("s")) f.add(word.slice(0, -1));
    if (word.endsWith("ing")) { f.add(word.slice(0, -3)); f.add(`${word.slice(0, -3)}e`); }
    if (word.endsWith("ed")) { f.add(word.slice(0, -2)); f.add(word.slice(0, -1)); }
  }
  return f;
}
const meets = (a, b) => [...a].some((x) => b.has(x));
/** One key per idea: inflections of the same word share it ("screened" and "screening" both give "screen"). */
const rootOf = (word) => [...forms(word)].reduce((a, b) => (b.length < a.length ? b : a));
const tieBreak = (path, file) => createHash("sha1").update(`${path}|${file}`).digest("hex");

function isSlot(v) {
  return v && typeof v === "object" && !Array.isArray(v) && typeof v.alt === "string" && ("image_prompt" in v || "src" in v);
}

const indexes = new WeakMap();
/** Per-library precomputation: each image's tag forms, and how many images each tag word appears on. */
function indexOf(manifest) {
  let ix = indexes.get(manifest);
  if (!ix) {
    ix = { n: manifest.images.length, tagForms: manifest.images.map((img) => new Set([...new Set(img.tags.flatMap(words))].flatMap((w) => [...forms(w)]))) };
    indexes.set(manifest, ix);
  }
  return ix;
}

/** Sum of how rare each matching slot word is across the library, or 0 when the evidence is too weak. */
function score(slotWords, i, ix, img, mode) {
  return evaluate(slotWords, i, ix, img, mode).score;
}

/** Same as score(), but also says which words matched and how common each is (for tuning tags with real data). */
function evaluate(slotWords, i, ix, img, mode) {
  let evidence = 0, hits = 0, specific = false;
  const matched = [];
  const specificDf = Math.max(2, Math.ceil(ix.n * SPECIFIC_SHARE));
  const seen = new Set();
  for (const w of slotWords) {
    const f = forms(w);
    if (!meets(f, ix.tagForms[i])) continue;
    const root = rootOf(w);
    if (seen.has(root)) continue; // the same idea in another inflection is not a second piece of evidence
    seen.add(root);
    const df = ix.tagForms.filter((t) => meets(f, t)).length; // images that carry this word
    evidence += Math.log(ix.n / df);
    hits++;
    matched.push(`${w}(${df})`);
    if (df <= specificDf) specific = true;
  }
  if (hits < MIN_MATCHING_WORDS || !specific || evidence < MIN_SCORE_FACTOR * Math.log(Math.max(ix.n, 2))) return { score: 0, matched };
  const m = img.mode ?? "any";
  return { score: evidence + (m === mode ? 0.5 : m === "any" ? 0 : -0.5), matched };
}

/** Which words made `file` match this slot? Returns e.g. ["bottles(5)", "label(6)"]; the number is how many images carry the word. */
export function explainMatch({ alt, image_prompt }, file, manifest) {
  const ix = indexOf(manifest);
  const i = manifest.images.findIndex((img) => img.file === file);
  const slotWords = [...new Set([...words(alt), ...words(image_prompt)])];
  return i < 0 ? [] : evaluate(slotWords, i, ix, manifest.images[i], "any").matched;
}

/** Loose relevance for the fill-everything pass: any matching word counts, mode is a mild nudge. Never 0 for a usable image. */
function looseScore(slotWords, i, ix, img, mode) {
  let evidence = 0;
  const seen = new Set();
  for (const w of slotWords) {
    const f = forms(w);
    if (!meets(f, ix.tagForms[i])) continue;
    const root = rootOf(w);
    if (seen.has(root)) continue;
    seen.add(root);
    evidence += Math.log(ix.n / ix.tagForms.filter((t) => meets(f, t)).length);
  }
  const m = img.mode ?? "any";
  return evidence + (m === mode ? 1 : m === "any" ? 0.4 : -0.6);
}
/** Each earlier use of an image on the page costs this much, so repeats happen only when nothing fresher is close. */
const REPEAT_PENALTY = 1.5;

/**
 * Returns { content, used } without mutating `content`. `order` is the section keys in page order, so earlier sections
 * get first pick. Pass 1 gives each slot a confident, never-repeated match. Pass 2 (`fillAll`, default on) fills every
 * slot still empty with the closest image, repeating the least-used ones when it has to: the visitor asked to see no
 * empty boxes. Avatars and slots that already have a src are never touched.
 */
export function injectImages({ content, order, mode, manifest, fillAll = true }) {
  const out = structuredClone(content);
  const used = new Set();
  const counts = new Map();
  const ix = indexOf(manifest);
  const pending = [];
  const assign = (value, img) => {
    counts.set(img.file, (counts.get(img.file) ?? 0) + 1);
    used.add(img.file);
    value.src = `${STOCK_URL_BASE}/${img.file}`;
    value.sample = true;
  };
  const visit = (value, path, inAvatars) => {
    if (Array.isArray(value)) return value.forEach((v, i) => visit(v, `${path}.${i}`, inAvatars));
    if (!value || typeof value !== "object") return;
    if (isSlot(value)) {
      if (inAvatars || value.src) return; // avatars are small round faces, and a real src is never overridden
      const slotWords = [...new Set([...words(value.alt), ...words(value.image_prompt)])];
      const pick = manifest.images
        .map((img, i) => ({ img, s: used.has(img.file) ? 0 : score(slotWords, i, ix, img, mode) }))
        .filter((c) => c.s > 0)
        .sort((a, b) => b.s - a.s || tieBreak(path, a.img.file).localeCompare(tieBreak(path, b.img.file)))[0];
      if (pick) assign(value, pick.img);
      else pending.push({ value, path, slotWords });
      return;
    }
    for (const [k, v] of Object.entries(value)) visit(v, `${path}.${k}`, inAvatars || /^avatars?$/.test(k));
  };
  for (const key of order) if (out[key]) visit(out[key], key, false);
  if (fillAll && manifest.images.length) {
    for (const { value, path, slotWords } of pending) {
      const best = manifest.images
        .map((img, i) => ({ img, s: looseScore(slotWords, i, ix, img, mode) - REPEAT_PENALTY * (counts.get(img.file) ?? 0) }))
        .sort((a, b) => b.s - a.s || tieBreak(path, a.img.file).localeCompare(tieBreak(path, b.img.file)))[0];
      assign(value, best.img);
    }
  }
  return { content: out, used: [...used] };
}
