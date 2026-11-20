# 02 — Intake & Classifier: Business → Design Direction

How the orchestrator turns "I run a dental clinic in Pune" or "we're a performance marketing agency" into a design direction. This file is injected (in parts) into P1 and P2.

---

## 1. Industry taxonomy

| Key | Includes | Typical goal |
|---|---|---|
| `agency_marketing` | performance, social, influencer, SEO, PR agencies | leads |
| `agency_branding` | branding, design, packaging studios | leads / portfolio |
| `studio_dev_web` | web/app dev shops, creative tech | leads |
| `saas_b2b` | software products, platforms, tools | signups |
| `ai_product` | AI apps, agents, LLM tools, ML platforms | signups |
| `fintech_finance` | banks, payments, wealth, accounting, insurance | signups / leads |
| `legal_consulting` | law firms, management consulting, advisory | leads |
| `luxury_fashion` | fashion labels, jewellery, watches, premium goods | sales / awareness |
| `real_estate_architecture` | developers, brokers, architects, interior design | leads |
| `restaurant_bar_cafe` | restaurants, bars, cafés, bakeries | bookings |
| `hotel_travel` | hotels, resorts, tour operators, villas | bookings |
| `fitness_sports` | gyms, studios, coaches, sports clubs | signups / bookings |
| `wellness_beauty` | spas, salons, skincare, yoga, therapy | bookings |
| `healthcare_clinic` | clinics, dental, hospitals, diagnostics | bookings |
| `education_course` | schools, edtech, courses, coaching programs | signups |
| `creator_personal_brand` | influencers, speakers, authors, coaches | awareness / signups |
| `photo_film` | photographers, videographers, production houses | portfolio / leads |
| `ecommerce_dtc` | D2C brands, product launches | sales |
| `event_music_nightlife` | conferences, festivals, artists, clubs | signups / sales |
| `nonprofit` | NGOs, foundations, causes | donations |
| `local_trades` | plumbers, electricians, cleaners, movers | leads (calls) |
| `construction_industrial` | construction, manufacturing, logistics | leads |
| `gaming_web3` | game studios, crypto, NFT, esports | awareness / signups |

---

## 2. Personality axes (1–5)

| Axis | 1 | 3 | 5 |
|---|---|---|---|
| **energy** | calm, slow, quiet | balanced | loud, kinetic, high-impact |
| **luxury** | accessible, everyday | polished | exclusive, rare |
| **playfulness** | serious, formal | warm | irreverent, cheeky |
| **tech** | human, organic, crafted | modern | technical, futuristic |
| **trust** | casual | professional | regulated, safety-critical |

### Default personality by industry (used when the user gives no hints)

| Industry | energy | luxury | playful | tech | trust |
|---|---|---|---|---|---|
| agency_marketing | 4 | 3 | 3 | 3 | 3 |
| agency_branding | 3 | 4 | 3 | 2 | 3 |
| studio_dev_web | 4 | 3 | 4 | 5 | 3 |
| saas_b2b | 3 | 3 | 2 | 4 | 4 |
| ai_product | 3 | 3 | 2 | 5 | 3 |
| fintech_finance | 2 | 4 | 1 | 4 | 5 |
| legal_consulting | 2 | 4 | 1 | 2 | 5 |
| luxury_fashion | 2 | 5 | 2 | 2 | 3 |
| real_estate_architecture | 2 | 4 | 1 | 2 | 4 |
| restaurant_bar_cafe | 3 | 3 | 3 | 1 | 2 |
| hotel_travel | 2 | 4 | 2 | 1 | 3 |
| fitness_sports | 5 | 2 | 3 | 2 | 2 |
| wellness_beauty | 1 | 4 | 2 | 1 | 3 |
| healthcare_clinic | 1 | 2 | 1 | 2 | 5 |
| education_course | 3 | 2 | 2 | 3 | 4 |
| creator_personal_brand | 4 | 3 | 4 | 2 | 2 |
| photo_film | 3 | 4 | 2 | 2 | 2 |
| ecommerce_dtc | 4 | 3 | 3 | 2 | 3 |
| event_music_nightlife | 5 | 3 | 4 | 3 | 2 |
| nonprofit | 2 | 2 | 2 | 1 | 4 |
| local_trades | 2 | 1 | 2 | 1 | 4 |
| construction_industrial | 3 | 2 | 1 | 3 | 4 |
| gaming_web3 | 5 | 2 | 4 | 5 | 2 |

---

## 3. The 8 archetypes (summary — full presets in `03-archetypes.md`)

| ID | Name | Look in one line | Inspired by |
|---|---|---|---|
| `A_NEON_NOIR` | Neon Noir | Near-black, one electric accent (lime), bold geometric sans, pill CTAs, card fans, logo tiles | UnFoldMart, Halo Lab |
| `B_CINEMATIC` | Cinematic | Full-bleed video, blur-in wordmark, uppercase tracked nav, giant white type, rotating badge, colour-highlighted keywords | AJ Marketing, Dogstudio |
| `C_RAW_WIRE` | Raw Wireframe | Pure black, grid lines, mono labels in [brackets], wireframe/dither imagery, status dots, irreverent copy | basement.studio |
| `D_MEGA_TYPE` | Mega Type | Warm black, viewport-wide condensed uppercase words, signal-red accent, hard edges, word cycling | BulletProof, Studio Dumbar |
| `E_LUXE_SERIF` | Luxe Serif | Black + parchment, large serif display with italics, burnt-orange/gold accents, classical imagery, slow fades | The Creed |
| `F_SPATIAL_GLOW` | Spatial Glow | Blue-black space, glowing orb/light object, glass pills, centred minimal type, starfield | Active Theory, Halo Lab hero |
| `G_EDITORIAL_LIGHT` | Editorial Light | Warm paper white, huge tight sans mixed with serif italics, cursor follower, hover-reveal lists, black rounded footer | Cuberto, Obys, Locomotive, Immersive Garden |
| `H_SWISS_PREMIUM` | Swiss Premium | White (or dark variant), strict 12-col grid, work-first, small labels, numbered sections, restraint | Instrument, Pentagram, Work & Co |

---

## 4. Archetype selection matrix (inject into P2)

Top-3 archetypes per industry, in order of fit. **First = default.**

| Industry | 1st | 2nd | 3rd |
|---|---|---|---|
| agency_marketing | A_NEON_NOIR | B_CINEMATIC | D_MEGA_TYPE |
| agency_branding | G_EDITORIAL_LIGHT | D_MEGA_TYPE | A_NEON_NOIR |
| studio_dev_web | C_RAW_WIRE | F_SPATIAL_GLOW | A_NEON_NOIR |
| saas_b2b | A_NEON_NOIR | H_SWISS_PREMIUM | F_SPATIAL_GLOW |
| ai_product | F_SPATIAL_GLOW | A_NEON_NOIR | H_SWISS_PREMIUM |
| fintech_finance | H_SWISS_PREMIUM | F_SPATIAL_GLOW | E_LUXE_SERIF |
| legal_consulting | H_SWISS_PREMIUM | E_LUXE_SERIF | G_EDITORIAL_LIGHT |
| luxury_fashion | E_LUXE_SERIF | G_EDITORIAL_LIGHT | B_CINEMATIC |
| real_estate_architecture | G_EDITORIAL_LIGHT | E_LUXE_SERIF | H_SWISS_PREMIUM |
| restaurant_bar_cafe | B_CINEMATIC | E_LUXE_SERIF | G_EDITORIAL_LIGHT |
| hotel_travel | B_CINEMATIC | E_LUXE_SERIF | G_EDITORIAL_LIGHT |
| fitness_sports | D_MEGA_TYPE | B_CINEMATIC | A_NEON_NOIR |
| wellness_beauty | G_EDITORIAL_LIGHT | E_LUXE_SERIF | H_SWISS_PREMIUM |
| healthcare_clinic | H_SWISS_PREMIUM | G_EDITORIAL_LIGHT | F_SPATIAL_GLOW |
| education_course | H_SWISS_PREMIUM | A_NEON_NOIR | G_EDITORIAL_LIGHT |
| creator_personal_brand | B_CINEMATIC | D_MEGA_TYPE | A_NEON_NOIR |
| photo_film | B_CINEMATIC | G_EDITORIAL_LIGHT | C_RAW_WIRE |
| ecommerce_dtc | G_EDITORIAL_LIGHT | D_MEGA_TYPE | A_NEON_NOIR |
| event_music_nightlife | D_MEGA_TYPE | B_CINEMATIC | F_SPATIAL_GLOW |
| nonprofit | H_SWISS_PREMIUM | G_EDITORIAL_LIGHT | B_CINEMATIC |
| local_trades | H_SWISS_PREMIUM | A_NEON_NOIR | D_MEGA_TYPE |
| construction_industrial | D_MEGA_TYPE | H_SWISS_PREMIUM | C_RAW_WIRE |
| gaming_web3 | C_RAW_WIRE | F_SPATIAL_GLOW | D_MEGA_TYPE |
| other | A_NEON_NOIR | G_EDITORIAL_LIGHT | H_SWISS_PREMIUM |

### Archetype personality profiles (for tie-breaks)

Pick the candidate with the **smallest total absolute difference** between the brief personality and this profile.

| Archetype | energy | luxury | playful | tech | trust |
|---|---|---|---|---|---|
| A_NEON_NOIR | 4 | 3 | 3 | 4 | 3 |
| B_CINEMATIC | 4 | 4 | 2 | 2 | 3 |
| C_RAW_WIRE | 5 | 2 | 5 | 5 | 1 |
| D_MEGA_TYPE | 5 | 2 | 4 | 2 | 2 |
| E_LUXE_SERIF | 2 | 5 | 1 | 1 | 4 |
| F_SPATIAL_GLOW | 3 | 4 | 1 | 5 | 3 |
| G_EDITORIAL_LIGHT | 3 | 4 | 3 | 2 | 3 |
| H_SWISS_PREMIUM | 2 | 3 | 1 | 3 | 5 |

### Hard overrides (always applied, in this order)

1. **Explicit style words beat everything.** Map: *futuristic/space/AI-ish* → F · *bold/loud/sporty/punchy* → D · *luxury/elegant/classy* → E · *minimal/clean/airy* → G or H · *edgy/raw/brutalist/techy* → C · *cinematic/video/moody* → B · *like Apple/corporate/professional* → H · *modern agency/startup* → A.
2. `mode_preference: light` → G or H only (or A/F in their light variants if the user explicitly asks for the "glow" or "neon" look on light).
3. `trust ≥ 4` → never C or D.
4. `healthcare_clinic`, `legal_consulting`, `fintech_finance` → motion ≤ 1, body text ≥ 17px.
5. Older or non-technical audience mentioned (e.g. "seniors", "families") → avoid C, D; motion ≤ 1.

---

## 5. Brand-colour handling

| Situation | Rule |
|---|---|
| User gives one brand colour | It becomes `--accent`. Compute `--accent-fg` (black or white, whichever has higher contrast). |
| Brand colour is very dark (L < 25%) on a dark archetype | Use it as `--accent-2` for fills/surfaces; keep the archetype's default bright accent for CTAs, **or** switch to the archetype's light variant. |
| Brand colour is very light (L > 85%) on a light archetype | Same rule mirrored: use it as a surface tint, keep ink accent for CTAs. |
| User gives 2+ colours | First = accent, second = accent-2 (only highlights, never large surfaces). Ignore the rest; mention in assumptions. |
| No colour given | Archetype accent options + variation seed. |

**Never** put more than 2 brand hues on a page. Restraint is what reads as premium.

---

## 6. Worked examples

**"We're a performance marketing agency in Dubai helping D2C brands scale on Meta and TikTok. Want something bold and modern."**
→ industry `agency_marketing`, personality (4,3,3,3,3), hints [bold, modern] → matrix top A; "bold" points at D, "modern agency" at A → profile distance: A=1, D=4 → **A_NEON_NOIR**, NAV-02 or NAV-01, HERO-01 or HERO-06, LOGOS-02, SERVICES-02, WORK-04 (card fan), STATS-01, TESTI-02, CTA-01, FOOTER-01.

**"Family dental clinic in Pune, want patients to book online."**
→ `healthcare_clinic`, trust 5 → **H_SWISS_PREMIUM**, motion 1, NAV-02, HERO-05 (split with photo), SERVICES-02, ABOUT-02, TESTI-01, FAQ-01, CONTACT-02 (hours + map), FOOTER-04.

**"Rooftop cocktail bar, dark and moody, we have drone video."**
→ `restaurant_bar_cafe`, hints [dark, moody], video → **B_CINEMATIC**, NAV-03, HERO-02, ABOUT-01, PRICELIST-01, GALLERY-01, CTA-02, CONTACT-02, FOOTER-02.

**"AI agent platform for customer support teams."**
→ `ai_product` → **F_SPATIAL_GLOW**, NAV-01, HERO-04 or HERO-10, LOGOS-01, FEATURES-01, SERVICES-04, STATS-01, PRICING-01, FAQ-01, CTA-01, FOOTER-01.

**"Independent jewellery label, handmade, gold, elegant."**
→ `luxury_fashion`, luxury 5 → **E_LUXE_SERIF**, NAV-07, HERO-09, ABOUT-01, WORK-03 (collections), GALLERY-01, TESTI-01, CTA-02, FOOTER-02.
