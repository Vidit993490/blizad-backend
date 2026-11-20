# BLIZAD — v4 Prompt: Hover Fixes + "Proof You Can See" (clients, campaigns, imagery)

> **What this is:** a paste-ready brief for your coding agent, continuing `BLIZAD-REDESIGN-PROMPT.md` (v3).
> **How to use:** paste **§0** first, then the **§10 phase prompts** one at a time. Every code block here type-checks
> under strict TypeScript (React 18, framer-motion 11, three 0.169 / fiber 8 / drei 9). Your repo's real selectors
> (`.offer-row`, `.marquee__track`, `.proof2`, `.founders2`, the `pin-spacer` work section) were read from the running
> site at `localhost:4173`, so the fixes target what is actually there.

---

## 0. Master prompt (paste first)

```text
You are continuing the Blizad homepage (Vite + React + TS + Tailwind v4 + framer-motion, three/fiber/drei for the
3D layer; the existing site also uses GSAP ScrollTrigger + Lenis for pinned sections — keep using them there).

This round has two goals:
1. Fix two hover bugs exactly as specified in §1 and §2 (root causes are measured, not guessed).
2. Make the site feel PROVEN: real brands, real campaigns, real faces. Today the homepage has 3 images in
   ~17,000px of scroll, and the Marketing aisle has none. Award-level sites (Locomotive, Obys, Lusion, Dogstudio,
   ajmarketing.io, unfoldmart.com) make imagery a first-class material: art-directed, consistent, big, moving.
   Build the image system in §4 and the sections in §5–§7.

Hard rules:
- Never invent client results, testimonials, logos or faces. Every unconfirmed value is typed
  Confirmable<{ confirmed:false }> and must not render as fact (see §9).
- Never hotlink: all media lives in /public/media and goes through the optimiser in §4.3.
- No layout shift on hover anywhere (no font-weight, padding, border-width or letter-spacing changes on :hover).
- Respect prefers-reduced-motion everywhere; all hover-reveals have a static, touch-friendly fallback.
- Do not change the design tokens, fonts or the 3D story from v3.
```

---

## 1. Bug: hovering MARKETING shows one card, the other two are missing

**What happens (measured at 1440×900):** the fan is positioned at `left: calc(100% + 2.5rem)` of *each word*. MARKETING
ends at x≈1161px, so the fan starts at x≈1201px and the 2nd and 3rd cards are pushed past the right edge of the
viewport and clipped (`body { overflow-x: clip }`). On TECH/TOOLS all three render, but each card is offset only
**46px** from the previous one (`x: i * 46`) while being 240px wide, so ~80% of cards 2 and 3 sit *behind* card 1:
you see two empty dark slivers, never their titles. Cards also render over the 3D bolt, which competes with them.
(That 46px offset came from the v3 spec. This section replaces it.)

**Fix — the rules:**
1. Render **one** fan for the whole headline, as a child of the `<h1>` (outside the `overflow-hidden` `<a>` and the `w-fit` `<span>`).
2. **Measure** the hovered word. If there are ≥ 668px + 40px gap to its right (TECH, TOOLS), deal the cards to the
   right, vertically centred on the word. Otherwise (MARKETING), deal them **below** the word, right-aligned to its
   end, over the rows that are already dimmed to 20%.
3. Cards sit **side by side** (212px each, 16px gap), each fully visible, with a slight dealt tilt (−3°, 1.5°, 4°)
   and drop (0, 18, 6px). They fly out from the word with a 70ms stagger.
4. Each card gets a 16:10 cover image (`offering.image`, see §4) so the hover is a visual moment, not three dark boxes.
5. While an aisle is hovered, the 3D bolt **steps back** (moves right 0.55 units, scales to 78%) and keeps its colour tint.
6. Never closer than 24px to the viewport edge; re-measure on resize. Hidden below `lg` (touch has no hover).

Add `image?: string` to the `Offering` type in `src/content/offerings.ts`:

```ts
  href: string;
  image?: string;                  // 16:10 cover, /media/offerings/<id>.webp
};
```

```tsx
// src/components/hero/AisleFan.tsx — the three offering cards dealt out when an aisle word is hovered
import { useLayoutEffect, useState } from "react";
import { motion } from "framer-motion";
import { cn } from "@/lib/cn";
import { AISLES, OFFERINGS, type Aisle } from "@/content/offerings";

const CARD_W = 212;
const GAP = 16;
const FAN_W = CARD_W * 3 + GAP * 2;          // 668px: all three cards fully visible, side by side
const EDGE = 24;                              // never closer than this to the viewport edge
const TILT = [-3, 1.5, 4];
const DROP = [0, 18, 6];
const EASE = [0.22, 1, 0.36, 1] as const;

type Place = { left: number; top: number; mode: "right" | "below" };

/**
 * Placement rule (this is the bug fix):
 * - If there is room to the RIGHT of the hovered word (TECH, TOOLS), deal the cards there, vertically centred on the word.
 * - If not (MARKETING fills ~80% of the width), deal them BELOW the word, right-aligned to it, over the dimmed rows.
 * - Positions are measured from the real DOM, so this works at every width and with any font.
 */
export function AisleFan({ aisle, getWord, getBox }: {
  aisle: Aisle;
  getWord: () => HTMLElement | null;           // the hovered <a>
  getBox: () => HTMLElement | null;            // the positioned <h1>
}) {
  const [place, setPlace] = useState<Place | null>(null);

  useLayoutEffect(() => {
    const measure = () => {
      const w = getWord(), b = getBox();
      if (!w || !b) return;
      const wr = w.getBoundingClientRect();
      const br = b.getBoundingClientRect();
      const maxRight = window.innerWidth - EDGE;
      if (maxRight - (wr.right + 40) >= FAN_W) {
        setPlace({ mode: "right", left: wr.right - br.left + 40, top: wr.top - br.top + wr.height / 2 });
      } else {
        const right = Math.min(wr.right, maxRight);
        setPlace({ mode: "below", left: Math.max(EDGE - br.left, right - br.left - FAN_W), top: wr.bottom - br.top + 12 });
      }
    };
    measure();
    window.addEventListener("resize", measure);
    return () => window.removeEventListener("resize", measure);
  }, [aisle, getWord, getBox]);

  const items = OFFERINGS.filter((o) => o.aisle === aisle).slice(0, 3);
  if (!place) return null;

  return (
    <div
      aria-hidden
      className={cn(
        "pointer-events-none absolute z-30 hidden gap-4 font-sans font-normal normal-case leading-normal tracking-normal lg:flex",
        place.mode === "right" && "-translate-y-1/2",
      )}
      style={{ left: place.left, top: place.top, width: FAN_W }}
    >
      {items.map((o, i) => (
        <motion.div
          key={o.id}
          initial={{ opacity: 0, x: -60 - i * (CARD_W / 2), y: 24, rotate: 0, scale: 0.94 }}
          animate={{ opacity: 1, x: 0, y: DROP[i], rotate: TILT[i], scale: 1 }}
          exit={{ opacity: 0, y: DROP[i] + 14, scale: 0.97, transition: { duration: 0.18 } }}
          transition={{ duration: 0.6, ease: EASE, delay: i * 0.07 }}
          className="relative shrink-0 overflow-hidden rounded-card border border-line-strong bg-elev shadow-[0_30px_80px_-24px_rgba(0,0,0,0.85)]"
          style={{ width: CARD_W }}
        >
          <span className={cn("absolute inset-x-0 top-0 z-10 h-[2px]", AISLES[aisle].stripe)} />
          {o.image ? (
            <img src={o.image} alt="" loading="eager" decoding="async" className="aspect-[16/10] w-full object-cover" />
          ) : (
            <div className="aspect-[16/10] w-full bg-[radial-gradient(120%_90%_at_20%_0%,var(--accent)_0%,transparent_60%)] opacity-60" />
          )}
          <div className="p-4">
            <p className={cn("font-mono text-[11px] uppercase tracking-widest", AISLES[aisle].text)}>
              {AISLES[aisle].label} · 0{i + 1}
            </p>
            <p className="mt-2 font-display text-lg font-semibold leading-tight tracking-tight text-fg">{o.name}</p>
            <p className="mt-1.5 line-clamp-2 text-[13px] leading-snug text-muted">{o.outcome}</p>
          </div>
        </motion.div>
      ))}
    </div>
  );
}
```

```tsx
// src/components/hero/AisleHeadline.tsx — v4: one shared AisleFan, measured placement
import { useCallback, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/cn";
import { AISLES, type Aisle } from "@/content/offerings";
import { useMarketplace } from "@/components/marketplace/store";
import { story } from "@/components/immersive/story";
import { AisleFan } from "./AisleFan";

const ORDER: Aisle[] = ["marketing", "tech", "tools"];
const EASE = [0.22, 1, 0.36, 1] as const;

export function AisleHeadline({ ready = true }: { ready?: boolean }) {
  const [hover, setHoverState] = useState<Aisle | null>(null);
  const setHover = (a: Aisle | null) => { setHoverState(a); story.hoverAisle = a; }; // also tints the 3D bolt
  const { goToAisle } = useMarketplace();
  const h1 = useRef<HTMLHeadingElement>(null);
  const words = useRef<Record<Aisle, HTMLAnchorElement | null>>({ marketing: null, tech: null, tools: null });
  const getBox = useCallback(() => h1.current, []);
  const getWord = useCallback(() => (hover ? words.current[hover] : null), [hover]);

  return (
    <h1 ref={h1} className="relative font-display font-bold uppercase leading-[0.84] tracking-[-0.045em]" aria-label="Marketing, tech and tools. Built for momentum.">
      {ORDER.map((aisle, i) => (
        <span key={aisle} className="relative block w-fit" aria-hidden="true">
          <a
            ref={(el) => { words.current[aisle] = el; }}
            href="#marketplace"
            data-cursor="Explore"
            onClick={(e) => { e.preventDefault(); goToAisle(aisle); }}
            onMouseEnter={() => setHover(aisle)} onMouseLeave={() => setHover(null)}
            onFocus={() => setHover(aisle)} onBlur={() => setHover(null)}
            className={cn(
              "electric block overflow-hidden pb-[0.06em] text-[clamp(2.5rem,13.2vw,8rem)] outline-none transition-opacity duration-500 lg:text-[clamp(5rem,min(13.5vw,19vh),15rem)]",
              hover && hover !== aisle && "opacity-20",
            )}
          >
            <motion.span className="inline-block" initial={{ y: "105%" }} animate={{ y: ready ? "0%" : "105%" }} transition={{ duration: 1.1, ease: EASE, delay: 0.1 + i * 0.12 }}>
              {AISLES[aisle].label}
              <motion.span
                className={AISLES[aisle].text}
                initial={{ opacity: 0 }} animate={ready ? { opacity: [0, 1, 0.2, 1] } : { opacity: 0 }}
                transition={{ delay: 1.1 + i * 0.12, duration: 0.4, times: [0, 0.3, 0.6, 1] }}
              >.</motion.span>
            </motion.span>
          </a>
        </span>
      ))}
      {/* ONE fan for the whole headline, rendered outside the overflow-hidden <a> and the w-fit <span> */}
      <AnimatePresence>
        {hover && <AisleFan key={hover} aisle={hover} getWord={getWord} getBox={getBox} />}
      </AnimatePresence>
    </h1>
  );
}
```

**3D bolt step-back** — in `ImmersiveCanvas.tsx` → `Shards` → `useFrame`, replace the `g.position.x` and `g.scale` lines with:

```ts
    // v4: while an aisle word is hovered, the bolt steps back so the dealt cards own the moment
    const recede = story.stage === "hero" && story.hoverAisle && !mobile ? 1 : 0;
    g.position.x = damp(g.position.x, mobile ? 0 : pose.x + recede * 0.55, 3, dt);
    // …keep the g.position.y line as it is…
    g.scale.setScalar(damp(g.scale.x, (mobile ? pose.s * 0.7 : pose.s) * (1 - recede * 0.22), 3, dt));
```

**Acceptance:** at 1280, 1440 and 1920px wide, hovering each word shows **three complete cards** (image, eyebrow,
title, outcome all readable), nothing clipped by the viewport, nothing covering the hovered word. Measured result of the
placement rule on your build at 1440×900: MARKETING → below (x 494–1162, y 430–720); TECH → right (x 613–1281);
TOOLS → right (x 734–1402). All inside the viewport.

---

## 2. Bug: offering marquee "jumps" when hovered (outline → white)

**What happens:** two rules fire together on hover:

```css
.offer-row:hover .offer-word { color: var(--fg); }                                   /* whole row turns white */
.marquee:hover .marquee__track { animation-duration: calc(var(--marquee-s,50s) * 2); } /* ← the jump */
```

A CSS animation's position is `currentTime ÷ duration`. Doubling the duration mid-flight halves the progress, so
the track **teleports**. Measured on your build: the same `currentTime` gave x = −1788px at 50s and x = −2456px at
the hover duration, a **668px jump** in one frame (and again on mouse-out). Changing `playbackRate` instead keeps
`currentTime`, so nothing moves: measured jump **0px**.

**Fix:**
1. **Delete** the `.marquee:hover .marquee__track { animation-duration… }` rule.
2. Slow down with `useMarqueeHover` (eases the playback rate to 0.25× on enter and back to 1× on leave, never snapping).
3. Replace the whole-row white flash with a **per-word fill that rises from the baseline** (background-clip text).
   The outline stays; only paint changes, so there is zero layout shift. The bolt glyph after the word tilts and lights up.

```ts
// src/lib/useMarqueeHover.ts — slow a CSS marquee on hover WITHOUT the jump
// Changing `animation-duration` on :hover rescales the animation's progress (currentTime / duration),
// so the track teleports. Changing playbackRate keeps currentTime, so the track only changes speed.
import { useEffect, useRef } from "react";

export function useMarqueeHover<T extends HTMLElement>({ slow = 0.25, ease = 0.08 } = {}) {
  const ref = useRef<T>(null);

  useEffect(() => {
    const root = ref.current;
    if (!root) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    let target = 1;
    let rate = 1;
    let raf = 0;
    const anims = () => Array.from(root.querySelectorAll<HTMLElement>(".marquee__track")).flatMap((t) => t.getAnimations());

    const tick = () => {
      rate += (target - rate) * ease;                       // glide to the new speed, never snap
      if (Math.abs(target - rate) < 0.004) rate = target;
      for (const a of anims()) a.playbackRate = rate;       // keeps currentTime → no jump (verified: 0px)
      raf = rate === target ? 0 : requestAnimationFrame(tick);
    };
    const go = (t: number) => { target = t; if (!raf) raf = requestAnimationFrame(tick); };
    const enter = () => go(slow);
    const leave = () => go(1);

    root.addEventListener("pointerenter", enter);
    root.addEventListener("pointerleave", leave);
    return () => {
      cancelAnimationFrame(raf);
      root.removeEventListener("pointerenter", enter);
      root.removeEventListener("pointerleave", leave);
    };
  }, [slow, ease]);

  return ref;
}
```

Usage on the existing band (wrap whatever element contains both `.offer-row`s):

```tsx
const bandRef = useMarqueeHover<HTMLElement>({ slow: 0.25 });
return <section ref={bandRef} className="offer-band">{/* …existing rows… */}</section>;
```

CSS — replace the old hover rule:

```css
/* remove:  .offer-row:hover .offer-word { color: var(--fg); }  */
/* remove:  .marquee:hover .marquee__track { animation-duration: … }  */

.offer-word {
  color: transparent;
  background: linear-gradient(var(--fg), var(--fg)) 0 100% / 100% 0% no-repeat;
  -webkit-background-clip: text;
  background-clip: text;
  transition: background-size 0.55s cubic-bezier(0.22, 1, 0.36, 1);
}
.offer-item:hover .offer-word { background-size: 100% 100%; }       /* fill rises inside the outline */
.offer-bolt { transition: rotate 0.5s cubic-bezier(0.22, 1, 0.36, 1), filter 0.5s; }
.offer-item:hover .offer-bolt { rotate: -12deg; filter: drop-shadow(0 0 18px currentColor); }
@media (hover: none) { .offer-word { background-size: 100% 0%; } }
```

**Acceptance:** hover any word: it fills white from the bottom; the row eases to slow motion; **no word changes
position** at the moment of enter or leave (record a 60fps screen capture and scrub it). Reduced motion: the
marquee is static and the fill still works.

---

## 3. What the reference sites do with imagery (what we are borrowing)

| Pattern | Seen on | Where it goes on Blizad |
|---|---|---|
| **Index list + floating image on hover** — giant names, a picture follows the cursor | Locomotive, Obys, many SOTDs | §5.3 Client Roster |
| **One art direction for mismatched photos** — duotone/grain until hover, colour on hover | Dogstudio, basement.studio | Founders, roster covers, work cards |
| **Work shown inside the medium** — ads in phone frames, products in browsers | ajmarketing.io, unfoldmart.com | §6 Campaign gallery |
| **Logo rows as a moving material**, not a static grid | almost every agency SOTD | §5.2 Client band |
| **Proof right under the hero CTA** — avatars + one line | SaaS SOTDs, ajmarketing.io | §5.1 Trust stack |
| **Images that react** — ripple, mask reveals, slow zoom | Lusion, Obys | RippleMedia (v3 I-8), DuotoneImage hover |

The common thread: **a few strong images, treated consistently and given room**, never a stock-photo collage.

---

## 4. The image system

### 4.1 Folder layout and formats

```text
media-src/                      ← originals you collect (not shipped)
  clients/  campaigns/  founders/  offerings/  work/
public/media/                   ← generated by scripts/optimize-media.mjs
  clients/<id>.webp             256×256, square, ≤ 25 KB
  campaigns/<id>.webp|.avif     1080w + 720w, 4:5 feed / 9:16 story
  founders/<id>.webp|.avif      1200w + 600w, 4:5
  offerings/<id>.webp           640×400 (16:10), ≤ 45 KB
  work/<id>.webp|.avif          1600w + 800w, 16:10
```

Rules: AVIF + WebP with `srcSet`/`sizes`; `width`/`height` or `aspect-ratio` on every image (CLS 0);
`loading="lazy"` everywhere except the hero trust stack; meaningful `alt` text (client + what is shown);
decorative images `alt=""`.

### 4.2 Client assets you already have (from blizad.in)

Download these from **your own** site into `media-src/clients/` and rename to the id:

| id | Brand | File on blizad.in | Size | Note |
|---|---|---|---|---|
| flp-india | FLP India | `/images/121278294_400440187787262_267209028345784844_n.jpg` | 480² | IG avatar |
| kushwaha-homes | Kushwaha Homes | `/images/152794882_763149677947446_7845581462253250274_n.jpg` | 1080² | IG avatar |
| connectx | ConnectX Events | `/images/327332993_1322759391835586_6367191414283540482_n.jpg` | **320²** | low-res: ask for the logo file |
| doz-dripz | Doz Dripz | `/images/454105874_513899641116058_509509400194186981_n.jpg` | 1080² | IG avatar |
| harmonica | Harmonica Studios | `/images/482493323_609951165335852_7997394840293189957_n.jpg` | 1080² | IG avatar |
| vestige | Vestige | `/images/495557617_18390090901118721_1740377429517365437_n.jpg` | 1080² | IG avatar |
| kmf-media | KMF Media | `/images/497451266_17913131853100775_4590171636718531678_n.jpg` | — | **broken on /portfolio.html** (path typo `…137853…`); the homepage path above is the right one |
| enabled-tech | Enabled Technologies | `/images/Enabled-Technologies-White-Logo-768x480.webp` | 768×480 | wide logo: the script pads it to a square |
| tunefry | TuneFry | `/images/435598695_2086992831675059_1552886013742252237_n.jpg` | 1080² | IG avatar |
| harmoniq | Harmoniq Studioz | `/images/497666481_17846195289473193_8815695319522763899_n.jpg` | 1080² | IG avatar |
| migrato | Migrato | `/images/image-e1654265350149.webp` | **344×140** | wide + small: ask for SVG |
| brusio-rebelle | Brusio Rebelle | `/images/With BG for Black BG.png` | 500² | link on blizad.in is `#`: get their URL |

These are **Instagram profile pictures**, mixed white and black backgrounds, so a monochrome logo wall would look
broken. Design around it: show them as **round avatars** (they are all square, so a circle unifies them) next to
the brand name in display type; the name carries the design and the avatar is the badge. Upgrade to real SVG logos
whenever a client sends one.

### 4.3 Optimiser script

`npm i -D sharp`, then add `"media": "node scripts/optimize-media.mjs"` to `package.json`.

```js
// scripts/optimize-media.mjs — media-src/** → public/media/** (webp + avif, sized per folder)
import sharp from "sharp";
import { readdir, mkdir } from "node:fs/promises";
import { join, parse } from "node:path";

const RULES = {
  clients:   { square: 256, widths: [256], formats: ["webp"] },
  offerings: { width: 640, height: 400, widths: [640], formats: ["webp"] },
  campaigns: { widths: [1080, 720], formats: ["avif", "webp"] },
  founders:  { widths: [1200, 600], formats: ["avif", "webp"] },
  work:      { widths: [1600, 800], formats: ["avif", "webp"] },
};

for (const [dir, rule] of Object.entries(RULES)) {
  const src = join("media-src", dir), out = join("public/media", dir);
  await mkdir(out, { recursive: true });
  let files = [];
  try { files = await readdir(src); } catch { continue; }
  for (const f of files.filter((f) => /\.(jpe?g|png|webp|avif)$/i.test(f))) {
    const { name } = parse(f);
    for (const w of rule.widths) {
      let img = sharp(join(src, f)).rotate();
      if (rule.square) {
        // pad non-square logos onto a square canvas filled with the image's dominant colour
        const { dominant } = await sharp(join(src, f)).stats();
        img = img.resize(rule.square, rule.square, { fit: "contain", background: { ...dominant, alpha: 1 } });
      } else if (rule.height) {
        img = img.resize(rule.width, rule.height, { fit: "cover", position: "attention" });
      } else {
        img = img.resize({ width: w, withoutEnlargement: true });
      }
      for (const fmt of rule.formats) {
        const suffix = rule.widths.length > 1 ? `-${w}` : "";
        await img.clone().toFormat(fmt, { quality: fmt === "avif" ? 50 : 78 }).toFile(join(out, `${name}${suffix}.${fmt}`));
      }
    }
  }
}
console.log("media optimised");
```

### 4.4 DuotoneImage — one look for every photo

Client photos, founder portraits and work shots come from different cameras and moods. A **Blizad duotone** (shadows
= `--bg`, highlights = `--accent-2`) plus grain makes them one family; full colour returns on hover.

```tsx
// src/components/ui/DuotoneImage.tsx — the "Blizad duotone": one art direction for mismatched photos
import { useId } from "react";
import { cn } from "@/lib/cn";

const rgb = (hex: string) => [1, 3, 5].map((i) => (parseInt(hex.slice(i, i + 2), 16) / 255).toFixed(3));

type Props = {
  src: string;
  alt: string;
  ratio?: string;                 // "4/5", "16/10", "1/1"
  shadow?: string;                // darkest tone  (default --bg)
  highlight?: string;             // lightest tone (default --accent-2)
  colorOnHover?: boolean;         // reveal the original colours on hover
  priority?: boolean;
  srcSet?: string;
  sizes?: string;
  className?: string;
};

export function DuotoneImage({
  src, alt, ratio = "4/5", shadow = "#07070A", highlight = "#7B93FF",
  colorOnHover = true, priority = false, srcSet, sizes, className,
}: Props) {
  const id = "dt" + useId().replace(/[^a-zA-Z0-9]/g, "");
  const s = rgb(shadow);
  const h = rgb(highlight);
  const img = "absolute inset-0 size-full object-cover transition-[scale,opacity] duration-700 ease-out-expo group-hover:scale-[1.04]";
  return (
    <div className={cn("group relative overflow-hidden bg-elev", className)} style={{ aspectRatio: ratio }}>
      <svg className="absolute size-0" aria-hidden>
        <filter id={id} colorInterpolationFilters="sRGB">
          <feColorMatrix type="matrix" values="0.2126 0.7152 0.0722 0 0  0.2126 0.7152 0.0722 0 0  0.2126 0.7152 0.0722 0 0  0 0 0 1 0" />
          <feComponentTransfer>
            <feFuncR type="table" tableValues={`${s[0]} ${h[0]}`} />
            <feFuncG type="table" tableValues={`${s[1]} ${h[1]}`} />
            <feFuncB type="table" tableValues={`${s[2]} ${h[2]}`} />
          </feComponentTransfer>
        </filter>
      </svg>
      <img src={src} srcSet={srcSet} sizes={sizes} alt={alt} loading={priority ? "eager" : "lazy"} decoding="async"
        style={{ filter: `url(#${id})` }} className={img} />
      {colorOnHover && (
        <img src={src} srcSet={srcSet} sizes={sizes} alt="" aria-hidden loading="lazy" decoding="async"
          className={cn(img, "opacity-0 group-hover:opacity-100")} />
      )}
      <span className="grain pointer-events-none absolute inset-0 opacity-40 mix-blend-overlay" aria-hidden />
    </div>
  );
}
```

Use it for founders, roster covers and the work section. **Do not** duotone the campaign creatives (§6): ads must
look like the real ads.

### 4.5 Offering cover images (the marketplace + hero fan)

Nine offerings need 16:10 covers. You have two options and can mix them:
- **A. Coded UI vignettes** (preferred for Tools): a cropped, real screenshot of the product (Website Builder, Growth
  Audit, Hub CRM) on `--bg-elev`, tilted 4°, with a spark-coloured glow.
- **B. Generated art-directed renders** (for Marketing and Tech services). One consistent style, generated with any
  image model, then cropped to 16:10. Base style string, always appended:

```text
studio product render, single floating object made of clear glass with an inner electric-blue glow (#2B4BFF),
small acid-yellow (#E8FF47) light accents, near-black background (#07070A), soft volumetric haze, sharp
reflections, 35mm, centred composition with empty space on the right, no text, no logos, no people
```

| Offering | Object prompt (prepend to the style string) |
|---|---|
| Meta Ads & lead generation | a glass smartphone slab emitting a beam that splits into dozens of small glowing particles |
| Google Ads | a glass magnifying lens focusing a beam of blue light into a single bright point |
| LinkedIn advertising | three stacked glass ID cards, the top one glowing |
| Social media marketing | a cluster of glass speech bubbles orbiting a bright core |
| SEO, GEO & AEO | a glass compass whose needle is a lightning bolt |
| Website development | a floating glass browser window with blue light pouring out of it |
| Web apps & marketplaces | interlocking glass modules like building blocks, light running between them |
| Website management | a glass gear with a glowing heartbeat line across it |
| Hosting | a glass server tower with blue light pulsing up through it |

Name the files `/media/offerings/<offering-id>.webp` and set `image` on each offering.

---

## 5. Clients — three sections

### 5.0 Data

```ts
// src/content/clients.ts — brands from blizad.in ("Brands we are working with" + /portfolio.html)
import type { Aisle, Confirmable } from "@/content/offerings";

export type Client = {
  id: string;
  name: string;
  href: string;                        // as linked on blizad.in ("" = no link yet: render as plain text)
  logo: string;                        // square avatar, /media/clients/<id>.webp (256×256)
  logoOnDark: boolean;                 // true = artwork already reads on a dark background
  sector: Confirmable<string>;
  work: Confirmable<string[]>;         // what Blizad did, e.g. ["Meta Ads", "Website"]
  aisles: Aisle[];
  cover?: string;                      // 4:5 hero image of the work (ad creative, site, shoot). Needs client OK.
  result?: Confirmable<string>;        // one line, e.g. "3.1× ROAS in 60 days"
  featured?: boolean;                  // shown in the hero trust stack
};

const tbc = <T,>(value: T): Confirmable<T> => ({ value, confirmed: false });
const IG = (h: string) => `https://www.instagram.com/${h}/`;

// Every `confirmed: false` value is a placeholder guess: confirm with the team before launch (§9).
export const CLIENTS: Client[] = [
  { id: "flp-india",       name: "FLP India",            href: IG("flpindia"),                logo: "/media/clients/flp-india.webp",       logoOnDark: false, sector: tbc("Wellness"),            work: tbc(["Meta Ads"]),           aisles: ["marketing"], featured: true },
  { id: "vestige",         name: "Vestige",              href: IG("vestige_official"),                 logo: "/media/clients/vestige.webp",         logoOnDark: false, sector: tbc("Wellness"),            work: tbc(["Social"]),             aisles: ["marketing"], featured: true },
  { id: "kushwaha-homes",  name: "Kushwaha Homes",       href: IG("kushwaha_homes_official"), logo: "/media/clients/kushwaha-homes.webp",  logoOnDark: false, sector: tbc("Real estate"),         work: tbc(["Lead generation"]),    aisles: ["marketing"], featured: true },
  { id: "connectx",        name: "ConnectX Events",      href: IG("connectx_events"),         logo: "/media/clients/connectx.webp",        logoOnDark: true,  sector: tbc("Events"),              work: tbc(["Social"]),             aisles: ["marketing"] },
  { id: "doz-dripz",       name: "Doz Dripz",            href: IG("doz.dripz"),                logo: "/media/clients/doz-dripz.webp",       logoOnDark: true,  sector: tbc("Fashion"),             work: tbc(["Meta Ads"]),           aisles: ["marketing"], featured: true },
  { id: "harmonica",       name: "Harmonica Studios",    href: IG("theharmonicastudios"),        logo: "/media/clients/harmonica.webp",       logoOnDark: false, sector: tbc("Music"),               work: tbc(["Branding"]),           aisles: ["marketing"] },
  { id: "kmf-media",       name: "KMF Media",            href: IG("kmfmedia.in"),                logo: "/media/clients/kmf-media.webp",       logoOnDark: true,  sector: tbc("Media"),               work: tbc(["Partner"]),            aisles: ["marketing"] },
  { id: "enabled-tech",    name: "Enabled Technologies", href: "https://enabledtechinfo.com/", logo: "/media/clients/enabled-tech.webp", logoOnDark: true, sector: tbc("Technology"),          work: tbc(["Website"]),            aisles: ["tech"] },
  { id: "tunefry",         name: "TuneFry",              href: IG("tunefry"),        logo: "/media/clients/tunefry.webp",         logoOnDark: true,  sector: tbc("Music distribution"),  work: tbc(["Platform", "Growth"]), aisles: ["tech", "marketing"], featured: true },
  { id: "harmoniq",        name: "Harmoniq Studioz",     href: IG("harmoniq.studioz"),        logo: "/media/clients/harmoniq.webp",        logoOnDark: true,  sector: tbc("Music"),               work: tbc(["Social"]),             aisles: ["marketing"] },
  { id: "migrato",         name: "Migrato",              href: "https://migrato.in/",        logo: "/media/clients/migrato.webp",         logoOnDark: false, sector: tbc("Immigration"),         work: tbc(["Google Ads"]),         aisles: ["marketing"] },
  { id: "brusio-rebelle",  name: "Brusio Rebelle",       href: "",           logo: "/media/clients/brusio-rebelle.webp",  logoOnDark: true,  sector: tbc("Fashion"),             work: tbc(["Branding"]),           aisles: ["marketing"] },
];

export const FEATURED = CLIENTS.filter((c) => c.featured).slice(0, 5);
```

Hrefs are copied from blizad.in. Sectors, services, `featured` and results are **guesses** marked
`confirmed:false`; the team confirms them (§9).

### 5.1 Trust stack (in the hero, under the AskBar)

Five overlapping client avatars + one line. It is the first proof a visitor sees, and it sits above the fold.

### 5.2 Client band (right after the split scene)

Two rows of client "chips" (round avatar + brand name in Clash Display) drifting in opposite directions. Grey avatars
turn colour on hover; the band slows down on hover **using the fixed hook from §2** (no jump).

```tsx
// src/components/proof/ClientBand.tsx — TrustStack (hero) + ClientBand (logo-chip marquee)
import { CLIENTS, FEATURED } from "@/content/clients";
import { useMarqueeHover } from "@/lib/useMarqueeHover";
import { cn } from "@/lib/cn";

/** Under the hero AskBar: overlapping avatars + one line of proof. */
export function TrustStack({ label = "50+ brands grew with the Blizad team" }: { label?: string }) {
  return (
    <div className="flex items-center gap-3">
      <div className="flex -space-x-2.5">
        {FEATURED.map((c, i) => (
          <img key={c.id} src={c.logo} alt={c.name} width={36} height={36} loading="eager" decoding="async"
            className="size-9 rounded-full border-2 border-bg object-cover" style={{ zIndex: FEATURED.length - i }} />
        ))}
      </div>
      <p className="text-sm text-muted">{label}</p>
    </div>
  );
}

function Chip({ name, logo }: { name: string; logo: string }) {
  return (
    <span className="mr-4 inline-flex shrink-0 items-center gap-3 rounded-full border border-line bg-elev/60 py-2 pl-2 pr-5 transition-colors duration-300 hover:border-line-strong">
      <img src={logo} alt="" loading="lazy" decoding="async" width={40} height={40} className="size-10 rounded-full object-cover grayscale transition duration-500 group-hover/chip:grayscale-0" />
      <span className="whitespace-nowrap font-display text-lg font-semibold tracking-tight text-fg">{name}</span>
    </span>
  );
}

/** Full-bleed band: two rows of client chips, opposite directions, slow down (no jump) on hover. */
export function ClientBand() {
  const ref = useMarqueeHover<HTMLDivElement>({ slow: 0.2 });
  const half = Math.ceil(CLIENTS.length / 2);
  const rows = [CLIENTS.slice(0, half), CLIENTS.slice(half)];
  return (
    <section aria-label="Brands we have worked with" ref={ref} className="grid gap-3 overflow-hidden border-y border-line py-10">
      {rows.map((row, r) => (
        <div key={r} className="marquee" style={{ ["--marquee-s" as string]: `${48 + r * 8}s` }}>
          <div className={cn("marquee__track", r === 1 && "marquee__track--rev")}>
            {[0, 1].map((copy) => (
              <div key={copy} className="marquee__set" aria-hidden={copy === 1 || undefined}>
                {row.map((c) => <span key={c.id} className="group/chip"><Chip name={c.name} logo={c.logo} /></span>)}
              </div>
            ))}
          </div>
        </div>
      ))}
    </section>
  );
}
```

### 5.3 Client Roster — the signature section ("Brands that moved with us")

A full-width index: number · giant brand name · sector · service tags. Hovering a row dims the others to 30%, slides
the name 12px, and a **4:5 image follows the cursor** with spring lag and a velocity tilt, opening with a clip-path
reveal. The image is the client's best creative (`cover`); until you have one, it shows their avatar on a clean
panel. On touch: the avatar sits inline in each row and nothing floats.

```tsx
// src/components/proof/ClientRoster.tsx — giant typographic client list + cursor-following image reveal
import { useRef, useState } from "react";
import { AnimatePresence, motion, useMotionValue, useSpring } from "framer-motion";
import { CLIENTS, type Client } from "@/content/clients";
import { cn } from "@/lib/cn";

const EASE = [0.22, 1, 0.36, 1] as const;

function Row({ c, i, active, onEnter }: { c: Client; i: number; active: number | null; onEnter: () => void }) {
  const dim = active !== null && active !== i;
  const body = (
    <div className="grid grid-cols-12 items-center gap-4 py-5 lg:py-7">
      <span className="col-span-2 font-mono text-xs text-subtle lg:col-span-1">{String(i + 1).padStart(2, "0")}</span>
      <span className="col-span-10 flex items-center gap-4 lg:col-span-6">
        <img src={c.logo} alt="" loading="lazy" decoding="async" className="size-10 shrink-0 rounded-full border border-line object-cover lg:hidden" />
        <span className="font-display text-[clamp(1.9rem,4.6vw,4.25rem)] font-semibold uppercase leading-[0.95] tracking-[-0.035em] transition-[translate,color] duration-500 ease-out-expo group-hover:translate-x-3 group-hover:text-fg">
          {c.name}
        </span>
      </span>
      <span className="col-span-12 text-sm text-muted lg:col-span-3 lg:pl-2">{c.sector.value}</span>
      <span className="col-span-12 flex flex-wrap gap-1.5 lg:col-span-2 lg:justify-end">
        {c.work.value.map((w) => (
          <span key={w} className="rounded-full border border-line px-2.5 py-1 font-mono text-[11px] uppercase tracking-wider text-muted">{w}</span>
        ))}
      </span>
    </div>
  );
  return (
    <li onPointerEnter={onEnter} className="group border-b border-line transition-opacity duration-300" style={{ opacity: dim ? 0.3 : 1 }}>
      {c.href ? <a href={c.href} target="_blank" rel="noopener noreferrer" data-cursor="View" className="block outline-none focus-visible:bg-fg/5">{body}</a> : body}
    </li>
  );
}

export function ClientRoster() {
  const [active, setActive] = useState<number | null>(null);
  const box = useRef<HTMLDivElement>(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const sx = useSpring(x, { stiffness: 260, damping: 28, mass: 0.5 });
  const sy = useSpring(y, { stiffness: 260, damping: 28, mass: 0.5 });
  const rot = useSpring(0, { stiffness: 120, damping: 14 });

  const onMove = (e: React.PointerEvent) => {
    const r = box.current?.getBoundingClientRect();
    if (!r) return;
    rot.set(Math.max(-8, Math.min(8, (e.clientX - r.left - x.get()) * 0.25)));  // tilt with horizontal velocity
    x.set(e.clientX - r.left);
    y.set(e.clientY - r.top);
  };
  const c = active === null ? null : CLIENTS[active];

  return (
    <div ref={box} className="relative" onPointerMove={onMove} onPointerLeave={() => setActive(null)}>
      <ul role="list" className="border-t border-line">
        {CLIENTS.map((cl, i) => <Row key={cl.id} c={cl} i={i} active={active} onEnter={() => setActive(i)} />)}
      </ul>

      {/* the floating reveal (desktop + fine pointer only) */}
      <motion.div aria-hidden className="pointer-events-none absolute left-0 top-0 z-20 hidden w-[280px] [@media(hover:hover)]:lg:block"
        style={{ x: sx, y: sy, rotate: rot, translateX: "-50%", translateY: "-50%" }}>
        <AnimatePresence mode="popLayout">
          {c && (
            <motion.div key={c.id}
              initial={{ opacity: 0, scale: 0.8, clipPath: "inset(50% 0% 50% 0% round 20px)" }}
              animate={{ opacity: 1, scale: 1, clipPath: "inset(0% 0% 0% 0% round 20px)" }}
              exit={{ opacity: 0, scale: 0.92, transition: { duration: 0.2 } }}
              transition={{ duration: 0.55, ease: EASE }}
              className="relative overflow-hidden rounded-[20px] border border-line-strong bg-elev shadow-[0_40px_90px_-30px_rgba(0,0,0,0.9)]">
              {c.cover ? (
                <img src={c.cover} alt="" className="aspect-[4/5] w-full object-cover" />
              ) : (
                <div className={cn("grid aspect-[4/5] w-full place-items-center", c.logoOnDark ? "bg-bg" : "bg-fg")}>
                  <img src={c.logo} alt="" className="w-3/5 rounded-2xl object-contain" />
                </div>
              )}
              {c.result && (
                <p className="absolute inset-x-3 bottom-3 rounded-xl bg-bg/85 px-3 py-2 font-mono text-[11px] uppercase tracking-wider text-spark backdrop-blur">
                  {c.result.value}
                </p>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>
    </div>
  );
}
```

Section header (left-aligned, above the list):

```text
eyebrow:  "NN — CLIENTS"   (renumber to fit the existing "01 — TRACK RECORD … 08 — THE TEAM" sequence)
title:    "Brands that moved with us."
lead:     "From real estate and wellness to music and fashion: the teams that trusted the Blizad crew with their growth."
```

---

## 6. Marketing work — "Campaigns we've run" (fills the empty Marketing aisle)

Tech already has "Products we've engineered" with browser screenshots. Marketing gets its twin: a **pinned,
horizontally scrolling gallery** of real ads shown inside coded phone and search frames, each paired with one giant
metric. Reuse the **same GSAP pin mechanism** as the existing products section (`pin-spacer`) so both work sections
feel like one system: about 140vh of scroll, 3–6 slides.

- Feed ads: 4:5 creative in a phone frame. Stories/Reels: 9:16. Search: a coded result card (no screenshot needed).
- Frames are generic (no platform logos), with a blue under-glow.
- Each slide: frame on the left; on the right the client name + channel as an eyebrow, then the **metric in 9vw
  type** (e.g. "3.1×" / "return on ad spend"). Until a metric is confirmed, the slide shows the ad's own headline instead.
- Below the gallery: a row of channel chips (Meta · Google · LinkedIn · SEO) linking into the Marketing aisle.

```tsx
// src/components/proof/AdFrames.tsx — real creatives shown in coded platform frames ("UI as imagery")
// Generic frames: no platform logos or trademarks, only the familiar shapes (story bar, "Sponsored", search result).
import { cn } from "@/lib/cn";

export type Campaign = {
  id: string;
  client: string;                 // must match a CLIENTS name
  clientLogo: string;
  format: "feed" | "story" | "search" | "linkedin";
  creative?: string;              // 4:5 (feed), 9:16 (story), 1.91:1 (linkedin) — real ad image. Needs client OK.
  headline: string;               // ad copy as it ran
  cta: string;                    // "Shop now", "Book a visit"
  metric: { value: string; label: string; confirmed: boolean };   // "3.1×" / "ROAS in 60 days"
  url?: string;                   // display URL for search ads
};

function Handle({ c }: { c: Campaign }) {
  return (
    <div className="flex items-center gap-2.5 px-3 py-2.5">
      <img src={c.clientLogo} alt="" className="size-8 rounded-full object-cover ring-2 ring-accent/60" />
      <div className="leading-tight">
        <p className="text-[13px] font-semibold text-fg">{c.client}</p>
        <p className="text-[11px] text-muted">Sponsored</p>
      </div>
    </div>
  );
}

export function PhoneFrame({ c, className }: { c: Campaign; className?: string }) {
  const story = c.format === "story";
  return (
    <div className={cn("relative w-[300px] shrink-0 rounded-[44px] border border-line-strong bg-[#0d0d12] p-2.5 shadow-[0_50px_100px_-30px_rgba(43,75,255,0.45)]", className)}>
      <div className="absolute left-1/2 top-4 z-20 h-6 w-24 -translate-x-1/2 rounded-full bg-black" aria-hidden />
      <div className={cn("relative overflow-hidden rounded-[36px] bg-bg", story ? "aspect-[9/19]" : "aspect-[9/18]")}>
        {story ? (
          <>
            {c.creative ? <img src={c.creative} alt={`${c.client} ad: ${c.headline}`} loading="lazy" className="absolute inset-0 size-full object-cover" /> : <div className="absolute inset-0 bg-elev-2" />}
            <div className="absolute inset-x-3 top-10 h-0.5 rounded bg-fg/30"><div className="h-full w-2/3 rounded bg-fg" /></div>
            <div className="absolute inset-x-0 top-12"><Handle c={c} /></div>
            <div className="absolute inset-x-4 bottom-6 rounded-full bg-fg py-2.5 text-center text-sm font-semibold text-bg">{c.cta}</div>
          </>
        ) : (
          <div className="pt-10">
            <Handle c={c} />
            {c.creative ? <img src={c.creative} alt={`${c.client} ad: ${c.headline}`} loading="lazy" className="aspect-[4/5] w-full object-cover" /> : <div className="aspect-[4/5] w-full bg-elev-2" />}
            <div className="flex items-center justify-between border-b border-line px-3 py-2.5 text-[13px] font-semibold text-fg">
              {c.cta}<span aria-hidden>›</span>
            </div>
            <p className="px-3 pt-2 text-[12px] leading-snug text-muted"><span className="font-semibold text-fg">{c.client}</span> {c.headline}</p>
          </div>
        )}
      </div>
    </div>
  );
}

export function SearchFrame({ c, className }: { c: Campaign; className?: string }) {
  return (
    <div className={cn("w-[420px] shrink-0 rounded-3xl border border-line-strong bg-elev p-5 font-sans", className)}>
      <div className="mb-5 flex items-center gap-3 rounded-full border border-line bg-bg px-4 py-2.5 text-sm text-muted">
        <span aria-hidden>⌕</span>{c.headline.toLowerCase()}
      </div>
      <p className="text-[12px] text-muted"><span className="font-semibold text-fg">Sponsored</span> · {c.url}</p>
      <p className="mt-1 text-lg font-medium leading-snug text-accent-2">{c.headline}</p>
      <p className="mt-1 text-sm text-muted">{c.cta}</p>
      <div className="mt-5 space-y-2" aria-hidden>
        {[90, 70, 80].map((w) => <div key={w} className="h-2 rounded bg-fg/10" style={{ width: `${w}%` }} />)}
      </div>
    </div>
  );
}

/** One slide of the campaign gallery: frame + giant metric. */
export function CampaignSlide({ c }: { c: Campaign }) {
  return (
    <article className="flex shrink-0 items-end gap-10 pr-[8vw]">
      {c.format === "search" ? <SearchFrame c={c} /> : <PhoneFrame c={c} />}
      <div className="max-w-[22ch] pb-8">
        <p className="font-mono text-xs uppercase tracking-widest text-accent-2">{c.client} · {c.format === "search" ? "Search" : "Paid social"}</p>
        {c.metric.confirmed ? (
          <>
            <p className="mt-4 font-display text-[clamp(4rem,9vw,8.5rem)] font-bold leading-[0.85] tracking-[-0.05em] text-fg">{c.metric.value}</p>
            <p className="mt-3 text-lg text-muted">{c.metric.label}</p>
          </>
        ) : (
          /* no confirmed number yet: lead with the ad's own line, never a fake metric */
          <p className="mt-4 font-display text-[clamp(2.25rem,4.5vw,4rem)] font-semibold leading-[0.95] tracking-[-0.03em] text-fg">“{c.headline}”</p>
        )}
      </div>
    </article>
  );
}
```

```ts
// src/content/campaigns.ts — the marketing work gallery. EXAMPLE SLOTS: replace headline/cta with the ad exactly as it ran,
// add the real creative and a confirmed metric. Until a metric is confirmed, the slide shows the ad headline instead.
import type { Campaign } from "@/components/proof/AdFrames";

export const CAMPAIGNS: Campaign[] = [
  { id: "kushwaha-leads", client: "Kushwaha Homes", clientLogo: "/media/clients/kushwaha-homes.webp", format: "feed",
    creative: "/media/campaigns/kushwaha-feed.webp", headline: "Site visits open this weekend.", cta: "Book a visit",
    metric: { value: "—", label: "Cost per qualified lead", confirmed: false } },
  { id: "doz-dripz-drop", client: "Doz Dripz", clientLogo: "/media/clients/doz-dripz.webp", format: "story",
    creative: "/media/campaigns/doz-dripz-story.webp", headline: "The new drop is live.", cta: "Shop now",
    metric: { value: "—", label: "Return on ad spend", confirmed: false } },
  { id: "migrato-search", client: "Migrato", clientLogo: "/media/clients/migrato.webp", format: "search",
    url: "migrato.in", headline: "Study abroad consultants", cta: "Free profile evaluation. Talk to an advisor today.",
    metric: { value: "—", label: "Leads from search", confirmed: false } },
];
```

**Where the creatives come from:** export the best-performing ads from Meta Ads Manager / Google Ads for 3–6 clients
and get each client's OK to show them. Results come from the same account reports (date range noted internally).

---

## 7. Everything else that needs pictures

| Section (current class) | Today | Change |
|---|---|---|
| Hero (`.hero2`) | type + 3D only | Add the **TrustStack** under the AskBar (§5.1) |
| Track record (`.proof2`) | 4 numbers, each visibly labelled **"Placeholder"** | Remove the visible "Placeholder" text now. Pair each number with a tiny avatar row of the brands behind it. Reconcile the figures (§9). |
| Marketplace cards | text only | 16:10 cover on every offering card (§4.5), RippleMedia on hover |
| Products we've engineered | 3 screenshots | Keep. Add a phone + desktop pair per product, RippleMedia on hover, and the client avatar for TuneFry in the corner |
| Founders (`.founders2`) | "SY" / "VV" monograms | Real portraits through **DuotoneImage** (4:5), colour on hover. Shoot: same background (dark grey), same side light, chest-up, 85mm, one serious + one candid each |
| Testimonials | none on the new site | Add only **real** quotes with real photos (or a 20s vertical video). The blizad.in testimonials use stock avatar photos from randomuser.me, so **do not port them** |
| Close (`.close2`) | text CTA | Faint looping 6s montage (muted, 30% opacity, duotone) of the campaign creatives behind the CTA |

New homepage order (new items in bold):
Hero (+ **TrustStack**) → Offer marquee (fixed) → Split scene → **Client band** → Track record → **Campaigns we've run**
→ Marketplace → Stack builder → Tools → Manifesto → Products we've engineered → **Client Roster** → How →
Founders (**portraits**) → FAQ → Close → Footer.

---

## 8. Motion + performance budget for the new imagery

- Images enter with a mask reveal (`clip-path: inset(100% 0 0 0)` → `inset(0)`, 0.9s, ease-out-expo) plus a 1.08 → 1.0 scale. Once per image.
- Parallax only on big images (work, founders): ±6% translate, via ScrollTrigger scrub or `useScroll`.
- Total image weight on first load ≤ 150 KB (trust stack avatars + LCP only). Everything else lazy.
- Lighthouse mobile Performance ≥ 85, CLS < 0.05 after this round.

---

## 9. Facts to confirm before launch

1. **Numbers.** The new site shows ₹13 Cr+ Google, ₹5 Cr+ Meta, 50+ brands, ₹1 Cr+ LinkedIn (founder's cumulative). blizad.in/portfolio shows 50+ brands, 5 Cr+ ad spend, **3 Lakh+ leads**, **1000+ campaigns** (and the blizad.in homepage counters display "0"). Pick one true set and add leads/campaigns if accurate.
2. **Per client:** sector, what Blizad did, featured yes/no, permission to show their logo/creative, one result line.
3. **Brusio Rebelle** URL (currently `#` on blizad.in). **KMF Media**: "Backed by KMF Media" on blizad.in. Should the new site say it?
4. **Real testimonials** (name, role, company, photo or video, written OK).
5. **Founder portraits:** schedule the shoot or pick existing photos that match the spec in §7.

---

## 10. Phase prompts (paste one at a time)

**Phase A — Hover bugs**
```text
Read §1 and §2. Replace the hero Fan with AisleFan + the new AisleHeadline exactly as given, add image? to Offering,
and apply the 3D bolt step-back patch. Then fix the offer marquee: delete the hover animation-duration rule and the
.offer-row:hover color rule, add useMarqueeHover to the band, and add the per-word fill CSS.
Verify at 1280/1440/1920: each aisle word shows three complete, unclipped cards; marquee words never move on
hover enter/leave. Report with screenshots of all three hovers.
```

**Phase B — Media pipeline + clients**
```text
Read §4 and §5. Create media-src/ and public/media/, add scripts/optimize-media.mjs and the "media" npm script.
Put the 12 client files listed in §4.2 into media-src/clients/ named by id (I will supply them if you cannot
download), run npm run media. Add clients.ts, DuotoneImage, ClientBand (TrustStack + band) and ClientRoster.
Mount TrustStack under the hero AskBar, ClientBand after the split scene, ClientRoster after "Products we've
engineered". Remove the visible "Placeholder" labels from .proof2. Test the roster on desktop (cursor image follows,
others dim) and at 390px (inline avatars, no floating image).
```

**Phase C — Campaigns we've run**
```text
Read §6. Add AdFrames.tsx and campaigns.ts. Build the pinned horizontal gallery with the same GSAP pin setup as the
existing products section, placed right after the track record. Slides without a confirmed metric must show the ad
headline, not a number. Check 1440px and 390px (on mobile: vertical stack, no pin).
```

**Phase D — Imagery everywhere else**
```text
Read §4.5, §7 and §8. Add 16:10 covers to every offering (use the files I provide in media-src/offerings/), RippleMedia
on marketplace cards, DuotoneImage portraits in .founders2 (keep the monograms as fallback until photos exist),
the close-section montage, and the image entrance/parallax motion from §8. Run Lighthouse mobile and report
Performance, LCP and CLS.
```

---

## 11. Checklist

- [ ] All three aisle hovers show 3 readable cards, unclipped, at 1280 / 1440 / 1920.
- [ ] The bolt steps back during aisle hover and returns on leave.
- [ ] Offer marquee: fill-on-hover per word, slow-down eases, **no positional jump** (scrub a 60fps capture).
- [ ] No "Placeholder" text visible anywhere on the page.
- [ ] Trust stack visible above the fold at 1440×900 and 390×844.
- [ ] Client band: avatars greyscale → colour on hover, rows slow without jumping.
- [ ] Client roster: floating 4:5 image follows with lag + tilt; touch shows inline avatars; every link opens the right profile.
- [ ] Campaign gallery pins and scrolls horizontally; no unconfirmed number is shown as a metric.
- [ ] Every offering card has a cover; founders have portraits (or monogram fallback).
- [ ] All media is local, AVIF/WebP, with dimensions; CLS < 0.05; Lighthouse mobile ≥ 85.
- [ ] Reduced motion: no floating images, no marquee motion, all content still visible.
- [ ] While you're there: the 3D bolt's edges looked stair-stepped in my 3D screenshots. Check at 100% zoom on a
      real screen. If they are jagged, raise `MeshTransmissionMaterial resolution` to 1024 and the desktop `dpr` cap to 2.
      In the split scene, confirm the three shards separate over the three columns and don't overlap.
