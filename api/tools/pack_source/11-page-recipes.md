# 11 — Page Recipes (section order per business type)

A recipe is a **default storyline**: the order in which a visitor's questions get answered. The Design Director starts from the recipe, then swaps variants to fit the archetype (each slot lists options in preference order; pick the first one allowed for the archetype, using the seed for ties).

Storyline every home page follows:
**Hook (hero) → Proof (logos/stats) → What (services) → Evidence (work/results) → How (process) → Trust (testimonials/FAQ) → Action (CTA)**

**Precedence rule:** the `nav`, `hero` and `footer` lines are *preferences*. The archetype's allowed lists in `03-archetypes.md §0` always win: pick the first recipe option that the archetype allows; if none is allowed, pick from the archetype's own list (seed tie-break). For body slots, if no option is allowed, drop the slot if it is optional, otherwise use the closest family from `catalog.json`.

Notation: `slot: OPTION-A | OPTION-B` · `(opt)` = optional · `[inverse]` / `[accent]` = recommended surface.

---

## R1 · Agency / Studio (marketing, branding, dev)
```
nav:         NAV-02 | NAV-01 | NAV-04 | NAV-05
hero:        HERO-01 | HERO-06 | HERO-02 | HERO-03 | HERO-07 | HERO-08
proof:       LOGOS-02 | LOGOS-01
statement:   ABOUT-01                         (opt)
services:    SERVICES-02 | SERVICES-01 | SERVICES-03
work:        WORK-04 | WORK-01 | WORK-02
results:     STATS-01 [inverse]
process:     PROCESS-01 | PROCESS-02          (opt)
trust:       TESTI-02 | TESTI-01
cta:         CTA-01 | CTA-03
footer:      FOOTER-01 | FOOTER-02 | FOOTER-05
```
Inner pages: **Services** (HERO-01 small → SERVICES-04 → PROCESS-01 → FAQ-01 → CTA-02) · **Work** (WORK-01 → CTA-03) · **About** (ABOUT-02 → STATS-02 → TEAM-01 → CTA-01) · **Contact** (CONTACT-01).

## R2 · SaaS / AI product
```
nav:         NAV-01 | NAV-02
hero:        HERO-10 | HERO-04 | HERO-01
proof:       LOGOS-01
features:    FEATURES-01 | SERVICES-04
deep-dive:   SERVICES-04 | SERVICES-02
results:     STATS-02
trust:       TESTI-02 | TESTI-01
pricing:     PRICING-01                       (only if prices given)
faq:         FAQ-01
cta:         CTA-02 [accent] | CTA-01
footer:      FOOTER-01 | FOOTER-03
```

## R3 · Local service (clinic, dental, salon, trades, gym)
```
nav:         NAV-02 | NAV-07 | NAV-01
hero:        HERO-05 | HERO-01
services:    SERVICES-02 | SERVICES-01
about:       ABOUT-02
prices:      PRICELIST-01                      (if prices given)
results:     STATS-01                          (opt)
trust:       TESTI-01
faq:         FAQ-01
visit:       CONTACT-02
cta:         CTA-02 [accent]
footer:      FOOTER-04 | FOOTER-02
```
Must-haves: phone number in nav CTA or hero secondary, hours, address, map. Motion ≤ 1 for clinics.

## R4 · Restaurant / Bar / Café
```
nav:         NAV-07 | NAV-03
hero:        HERO-02 | HERO-09 | HERO-05
story:       ABOUT-01 | ABOUT-02
menu:        PRICELIST-01
gallery:     GALLERY-01
signature:   WORK-03                           (signature dishes / experiences)
trust:       TESTI-01                          (opt)
reserve:     CTA-02 [accent] | CTA-03
visit:       CONTACT-02
footer:      FOOTER-02 | FOOTER-03
```
Primary CTA: "Book a table". Show hours above the fold on mobile (hero lead or secondary CTA).

## R5 · Hotel / Travel
```
nav:         NAV-07 | NAV-03 | NAV-04
hero:        HERO-02 | HERO-09
manifesto:   ABOUT-01
rooms:       WORK-03 | WORK-02                 (rooms / experiences)
gallery:     GALLERY-01
amenities:   SERVICES-02
trust:       TESTI-01
location:    CONTACT-02
cta:         CTA-02 [accent]
footer:      FOOTER-02 | FOOTER-03
```

## R6 · Personal brand / Creator / Coach
```
nav:         NAV-08 | NAV-04 | NAV-03
hero:        HERO-02 | HERO-05 | HERO-03
proof:       LOGOS-01 ("As seen on")          (only if real)
about:       ABOUT-02
offers:      SERVICES-04 | SERVICES-02         (courses, coaching, speaking)
results:     STATS-01
content:     BLOG-01 | WORK-02                 (videos, articles, podcast)
trust:       TESTI-02
cta:         CTA-03 | CTA-01
footer:      FOOTER-01 | FOOTER-02
```

## R7 · Consultant / Legal / Finance
```
nav:         NAV-02 | NAV-07
hero:        HERO-01 | HERO-05 | HERO-09
proof:       LOGOS-02 | LOGOS-01               (only if real)
statement:   ABOUT-01
practice:    SERVICES-01
results:     STATS-02
process:     PROCESS-02
team:        TEAM-01
trust:       TESTI-01
faq:         FAQ-01
cta:         CTA-02 [accent]
footer:      FOOTER-04 | FOOTER-02
```

## R8 · E-commerce / DTC brand landing
```
nav:         NAV-01 | NAV-06
hero:        HERO-08 | HERO-03 | HERO-05
products:    WORK-02 | WORK-01                 (product cards)
story:       ABOUT-01
benefits:    SERVICES-02
gallery:     GALLERY-01                        (UGC / lifestyle)
trust:       TESTI-02 | TESTI-01
faq:         FAQ-01
cta:         CTA-03 | CTA-02 [accent]
footer:      FOOTER-01 | FOOTER-03
```

## R9 · Event / Conference / Music
```
nav:         NAV-04 | NAV-05
hero:        HERO-03 | HERO-04 | HERO-02
about:       ABOUT-01
lineup:      TEAM-01                           (speakers / artists)
schedule:    PROCESS-02 | PRICELIST-01         (agenda; PRICELIST works as a timetable)
tickets:     PRICING-01
venue:       CONTACT-02
partners:    LOGOS-01                          (only if real)
cta:         CTA-03 | CTA-01
footer:      FOOTER-01 | FOOTER-05
```

## R10 · Portfolio (photographer, architect, designer)
```
nav:         NAV-06 | NAV-04
hero:        HERO-08 | HERO-05 | HERO-02
work:        SERVICES-03 | WORK-01 | WORK-02   (SERVICES-03 as an index of projects)
gallery:     GALLERY-01
about:       ABOUT-02
clients:     LOGOS-01                          (opt)
cta:         CTA-01 | CTA-03
footer:      FOOTER-03 | FOOTER-01
```

## R11 · Education / Course
```
nav:         NAV-02 | NAV-01
hero:        HERO-01 | HERO-10
proof:       STATS-01
curriculum:  SERVICES-01 | PROCESS-01
instructor:  ABOUT-02
outcomes:    WORK-03
trust:       TESTI-02 | TESTI-01
pricing:     PRICING-01
faq:         FAQ-01
cta:         CTA-02 [accent]
footer:      FOOTER-02 | FOOTER-04
```

## R12 · Nonprofit
```
nav:         NAV-02 | NAV-07
hero:        HERO-05 | HERO-02
mission:     ABOUT-01
impact:      STATS-02
programs:    WORK-03 | SERVICES-02
stories:     TESTI-01
partners:    LOGOS-01                          (only if real)
donate:      CTA-02 [accent]
footer:      FOOTER-02 | FOOTER-04
```

---

## Industry → recipe map

| Industry | Recipe |
|---|---|
| agency_marketing, agency_branding, studio_dev_web | R1 |
| saas_b2b, ai_product, fintech_finance (product) | R2 |
| healthcare_clinic, wellness_beauty, local_trades, fitness_sports (single location) | R3 |
| restaurant_bar_cafe | R4 |
| hotel_travel | R5 |
| creator_personal_brand | R6 |
| legal_consulting, fintech_finance (advisory), construction_industrial | R7 |
| ecommerce_dtc, luxury_fashion | R8 |
| event_music_nightlife, gaming_web3 (launch/event) | R9 |
| photo_film, real_estate_architecture | R10 |
| education_course | R11 |
| nonprofit | R12 |
| other | R1 (services business) or R2 (product) |

---

## Rhythm checklist (the director applies this after picking)

- [ ] No two adjacent sections from the same **family** (see `catalog.json` → `family`).
- [ ] Dense → airy → dense alternation (dense: grid, list, pricing, faq · airy: statement, quote, cta, gallery).
- [ ] Max one `inverse` and one `accent` surface per page; they are not adjacent.
- [ ] The section right after the hero is short (logos, stats or statement) — it lets the hero breathe.
- [ ] The last body section before the footer is a CTA, unless the footer is FOOTER-02/03 (which contain one) — then end with TESTI or FAQ.
- [ ] Home page 6–10 body sections; inner pages 3–6.
