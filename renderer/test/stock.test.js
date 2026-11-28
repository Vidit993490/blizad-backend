import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, existsSync, readFileSync, readdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { injectImages, loadManifest } from "../render/stock.js";
import { buildVersion } from "../render/build.js";
import { buildEntry } from "../render/page.js";
import { makeVersion } from "./fixtures.js";

const img = (file, tags, mode = "any") => ({ file, tags, mode });
const manifest = {
  images: [
    img("wedding-dark.webp", ["wedding", "couple", "portrait"], "dark"),
    img("wedding-light.webp", ["wedding", "couple", "portrait"], "light"),
    img("office-light.webp", ["office", "team", "workspace"], "light"),
    img("texture-dark.webp", ["abstract", "texture"], "dark"),
  ],
};
const slot = (alt, image_prompt = "") => ({ alt, image_prompt });
const run = (content, mode = "dark", m = manifest) => injectImages({ content, order: Object.keys(content), mode, manifest: m, fillAll: false });

test("picks the image whose tags match the slot, preferring the page's mode", () => {
  const dark = run({ hero: { image: slot("Bride and groom at dusk", "wedding couple portrait") } }, "dark");
  assert.equal(dark.content.hero.image.src, "./assets/stock/wedding-dark.webp");
  assert.equal(dark.content.hero.image.sample, true);
  const light = run({ hero: { image: slot("Bride and groom", "wedding couple") } }, "light");
  assert.equal(light.content.hero.image.src, "./assets/stock/wedding-light.webp");
});

test("a slot with no tag match keeps its placeholder (never an irrelevant photo)", () => {
  const out = run({ hero: { image: slot("Plate of pasta", "steaming pasta, rustic table") } });
  assert.equal(out.content.hero.image.src, undefined);
  assert.equal(out.content.hero.image.sample, undefined);
  assert.deepEqual(out.used, []);
});

test("mode alone never qualifies an image", () => {
  assert.equal(run({ a: { image: slot("something unrelated") } }, "dark").used.length, 0);
});

test("an image is never used twice on one page", () => {
  const out = run({ a: { image: slot("office workspace", "office workspace") }, b: { image: slot("office workspace", "workspace office") } }, "light");
  assert.equal(out.used.length, 1);
  assert.equal(out.content.a.image.src, "./assets/stock/office-light.webp");
  assert.equal(out.content.b.image.src, undefined);
});

test("avatars and slots that already have a src are left alone", () => {
  const out = run({
    proof: { avatars: [slot("couple portrait", "wedding couple")] },
    hero: { image: { alt: "wedding couple", image_prompt: "wedding", src: "https://example.com/real.jpg" } },
  });
  assert.equal(out.content.proof.avatars[0].src, undefined);
  assert.equal(out.content.hero.image.src, "https://example.com/real.jpg");
  assert.deepEqual(out.used, []);
});

test("is deterministic and does not mutate its input", () => {
  const content = { a: { items: [{ image: slot("wedding couple", "wedding portrait") }] } };
  const copy = structuredClone(content);
  const one = run(content, "any"), two = run(content, "any");
  assert.deepEqual(one, two);
  assert.deepEqual(content, copy);
});

test("tags match across simple word forms (weddings ~ wedding)", () => {
  assert.equal(run({ a: { image: slot("Chennai weddings couple") } }).used.length, 1);
});

// ---- the wrong-photo failures found on real generated sites (see tools/stock_coverage.mjs) ----

test("one coincidental word is never enough", () => {
  // "couple" alone would match the wedding photos; a single shared word is not evidence
  assert.equal(run({ a: { image: slot("A couple of loaves of sourdough") } }).used.length, 0);
});

test("inflections of one word are one piece of evidence, not two (screened + screening vs 'screen')", () => {
  const m = { images: [img("phone-screen.webp", ["phone", "screen", "mockup"], "light"), img("filler-a.webp", ["alpha", "beta"]), img("filler-b.webp", ["gamma", "delta"]), img("filler-c.webp", ["omega", "sigma"])] };
  assert.equal(run({ a: { image: slot("Senior man screened for retinopathy", "eye screening in a clinic") } }, "light", m).used.length, 0);
});

test("colours and vague words never count as evidence", () => {
  // "white", "design" and "paper" are all words the paper photo carries; "white" and "design" alone must not pick it
  const m = { images: [img("paper-texture.webp", ["abstract", "paper", "white", "design"], "light"), img("filler-a.webp", ["alpha", "beta"]), img("filler-b.webp", ["gamma", "delta"]), img("filler-c.webp", ["omega", "sigma"])] };
  assert.equal(run({ a: { image: slot("Homecare bottles, new label design, white surface") } }, "light", m).used.length, 0);
});

test("a generic word cannot be the reason for a match (needs a specific word too)", () => {
  // 'office' is tagged on every image below, so it is generic here; two generic words alone must not match
  const m = { images: ["a", "b", "c", "d", "e", "f"].map((x) => img(`${x}.webp`, ["office", "workspace", `only${x}`], "light")) };
  assert.equal(run({ a: { image: slot("office workspace") } }, "light", m).used.length, 0);
  assert.equal(run({ a: { image: slot("office workspace onlyc") } }, "light", m).used.length, 1); // a specific word flips it
});

test("loadManifest rejects unsafe file names and untagged images", () => {
  const dir = mkdtempSync(join(tmpdir(), "wb-stock-"));
  for (const bad of [{ file: "../x.webp", tags: ["a"] }, { file: "x.png", tags: ["a"] }, { file: "x.webp", tags: [] }, { file: "x.webp", tags: ["a"], mode: "sepia" }]) {
    writeFileSync(join(dir, "manifest.json"), JSON.stringify({ images: [bad] }));
    assert.throws(() => loadManifest(dir), /stock manifest/);
  }
  assert.deepEqual(loadManifest(mkdtempSync(join(tmpdir(), "wb-stock-"))), { images: [] }); // no manifest = no injection
});

test("a build copies only the chosen stock images and bundles their paths", async () => {
  const stockDir = mkdtempSync(join(tmpdir(), "wb-stock-"));
  writeFileSync(join(stockDir, "manifest.json"), JSON.stringify({ images: [img("hero-pic.webp", ["workshop", "seminar", "training"], "dark"), img("unused.webp", ["zebra"], "dark")] }));
  for (const f of ["hero-pic.webp", "unused.webp"]) writeFileSync(join(stockDir, f), Buffer.from("RIFF0000WEBPVP8 "));
  const version = makeVersion();
  version.content.hero.image = slot("Training workshop", "seminar session");
  const buildsDir = mkdtempSync(join(tmpdir(), "wb-builds-"));
  await buildVersion({ version, buildsDir, stockDir });
  const out = join(buildsDir, version.project_id, version.id);
  assert.ok(existsSync(join(out, "assets/stock/hero-pic.webp")));
  assert.ok(!existsSync(join(out, "assets/stock/unused.webp")));
  const js = readdirSync(join(out, "assets")).filter((f) => f.endsWith(".js")).map((f) => readFileSync(join(out, "assets", f), "utf8")).join("");
  assert.ok(js.includes("./assets/stock/hero-pic.webp") && js.includes("just example image"));
});

import { stripNestedEmphasis } from "../render/page.js";

test("em markup is stripped from eyebrows and nested items, but kept where a component parses it (headline, intro)", () => {
  const out = stripNestedEmphasis({ eyebrow: "Our *cosy* story", headline: "Fresh *bread* daily", items: [{ text: "keeps their *shape*" }] });
  assert.equal(out.eyebrow, "Our cosy story");
  assert.equal(out.headline, "Fresh *bread* daily");
  assert.equal(out.items[0].text, "keeps their shape");
});

test("fillAll: no empty slot is left, repeats are allowed, relevant images still go first", () => {
  const content = { a: { image: slot("wedding couple") }, b: { image: slot("completely unrelated words") }, c: { image: slot("another unrelated thing") }, d: { image: slot("yet more unrelated") } };
  const out = injectImages({ content, order: Object.keys(content), mode: "dark", manifest });
  for (const k of Object.keys(content)) { assert.ok(out.content[k].image.src.startsWith("./assets/stock/"), k); assert.equal(out.content[k].image.sample, true); }
  assert.match(out.content.a.image.src, /wedding-/);
  assert.equal(out.used.length <= manifest.images.length, true);
});

test("fillAll still skips avatars and existing src, and leaves slots alone with an empty library", () => {
  const content = { a: { avatars: [slot("face")], image: { alt: "x", src: "keep.png" } }, b: { image: slot("nothing") } };
  const out = injectImages({ content, order: ["a", "b"], mode: "dark", manifest });
  assert.equal(out.content.a.avatars[0].src, undefined);
  assert.equal(out.content.a.image.src, "keep.png");
  const none = injectImages({ content, order: ["a", "b"], mode: "dark", manifest: { images: [] } });
  assert.equal(none.content.b.image.src, undefined);
});

test("every generated entry starts smooth scrolling (compulsory)", () => {
  const { source } = buildEntry({ plan: makeVersion().plan, content: makeVersion().content, fontImports: "", stockDir: join(tmpdir(), "no-stock") });
  assert.match(source, /import \{ startSmoothScroll \} from "@\/runtime\/smoothScroll"/);
  assert.match(source, /^startSmoothScroll\(\);$/m);
});
