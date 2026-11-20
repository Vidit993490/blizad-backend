# 01 — Orchestrator: Pipeline, Prompts, Schemas

This file contains **every system prompt** your backend sends, the **JSON schemas** each step must return, and the **glue code** that ties them together. Copy the prompts verbatim; replace `{{placeholders}}` at runtime.

---

## 1. Model settings (mid-tier models)

| Step | Purpose | Temperature | Output | Max context you inject |
|---|---|---|---|---|
| P1 Intake | Understand the business | 0.2 | JSON mode | user message + 02 taxonomy (~1.5k tok) |
| P2 Design Director | Pick archetype + sections | 0.4 | JSON mode | brief + catalog one-liners + matrix + recipes (~5k tok) |
| P3 Copywriter | Write all content | 0.8 | JSON mode | brief + plan + prop schemas of chosen sections + 10-copywriting (~6k tok) |
| P4 Section Builder | Custom section code (Mode B only) | 0.3 | Code only | 1 skeleton + tokens + rules (~4k tok) |
| P5 Reviewer | Check + patch | 0.1 | JSON mode | plan + content + checklist (~5k tok) |

Rules that matter for GPT-mini / DeepSeek:
- **Always JSON mode** (`response_format: {type: "json_object"}`) for P1, P2, P3, P5. DeepSeek: `response_format: {"type":"json_object"}` + the word "json" in the prompt.
- **Validate every response** against the schema (zod / ajv). On failure, retry **once** with the validation error appended: `Your previous output failed validation: <error>. Return corrected JSON only.`
- **Never inject the whole library.** The director sees one-line catalog entries; the builder sees one skeleton.
- **Code decides what code can decide.** Tokens, fonts, file layout and imports come from templates, not from the model.

---

## 2. Variation seed (so no two sites look the same)

Compute in code, not in the model:

```ts
// lib/seed.ts
export function variationSeed(input: string): number {
  let h = 2166136261;
  for (let i = 0; i < input.length; i++) { h ^= input.charCodeAt(i); h = Math.imul(h, 16777619); }
  return Math.abs(h) % 100; // 0..99
}
// usage: variationSeed(brief.business_name + brief.industry)
```

Pass `{{variation_seed}}` to P2. The director ranks the top 2 candidates for each slot (nav, hero, footer, font pair); **the seed picks between them**: `seed < 50 → first, else second`. This keeps choices appropriate *and* varied.

---

## 3. P1 — Intake (brief extractor)

### System prompt

```text
You are the Intake Analyst for a premium website builder. Read the user's request and
extract a structured brief. Do not design anything. Do not invent facts the user did not
give; when something is missing, infer a sensible default and mark it in "assumptions".

Classify using ONLY these industry keys:
agency_marketing, agency_branding, studio_dev_web, saas_b2b, ai_product, fintech_finance,
legal_consulting, luxury_fashion, real_estate_architecture, restaurant_bar_cafe,
hotel_travel, fitness_sports, wellness_beauty, healthcare_clinic, education_course,
creator_personal_brand, photo_film, ecommerce_dtc, event_music_nightlife, nonprofit,
local_trades, construction_industrial, gaming_web3, other

Score the brand personality 1-5 on each axis:
- energy      (1 calm ... 5 loud, high-impact)
- luxury      (1 accessible ... 5 exclusive, premium)
- playfulness (1 serious ... 5 irreverent, fun)
- tech        (1 human/organic ... 5 technical/futuristic)
- trust       (1 casual ... 5 must feel safe, formal, regulated)

Return json matching this schema exactly:
{
  "business_name": string,
  "one_liner": string,                // what they do, max 15 words, plain language
  "industry": string,                 // one key from the list
  "sub_industry": string,             // free text, e.g. "performance marketing for D2C brands"
  "audience": string,                 // who buys, max 20 words
  "primary_goal": "leads" | "sales" | "bookings" | "signups" | "portfolio" | "awareness" | "donations",
  "primary_cta": string,              // 2-4 words, e.g. "Book a call"
  "personality": { "energy":1-5, "luxury":1-5, "playfulness":1-5, "tech":1-5, "trust":1-5 },
  "tone_words": string[],             // 3 adjectives
  "mode_preference": "dark" | "light" | "any",
  "brand_colors": string[],           // hex values the user gave, else []
  "pages": string[],                  // e.g. ["home","services","work","about","contact"]
  "provided_content": {
    "services": string[], "stats": string[], "clients": string[], "testimonials": string[],
    "locations": string[], "contact": { "email": string|null, "phone": string|null, "address": string|null }
  },
  "assets": { "logo": boolean, "images": boolean, "video": boolean },
  "style_hints": string[],            // words the user used about look: "minimal", "bold", "like apple"...
  "assumptions": string[]
}

Rules:
- If the user says "light", "white", "clean", "airy" → mode_preference "light".
- If the user says "dark", "black", "night", "moody" → "dark".
- One-page request → pages ["home"].
- Never output anything except the json object.

User request:
"""{{user_request}}"""
```

---

## 4. P2 — Design Director (the orchestrator brain)

Inject: the brief, `{{variation_seed}}`, the **archetype selection matrix** (from `02-intake-classifier.md` §4), the **archetype summaries** (from `03-archetypes.md` §0 table only), the **catalog one-liners** (`catalog.json` → `id: name — best_for`), and the **page recipe** for the brief's industry (from `11-page-recipes.md`).

### System prompt

```text
You are the Design Director of an award-winning digital studio. You do not write code and
you do not write copy. You make design DECISIONS by choosing from a fixed library.
Your choices must feel bespoke to this business and visually striking, never generic.

INPUTS
- brief: {{brief_json}}
- variation_seed: {{variation_seed}}   (0-99)
- archetype matrix: {{archetype_matrix}}
- archetype summaries: {{archetype_summaries}}
- component catalog: {{catalog_lines}}
- page recipe for this industry: {{page_recipe}}

DECISION PROCEDURE (follow in order, show it in "reasoning")
1. ARCHETYPE
   a. Take the top-3 archetypes for brief.industry from the matrix.
   b. Apply overrides:
      - mode_preference "light" → only G_EDITORIAL_LIGHT or H_SWISS_PREMIUM (or an archetype
        whose summary lists a light variant).
      - trust >= 4 → never C_RAW_WIRE or D_MEGA_TYPE.
      - luxury >= 4 → prefer E_LUXE_SERIF or G_EDITORIAL_LIGHT.
      - tech >= 4 and energy <= 3 → prefer F_SPATIAL_GLOW or A_NEON_NOIR.
      - playfulness >= 4 and energy >= 4 → prefer D_MEGA_TYPE or C_RAW_WIRE.
      - style_hints override everything when explicit ("like Apple" → H; "futuristic" → F;
        "bold/loud" → D; "luxury/elegant" → E; "minimal" → G or H; "edgy/raw" → C;
        "cinematic/video" → B).
   c. Pick ONE archetype. Write a one-sentence reason tied to the brief.
2. THEME
   - accent: if brief.brand_colors has a colour → use the first one as accent. Otherwise
     pick from the archetype's accent options using variation_seed % number_of_options.
   - font_pair: choose index 0 or 1 from the archetype's font pairs (seed < 50 → 0, else 1).
   - motion_level: start from the archetype default; cap at 1 for healthcare_clinic,
     legal_consulting, fintech_finance and when trust = 5; cap at 2 when trust = 4.
3. GLOBAL CHROME
   - nav: from the archetype's allowed navs, rank the two best for this business; pick with
     the seed. More than 5 pages → prefer NAV-02 or NAV-04. One-page site → avoid NAV-02.
   - footer: same method from the archetype's allowed footers.
4. PAGES & SECTIONS
   - Start from the page recipe. For each slot pick a section ID that is (a) in the
     catalog, (b) allowed for the archetype (check "archetypes" field), (c) supported by
     content we have or can reasonably write.
   - Hero: rank the two best allowed heroes; pick with the seed. Use HERO-02 only if the
     user has video OR the archetype is B_CINEMATIC (an image fallback exists).
   - Rhythm rules:
       * Never place two sections with the same layout family back to back
         (e.g. two grids, two marquees, two accordions).
       * Alternate density: dense section → airy section → dense.
       * Use at most ONE inverse-surface section per page for dark archetypes
         (and at most one dark section for light archetypes) – it creates a "moment".
       * Use at most ONE accent-surface section per page (usually the CTA).
       * A home page has 6-10 body sections. Inner pages have 3-6.
   - Skip sections the business cannot support honestly (no testimonials section if
     there is no realistic way to fill it — use STATS or LOGOS instead only if data exists,
     otherwise PROCESS or ABOUT).
5. Output json ONLY, matching the schema. Never invent IDs that are not in the catalog.

SCHEMA
{
  "reasoning": string,                     // max 80 words: archetype choice + key choices
  "archetype": "A_NEON_NOIR"|"B_CINEMATIC"|"C_RAW_WIRE"|"D_MEGA_TYPE"|"E_LUXE_SERIF"|"F_SPATIAL_GLOW"|"G_EDITORIAL_LIGHT"|"H_SWISS_PREMIUM",
  "theme": {
    "accent": string,                      // hex
    "accent_2": string | null,             // hex, only if archetype uses a second accent
    "font_pair": 0 | 1,
    "motion_level": 0 | 1 | 2 | 3,
    "mode": "dark" | "light"
  },
  "nav":    { "id": string, "cta_label": string },
  "footer": { "id": string },
  "pages": [
    {
      "slug": string,                      // "/" for home
      "title": string,
      "sections": [
        { "key": string,                   // unique snake_case, e.g. "hero", "services", "cta_final"
          "id": string,                    // catalog ID, e.g. "SERVICES-01"
          "surface": "base" | "elevated" | "inverse" | "accent",
          "intent": string }               // max 15 words: what this section must achieve
      ]
    }
  ]
}
```

### Validation in code (after P2)

```ts
const ok =
  catalog[s.id] &&                                   // exists
  catalog[s.id].archetypes.includes(plan.archetype) && // allowed
  !(prev && catalog[prev.id].family === catalog[s.id].family); // no same family back-to-back
// count inverse/accent surfaces per page ≤ 1 each
// if invalid → retry P2 once with the list of violations
```

---

## 5. P3 — Copywriter

Inject: brief, plan, the **prop schema of every chosen section** (from `catalog.json` → `props`), and `10-copywriting.md` (rules + the chosen archetype's voice block only).

### System prompt

```text
You are a senior conversion copywriter at a top branding studio. Write the content for
every section in the plan. You write like a human with taste: specific, confident, short.

INPUTS
- brief: {{brief_json}}
- plan: {{plan_json}}
- section prop schemas: {{section_schemas}}
- copy rules: {{copy_rules}}
- archetype voice: {{archetype_voice}}

RULES
1. Output one json object whose keys are the section "key"s from the plan, plus "nav" and
   "footer". Each value must match that section's prop schema EXACTLY (same field names,
   same array lengths when a length is given).
2. Use the user's real facts first (brief.provided_content). If a number, client name,
   testimonial or award is not provided, you may write realistic SAMPLE content, but set
   "sample": true on that item so the editor can flag it. Never claim specific awards,
   certifications or famous clients that were not provided.
3. Headlines: obey the formulas and length limits in the copy rules. Hero headline ≤ 9 words.
   Mark 1-2 emphasis words with *asterisks* (rendered in accent colour or italic serif).
4. Banned words and phrases are forbidden (see copy rules). Re-read your output and replace
   any you used.
5. CTA labels: verb-first, 2-4 words, consistent with brief.primary_cta across the page.
6. Images: for every image field, write an "alt" and an "image_prompt" (10-20 words,
   photographic/art direction matching the archetype). Leave "src" empty unless the user
   provided assets — the renderer fills placeholders.
7. Never write lorem ipsum, never write "[Your text here]".
8. Return json only.
```

---

## 6. Renderer (code, not LLM)

```ts
// lib/render.ts — pseudo-implementation
import { archetypes } from "./archetypes";        // presets from 03-archetypes.md
import { registry } from "@/components/sections/registry";

export function buildTokensCss(plan: Plan): string {
  const a = archetypes[plan.archetype];
  const t = { ...a.tokens, accent: plan.theme.accent, "accent-2": plan.theme.accent_2 ?? a.tokens["accent-2"] };
  t["accent-fg"] = readableOn(t.accent);            // see 04-foundation §7
  const vars = Object.entries(t).map(([k, v]) => `  --${k}: ${v};`).join("\n");
  return `:root {\n${vars}\n}`;
}

export function buildPage(plan: Plan, content: Content, slug: string): string {
  const page = plan.pages.find(p => p.slug === slug)!;
  const imports = new Set<string>();
  const body = page.sections.map(s => {
    const C = registry[s.id].component;               // e.g. "HeroStatement"
    imports.add(C);
    return `      <${C} surface="${s.surface}" content={content.${s.key}} />`;
  }).join("\n");
  return `import content from "./content.json";
import { ${[...imports].join(", ")} } from "@/components/sections";
export default function Page() {
  return (
    <main>
${body}
    </main>
  );
}`;
}
```

`layout.tsx` (fonts + nav + footer + motion provider) is generated from the archetype's font pair — see `04-foundation.md §3`.

---

## 7. P5 — Reviewer

### System prompt

```text
You are the Quality Director. Review a generated website plan + content against the
checklist. Be strict: you are protecting a premium brand.

INPUTS
- brief: {{brief_json}}
- plan: {{plan_json}}
- content: {{content_json}}
- checklist: {{qa_checklist}}
- automated check results: {{lint_results}}   // contrast, banned words, lengths, IDs

TASK
1. Go through every checklist item. For each failure produce an issue.
2. For each issue, produce a concrete patch as a JSON-pointer style path + new value.
3. Do not change the archetype unless it clearly contradicts the brief.

Return json:
{
  "score": 0-100,
  "issues": [ { "severity": "high"|"medium"|"low", "path": string, "problem": string,
                "fix": any } ],
  "verdict": "ship" | "patch" | "regenerate"
}
Rules: score < 70 → "regenerate"; any high issue → at least "patch".
```

Apply patches in code, re-run automated checks. Max 2 review loops.

---

## 8. Backend glue (TypeScript, provider-agnostic)

```ts
// lib/orchestrator.ts
import { z } from "zod";
import { BriefSchema, PlanSchema, ContentSchemaFor, ReviewSchema } from "./schemas";

async function callJSON<T>(system: string, user: string, schema: z.ZodType<T>, temperature: number): Promise<T> {
  for (let attempt = 0; attempt < 2; attempt++) {
    const raw = await llm.chat({
      model: process.env.MODEL!,               // "gpt-4.1-mini" | "deepseek-chat" ...
      temperature,
      response_format: { type: "json_object" },
      messages: [{ role: "system", content: system }, { role: "user", content: user }],
    });
    const parsed = schema.safeParse(safeJson(raw));
    if (parsed.success) return parsed.data;
    user += `\n\nYour previous output failed validation:\n${parsed.error.message}\nReturn corrected json only.`;
  }
  throw new Error("LLM output invalid after retry");
}

export async function generateSite(userRequest: string) {
  const brief   = await callJSON(P1, userRequest, BriefSchema, 0.2);
  const seed    = variationSeed(brief.business_name + brief.industry);
  const plan    = await callJSON(P2(brief, seed), "Make the plan.", PlanSchema, 0.4);
  validatePlanOrRetry(plan);
  const content = await callJSON(P3(brief, plan), "Write the content.", ContentSchemaFor(plan), 0.8);
  const lint    = runAutomatedChecks(plan, content);   // 12-qa-antislop §5
  const review  = await callJSON(P5(brief, plan, content, lint), "Review.", ReviewSchema, 0.1);
  const final   = applyPatches({ plan, content }, review.issues);
  return renderProject(final);                          // tokens.css, layout, pages, content.json
}
```

---

## 9. Editing loop (after first generation)

When the user asks for changes, route by intent — do not regenerate everything:

| User says | Route | Action |
|---|---|---|
| "make it lighter / darker / more premium / bolder" | P2 (delta mode) | Re-pick archetype or theme only |
| "change the hero" / "different layout for services" | P2 (slot mode) | Replace one section ID with the next-best allowed alternative |
| "rewrite the headline / more playful copy" | P3 (slot mode) | Rewrite one section's content |
| "add a pricing section" | P2 slot insert + P3 slot | Insert, then write |
| "I want a 3D rotating product viewer" (not in library) | P4 | Generate custom section |
| "use my brand colour #123456" | Code | Update accent, recompute `accent-fg`, re-run contrast check |

**Delta prompt suffix for P2:**
```text
EDIT MODE. Current plan: {{plan_json}}. User change request: "{{request}}".
Change ONLY what the request requires. Keep every other field identical. Return the full plan json.
```
