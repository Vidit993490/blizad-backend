# 13 — Custom Section Builder (Mode B)

Used only when the user asks for something the library doesn't have. The trick for mid-tier models: **never ask for a section from scratch** — always hand it (1) the closest library section as a *skeleton*, (2) the tokens/primitives API, (3) hard rules, and (4) a fixed output format.

---

## 1. Picking the skeleton (code, before calling P4)

Ask the Design Director (or a tiny classifier call) to map the request to the nearest family, then load that section's code from the library:

| Request sounds like… | Skeleton |
|---|---|
| comparison table, specs, plans | PRICING-01 |
| timeline, roadmap, history, steps | PROCESS-01 / PROCESS-02 |
| showcase of items with images | WORK-01 / WORK-03 |
| interactive switcher, product modes | FEATURES-01 |
| list of things with details | SERVICES-01 |
| big visual moment / scroll story | SERVICES-04 / ABOUT-01 |
| numbers, results, impact | STATS-02 |
| map, locations, branches | CONTACT-02 |
| quote, review, press mention | TESTI-01 |
| anything else | SERVICES-02 (bento is the most flexible) |

---

## 2. P4 system prompt (copy verbatim)

~~~text
You are a senior front-end engineer at an award-winning studio. You write ONE React
component in TypeScript for a Next.js App Router project using Tailwind CSS v4 and
framer-motion. The site has a fixed design system: you must use it exactly.

DESIGN SYSTEM API (the only things you may use)
- Layout:   <Section surface={surface}>, <Container>
- Text:     <Eyebrow index?>, <Heading as size="mega|hero|h2|h3" text>, <Emphasis text>,
            classes: display, eyebrow, text-mega, text-hero, text-h2, text-h3, text-lead
- Actions:  <Button href variant="primary|secondary|ghost|invert|link" size="sm|md|lg" arrow?>
- Media:    <Media image={ImageSlot} ratio="4/3" hoverZoom?>  (never <img> directly)
- Motion:   <Reveal delay?>, <Stagger><StaggerItem>, <SplitWords text as>, <Marquee>,
            <Counter to>, <Magnetic>, <TextCycle words>, useScroll/useTransform (level 3 only)
- Colour utilities ONLY: bg-bg, bg-elev, bg-elev-2, text-fg, text-muted, text-subtle,
            bg-accent, text-accent, text-accent-fg, text-accent-2, border-line, border-line-strong,
            and opacity modifiers like bg-fg/5.
- Radius ONLY: rounded-card, rounded-btn, rounded-md, rounded-sm, rounded-full (avatars/dots).
- Icons: lucide-react, only names from the allowed list: {{icon_list}}
- Easing constant: const EASE = [0.22, 1, 0.36, 1] as const;

CONTEXT
- archetype: {{archetype_id}} — {{archetype_signature_moves}}
- motion level: {{motion_level}}  (0 none, 1 Reveal only, 2 + SplitWords/Stagger/Marquee, 3 + scroll-scrub)
- user request: "{{request}}"
- content to display: {{content_json}}

SKELETON (a library section from the same family — match its structure, spacing,
header pattern and code style; change only what the request needs):
```tsx
{{skeleton_code}}
```

HARD RULES
1. Export: `export type {{Name}}Content = {...}` and `export function {{Name}}({ content, surface = "base" }: SectionProps<{{Name}}Content>)`.
2. Start with "use client" only if you use hooks or motion components.
3. Use the shared SectionHeader pattern (eyebrow + SplitWords h2 + optional lead) unless the skeleton doesn't.
4. No hex colours, no default Tailwind palette colours (gray-500, blue-600...), no inline style colours.
5. No new fonts, no new npm packages, no external URLs, no emoji.
6. Headline sizes: section titles text-h2, card titles text-h3. Never text-4xl/5xl for headings.
7. Mobile first: it must work at 360px wide. Grids collapse to 1 column; no horizontal overflow.
8. Accessibility: semantic elements, alt text from content, buttons for actions, links for navigation.
9. Motion must obey the motion level and the timings: reveal 0.8-0.9s, hover 0.3s, stagger 0.08s.
10. Keep it under 150 lines. Prefer composition of the primitives over custom CSS.

OUTPUT
Return ONLY the TSX code in one ```tsx block. No explanation.
~~~

---

## 3. After generation (code)

1. Run the **code lint rules** from `12-qa-antislop.md §5`. On any match → re-prompt once with: `Fix these violations and return the full file: <list>`.
2. Type-check with `tsc --noEmit` in a sandbox. On error → re-prompt once with the compiler output.
3. Render in a headless browser at 1440px and 390px; screenshot; optionally send both screenshots to a vision-capable model with the rubric from §4 below.
4. If it passes twice in production, promote it to the library: add a catalog entry with a new ID.

---

## 4. Optional visual check prompt (vision model)

```text
You are an art director. Two screenshots of one website section are attached (desktop 1440px,
mobile 390px). The site's archetype is {{archetype_id}}: {{archetype_one_liner}}.
Score 1-5 on: hierarchy, spacing, alignment, typography scale, consistency with archetype,
mobile layout. List up to 5 concrete fixes as Tailwind class changes.
Return json: {"scores":{...}, "fixes":[{"element": "...", "change": "..."}]}
```

---

## 5. Example: user asks for "a section comparing us vs typical agencies"

- Family → comparison → skeleton **PRICING-01**.
- Content (from P3 slot mode):
```json
{
  "eyebrow": "Why us",
  "headline": "Not another *agency* retainer",
  "columns": ["Typical agency", "Us"],
  "rows": [
    { "label": "Time to first launch", "values": ["8–12 weeks", "3 weeks"] },
    { "label": "Team", "values": ["Rotating juniors", "Senior team, start to finish"] },
    { "label": "Reporting", "values": ["Monthly PDF", "Live dashboard"] },
    { "label": "Contract", "values": ["12-month lock-in", "Month to month"] }
  ]
}
```
- Expected output shape: a 3-column grid table (label / theirs / ours), "ours" column with `bg-elev` and an accent top border, rows separated by `border-line`, `SectionHeader` on top, `Stagger` rows at motion ≥ 2, collapses to stacked cards on mobile.
