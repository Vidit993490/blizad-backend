# Integrating Design Library v2 — paste-ready prompts for your coding agent

Paste the **Master prompt** first, then run the phases one at a time. Each phase ends with a check that must pass before
you start the next one. Nothing in `design-library-v2/` needs to be rewritten: the phases copy it into place and wire it up.

> The repo is not under git. Before Phase 1, run `git init && git add -A && git commit -m "before v2"` (or zip the folder), so every phase can be undone.

---

## Master prompt

```text
You are integrating design-library-v2 into the website-builder repo (api/ = FastAPI pipeline, renderer/ = Vite+React
renderer). Read design-library-v2/README.md and 01-STYLE-DNA.md fully before touching code.

Goal: stop generated sites from looking alike. Code (api/app/pipeline/style_dna.py) decides the LOOK: style, palette, type
pair, shape, texture, imagery, emphasis, density, motion, nav, hero, footer and layouts. The LLM (prompt p2v2) only ranks taste
and plans the content story. v1 stays working: a plan WITHOUT "style" goes through the old path unchanged.

Rules:
- Do not edit the generated files (registry.ts, supported.json, globals.css, primitives.tsx, body/hero/nav/footer.tsx).
  Change the generators (renderer/tools/extract_pack.mjs, api/tools/build_library.py) instead.
- Copy the v2 files exactly as given. Their tests already pass: 6 pytest tests, tsc, and 52 of 52 components mounted.
- After each phase, run the phase check and paste the output.
- Keep the v1 path alive behind a flag: settings.style_engine = "v2" | "v1" (default "v2").
```

---

## Phase 1: Renderer (components, CSS, fonts)

```text
1. Fonts: cd renderer && npm i $(cat ../design-library-v2/library/font-packages.txt | tr '\n' ' ')
   (71 @fontsource packages, all verified on npm. Each page bundles only its own pair.)
2. Copy design-library-v2/renderer/components/v2/*.tsx and registry-v2.ts to renderer/src/components/sections/v2/.
   This folder is hand-maintained (not extracted).
3. Copy design-library-v2/library/typepairs.json to renderer/src/lib/typepairs.json, and
   design-library-v2/renderer/render/fonts-v2.js to renderer/render/fonts-v2.js.
4. In renderer/tools/extract_pack.mjs:
   a) Add this to PATCHES["ui/primitives"]:
      { why: "v2: [data-media] lets the Style DNA shape/imagery tokens style every Media",
        from: '<div className={cn("group/media relative overflow-hidden bg-elev", rounded && "rounded-card", className)} style={{ aspectRatio: ratio }}>',
        to:   '<div data-media="" className={cn("group/media relative overflow-hidden bg-elev", rounded && "rounded-card", className)} style={{ aspectRatio: ratio }}>' }
   b) Change the globals line to append the v2 style layer:
      write("src/styles/globals.css", one("04-foundation.md", "app/globals.css") + "\n\n" +
            readFileSync(resolve(root, "../design-library-v2/renderer/styles/v2.css"), "utf8"));
   c) After the registry.ts write, merge in v2:
      const v2cat = JSON.parse(readFileSync(resolve(root, "../design-library-v2/library/catalog-v2.json"), "utf8"));
      const regPath = join(root, "src/components/sections/registry.ts");
      writeFileSync(regPath, readFileSync(regPath, "utf8")
        .replace("export const registry = {", 'import { registryV2 } from "./v2/registry-v2";\n\nexport const registry = {\n  ...registryV2,'));
      writeFileSync(join(root, "src/components/sections/supported.json"), JSON.stringify([...ids, ...Object.keys(v2cat)]) + "\n");
5. In renderer/render/build.js, replace the fonts line with:
      import { fontsForTypePair } from "./fonts-v2.js";
      const fonts = plan?.style?.type ? fontsForTypePair(plan.style.type) : fontsFor(plan?.archetype, plan?.theme?.font_pair);
6. In renderer/src/smoke/main.tsx, also mount v2 ids, each with fixtures[catalogV2[id].schema] (the v2 entry's schema id).
   design-library-v2/tools/build_demo.py and its "all" page show the pattern.
7. npm run extract && npm run typecheck && node tools/smoke_all.mjs

CHECK: typecheck is clean, the smoke test reports 105 components OK (53 v1 + 52 v2), and there are no console errors.
```

---

## Phase 2: API (library, director, schemas, QA)

```text
1. Copy design-library-v2/api/style_dna.py and design-library-v2/api/director_v2.py to api/app/pipeline/.
   In director_v2.py, change the import to `from app.pipeline.style_dna import ...`, set
   PROMPT_FILE = LIBRARY_DIR / "prompts" / "p2v2.txt", and point voices_file at api/app/library/voices.json.
2. Copy into api/app/library/: library/{catalog-v2.json, styles.json, palettes.json, typepairs.json, presets.json, voices.json}
   and api/prompts/p2v2.txt (keep its first line "#version: p2v2-1").
3. api/app/pipeline/library.py:
   - load_library(): catalog = {**catalog.json, **catalog-v2.json}; prompts += "p2v2".
   - Add a cached `load_v2()` that calls style_dna.load_v2(...) with LIBRARY_DIR, reading the v2 json files from LIBRARY_DIR
     (adjust load_v2's paths: it currently expects <dir>/library/*.json).
4. api/app/pipeline/schemas.py: add `style: dict[str, Any] | None = None` to Plan, then delete the PlanV2 subclass
   in director_v2.py and use Plan.
5. api/app/pipeline/orchestrator.py: when settings.style_engine == "v2", call
   plan, tokens, dna, notes = run_design_director_v2(llm, lib, v2, brief, salt=<version id or uuid4>, recent=<recent dnas>)
   and build ResolvedTokens(tokens=tokens, theme=plan.theme, seed=0, notes=notes). Everything after (P3, P5) is unchanged.
   Thread `salt` and `recent` through generate_site(...) as keyword arguments.
6. Recent memory: add jobs/store.py recent_styles(limit=40) ->
   select plan->'style' from wb_versions where plan ? 'style' order by created_at desc limit 40
   Pass the list as `recent`. Give guests their own memory too (same query, no user filter: variety is global).
7. api/app/pipeline/copywriter.py: archetype_voice = voice_for(plan, v2, lib) when plan.style is set.
8. api/app/pipeline/qa.py: when plan.style is set, use director_v2.validate_plan_v2(plan, v2) in place of validate_plan(...).
   api/app/pipeline/patching.py: add "/plan/style" to PROTECTED_PREFIXES.
9. Move design-library-v2/api/test_v2.py to api/tests/test_style_dna.py (fix the imports) and run the whole suite.

CHECK: pytest -q passes (old tests plus the 6 new ones). Run tools/run_live.py on the 3 user briefs (bedding, wedding studio,
fashion shop), render all three, and screenshot each hero. They must show different styles, palettes, fonts and heroes.
```

---

## Phase 3: "Try another look" (zero LLM cost)

```text
Add POST /generations/{id}/reskin:
  1. Load the version (plan, content, brief).
  2. new = style_dna.reskin(DNA(**plan.style), v2, brief, sections=[{key, schema: v2.schema_of(id)} for body sections], salt=uuid4(), recent=recent_styles())
  3. Copy the plan, replacing nav.id, footer.id, the hero id, each section id (new.layouts[key]) and plan.style (new.to_json()).
  4. tokens, notes = resolve_tokens_v2(new, v2, brief); write a new wb_versions row with the SAME content and enqueue a render.
  5. Validate with validate_content(new_plan, content, lib): it must pass (layouts share schemas).
In the builder UI, add a "Try another look" button next to Regenerate, rate-limited like a render.

CHECK: clicking it 5 times gives 5 visibly different sites with identical text, and the LLM log shows 0 calls.
```

---

## Phase 4: Cost

```text
Per-stage models in api/app/core/config.py: openrouter_model_intake, _plan, _copy, _review.
Set intake and plan to a cheaper model (e.g. openai/gpt-4.1-mini or deepseek); keep copy and review on the current model.
Variety no longer depends on the plan model, so this is safe. Watch plan_invalid errors in llm_log for a week; if they rise
above 3%, move only plan back.

CHECK: cost per site in llm_log drops, and plan_invalid stays under 3%.
```

---

## Phase 5: Growing the library (how to add a style or a layout)

```text
New layout:
  1. Write the component in renderer/src/components/sections/v2/<family>.tsx. It must take an EXISTING schema type
     (SectionProps<ServicesBentoContent>, etc.) and use the primitives and tokens: never hard-code brand colours
     or fonts; use var(--r-lg), var(--border-w), var(--shadow-card), .v2-card, Media.
  2. Add it to registry-v2.ts and to design-library-v2/library/catalog-v2.json
     (props "same as <SCHEMA-ID>", schema, family, density, best_for).
  3. Add it to body_prefer of the styles it suits. If it only fits a few styles, add it to restricted_layouts (tools/make_styles.py).
New style: add an S(...) row in tools/make_styles.py (pools must reference existing ids), then run
  python tools/make_styles.py && python tools/build_library_v2.py   ← fails loudly if any axis resolves to < 2 options.
New palette: add it to library/_src_palettes.json, plus its mood tags in MOOD (build_library_v2.py). The build contrast-checks it.
New font pair: add a row to PAIRS (verify the package with `npm view @fontsource-variable/<name> version`), rebuild, npm i.
Always finish with: pytest, tsc, the smoke page, and api/demo_diversity.py (the user's 3 sites must stay > 0.8 apart).
```
