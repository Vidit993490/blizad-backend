# Design Library v2 — Research notes

Five research passes in November 2026. Fonts, hex values, radii, borders and shadows were read from each live site's HTML and CSS with curl. Layout descriptions come from page markup and are less certain than the CSS facts. Sites that blocked bots (Aesop, Haus, Ace Hotel, Gagosian, MoMA, Warp) were skipped. The patterns below are described in our own words, and the components in `renderer/components/v2` are original code that reproduces each **pattern**, not any site's code or branding.

## 1. What separates memorable sites from template sites

1. **One strong opinion per axis.** Aman uses zero radius and no shadows on a sand background. Gumroad uses black outlines with 4px hard offset shadows. Headspace puts a 32px radius on everything. No site mixes three shape languages.
2. **An off-white or off-black page, never `#FFF` or `#000`.**

   | Site | Background |
   |---|---|
   | Parsley | `#FCFBFA` |
   | Kinfolk | `#DBDED5` |
   | Fishwife | `#FFF8EA` |
   | Oxide | `#080F11` |
   | Resend | `#010101` |

3. **One hot accent, used rarely.**

   | Site | Accent |
   |---|---|
   | Pentagram | red `#E61428` on hover only |
   | Graza | chartreuse `#D1E030` |
   | charity: water | yellow `#FFCA0A` |
   | Dazed | neon `#00FF19` |

4. **Type pairing does most of the branding.**

   | Pairing | Sites |
   |---|---|
   | Serif display + grotesk body | Parsley, Brightland, Resend |
   | Condensed caps | Graza, NTS, charity: water |
   | Mono labels | Oxide, Zed, Mejuri |
   | Dot-matrix numerals | Nothing |

5. **A signature detail repeated everywhere:**
   - Raycast: key-cap chips.
   - Oxide: "Fig. N" captions.
   - Zed: "Est 2021" labels.
   - Serpentine: one rounded bottom-left corner.
   - Fishwife: header and footer share one sky-blue bar.
6. **Trust surfaces, on trust sites:**
   - Parsley: insurance strip, explicit prices.
   - charity: water: live counters, a "100% model" line.
   - One Medical: price plus employer count under the hero.

## 2. Sites studied

| Site | Niche | Aesthetic → v2 style | Fonts (free stand-in) | Key hex | Signature |
|---|---|---|---|---|---|
| Fishwife | tinned fish DTC | sunny retro pop → `retro-pop` | Petrona, Albert Sans (free) | `#FFF8EA` `#73C3F5` `#FECD59` | matching sky-blue header and footer, black-outlined buttons |
| Graza | olive oil | olive pop → `retro-pop`, `color-block` | GT Alpina Typewriter, ITC Garamond Condensed, Apercu (Antonio + DM Sans) | `#3C422E` `#D1E030` `#F6E6D9` | very tall condensed caps, chartreuse pills |
| Brightland | olive oil gifts | gallery editorial → `editorial-journal` | Fraunces, Mulish | `#FDFAF7` `#0A0200` `#DE421D` | every control set to radius 0 |
| Oatly | oat drink | anti-brand colour block → `color-block` | Girdo, Margo (Rubik 900 + Nunito Sans) | `#F40000` `#98C5D3` `#F8C8D8` | dashed link underlines, hard white shadow |
| Parachute | bedding | quiet luxury → `quiet-luxe` | Canela, Suisse (Cormorant + Inter) | `#F1EEE9` `#C49C8C` | light serif with a tiny sans UI, swatches as navigation |
| Mejuri | jewellery | warm minimal → `quiet-luxe` | Brandon, Syndicat, Simon Mono (Jost, Archivo, DM Mono) | `#F8F8F8` `#EAC37C` `#E0320F` | mono promo strip |
| Rhode | skincare | soft neutral → `friendly-blob`, `swiss-grid` | Swiss 721 (Inter) | `#67645E` text, `#2332D5` | greige text in place of black |
| Glossier | beauty | stark + blush → `swiss-grid` | Apercu (DM Sans) | `#0600FF` `#F8DDE9` | black and white broken by a single blue |
| Gumroad | creator commerce | neo-brutalist → `neo-brutal` | ABC Favorit (Bricolage / Familjen Grotesk) | `#FF90E8` `#FFC900` `#F4F4F0` | `4px 4px 0 #000` shadows that collapse on hover |
| Oxide | hardware | technical manual → `terminal` | Suisse, GT America Mono (Inter Tight, JetBrains Mono) | `#080F11` `#00D497` | "Fig." captions, ASCII dot leaders |
| Raycast | dev tool | dark glass → `dark-glass` | Inter, Geist Mono, Instrument Serif | `#07080A` `#FF6363` | inset top highlight, key-cap chips, app window as the hero |
| Resend | email API | black editorial → `black-editorial` | Domaine, Favorit, Commit Mono (Newsreader / Instrument Serif) | `#010101` `#62FFB3` | serif display over a live code block |
| Zed | editor | paper editorial → `swiss-grid` | IBM Plex Sans/Serif/Mono | `#FFFFFF` `#155DFC` | "Est YEAR" labels, UI mock-ups built in HTML |
| PostHog | analytics | retro OS → `retro-os` | custom rounded face (Fredoka), Source Code Pro | `#EEEFE9` `#F54E00` | bevelled buttons, switchable skins |
| Nothing | hardware | dot matrix → `dot-matrix` | Ndot (Doto / Silkscreen), Geist | `#000` `#FFF` `#C8102E` | dot-font numerals, single red dot |
| Linear | SaaS | dark minimal → `dark-glass` | Inter (inferred) | — | muted second line in the headline |
| Pentagram | agency | Swiss neutral → `swiss-grid` | Plain, Neue Haas (Inter Tight, Inter) | `#1A1A1A` `#E61428` | the work is the only colour |
| NTS Radio | radio / nightlife | club zine → `club-zine` | Univers Condensed (Barlow Condensed) | `#E81717` `#6E32FF` | ruled rows, round play buttons |
| Cabinet | arts magazine | literary print → `editorial-journal` | Bembo- and Palatino-style serifs (EB Garamond) | `#F26D21` `#FFF7A3` | 2px link underlines, two-column text |
| Kinfolk | lifestyle magazine | quiet editorial → `editorial-journal` | Kinfolk Serif (Newsreader / Fraunces) | `#DBDED5` `#1C1C1C` | stone page, italic decks |
| Serpentine | gallery | white cube → `white-cube` | Tstar, Platanus, Noe (Outfit, Fraunces, Newsreader) | `#000` `#00CBAB` `#F46C21` | `border-radius: 0 0 0 20px` |
| Dazed | culture magazine | wide neon → `club-zine` | Druk Wide (Unbounded) | `#00FF19` `#FF5B3E` | half-height gradient highlight on hover |
| Sónar | festival | tech festival → `club-zine` | system stack | `#171A1D` | the date as the headline |
| Parsley Health | clinic | warm clinical → `warm-clinical` | Euclid, Teodor (Figtree, Fraunces) | `#FCFBFA` `#477568` `#814239` | trust strip, prices on the homepage |
| Headspace | wellness app | friendly blob → `friendly-blob` | Apercu (DM Sans) | `#F9F4F2` `#0040EA` `#FFCE00` | 2rem radius everywhere |
| Calm | wellness app | midnight serenity → `friendly-blob` (dark) | Figtree | `#1A3E6F` `#555BE4` `#F8D22D` | navy text instead of black |
| Brilliant | education | playful Bauhaus → `playful-bauhaus` | CoFo (Sora / Outfit) | `#141414` `#F7C325` `#FF90E0` | ring outlines instead of shadows |
| charity: water | nonprofit | documentary → `documentary` | Gabriel Sans, Proxima, Kazimir (Barlow Condensed, Figtree, Newsreader) | `#FFCA0A` `#333232` `#F4F5F0` | live impact counters |
| Aman | luxury hotels | quiet luxury stone → `quiet-luxe` | Lyon, Whitney (Cormorant Garamond, Source Sans 3) | `#F3EEE7` `#313131` | no radius, no shadow, tracked caps |
| Hoshinoya | ryokan | zen mist → `quiet-luxe` / `organic` | Klee One, Noto Serif JP | `#F3F5F9` `#00A0CB` | calligraphic warmth |

## 3. Patterns turned into components

| Pattern (where it was seen) | v2 component |
|---|---|
| Centred wordmark with links split either side (Kinfolk, Parachute) | NAV-09 Split Centre |
| Bordered bar, boxed links, hard-shadow CTA (Gumroad) | NAV-10, HERO-12, SERVICES-06, STATS-03, FOOTER-07 |
| Newspaper masthead with double rules (Cabinet, Kinfolk) | NAV-11, HERO-11, ABOUT-03, FAQ-02, FOOTER-06 |
| Vertical side rail (architecture studios) | NAV-12 |
| Promo ticker strip (Mejuri, Brightland) | NAV-13 |
| Segmented pill nav (Headspace, Brilliant) | NAV-14 |
| Two-tier utility nav with contact facts (Parsley, charity: water) | NAV-15, FOOTER-08, CONTACT-03 |
| Mono numbered index (Pentagram, Zed) | NAV-16, SERVICES-05, TEAM-02 |
| Soft centred hero with blobs (Headspace, Calm) | HERO-13 |
| Arch-cropped portrait (bakeries, spas) | HERO-14, SERVICES-09, shape `arch` |
| Full-bleed photo with type bottom-left (Aman, Serpentine) | HERO-15 |
| Taped photo with stickers (Fishwife, Omsom) | HERO-16 |
| Matted print with caption (galleries) | HERO-17, shape `framed` |
| Colour split screen (Graza, Oatly) | HERO-18, CTA-05 |
| Bento hero (Raycast, Linear) | HERO-19 |
| Image left with kicker and serif right (Aman, Parachute) | HERO-20 |
| Product in an OS window over a grid (Raycast, PostHog, Zed) | HERO-21, `.v2-kbd` chip |
| Alternating outline and solid lines with a cycling word (Dazed, NTS) | HERO-22 |
| Tilted sticker cards (Oatly, Brilliant) | SERVICES-08, TESTI-03 |
| Offset masonry (Pentagram) | WORK-05 |
| Polaroids (wedding and events) | WORK-06 |
| Ornament statement (luxury stationery) | ABOUT-04, FOOTER-11 |
| Serif numerals separated by hairlines (Aman) | STATS-04 |
| Pull-quote (Kinfolk, Resend) | TESTI-04 |
| Receipt with dot leaders (Oxide leaders, retail) | PROCESS-04, PRICELIST-02 (menu board) |
| Postcard and stamp (hospitality) | CTA-04 |
| Filmstrip (photographers) | GALLERY-02 |
| Asymmetric mosaic (Serpentine) | GALLERY-03 |
| Typographic client list (Pentagram) | LOGOS-03 |
| Outlined wordmark marquee on accent (Fishwife, Oatly) | FOOTER-09 |
| Rounded sitemap cards (Headspace) | FOOTER-10 |
| Single asymmetric corner (Serpentine) | shape `corner` |
| Hard offset shadow (Gumroad, Oatly) | shape `brutal` |
| Half-height marker highlight (Dazed) | emphasis `marker` |
| Monochrome or duotone photo grade (Pentagram, NTS) | imagery `mono`, `duotone`, `noir` |
| Grid and scanline textures (Oxide, NTS) | textures `fine-grid`, `scan` |

## 4. Fonts

The type-research pass checked 90+ `@fontsource` and `@fontsource-variable` packages on npm, and every package used in `typepairs.json` exists. The full install list (71 packages) is in `library/font-packages.txt`. A page loads only its own pair, usually 3–4 font files, so bundle cost does not grow with the library.

Voices covered:
- **Didone:** Bodoni Moda, Playfair, Italiana, Abril, Cormorant.
- **Soft serif:** Fraunces, Young Serif, DM Serif, Instrument Serif.
- **Book serif:** Newsreader, Gloock, Cinzel.
- **Grotesk:** Bricolage, Familjen, Darker Grotesque, Space Grotesk, Archivo Black.
- **Neo-grotesk:** Schibsted, Geist, Inter Tight, Red Hat Display.
- **Geometric and humanist:** Plus Jakarta, Outfit, Sora, Figtree.
- **Rounded:** Fredoka, Baloo 2, Quicksand.
- **Condensed:** Big Shoulders, Bebas, Oswald, Anton, Fjalla, Antonio.
- **Wide:** Unbounded, Syne, Dela Gothic, Bungee.
- **Mono:** Space Mono, Martian Mono.
- **Pixel:** VT323, Silkscreen.
- **Slab:** Zilla.
- **Script:** Caveat, Pirata One.

## 5. Palettes

There are 66 palettes: 48 from the colour-research pass plus 18 sampled from the sites above (for example `sand-aman`, `gumroad-cream`, `oxide-teal`, `raycast-coral`, `parsley-sage`). `tools/build_library_v2.py` checks every palette and builds it only if all checks pass:
- fg on bg ≥ 7:1
- fg-muted ≥ 4.5:1 on both bg and bg-elev
- accent-fg on accent ≥ 4.5:1

No fixes were needed in this build. Each palette carries mood tags (sand, sage, butter, cobalt, acid, neon, oxblood, kraft and so on), and styles select palettes by tag. That is why a new palette is picked up by the right styles automatically.
