# 10 — Copywriting Skill

Bad copy kills a beautiful layout faster than bad spacing. Mid-tier models default to "Elevate your business with cutting-edge solutions". This file is injected into P3 so they don't.

---

## 1. The ten laws

1. **Specific beats impressive.** "Same-week root canals in Koregaon Park" > "Exceptional dental care".
2. **Say what you do in the hero, in plain words.** Clever goes in the second line, never instead of clarity.
3. **Short.** Hero headline ≤ 9 words. Section headlines ≤ 8 words. Paragraphs ≤ 3 sentences. Sentences ≤ 20 words.
4. **One idea per section.** The headline states it; the body proves it.
5. **Numbers prove, adjectives claim.** Use real numbers from the brief. If none, use concrete details (names of services, places, durations), not fake stats.
6. **Write to one person.** "You", not "businesses" or "clients".
7. **Verb-first CTAs**, 2–4 words, consistent: if the hero says "Book a call", the footer says "Book a call" — not "Get in touch".
8. **Rhythm:** alternate a short punchy line with a longer explanatory one.
9. **No filler transitions:** delete "In today's fast-paced world", "Look no further", "We are passionate about".
10. **Honesty:** never invent awards, certifications, famous clients, or exact results. Sample content must carry `"sample": true`.

---

## 2. Banned words & phrases (auto-checked by the linter)

```
elevate, elevated, unlock, unleash, empower, leverage, synergy, seamless, seamlessly,
cutting-edge, state-of-the-art, next-level, game-changer, game-changing, revolutionize,
revolutionary, innovative solutions, one-stop shop, world-class, best-in-class, top-notch,
robust, holistic, tailored solutions, bespoke solutions, in today's fast-paced world,
look no further, we are passionate about, take your business to the next level,
your trusted partner, dive in, delve, harness the power, transform your business,
welcome to our website, lorem ipsum, click here, learn more (as the only CTA), solutions
(more than once per page), journey (unless travel), unparalleled, tapestry, embark
```

Replace with a concrete noun or a number. "Seamless onboarding" → "Live in 48 hours".

---

## 3. Headline formulas (pick per section)

| Formula | Example | Good for |
|---|---|---|
| **What + for whom + outcome** | "Branding and websites for D2C brands that want to scale" | Hero (A, H) |
| **Bold claim + proof line** | "Create desire through disruption." / "40+ brand launches since 2014." | Hero (D) |
| **Not X. Y.** | "We don't just build brands. We build *beliefs*." | Hero (E), manifesto |
| **Place + promise** | "Solving your marketing challenges in the *Asia-Pacific*." | Hero (B), local |
| **Imperative** | "Make the call. Skip the queue." | CTA, D |
| **Number-led** | "15,000+ patients, one family practice." | Stats, H |
| **Problem flip** | "Support that *resolves* itself." | Hero (F) |
| **Irreverent truth** | "We make cool stuff that actually performs." | Hero (C) |
| **Single word** | "CREATE" / "Studio" / "Work" | Mega type (D), section titles (G) |
| **Question (sparingly)** | "Have a project in mind?" | Footer/CTA only |

### Emphasis marking
Mark **1–2 words** per headline with `*asterisks*` — the most meaningful word, usually the outcome, the place or the contrast. Never mark articles or the brand name.

---

## 4. Section copy specs

| Section | Eyebrow | Headline | Body | Notes |
|---|---|---|---|---|
| Hero | 2–5 words, CAPS ok, may use "—" and "·" | ≤ 9 words | lead ≤ 28 words | must contain what you do |
| Logos | — | caption ≤ 6 words ("Trusted by teams at") | — | real names only, else skip section |
| Stats | 2–3 words | — | label ≤ 6 words each | numbers from brief or `sample: true` |
| Manifesto | 1–3 words | — | 35–70 words, first person plural, 1–2 *emphasis* | reads like a belief, not a sales pitch |
| Services | "Services" / "What we do" | ≤ 7 words | item: title 1–3 words, description ≤ 30 words, 3–5 tags | titles are nouns ("Brand identity"), not verbs |
| Work | "Selected work" | ≤ 6 words | item title ≤ 6 words, metric short ("+212% ROAS") | |
| Process | "How we work" | ≤ 7 words | step title 1–2 words, text ≤ 25 words | 3–5 steps, verbs ("Discover", "Design", "Launch") |
| Testimonials | "Kind words" | ≤ 6 words | quote ≤ 40 words (≤ 30 for wall) | specific outcome in each quote |
| Pricing | "Pricing" | ≤ 6 words | plan description ≤ 15 words, 4–7 features ≤ 6 words | |
| FAQ | "FAQ" | ≤ 6 words | answers ≤ 45 words | answer real objections: price, timeline, process |
| CTA | — | ≤ 5 words ("Let's build it.") | ≤ 20 words | |
| Footer tagline | — | ≤ 12 words | — | |

---

## 5. Voice per archetype (inject only the chosen one)

**A_NEON_NOIR — Confident operator.** Short declaratives, numbers, "one team" framing. Light swagger, never arrogant.
> "One team for your brand, packs, website and AI search." · "From brief to live in 6 weeks."

**B_CINEMATIC — Storyteller.** Sensory, place-specific, emotional verbs (reach, move, feel). Longer leads allowed.
> "Harness the power of creative content and reach over a billion consumers in Asia." → rewrite without "harness": "Reach over a billion consumers in Asia with stories they actually watch."

**C_RAW_WIRE — Irreverent builder.** Lowercase energy, a little rude, technical jokes, brackets and arrows.
> "We make cool stuff that performs." · "[ ships weekly ]" · "No decks. Just builds."

**D_MEGA_TYPE — Chant.** Imperatives, 1–3 word lines, repetition, rhythm.
> "Create. Disrupt. Deliver." · "Loud brands win."

**E_LUXE_SERIF — Quiet authority.** Few words, elevated vocabulary (but not "elevate"), restraint, no exclamation marks.
> "Crafted for those who notice." · "We don't just build brands. We build *beliefs*."

**F_SPATIAL_GLOW — Precise visionary.** Clear benefit, calm, future-facing, no hype words.
> "Support that *resolves* itself." · "Every answer, in under a second."

**G_EDITORIAL_LIGHT — Thoughtful maker.** Warm, considered, crafted; serif-italic word for contrast.
> "Brands with a *point of view*." · "We design slowly so you can grow quickly."

**H_SWISS_PREMIUM — Clear and reassuring.** Plain language, facts, outcomes, zero jargon.
> "Same-week appointments. Transparent pricing." · "Book online in under a minute."

---

## 6. Image prompts (for every ImageSlot)

Write `image_prompt` as: **subject + setting + light + lens/composition + colour grade + archetype mood**. 10–20 words.

| Archetype | Example image_prompt |
|---|---|
| A | "skincare bottle on saturated lime backdrop, hard studio flash, centered, crisp shadows, editorial product shot" |
| B | "bartender pouring cocktail, rooftop at blue hour, shallow depth of field, 35mm film grain, moody teal-orange grade" |
| C | "white wireframe 3D render of city block on black, isometric, thin lines, monochrome, technical" |
| D | "sprinter mid-stride, harsh direct flash, motion blur, high contrast, saturated red background" |
| E | "marble classical bust, chiaroscuro lighting, black background, warm highlights, still life, museum quality" |
| F | "abstract glowing glass sphere floating in dark blue space, volumetric light, soft bloom, minimal" |
| G | "ceramic vase on warm beige seamless paper, soft window light, long shadow, minimal still life" |
| H | "dentist explaining x-ray to smiling patient, bright modern clinic, natural light, candid, eye level" |

`alt` text describes what's in the image for screen readers (≤ 15 words), never "image of".

---

## 7. Sample content policy (when the user gave no data)

| Field | Allowed sample | Not allowed |
|---|---|---|
| Stats | Round, modest, plausible ("40+ projects") with `sample: true` | Precise fake numbers ("2,347 clients"), revenue claims |
| Testimonials | Generic role ("Founder, D2C skincare brand") with `sample: true` | Real-sounding full names of real people, famous brands |
| Logos | Skip LOGOS sections entirely | Invented company names presented as clients |
| Awards | Skip | Any award name |
| Team | Role titles, first names, `sample: true` | Real people |
| Prices | Only if user gave them; else omit PRICING | Made-up prices |

The editor UI highlights every `sample: true` item so the user replaces it before publishing.
