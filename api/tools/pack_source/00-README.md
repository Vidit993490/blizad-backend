# High-End Website Builder — Design Skill Pack

A complete prompt + code library that lets a **mid-tier model (GPT-4o-mini / GPT-4.1-mini / DeepSeek-V3 class)** produce websites that look like award-level studio work.

Inspired by the design language of: **UnFoldMart, AJ Marketing, Halo Lab, basement.studio, BulletProof, The Creed, Dogstudio, Active Theory, Cuberto, Lusion, Obys, Immersive Garden, Locomotive, Studio Dumbar, Instrument, Unseen, Preymaker.**
(We borrow *patterns* — layout ideas, motion ideas, typographic attitude — never their logos, copy, images or brand assets.)

---

## 1. The one idea that makes this work

> **Weak models fail at *designing*. They are good at *choosing* and *filling*.**

Generic AI websites happen because the model is asked to invent layout, spacing, type scale, colour, motion and copy all at once. A mid-tier model averages everything into "purple gradient + three cards + Get Started".

This pack removes design invention from the model's job:

| Layer | Who does it | How |
|---|---|---|
| Design tokens (colour, type, radius, spacing, motion) | **Code** (template fill) | 8 hand-tuned archetype presets |
| Primitives (Button, Reveal, Marquee, Magnetic…) | **Static files** | Shipped verbatim, never regenerated |
| Section components (8 navs, 10 heroes, 30+ sections, 5 footers) | **Static files** | Prop-driven, token-styled |
| Which archetype / which variants / which order | **LLM (Design Director)** | Picks IDs from a catalog using rules |
| Words, structure of content | **LLM (Copywriter)** | Writes JSON that matches the props |
| Custom one-off sections | **LLM (Section Builder)** | Uses a skeleton + rules, only when needed |
| Final check | **LLM (Reviewer)** + linter | Checklist, auto-fix |

The result: the **ceiling** of quality comes from the library (human-designed), and the **floor** is protected by the rules. The model can't make it ugly because it never touches the parts that make things ugly.

---

## 2. Two build modes

**Mode A — Library mode (recommended, default).**
Sections live in your codebase as real React components. The LLM outputs only `plan.json` + `content.json`. Your renderer maps IDs → components. Fast, cheap, consistent, almost impossible to break.

**Mode B — Generative mode (for custom requests).**
When a user asks for something not in the library ("a section showing our 3D printer specs as a rotating exploded diagram"), the Section Builder prompt writes a new TSX component, *using the closest library section as a reference skeleton* plus the token system. Output is reviewed and can be promoted into the library.

You can mix: 90% library sections + 10% generated.

---

## 3. Pipeline overview

```
 User request
     │
     ▼
 [P1 Intake]           → brief.json        (business, audience, tone, goals, assets)
     │
     ▼
 [P2 Design Director]  → plan.json         (archetype, tokens tweaks, pages, section IDs)
     │                     uses: catalog.json + 03-archetypes + 11-page-recipes
     ▼
 [P3 Copywriter]       → content.json      (props for every section)
     │                     uses: 10-copywriting + section prop schemas
     ▼
 [Renderer — code]     → tokens.css, layout.tsx, page.tsx   (no LLM)
     │
     ├── (only for custom sections) [P4 Section Builder] → CustomX.tsx
     ▼
 [P5 Reviewer]         → issues[] + patches (uses 12-qa-antislop)
     ▼
 Preview / editor
```

Each prompt receives **only the slice of the library it needs** (catalog one-liners for the director; one section spec for the builder). Small context = better obedience from mid-tier models.

---

## 4. Files in this pack

| File | Purpose | Fed to |
|---|---|---|
| `01-orchestrator.md` | Pipeline, all system prompts (P1–P5), JSON schemas, model settings | Your backend |
| `02-intake-classifier.md` | Business taxonomy, personality axes, archetype selection matrix | P1, P2 |
| `03-archetypes.md` | 8 style systems with full token presets | P2 + renderer |
| `04-foundation.md` | `globals.css`, Tailwind v4 theme, fonts, all primitives (code) | Static files |
| `05-nav.md` | 8 navigation variants (code) | Library / P4 |
| `06-hero.md` | 10 hero variants (code) | Library / P4 |
| `07-sections.md` | 30+ body sections (code) | Library / P4 |
| `08-footer.md` | 5 footer variants (code) | Library / P4 |
| `09-motion.md` | Motion recipes, intensity levels, Lenis smooth scroll | Static + P4 |
| `10-copywriting.md` | Headline formulas, banned words, tone per archetype | P3 |
| `11-page-recipes.md` | Section order per business type | P2 |
| `12-qa-antislop.md` | Quality checklist, anti-patterns, reviewer rubric | P5 + linter |
| `13-custom-section-builder.md` | Prompt + rules for generating new sections | P4 |
| `catalog.json` | Machine-readable index of every component ID | P2 + renderer |

---

## 5. Assumed stack

- **Next.js 15 (App Router) + React 19 + TypeScript**
- **Tailwind CSS v4** (CSS-first `@theme`)
- **framer-motion** (v11/12) for motion · **lucide-react** for icons · **clsx** for class joining
- Optional: **lenis** (smooth scroll) for motion level 3

Install once in your generated project template:

```bash
npm i framer-motion lucide-react clsx lenis
```

> Do **not** use `tailwind-merge` with this system: it mis-classifies custom utilities like `text-hero` as colours and silently deletes them.

Porting to Vite/Astro/plain HTML: tokens + CSS are framework-agnostic; components translate 1:1 (replace `next/link` with `<a>`).

---

## 6. Quick start (what to wire in your backend)

1. Copy `04-foundation.md` code into your project template (`app/globals.css`, `components/ui/*`).
2. Copy section components from `05`–`08` into `components/sections/*`, export them through a registry keyed by ID (`NAV-01` → `NavFloatingPill`).
3. Load `catalog.json` in the backend.
4. Run prompts P1 → P2 → P3 from `01-orchestrator.md` (JSON mode on).
5. Renderer: write `tokens.css` from the archetype preset + plan overrides, generate `page.tsx` that renders `registry[section.id]` with `content[section.key]`.
6. Run P5 Reviewer + the automated checks in `12-qa-antislop.md`.
