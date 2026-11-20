# 12 — QA, Anti-Slop Rules & Reviewer Rubric

Two layers protect quality: **automated checks in code** (cheap, deterministic, run every time) and the **Reviewer prompt** (P5) for judgement calls.

---

## 1. The "AI slop" list — patterns that instantly look generic

The Reviewer and the Section Builder must treat each of these as a **high-severity** defect.

| # | Slop pattern | Fix |
|---|---|---|
| S1 | Purple→blue (indigo/violet) gradient hero background | Archetype bg + one accent; glow only via `glow-top` |
| S2 | Three identical feature cards with emoji icons | Bento (SERVICES-02) or numbered list (SERVICES-01) with lucide icons |
| S3 | Everything centred, every section | Alternate: left-aligned split headers, 12-col offsets |
| S4 | Hero headline at `text-4xl`/`text-5xl` | `text-hero` (clamp to 8.5rem) or `text-mega` |
| S5 | `rounded-2xl shadow-lg` on every card | Hairline `border-line`, archetype radius, no shadow on dark |
| S6 | Gradient text on multiple headlines | At most one `*emphasis*` per headline, solid accent |
| S7 | "Get Started" on every button | One CTA label repeated consistently, verb-first, specific |
| S8 | Stock "handshake/laptop/team high-five" imagery | Archetype `image_prompt` direction |
| S9 | More than 2 accent colours / rainbow icons | One accent (+ optional accent-2 for small highlights) |
| S10 | Same section padding and same layout repeated | Rhythm rules: family alternation, dense/airy |
| S11 | Glassmorphism on everything | Glass only for floating nav/pills (A, F) |
| S12 | Lorem ipsum, "Your Company", "[Insert]" | Real or `sample: true` content |
| S13 | Fake client logos / fake awards | Skip LOGOS if no real names |
| S14 | Tiny body text (14px) on desktop, low-contrast grey on grey | Body ≥ 16px (17–18px for trust ≥ 4), contrast ≥ 4.5:1 |
| S15 | Animations on everything, bouncy springs | Motion levels + choreography rules (09) |
| S16 | Default Tailwind colours (`bg-blue-600`, `text-gray-500`) | Token utilities only |
| S17 | Icons as the main visual of every section | Type and imagery lead; icons are small supporting marks |
| S18 | Generic headings ("Our Services", "About Us", "Why Choose Us") as H2 | Those words go in the eyebrow; H2 makes a claim |
| S19 | Footer as a 5-column link dump with icon soup | FOOTER variants (a final moment) |
| S20 | Long paragraphs (> 3 sentences) in marketing sections | Cut; move detail to inner pages |

---

## 2. Premium signals checklist (what the result SHOULD have)

- [ ] Oversized display type with tight tracking in the hero.
- [ ] Generous whitespace (`--section-y`), content never cramped against edges.
- [ ] One accent colour used on ≤ 10% of the surface (CTAs, emphasis, small marks).
- [ ] Eyebrow labels with structure (`01 — Services`, `[02]`, `SELECTED WORK`).
- [ ] At least one signature move from the archetype (03) per page, at most four.
- [ ] Hairline borders and consistent radius throughout.
- [ ] A real micro-interaction on every interactive element (arrow swap, magnetic, hover zoom).
- [ ] An inverse or accent section creating one "moment" mid-page.
- [ ] Images: consistent treatment (same radius, same grade, same aspect family).
- [ ] The CTA appears at least 3 times (hero, mid-page, end) with the same label.

---

## 3. Accessibility & technical checklist

- [ ] Text contrast: body ≥ 4.5:1, large text (≥ 24px) ≥ 3:1, accent button text ≥ 4.5:1.
- [ ] One `h1` per page (the hero). Sections use `h2`, cards `h3`.
- [ ] Landmarks: `header`, `main`, `footer`, `nav`.
- [ ] Every image has meaningful `alt` (or `alt=""` if decorative).
- [ ] Interactive elements are `a` or `button`, ≥ 44×44px on touch, visible focus ring.
- [ ] `prefers-reduced-motion` respected (global CSS + `MotionConfig`).
- [ ] No horizontal scroll at 360px width (`overflow-x: clip` on body; marquees inside `overflow-hidden`).
- [ ] Videos: `muted autoPlay loop playsInline`, poster set, never the only carrier of text.
- [ ] No invented external URLs (images, videos, embeds) except Google Maps embed and user-supplied assets.
- [ ] Forms: labels or `placeholder` + `aria-label`, `required`, correct `type` and `autoComplete`.

---

## 4. Reviewer rubric (P5 scores out of 100)

| Area | Points | Full marks when |
|---|---|---|
| Brief fit | 20 | Archetype, tone and sections clearly match business, audience and goal |
| Visual hierarchy | 15 | One focal point per section, hero dominates, headings make claims |
| Rhythm & variety | 15 | No repeated families back-to-back, dense/airy alternation, one surface moment |
| Copy quality | 20 | Specific, short, no banned words, consistent CTA, emphasis used well |
| Honesty | 10 | No fake logos/awards/precise stats; samples flagged |
| Accessibility | 10 | Section 3 passes |
| Restraint | 10 | ≤ 2 hues, ≤ 4 signature moves, motion level respected |

`score ≥ 85` ship · `70–84` patch · `< 70` regenerate the failing step (usually P2 or P3, not both).

---

## 5. Automated checks (run in code before P5)

```ts
// lib/qa.ts
import { contrast } from "./color";
import catalog from "./catalog.json";

const BANNED = ["elevate","elevated","unlock","unleash","empower","leverage","synergy","seamless","seamlessly",
  "cutting-edge","state-of-the-art","next-level","game-changer","game-changing","revolutionize","revolutionary",
  "innovative solutions","one-stop shop","world-class","best-in-class","top-notch","robust","holistic",
  "tailored solutions","bespoke solutions","fast-paced world","look no further","passionate about",
  "to the next level","trusted partner","dive in","delve","harness the power","transform your business",
  "welcome to","lorem ipsum","click here","unparalleled","tapestry","embark"];

type Issue = { severity: "high" | "medium" | "low"; path: string; problem: string };

export function runAutomatedChecks(plan: Plan, content: Record<string, unknown>, tokens: Record<string, string>): Issue[] {
  const issues: Issue[] = [];

  // 1. Contrast
  const pairs: [string, string, number, string][] = [
    ["fg", "bg", 7, "body text"], ["fg-muted", "bg", 4.5, "muted text"],
    ["accent-fg", "accent", 4.5, "button text"], ["accent", "bg", 3, "accent on bg"],
    ["inv-fg", "inv-bg", 7, "inverse text"],
  ];
  for (const [a, b, min, label] of pairs)
    if (contrast(tokens[a], tokens[b]) < min) issues.push({ severity: "high", path: `tokens.${a}`, problem: `${label} contrast ${contrast(tokens[a], tokens[b]).toFixed(2)} < ${min}` });

  // 2. Banned words + lengths
  walk(content, (path, value) => {
    if (typeof value !== "string") return;
    const lower = value.toLowerCase();
    for (const w of BANNED) if (lower.includes(w)) issues.push({ severity: "medium", path, problem: `banned phrase "${w}"` });
    if (path.endsWith("headline") && wordCount(value) > (path.includes("hero") ? 9 : 10)) issues.push({ severity: "medium", path, problem: "headline too long" });
    if ((value.match(/\*/g) ?? []).length > 4) issues.push({ severity: "low", path, problem: "more than 2 emphasis words" });
  });

  // 3. Plan structure
  for (const page of plan.pages) {
    let inverse = 0, accent = 0;
    page.sections.forEach((s, i) => {
      const meta = (catalog as Record<string, { family: string; archetypes: string[] }>)[s.id];
      if (!meta) issues.push({ severity: "high", path: `pages.${page.slug}.${s.key}`, problem: `unknown id ${s.id}` });
      else if (!meta.archetypes.includes(plan.archetype)) issues.push({ severity: "high", path: `pages.${page.slug}.${s.key}`, problem: `${s.id} not allowed for ${plan.archetype}` });
      const prev = page.sections[i - 1];
      if (prev && meta && (catalog as any)[prev.id]?.family === meta.family) issues.push({ severity: "medium", path: `pages.${page.slug}.${s.key}`, problem: `same family as previous (${meta.family})` });
      if (s.surface === "inverse") inverse++;
      if (s.surface === "accent") accent++;
    });
    if (inverse > 1) issues.push({ severity: "medium", path: `pages.${page.slug}`, problem: "more than one inverse section" });
    if (accent > 1) issues.push({ severity: "medium", path: `pages.${page.slug}`, problem: "more than one accent section" });
  }

  // 4. CTA consistency
  const ctaLabels = new Set<string>();
  walk(content, (path, v) => { if (/(cta|primary)\.label$/.test(path) && typeof v === "string") ctaLabels.add(v.trim().toLowerCase()); });
  if (ctaLabels.size > 3) issues.push({ severity: "low", path: "content", problem: `too many different CTA labels: ${[...ctaLabels].join(", ")}` });

  return issues;
}

function walk(o: unknown, fn: (path: string, v: unknown) => void, path = "") {
  if (Array.isArray(o)) o.forEach((v, i) => walk(v, fn, `${path}[${i}]`));
  else if (o && typeof o === "object") for (const [k, v] of Object.entries(o)) walk(v, fn, path ? `${path}.${k}` : k);
  else fn(path, o);
}
const wordCount = (s: string) => s.replace(/\*/g, "").trim().split(/\s+/).length;
```

### Code-level lint for generated components (Mode B)

Reject a generated TSX file if any regex matches:

```ts
const CODE_RULES: [RegExp, string][] = [
  [/#[0-9a-fA-F]{3,8}\b/, "hard-coded hex colour (use tokens)"],
  [/\b(bg|text|border|from|to|via)-(slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-\d{2,3}\b/, "default Tailwind palette colour"],
  [/\btext-(4xl|5xl|6xl|7xl)\b[^"]*\bh1\b|<h1[^>]*text-(3xl|4xl|5xl)/, "hero headline too small"],
  [/lorem ipsum/i, "lorem ipsum"],
  [/https?:\/\/(?!www\.google\.com\/maps)[^"'\s]+\.(jpg|jpeg|png|webp|mp4|gif)/i, "invented media URL"],
  [/type:\s*["']spring["'][^}]*bounce/, "bouncy spring"],
  [/[\u{1F300}-\u{1FAFF}]/u, "emoji used as icon"],
  [/shadow-(lg|xl|2xl)[^"]*rounded-2xl|rounded-2xl[^"]*shadow-(lg|xl|2xl)/, "generic card styling"],
  [/from-(purple|indigo|violet)-\d+.*to-(blue|pink|indigo)-\d+/, "AI-slop gradient"],
];
```
