# 09 — Motion System

Motion is what separates "nice template" from "award site". It is also where weak models do the most damage (bouncy springs, everything fading at once, janky scroll). So motion is **levelled**, **named**, and **pre-built**.

---

## 1. Motion levels (set by the Design Director)

| Level | Name | What's allowed | Typical archetypes / industries |
|---|---|---|---|
| 0 | Still | No animation (only hover colour changes). Used when the user asks or for accessibility-critical sites. | — |
| 1 | Subtle | `Reveal` fade-ups (y ≤ 20px), hover states, accordion height. No marquees, no scroll-scrub. | H, E · healthcare, legal, finance |
| 2 | Expressive | Level 1 + `SplitWords`, `Stagger`, `Marquee`, `Counter`, `Magnetic`, card-fan, sticky sections, `TextCycle`. | A, C, D · agencies, SaaS |
| 3 | Immersive | Level 2 + Lenis smooth scroll, scroll-scrubbed transforms (`useScroll`), horizontal pinned galleries, cursor follower, parallax, clip-path reveals. | B, F, G · studios, hospitality, AI |

**Renderer enforcement:** the level is written to `<html data-motion="2">`. Components check it with the `useMotionLevel()` hook and downgrade themselves (e.g. `WorkHorizontal` renders the snap carousel when level < 2; `Manifesto` renders plain text at level < 2).

```tsx
// components/ui/use-motion-level.ts
"use client";
import { useEffect, useState } from "react";
export function useMotionLevel(): number {
  const [lvl, set] = useState(2);
  useEffect(() => {
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    set(reduce ? 0 : Number(document.documentElement.dataset.motion ?? 2));
  }, []);
  return lvl;
}
```

---

## 2. Timing tokens (never invent other values)

| Token | Value | Use |
|---|---|---|
| `EASE` | `[0.22, 1, 0.36, 1]` (expo-out) | 95% of all motion |
| `EASE_IN_OUT` | `[0.65, 0, 0.35, 1]` | looping/floating, page-level transitions |
| `DUR_FAST` | 0.3s | hover, colour, icon nudges |
| `DUR_BASE` | 0.8–0.9s | reveals, fades |
| `DUR_SLOW` | 1.2–1.6s | hero headline, image clip reveals, E_LUXE_SERIF everything |
| `DUR_EPIC` | 2–3s | hero blur-in wordmark, orb entrance |
| `STAGGER_WORDS` | 0.05–0.08s | SplitWords |
| `STAGGER_ITEMS` | 0.08–0.12s | cards, list items |

**Banned:** `type: "spring"` with bounce for layout entrances (feels cheap), durations < 0.2s for reveals, `ease: "linear"` except marquees, animating `width/height/top/left` (use transforms), more than 3 different simultaneous motions in one viewport.

---

## 3. Recipe catalogue

Each recipe is implemented in `components/ui/*` (see `04-foundation.md`) or inline in sections. The builder (P4) may only use recipes from this list.

| ID | Recipe | Implementation | Level |
|---|---|---|---|
| M-01 | Fade-up reveal | `<Reveal>` | 1 |
| M-02 | Staggered children | `<Stagger><StaggerItem>` | 1 |
| M-03 | Masked word reveal | `<SplitWords>` | 2 |
| M-04 | Infinite marquee | `<Marquee>` | 2 |
| M-05 | Count-up numbers | `<Counter>` | 2 |
| M-06 | Magnetic element | `<Magnetic>` | 2 |
| M-07 | Word cycling | `<TextCycle>` | 2 |
| M-08 | Rotating text badge | `<RotatingBadge>` | 2 |
| M-09 | Arrow swap on hover | built into `<Button>` | 1 |
| M-10 | Image hover zoom | `<Media hoverZoom>` | 1 |
| M-11 | Pointer glow card | `GlowCard` (SERVICES-02) | 2 |
| M-12 | Clip-path image reveal | `initial={{clipPath:"inset(100% 0 0 0)"}}` | 2 |
| M-13 | Blur-in | `initial={{filter:"blur(24px)",opacity:0,scale:1.1}}` | 2 |
| M-14 | Scroll-scrub transform | `useScroll` + `useTransform` | 3 |
| M-15 | Scroll-lit text | `Manifesto` (ABOUT-01) | 2 |
| M-16 | Sticky stacking cards | `ServicesStack` (SERVICES-04) | 2 |
| M-17 | Horizontal pinned scroll | `WorkHorizontal` (WORK-02) | 3 |
| M-18 | Parallax columns | `Gallery` (GALLERY-01) | 3 |
| M-19 | Cursor follower | `<CursorFollower>` + `data-cursor="View"` | 3 |
| M-20 | Hover-reveal floating image | `ServicesHover` (SERVICES-03) | 3 |
| M-21 | Shared layout pill | `layoutId="tab-pill"` | 2 |
| M-22 | Smooth scroll | `<SmoothScroll>` (Lenis) | 3 |
| M-23 | Hide-on-scroll nav | `useHideOnScroll` | 2 |
| M-24 | Ken-Burns | `animate-[ken-burns_22s_ease-in-out_infinite_alternate]` | 2 |
| M-25 | Text scramble (C only) | `<Scramble>` below | 2 |

---

## 4. Extra recipe code

### M-22 Smooth scroll (Lenis)

```tsx
// components/ui/smooth-scroll.tsx
"use client";
import { useEffect } from "react";
import Lenis from "lenis";

export function SmoothScroll() {
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const lenis = new Lenis({ duration: 1.15, easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)), smoothWheel: true });
    let id = 0;
    const raf = (time: number) => { lenis.raf(time); id = requestAnimationFrame(raf); };
    id = requestAnimationFrame(raf);
    // make in-page anchors smooth too
    const onClick = (e: MouseEvent) => {
      const a = (e.target as HTMLElement).closest<HTMLAnchorElement>('a[href^="#"]');
      if (!a) return;
      const el = document.querySelector(a.getAttribute("href")!);
      if (el) { e.preventDefault(); lenis.scrollTo(el as HTMLElement, { offset: -80 }); }
    };
    document.addEventListener("click", onClick);
    return () => { cancelAnimationFrame(id); lenis.destroy(); document.removeEventListener("click", onClick); };
  }, []);
  return null;
}
```
Also add to `globals.css` when Lenis is used:
```css
html.lenis, html.lenis body { height: auto; }
.lenis.lenis-smooth { scroll-behavior: auto !important; }
.lenis.lenis-stopped { overflow: hidden; }
```

### M-25 Text scramble (for C_RAW_WIRE labels)

```tsx
"use client";
import { useEffect, useRef, useState } from "react";
import { useInView } from "framer-motion";
const CHARS = "!<>-_\\/[]{}—=+*^?#01";
export function Scramble({ text, className }: { text: string; className?: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useInView(ref, { once: true });
  const [out, setOut] = useState(text);
  useEffect(() => {
    if (!inView) return;
    let frame = 0; const total = 24;
    const id = setInterval(() => {
      frame++;
      setOut(text.split("").map((c, i) => (i < (frame / total) * text.length ? c : c === " " ? " " : CHARS[Math.floor(Math.random() * CHARS.length)])).join(""));
      if (frame >= total) clearInterval(id);
    }, 35);
    return () => clearInterval(id);
  }, [inView, text]);
  return <span ref={ref} className={className} aria-label={text}>{out}</span>;
}
```

### M-14 Generic scroll-scrub template (for custom sections)

```tsx
const ref = useRef<HTMLDivElement>(null);
const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] });
// 0 = element bottom enters viewport bottom, 1 = element top leaves viewport top
const y      = useTransform(scrollYProgress, [0, 1], ["10%", "-10%"]);   // parallax
const scale  = useTransform(scrollYProgress, [0, 0.5], [0.9, 1]);        // grow in
const radius = useTransform(scrollYProgress, [0, 0.5], [48, 0]);         // corners flatten
return <motion.div ref={ref} style={{ y, scale, borderRadius: radius }} />;
```

### Image "window expand" (popular award effect, level 3)
A media frame starts inset with large radius and expands to full-bleed as you scroll.

```tsx
export function ExpandingMedia({ image }: { image: ImageSlot }) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "center center"] });
  const clipPath = useTransform(scrollYProgress, (v) => {
    const p = Math.min(1, Math.max(0, v));
    return `inset(0 ${12 - 12 * p}% round ${32 - 32 * p}px)`;
  });
  return (
    <div ref={ref} className="h-[90vh]">
      <motion.div style={{ clipPath }} className="size-full"><Media image={image} rounded={false} className="size-full" ratio="auto" /></motion.div>
    </div>
  );
}
```

---

## 5. Choreography rules (what makes it feel directed)

1. **One hero moment.** Only the hero gets an epic (2s+) entrance. Everything else ≤ 1.2s.
2. **Top-to-bottom, left-to-right.** Stagger in reading order. Never animate the CTA before the headline.
3. **Offset by role:** eyebrow 0 → headline +0.1 → body +0.4 → CTA +0.55 → media +0.7.
4. **Once.** Scroll reveals use `viewport={{ once: true }}`. Re-animating on scroll-up feels cheap.
5. **Hover = 300ms, reveal = 900ms, hero = 1.2–2.2s.** Keep these three tempos consistent site-wide.
6. **Never move text and its container in different directions.**
7. **Always respect `prefers-reduced-motion`** — `MotionConfig reducedMotion="user"` + the CSS media query in `globals.css` handle it globally.
8. **Performance:** animate only `transform`, `opacity`, `filter`, `clip-path`. Set `will-change` only on elements that animate continuously (marquee, orb).
