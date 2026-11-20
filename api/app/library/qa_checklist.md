## 1.The "AI slop" list — patterns that instantly look generic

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
