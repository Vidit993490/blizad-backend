# 03 — Archetypes: 8 Complete Style Systems

Each archetype is a **complete, hand-tuned design system**: colours, type, radius, motion, allowed components, image direction and "signature moves". The renderer writes these values into CSS variables; every component reads only variables, so one component library produces eight very different-looking sites.

---

## 0. Summary table (inject this into P2)

| ID | Mode | Motion default | Allowed navs | Allowed heroes | Allowed footers |
|---|---|---|---|---|---|
| A_NEON_NOIR | dark (light variant) | 2 | NAV-01, NAV-02, NAV-04 | HERO-01, HERO-06, HERO-04, HERO-10 | FOOTER-01, FOOTER-02 |
| B_CINEMATIC | dark | 3 | NAV-03, NAV-04, NAV-06, NAV-08 | HERO-02, HERO-05, HERO-08 | FOOTER-02, FOOTER-01, FOOTER-03 |
| C_RAW_WIRE | dark | 2 | NAV-05, NAV-06, NAV-04 | HERO-07, HERO-03, HERO-08 | FOOTER-05, FOOTER-01 |
| D_MEGA_TYPE | dark (light variant) | 2 | NAV-04, NAV-05, NAV-01 | HERO-03, HERO-08, HERO-02, HERO-06 | FOOTER-01, FOOTER-02 |
| E_LUXE_SERIF | dark (light variant) | 1 | NAV-07, NAV-04, NAV-03 | HERO-09, HERO-02, HERO-05 | FOOTER-02, FOOTER-04, FOOTER-03 |
| F_SPATIAL_GLOW | dark | 3 | NAV-01, NAV-04, NAV-08 | HERO-04, HERO-10, HERO-01, HERO-06 | FOOTER-01, FOOTER-03 |
| G_EDITORIAL_LIGHT | light | 3 | NAV-06, NAV-04, NAV-01, NAV-07, NAV-08 | HERO-08, HERO-05, HERO-03 | FOOTER-03, FOOTER-01, FOOTER-02 |
| H_SWISS_PREMIUM | light (dark variant) | 1 | NAV-02, NAV-01, NAV-07 | HERO-01, HERO-10, HERO-05 | FOOTER-04, FOOTER-02 |

---

## Token reference (what every preset defines)

| Token | Meaning |
|---|---|
| `--bg`, `--bg-elev`, `--bg-elev-2` | page background, card background, raised card |
| `--fg`, `--fg-muted`, `--fg-subtle` | main text, secondary text, tertiary/meta text |
| `--accent`, `--accent-fg` | the one brand colour + readable text on it |
| `--accent-2` | optional highlight colour (keywords, tags) — never large surfaces |
| `--inv-bg`, `--inv-fg`, `--inv-muted`, `--inv-elev` | colours for the one "inverse" section |
| `--r-sm`, `--r-md`, `--r-lg`, `--r-btn` | radii: small UI, inputs, cards/media, buttons |
| `--display-weight`, `--tracking-display`, `--leading-display`, `--display-case` | display type attitude |
| `--section-y` | vertical padding of sections |
| fonts | `display`, `body`, `mono`, optional `serif` (for italic emphasis) |

---

## A_NEON_NOIR — "Neon Noir"

**Inspired by:** UnFoldMart (lime announcement bar, card fan of case studies, logo tiles with pause button, pill CTAs), Halo Lab (deep dark, confident agency tone).
**Best for:** marketing & growth agencies, SaaS, dev studios, startups, education platforms, modern local businesses that want to look "big".
**Avoid for:** luxury, healthcare, anything calm.

```ts
A_NEON_NOIR: {
  mode: "dark",
  tokens: {
    "bg": "#0B0B0C", "bg-elev": "#141416", "bg-elev-2": "#1C1C1F",
    "fg": "#F4F4F2", "fg-muted": "#A1A1A6", "fg-subtle": "#6B6B70",
    "accent": "#C8F135", "accent-fg": "#0B0B0C", "accent-2": "#5B8CFF",
    "inv-bg": "#F4F4F2", "inv-fg": "#0B0B0C", "inv-muted": "#55555A", "inv-elev": "#FFFFFF",
    "r-sm": "10px", "r-md": "14px", "r-lg": "24px", "r-btn": "999px",
    "display-weight": "700", "tracking-display": "-0.04em", "leading-display": "0.95", "display-case": "none",
    "section-y": "clamp(88px, 11vw, 168px)"
  },
  accentOptions: ["#C8F135", "#B4FF39", "#7CFFCB", "#FF5C39", "#5B8CFF"],
  fontPairs: [
    { display: "Space_Grotesk", displayWeights: ["500","700"], body: "Inter", mono: "JetBrains_Mono" },
    { display: "Inter_Tight",   displayWeights: ["600","700"], body: "Inter", mono: "JetBrains_Mono" }
  ],
  lightVariant: { "bg":"#F5F5F0", "bg-elev":"#FFFFFF", "bg-elev-2":"#ECECE6", "fg":"#0B0B0C", "fg-muted":"#55555A", "fg-subtle":"#8A8A90", "accent":"#0B0B0C", "accent-fg":"#C8F135" }
}
```

**Signature moves (use 3–4 per site):**
1. Accent announcement bar above the nav ("New: … →").
2. Eyebrow in accent mono caps: `UNFOLD — BRANDING · WEB · SEO`.
3. Pill primary button in accent with an arrow that slides diagonally on hover.
4. Case studies as a **fanned arc of coloured cards** with a big metric ("5X", "200%").
5. Client logos in a tiled grid with hairline borders + "Pause logos" control, or a marquee.
6. Big stat numbers with the unit in accent.
7. Hairline (1px, 12% white) borders instead of shadows.

**Image direction:** high-contrast product/brand shots on saturated colour backgrounds; screenshots of work inside dark frames; never stock handshakes.
**Voice:** confident, numbers-driven, short sentences. "One team for your brand, packs, website and AI search."

---

## B_CINEMATIC — "Cinematic"

**Inspired by:** AJ Marketing (full-screen video hero with blurred logo reveal, uppercase spaced nav with blue active state, huge white headline scrolling in, orange highlighted city list, rotating hand-drawn "Contact us" badge), Dogstudio (cinematic dark storytelling).
**Best for:** marketing agencies with strong visuals, creators, restaurants/bars, hotels, film & photo, fashion, events.
**Avoid for:** SaaS dashboards, regulated industries.

```ts
B_CINEMATIC: {
  mode: "dark",
  tokens: {
    "bg": "#050505", "bg-elev": "#0F0F0F", "bg-elev-2": "#181818",
    "fg": "#FFFFFF", "fg-muted": "#9A9A9A", "fg-subtle": "#5E5E5E",
    "accent": "#2F7BFF", "accent-fg": "#FFFFFF", "accent-2": "#FF9F1C",
    "inv-bg": "#FFFFFF", "inv-fg": "#050505", "inv-muted": "#5A5A5A", "inv-elev": "#F2F2F2",
    "r-sm": "4px", "r-md": "6px", "r-lg": "8px", "r-btn": "999px",
    "display-weight": "800", "tracking-display": "-0.03em", "leading-display": "0.98", "display-case": "none",
    "section-y": "clamp(96px, 13vw, 200px)"
  },
  accentOptions: ["#2F7BFF", "#FF9F1C", "#E8FF3A", "#FF3B5C"],
  accent2Options: ["#FF9F1C", "#2F7BFF", "#FFFFFF"],
  fontPairs: [
    { display: "Archivo",     displayWeights: ["700","800"], body: "Inter", mono: "JetBrains_Mono" },
    { display: "Inter_Tight", displayWeights: ["700","800"], body: "Inter", mono: "JetBrains_Mono" }
  ]
}
```

**Signature moves:**
1. Full-bleed muted autoplay video (or slow Ken-Burns image) with dark overlay; wordmark blurs in from 24px blur.
2. Transparent uppercase nav (`tracking-[0.14em] text-xs`), active link in accent; hides on scroll down.
3. After the hero, a white **inverse** "statement" section: giant black headline, one word in accent ("Asia-Pacific*.*"), list of keywords in accent-2.
4. Rotating circular text badge ("CONTACT US • CONTACT US •") with a hand-drawn wobbly outline.
5. Editorial photo crops — tall portrait images bleeding off the edge.
6. Sections enter with slow scale (1.08 → 1) + fade.

**Image direction:** cinematic, shallow depth of field, film grain, moody colour grade, people and texture.
**Voice:** storytelling, emotional, place-specific. "Solving your marketing challenges in the Asia-Pacific."

---

## C_RAW_WIRE — "Raw Wireframe"

**Inspired by:** basement.studio (black, white wireframe 3D scenes, tiny mono nav, "● Online" status, bold irreverent copy "We make cool shit that performs", red micro-accents).
**Best for:** dev studios, creative technologists, gaming, web3, streetwear, music producers, hackathons.
**Avoid for:** trust ≥ 4, older audiences, hospitality.

```ts
C_RAW_WIRE: {
  mode: "dark",
  tokens: {
    "bg": "#000000", "bg-elev": "#0A0A0A", "bg-elev-2": "#141414",
    "fg": "#E8E8E8", "fg-muted": "#8A8A8A", "fg-subtle": "#555555",
    "accent": "#FF4D00", "accent-fg": "#000000", "accent-2": "#E8E8E8",
    "inv-bg": "#E8E8E8", "inv-fg": "#000000", "inv-muted": "#444444", "inv-elev": "#FFFFFF",
    "r-sm": "0px", "r-md": "0px", "r-lg": "0px", "r-btn": "0px",
    "display-weight": "700", "tracking-display": "-0.05em", "leading-display": "0.88", "display-case": "uppercase",
    "section-y": "clamp(72px, 10vw, 144px)"
  },
  accentOptions: ["#FF4D00", "#FF2E2E", "#00FF85", "#3DF2FF"],
  fontPairs: [
    { display: "Space_Grotesk", displayWeights: ["700"], body: "Inter",         mono: "JetBrains_Mono" },
    { display: "Unbounded",     displayWeights: ["700"], body: "JetBrains_Mono", mono: "JetBrains_Mono" }
  ]
}
```

**Signature moves:**
1. Background grid lines (80px) at 8–15% opacity.
2. Everything labelled in mono: `[01] SERVICES`, `(2026)`, `→ VIEW`.
3. Status dot: `● AVAILABLE FOR PROJECTS — Q1 2027`.
4. Images processed: grayscale + high contrast + dither/scanline overlay; colour only on hover.
5. Text scramble/typing effects on labels.
6. Zero radius everywhere; 1px borders; brutal alignment to the grid.

**Image direction:** wireframe renders, monochrome, screenshots with scanlines, glitch, technical diagrams.
**Voice:** irreverent, short, a little rude (but never offensive). "We build sites that slap. Fast."

---

## D_MEGA_TYPE — "Mega Type"

**Inspired by:** BulletProof (warm black, one giant word filling the viewport "CREATE"), Studio Dumbar (massive type and striking colour combinations).
**Best for:** branding agencies, fitness & sports, events/festivals, DTC brands, construction, creators with big energy.
**Avoid for:** healthcare, legal, finance, wellness.

```ts
D_MEGA_TYPE: {
  mode: "dark",
  tokens: {
    "bg": "#181713", "bg-elev": "#22201B", "bg-elev-2": "#2C2A24",
    "fg": "#F2EEE6", "fg-muted": "#A8A397", "fg-subtle": "#6E6A60",
    "accent": "#FF3D2E", "accent-fg": "#181713", "accent-2": "#FFD400",
    "inv-bg": "#F2EEE6", "inv-fg": "#181713", "inv-muted": "#5C584F", "inv-elev": "#FFFFFF",
    "r-sm": "0px", "r-md": "0px", "r-lg": "0px", "r-btn": "0px",
    "display-weight": "400", "tracking-display": "-0.01em", "leading-display": "0.82", "display-case": "uppercase",
    "section-y": "clamp(80px, 11vw, 160px)"
  },
  accentOptions: ["#FF3D2E", "#FFD400", "#2BFF88", "#3D5AFE", "#FF5FA2"],
  fontPairs: [
    { display: "Anton",         displayWeights: ["400"], body: "Inter", mono: "JetBrains_Mono" },
    { display: "Archivo_Black", displayWeights: ["400"], body: "Inter", mono: "JetBrains_Mono" }
  ],
  lightVariant: { "bg":"#F2EEE6", "bg-elev":"#FFFFFF", "bg-elev-2":"#E7E2D8", "fg":"#181713", "fg-muted":"#5C584F", "fg-subtle":"#8C877C" }
}
```

**Signature moves:**
1. One word per line, `text-mega` (up to 17vw), uppercase, leading 0.82, filling the width.
2. A cycling word inside the headline (`CREATE → DISRUPT → DELIVER`).
3. Full-width colour-block sections (accent surface) with black type.
4. Sticker labels rotated −6° (`NEW`, `SINCE 2014`).
5. Marquee bands of giant outlined text (`-webkit-text-stroke`).
6. Hard 0px corners; no gradients.

**Image direction:** high-energy action photography, strong colour, flash photography, bold product shots.
**Voice:** imperative, punchy, chantable. "Create desire through disruption."

---

## E_LUXE_SERIF — "Luxe Serif"

**Inspired by:** The Creed (near-black, Renaissance 3D renders, "We don't just build brands. WE BUILD BELIEFS.", burnt-orange highlights).
**Best for:** luxury & fashion, jewellery, premium real estate, fine dining, hotels, law & wealth firms, premium consultants.
**Avoid for:** fitness, gaming, playful brands, budget offers.

```ts
E_LUXE_SERIF: {
  mode: "dark",
  tokens: {
    "bg": "#070707", "bg-elev": "#111110", "bg-elev-2": "#1A1918",
    "fg": "#EDE6DA", "fg-muted": "#9C9486", "fg-subtle": "#655F56",
    "accent": "#C8642B", "accent-fg": "#070707", "accent-2": "#C9A45C",
    "inv-bg": "#EDE6DA", "inv-fg": "#070707", "inv-muted": "#5E574D", "inv-elev": "#F6F1E8",
    "r-sm": "0px", "r-md": "2px", "r-lg": "2px", "r-btn": "0px",
    "display-weight": "400", "tracking-display": "-0.02em", "leading-display": "1.0", "display-case": "none",
    "section-y": "clamp(104px, 14vw, 220px)"
  },
  accentOptions: ["#C8642B", "#C9A45C", "#8E2F2F", "#B8B2A6"],
  fontPairs: [
    { display: "Cormorant_Garamond", displayWeights: ["400","500"], body: "Manrope", mono: "Manrope", serif: "Cormorant_Garamond" },
    { display: "Instrument_Serif",   displayWeights: ["400"],       body: "Inter",   mono: "Inter",   serif: "Instrument_Serif" }
  ],
  lightVariant: { "bg":"#F3EEE5", "bg-elev":"#FBF8F2", "bg-elev-2":"#E9E2D6", "fg":"#141210", "fg-muted":"#6B645A", "fg-subtle":"#9A9387" }
}
```

**Signature moves:**
1. Huge serif headline with one italic word in accent: "We don't just build brands. We build *beliefs*."
2. Tiny tracked caps labels (`tracking-[0.3em] text-[11px]`) — the "mono" font is the body font in caps.
3. Thin 1px accent-2 (gold) rules and roman numerals (I, II, III).
4. Classical/sculptural imagery with a radial vignette.
5. Slow motion only: 1.2–1.6s fades, no bouncy springs, no marquees except one slow one.
6. Square buttons with an underline-grow hover, or text links with a long arrow.

**Image direction:** sculpture, marble, chiaroscuro lighting, still life, architecture details, warm shadows.
**Voice:** measured, elevated, few words. "Crafted for those who notice."

---

## F_SPATIAL_GLOW — "Spatial Glow"

**Inspired by:** Active Theory (immersive dark 3D), Halo Lab hero (glowing light object in a deep-blue space), Lusion (3D storytelling).
**Best for:** AI products, SaaS, fintech, deep tech, product launches, futuristic events.
**Avoid for:** food, local trades, handmade/organic brands.

```ts
F_SPATIAL_GLOW: {
  mode: "dark",
  tokens: {
    "bg": "#05060A", "bg-elev": "#0D1018", "bg-elev-2": "#151A26",
    "fg": "#EEF1F8", "fg-muted": "#8C93A6", "fg-subtle": "#5A6072",
    "accent": "#4DE1FF", "accent-fg": "#05060A", "accent-2": "#FFB86B",
    "inv-bg": "#EEF1F8", "inv-fg": "#05060A", "inv-muted": "#4D5366", "inv-elev": "#FFFFFF",
    "r-sm": "10px", "r-md": "16px", "r-lg": "28px", "r-btn": "999px",
    "display-weight": "600", "tracking-display": "-0.035em", "leading-display": "1.0", "display-case": "none",
    "section-y": "clamp(96px, 12vw, 180px)"
  },
  accentOptions: ["#4DE1FF", "#FFB86B", "#9DFF6B", "#FF7AD9", "#8AA4FF"],
  fontPairs: [
    { display: "Sora",    displayWeights: ["500","600"], body: "Inter",   mono: "Geist_Mono" },
    { display: "Manrope", displayWeights: ["600","700"], body: "Manrope", mono: "Geist_Mono" }
  ]
}
```

**Signature moves:**
1. A glowing orb / light object in the hero (pure CSS — see HERO-04), slow float + pointer parallax.
2. Faint starfield / dot noise background.
3. Glass pills (`bg-fg/5 backdrop-blur border-line`) for nav and tags.
4. Product UI shown in floating frames with an accent glow beneath.
5. Centred, calm, short headlines; generous negative space.
6. Gradient borders on featured cards (accent → transparent).

**Image direction:** abstract light, 3D renders, product UI, data visualisation, macro tech photography.
**Voice:** clear, precise, visionary but plain. "Support that resolves itself."

---

## G_EDITORIAL_LIGHT — "Editorial Light"

**Inspired by:** Cuberto (huge type, cursor follower, playful motion), Obys (editorial grid, hover-reveal lists), Locomotive (smooth scroll, marquee type), Immersive Garden (light, crafted, art-directed).
**Best for:** branding/design studios, architecture & interiors, wellness & beauty, DTC brands, fashion, photographers, premium consultants who want light.
**Avoid for:** dark-preference users, gaming.

```ts
G_EDITORIAL_LIGHT: {
  mode: "light",
  tokens: {
    "bg": "#F3F1EC", "bg-elev": "#FFFFFF", "bg-elev-2": "#E9E6DF",
    "fg": "#111111", "fg-muted": "#5F5F5F", "fg-subtle": "#9A9A9A",
    "accent": "#FF4F1F", "accent-fg": "#FFFFFF", "accent-2": "#111111",
    "inv-bg": "#111111", "inv-fg": "#F3F1EC", "inv-muted": "#A3A3A3", "inv-elev": "#1C1C1C",
    "r-sm": "8px", "r-md": "14px", "r-lg": "28px", "r-btn": "999px",
    "display-weight": "500", "tracking-display": "-0.055em", "leading-display": "0.92", "display-case": "none",
    "section-y": "clamp(96px, 13vw, 200px)"
  },
  accentOptions: ["#FF4F1F", "#3B5BFF", "#1F7A4D", "#E8B4A0", "#111111"],
  fontPairs: [
    { display: "Inter_Tight", displayWeights: ["400","500"], body: "Inter",   mono: "JetBrains_Mono", serif: "Instrument_Serif" },
    { display: "Syne",        displayWeights: ["600","700"], body: "DM_Sans", mono: "JetBrains_Mono", serif: "Instrument_Serif" }
  ]
}
```

**Signature moves:**
1. Mixed type: tight sans + one serif-italic word ("We craft *digital* experiences").
2. Custom cursor follower that grows into a "View" disc over work.
3. Hover-reveal list: big rows; hovering shows a floating image following the cursor.
4. Giant marquee of the tagline across the page.
5. Media with large radius (28px), images scale 1.0 → 1.05 on hover.
6. Footer as a black rounded card that is revealed from under the page.

**Image direction:** art-directed, natural light, soft shadows, tactile materials, product on seamless colour.
**Voice:** thoughtful, crafted, warm. "Brands with a point of view."

---

## H_SWISS_PREMIUM — "Swiss Premium"

**Inspired by:** Instrument (work-first confidence), Pentagram (grid of work, minimal navigation), Work & Co (product clarity).
**Best for:** healthcare, legal, finance, consulting, B2B, education, nonprofits, local trades that need trust.
**Avoid for:** nightlife, gaming, when the user explicitly wants "bold/edgy".

```ts
H_SWISS_PREMIUM: {
  mode: "light",
  tokens: {
    "bg": "#FFFFFF", "bg-elev": "#F6F6F4", "bg-elev-2": "#ECECEA",
    "fg": "#0A0A0A", "fg-muted": "#5C5C5C", "fg-subtle": "#8F8F8F",
    "accent": "#0047FF", "accent-fg": "#FFFFFF", "accent-2": "#0A0A0A",
    "inv-bg": "#0A0A0A", "inv-fg": "#FFFFFF", "inv-muted": "#A0A0A0", "inv-elev": "#161616",
    "r-sm": "6px", "r-md": "8px", "r-lg": "12px", "r-btn": "8px",
    "display-weight": "600", "tracking-display": "-0.035em", "leading-display": "1.02", "display-case": "none",
    "section-y": "clamp(80px, 10vw, 144px)"
  },
  accentOptions: ["#0047FF", "#0F766E", "#E4572E", "#0A0A0A", "#6D28D9"],
  fontPairs: [
    { display: "Geist",       displayWeights: ["500","600"], body: "Geist", mono: "Geist_Mono" },
    { display: "Inter_Tight", displayWeights: ["500","600"], body: "Inter", mono: "JetBrains_Mono" }
  ],
  darkVariant: { "bg":"#0A0A0A", "bg-elev":"#141414", "bg-elev-2":"#1E1E1E", "fg":"#F5F5F5", "fg-muted":"#A3A3A3", "fg-subtle":"#6B6B6B", "inv-bg":"#FFFFFF", "inv-fg":"#0A0A0A" }
}
```

**Signature moves:**
1. Strict 12-column grid; labels in column 1–3, content in 4–12.
2. Numbered section labels: `01 / Services`.
3. Work-first: big project images, minimal captions.
4. Hairline dividers between list rows; no shadows, no gradients.
5. Accent only on primary buttons, links and one key number.
6. Motion: fades only, 0.6s.

**Image direction:** real people in real environments, natural light, clean product/office photography.
**Voice:** clear, specific, reassuring. "Same-week appointments. Transparent pricing."

---

## Using a variant (light/dark)

If the plan says `mode: "light"` for an archetype whose default is dark (or the reverse), the renderer merges `lightVariant` / `darkVariant` over `tokens`, then recomputes `accent-fg` and re-runs contrast checks. Archetypes with no variant (B, C, F, G) must be used in their native mode.
