# Style DNA: how the v2 orchestrator decides

## 1. The rule: the LLM decides WHAT, code decides HOW

| Decision | v1 owner | v2 owner | Why |
|---|---|---|---|
| Industry, personality, goal, facts (P1) | LLM | LLM (unchanged) | Reading people is what LLMs are good at |
| Which **aesthetic families** fit (top 4, with fit 0–1) | LLM picked one archetype | **LLM ranks; code draws** | An LLM judges taste well, but it can't be random |
| Which **content sections**, their order and their intent | LLM (with layout IDs mixed in) | LLM, using content *schemas* only | Story is judgement; layout is variety |
| Palette, type pair, shape, texture, image grade, emphasis, density, motion | archetype preset (1 bg, 2 font pairs) | **code** (seeded, weighted, anti-repetition) | Mid-tier models always return the same "best" answer |
| Nav, hero, footer | LLM from the archetype's 3–5 allowed | **code** from the style's pools | Same reason |
| Concrete layout per section | LLM | **code** (same schema, rhythm search) | Lets you restyle a site without rewriting content |
| Copy (P3), review (P5) | LLM | LLM (unchanged; voice now per style) | — |

## 2. Pipeline

```
P1 intake (LLM, unchanged) ─► Brief
P2v2 art direction (LLM, smaller prompt) ─► { style_fit[4], sections[5-9] (schema + intent), nav_cta_label }
style_dna.sample_dna (code) ─► Style DNA: style · mode · palette · type · shape · texture · imagery · em · density · motion · nav · hero · footer
style_dna.assign_layouts (code) ─► one layout id per section; layouts share the section's schema; no two neighbours from the same family
style_dna.resolve_tokens_v2 (code) ─► CSS custom properties (palette + presets + type tokens + brand colour + contrast fixes)
P3 copy (LLM, unchanged schemas) ─► content
P5 review (LLM, unchanged) ─► ship / patch / regenerate
renderer ─► v1 + v2 components, tokens.css, fonts for the chosen type pair
```

## 3. Sampling, step by step (`api/style_dna.py`)

1. **Score all 24 styles** (`score_styles`):
   - Base score: `1 / (1 + |personality − style profile| / 3)`.
   - Industry match: +0.55.
   - Explicit `style_hints` / `tone_words` keywords: +0.8 each (for example "earthy" → `organic`).
   - Niche words in `one_liner` / `sub_industry` ("bedding", "wedding", "physio" and so on): +0.45 each, capped at 0.9.
   - Wrong mode: ×0.1. Trust ≥ 4 or a regulated industry on a loud style: ×0.15.
   - The LLM's `style_fit` is blended in: `0.45 · code + 1.1 · llm`.
2. **Shortlist:** the top 5 styles, keeping only those within 70% of the best score. Novelty can reorder a good fit, but it can never pull in a misfit.
3. **Draw the style:**
   - Weight is `score⁴ × novelty`.
   - `novelty = 1 / (1 + 1.5 × uses in the last N generations)`.
   - The random generator is seeded with SHA-256 of business + industry + **salt** (use the version id), so a retry with the same salt gives the same site and a new version gets a new one.
4. **Draw each axis** inside the style's ranges, each with its own novelty penalty:
   - Mode
   - Palette (by mood tag)
   - Type pair (by voice)
   - Shape, texture, imagery, emphasis, density
   - Motion: capped at 1 for clinics, legal and finance, and when trust is 5; capped at 2 when trust is 4.
   - Nav, hero and footer. `restricted_layouts` keeps very specific pieces inside their styles; for example, a brutal nav only appears in brutal styles.
   - HERO-02 (video) only when the brief has video, or the style is `cinematic`, which has a poster fallback.
5. **Layouts** (`assign_layouts`):
   - For each section, the candidates are every layout whose schema matches.
   - Candidates are filtered by `restricted_layouts` and `body_avoid`.
   - Candidates are weighted: `body_prefer` ×3, new v2 layouts ×1.3, novelty.
   - The weighted order is shuffled, then a depth-first search finds an order with **no two neighbours from the same layout family**, with the hero counting as the first neighbour.
6. **Tokens** (`resolve_tokens_v2`):
   - Palette roles, then the five presets, then the type tokens.
   - Brand colours: the v1 02-intake rule is kept. A brand colour that is too dark on a dark page, or too light on a light page, becomes accent-2.
   - Contrast fixes: accent ≥ 3:1 on bg, accent-fg ≥ 4.5:1 on the accent. Body text is 17px for cautious industries.

## 4. Anti-repetition memory

`sample_dna(..., recent=[...])` takes the DNA of recent generations. In production, read the last 40 versions:

```sql
select plan->'style' as dna from wb_versions where plan ? 'style' order by created_at desc limit 40;
```

Pass `[row.dna for row in rows]`. Without memory, the salt alone still varies sites. With memory, the system actively avoids what it just made. In the test run, 30 fashion-DTC sites had a mean distance of 0.81 with memory against 0.78 without, using 11 heroes and 24 palettes.

## 5. Restyle for free (`reskin`)

Every v2 layout shares its content schema with a v1 component (`"props": "same as SERVICES-03"`). `reskin()` draws a new DNA under a new salt and keeps only a hero with the same schema, so the **existing content stays valid**. `test_reskin_keeps_content_valid_without_llm` proves this.

Ship it as a "Try another look" button. It needs no LLM call. The only cost is the render: about one Vite build.

## 6. Cost

| | v1 | v2 |
|---|---|---|
| P2 system prompt | ~3,830 tokens (full matrix, archetype summaries, 53 catalog lines, recipe) | **~2,550 tokens** (24 style lines, 31 content kinds, body-only recipe) |
| P2 output | archetype, theme, nav, footer and every section ID | 4 style scores, the sections and a CTA label (smaller, simpler, fewer retries) |
| LLM calls per site | P1 + P2 + P3 + P5 (+ regenerations) | **same count** |
| Restyle | a new P2 + P3 + P5 run | **0 LLM calls** |
| Fonts per page | 3–4 files | 3–4 files (only the chosen pair is bundled) |

Because the LLM no longer has to "be creative" or obey the seed, P1 and P2v2 can run on a cheaper model, such as gpt-4.1-mini or DeepSeek, without losing variety. Keep the stronger model for P3 copy and P5 review. That is where quality is visible.

## 7. Diversity measured (`api/demo_diversity.py`)

`distance(a, b)` weights each axis: style 3, palette 2, type 2, hero 2, nav 1, footer 1, mode 1, shape 1, texture 0.5, imagery 0.5, emphasis 0.5, plus body layouts 2. A score of 0 means identical and 1 means nothing shared.

| Test | v1 | v2 |
|---|---|---|
| Your 3 sites (bedding, wedding, fashion) | **0.00**: all G_EDITORIAL_LIGHT, `#F3F1EC`, NAV-06 + HERO-08 + FOOTER-03 | **0.91**: quiet-luxe / romance / neo-brutal |
| 30 fashion-DTC sites in a row | 1 look | mean 0.81, 5 styles, 11 heroes, 24 palettes |

## 8. Validation that changes for v2 plans

- `plan_rules.validate_plan` checks the archetype allow-lists. Use `director_v2.validate_plan_v2` whenever `plan.style` is set. It checks that every ID exists, that the page starts with a hero, and that no two neighbours share a family.
- `qa.py` calls `validate_plan`. Add the same branch there.
- `patching.PROTECTED_PREFIXES`: add `"/plan/style"` so the reviewer can never patch the DNA.
- P3: `archetype_voice` becomes `director_v2.voice_for(plan, v2, lib)`, which reads `library/voices.json` (24 voices).
