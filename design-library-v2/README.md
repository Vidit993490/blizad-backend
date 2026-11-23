# Design Library v2: no two sites alike

**Problem:** sites from the builder look the same. Cotton Home (bedding), Chennai Wedding Studio and Aesthetica Shop (fashion) all came out with the same `#F3F1EC` page, the same Inter Tight type, the same text-only corner nav, the same giant cut-off marquee hero and the same footer.

**Fix:** a bigger library (**52 new layouts, 24 aesthetic families, 66 palettes, 48 font pairs**, built from 30 researched sites) plus a new orchestrator in which **code** varies the look and the LLM only judges taste and plans the story.

| v1 (what you have) | v2 (this folder) |
|---|---|
| ![](demo/screens/v1-cotton-home.jpg) | ![](demo/screens/v2-cotton-home-1-hero.jpg) |
| ![](demo/screens/v1-chennai-wedding.jpg) | ![](demo/screens/v2-chennai-wedding-1-hero.jpg) |
| ![](demo/screens/v1-aesthetica.jpg) | ![](demo/screens/v2-aesthetica-1-hero.jpg) |

The v2 column was rendered by your own renderer components (v1 and v2 registry merged), with tokens and fonts from `style_dna.py`. The demo content was written for these three businesses, and the stock photos are your existing `renderer/stock` files. More screens are in `demo/screens/`.

---

## 1. Why every site looked the same (diagnosis from your repo)

1. **Archetype funnel.** `matrix.json` sends `ecommerce_dtc`, `wellness_beauty`, `real_estate_architecture` and `agency_branding` to `G_EDITORIAL_LIGHT` first. Across the 10 runs in `api/.live_out/`, 7 came out G or H (light).
2. **An archetype hard-locks the look.**
   - One background and fg colour per archetype.
   - Font pair limited to `seed < 50 ? 0 : 1` (only 2).
   - Accent limited to 4–5 options.
   - 3–5 allowed navs and heroes, and the LLM picks the first "best" one every time. All G runs used NAV-06 + HERO-08 + FOOTER-03.
3. **"Pick with the seed" does not work with LLMs.** At temperature 0.4, the same kind of brief gives the same answer. The model doesn't randomise, and the prompt has no memory of earlier sites.
4. **Each component has one look.** Nothing varies radius, borders, shadows, image grade, texture or emphasis, so the 53 components can't feel different from site to site.
5. **The prompt is big.** P2 carries the full archetype matrix and all 53 catalog lines (~3.8k tokens) for decisions code could make.

## 2. What v2 changes

- **The LLM decides WHAT** (P2v2):
  - It scores the 4 best-fitting aesthetic families.
  - It picks 5–9 content sections, using content *schemas* only, with an order and an intent for each.
- **Code decides HOW** (`api/style_dna.py`). It makes a seeded, weighted draw with **anti-repetition memory** over 13 independent axes:
  - style, mode, palette (66), type pair (48)
  - shape (8): hairline, crisp, soft, round, brutal, arch, corner, framed
  - texture (7), image treatment (7), emphasis (6), density (3), motion
  - nav (16), hero (22), footer (11)
- **Every new layout re-uses an existing content schema.** P3 writes the same JSON it writes today, and a site can be **restyled with zero LLM calls** ("Try another look").
- **Result:**
  - Your 3 sites go from distance **0.00 → 0.91** (1 = nothing shared).
  - 30 fashion sites in a row average **0.81** apart, across 11 heroes and 24 palettes.
  - The P2 prompt shrinks **~33%**, and P1/P2 can move to a cheaper model.

## 3. What's in this folder

| Path | What |
|---|---|
| `01-STYLE-DNA.md` | The orchestrator spec: LLM/code split, sampling maths, memory, reskin, cost, validation changes |
| `02-LIBRARY-CATALOG.md` | Every new layout, style, palette (with hex), type pair and preset (generated from the JSON) |
| `03-RESEARCH.md` | 30 sites researched (fonts, hex, radii from live CSS) and the pattern-to-component map |
| `04-INTEGRATION-PROMPTS.md` | **Paste-ready prompts** for your coding agent, 5 phases, each with a check |
| `renderer/components/v2/` | `nav.tsx` (8), `hero.tsx` (12), `body.tsx` (26), `footer.tsx` (6), `registry-v2.ts` |
| `renderer/styles/v2.css` | The style layer: shape, texture, imagery and emphasis tokens, plus `.v2-*` utilities |
| `renderer/render/fonts-v2.js` | Font loading for any type pair (static and variable fontsource) |
| `library/*.json` | `catalog-v2`, `styles` (24), `palettes` (66), `typepairs` (48), `presets`, `voices` (24); `font-packages.txt` |
| `api/style_dna.py` | Scoring, sampling, layouts, tokens, reskin, distance metric |
| `api/director_v2.py` | Drop-in P2: LLM art direction, then DNA, then a v1-compatible `Plan` with `plan.style` |
| `api/prompts/p2v2.txt` | The new Creative Director prompt |
| `api/test_v2.py`, `api/demo_diversity.py` | Tests (scripted LLM, no cost) and the diversity report |
| `tools/` | Build scripts for styles, palettes, type pairs, catalog doc and demo pages |
| `demo/` | `dna-samples.json` and screenshots (v1 vs v2) |

## 4. What was verified, and what wasn't

**Verified in this session:**
- All 52 components pass TypeScript strict against your real renderer `src`, and a planted error is caught.
- All 52 mount with schema-valid fixtures, with 0 runtime errors and 0 console errors on a clean load.
- All 52 v2 catalog entries pass the API's own `SectionSchema` content validation.
- `test_v2.py`: 6 of 6 pass:
  - a valid plan and valid content for each of the 3 briefs
  - the same LLM answer still gives different sites
  - reskin keeps content valid with no LLM call
  - bad stories are rejected
- All 66 palettes pass the contrast checks.
- The three demo sites render at 1440px. Aesthetica was also checked at 375px: no sideways scroll, mobile layout correct.
- `fonts-v2.js` emits the right imports, and errors clearly when a package is missing.

**Not done yet:**
- Wiring into your API and renderer, and a full live run against OpenRouter. Live runs spend your credits, so `04-INTEGRATION-PROMPTS.md` Phases 1–2 do this with checks.
- Every component checked visually at mobile width. Only three sites were screenshotted, plus the all-components page.
- Lighthouse scores.
- The P2v2 prompt with a real model. Its output schema is validated by `check_art`, and invalid output retries once, as in v1.

**Seen while testing, already in v1:**
- `NAV-07` (centred nav) overlaps long brand names such as "Chennai Wedding Studio".
- The stock library has only five wedding photos, so images repeat. Adding 3–4 photos per niche to `renderer/stock` will help v2 as much as the layouts do.

## 5. Run the checks yourself

```bash
api/.venv/Scripts/python.exe design-library-v2/tools/make_styles.py
```

```bash
api/.venv/Scripts/python.exe design-library-v2/tools/build_library_v2.py
```

```bash
api/.venv/Scripts/python.exe -m pytest -q design-library-v2/api/test_v2.py -p no:cacheprovider
```

```bash
api/.venv/Scripts/python.exe design-library-v2/api/demo_diversity.py
```

## 6. After changing the library: what to re-copy

This folder is the source of truth for the data and the components. The app runs on copies of them, so after any rebuild (`make_styles.py`, `build_library_v2.py`) or component fix, re-copy these:

| Source (here) | Copy (app) | Guard |
|---|---|---|
| `library/{catalog-v2,palettes,presets,styles,typepairs,voices}.json` | `api/app/library/` | `api/tests/test_style_dna.py` fails if they differ |
| `api/prompts/p2v2.txt` | `api/app/library/prompts/p2v2.txt` | `#version:` header checked at load |
| `library/typepairs.json`, `library/catalog-v2.json` | `renderer/src/lib/` | none, so diff by hand |
| `renderer/render/fonts-v2.js` | `renderer/render/` | none |
| `renderer/components/v2/*.tsx` | `renderer/src/components/sections/v2/` | `node tools/smoke_all.mjs` (mount + 390px overflow) |
| `renderer/styles/v2.css` | appended to `globals.css` by `npm run extract` | nothing to copy |
| `library/font-packages.txt` | `npm i` in `renderer/` for any new package | `npm run typecheck` |

`api/style_dna.py` and `api/director_v2.py` are **not** copied verbatim any more. The app versions in `api/app/pipeline/` have app imports, `DNA.from_json`, strict typing and the restyle/voice changes. Port logic changes into them by hand, then run `pytest -q`, `ruff check app tests` and `mypy app` in `api/`.

After re-copying, run `npm run extract && npm run typecheck` in `renderer/` and the smoke page at 1440 and 390, so a new layout is never shipped unmounted.
