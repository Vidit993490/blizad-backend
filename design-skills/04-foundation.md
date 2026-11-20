# 04 — Foundation: Tokens, CSS, Fonts, Primitives

These files are **static**. Ship them in your project template. The LLM never writes or rewrites them — it only *uses* them. That single rule is responsible for most of the quality.

```
app/
  globals.css          ← §1 (tokens block replaced by renderer)
  layout.tsx           ← §3 (font imports filled by renderer)
components/ui/
  primitives.tsx       ← §4  Container, Section, Eyebrow, Heading, Button, Media
  motion.tsx           ← §5  Reveal, Stagger, SplitWords, Marquee, Magnetic, Counter, TextCycle
  extras.tsx           ← §6  RotatingBadge, CursorFollower, Orb, Grain
lib/
  cn.ts, color.ts      ← §7
  types.ts             ← §8
```

---

## 1. `app/globals.css`

```css
@import "tailwindcss";

/* ==========================================================================
   TOKENS — the renderer REPLACES this :root block with the archetype preset.
   Values below = A_NEON_NOIR defaults so the template renders on its own.
   ========================================================================== */
:root {
  --bg: #0B0B0C;  --bg-elev: #141416;  --bg-elev-2: #1C1C1F;
  --fg: #F4F4F2;  --fg-muted: #A1A1A6; --fg-subtle: #6B6B70;
  --accent: #C8F135; --accent-fg: #0B0B0C; --accent-2: #5B8CFF;
  --inv-bg: #F4F4F2; --inv-fg: #0B0B0C; --inv-muted: #55555A; --inv-elev: #FFFFFF;

  --r-sm: 10px; --r-md: 14px; --r-lg: 24px; --r-btn: 999px;
  --display-weight: 700; --tracking-display: -0.04em; --leading-display: 0.95; --display-case: none;
  --section-y: clamp(88px, 11vw, 168px);

  /* emphasis (*word*) styling — set per archetype, see §2 */
  --em-color: var(--accent); --em-font: inherit; --em-style: normal;
}

/* Fixed (not per-archetype) tokens */
:root {
  --line: color-mix(in oklab, var(--fg) 12%, transparent);
  --line-strong: color-mix(in oklab, var(--fg) 24%, transparent);
  --container: 1320px;
  --gutter: clamp(20px, 4vw, 48px);
  --ease-out: cubic-bezier(.22, 1, .36, 1);
  --ease-in-out: cubic-bezier(.65, 0, .35, 1);
}

/* ---- Surfaces: a section can flip its palette with data-surface ---- */
[data-surface="elevated"] { --bg: var(--bg-elev); }
[data-surface="inverse"] {
  --bg: var(--inv-bg); --fg: var(--inv-fg); --fg-muted: var(--inv-muted);
  --fg-subtle: color-mix(in oklab, var(--inv-fg) 45%, transparent);
  --bg-elev: var(--inv-elev); --bg-elev-2: color-mix(in oklab, var(--inv-fg) 6%, var(--inv-bg));
  --line: color-mix(in oklab, var(--inv-fg) 12%, transparent);
  --line-strong: color-mix(in oklab, var(--inv-fg) 24%, transparent);
}
[data-surface="accent"] {
  --bg: var(--accent); --fg: var(--accent-fg);
  --fg-muted: color-mix(in oklab, var(--accent-fg) 72%, transparent);
  --fg-subtle: color-mix(in oklab, var(--accent-fg) 50%, transparent);
  --bg-elev: color-mix(in oklab, var(--accent-fg) 8%, var(--accent));
  --line: color-mix(in oklab, var(--accent-fg) 18%, transparent);
  --em-color: var(--accent-fg);
}
[data-surface] { background: var(--bg); color: var(--fg); }

/* ---- Tailwind v4 theme bridge (utilities read the live variables) ---- */
@theme inline {
  --color-bg: var(--bg);
  --color-elev: var(--bg-elev);
  --color-elev-2: var(--bg-elev-2);
  --color-fg: var(--fg);
  --color-muted: var(--fg-muted);
  --color-subtle: var(--fg-subtle);
  --color-accent: var(--accent);
  --color-accent-fg: var(--accent-fg);
  --color-accent-2: var(--accent-2);
  --color-line: var(--line);
  --color-line-strong: var(--line-strong);

  --font-display: var(--ff-display), ui-sans-serif, system-ui, sans-serif;
  --font-sans: var(--ff-body), ui-sans-serif, system-ui, sans-serif;
  --font-mono: var(--ff-mono), ui-monospace, SFMono-Regular, monospace;
  --font-serif: var(--ff-serif, var(--ff-display)), ui-serif, Georgia, serif;

  --radius-sm: var(--r-sm);
  --radius-md: var(--r-md);
  --radius-card: var(--r-lg);
  --radius-btn: var(--r-btn);

  --ease-out-expo: var(--ease-out);
}

/* ---- Fluid type scale (static) ---- */
@theme {
  --text-mega: clamp(4.5rem, 17vw, 19rem);
  --text-mega--line-height: 0.82;
  --text-hero: clamp(3rem, 8vw, 8.5rem);
  --text-hero--line-height: 0.95;
  --text-h2: clamp(2.25rem, 5.2vw, 5rem);
  --text-h2--line-height: 1;
  --text-h3: clamp(1.5rem, 2.4vw, 2.25rem);
  --text-h3--line-height: 1.1;
  --text-lead: clamp(1.0625rem, 1.25vw, 1.3125rem);
  --text-lead--line-height: 1.5;
}

@layer base {
  html { background: var(--bg); color: var(--fg); -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; text-rendering: optimizeLegibility; }
  body { font-family: var(--font-sans); background: var(--bg); color: var(--fg); font-size: 16px; line-height: 1.6; overflow-x: clip; }
  ::selection { background: var(--accent); color: var(--accent-fg); }
  img, video { display: block; max-width: 100%; }
  :focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
}

@layer components {
  .container-x { width: 100%; max-width: var(--container); margin-inline: auto; padding-inline: var(--gutter); }
  .section-y   { padding-block: var(--section-y); }

  /* Display type attitude comes from archetype tokens */
  .display { font-family: var(--font-display); font-weight: var(--display-weight); letter-spacing: var(--tracking-display); line-height: var(--leading-display); text-transform: var(--display-case); text-wrap: balance; }
  .em      { color: var(--em-color); font-family: var(--em-font); font-style: var(--em-style); }
  .eyebrow { font-family: var(--font-mono); font-size: .75rem; line-height: 1; letter-spacing: .14em; text-transform: uppercase; }
  .text-outline { color: transparent; -webkit-text-stroke: 1.5px currentColor; }

  /* Texture & backgrounds */
  .grain { position: relative; isolation: isolate; }
  .grain::after { content: ""; position: absolute; inset: 0; pointer-events: none; z-index: 1; opacity: .08; mix-blend-mode: overlay;
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>"); }
  .grid-lines { background-image: linear-gradient(var(--line) 1px, transparent 1px), linear-gradient(90deg, var(--line) 1px, transparent 1px); background-size: 80px 80px; }
  .dot-field  { background-image: radial-gradient(color-mix(in oklab, var(--fg) 22%, transparent) 1px, transparent 1px); background-size: 28px 28px; }
  .glow-top   { background: radial-gradient(60% 50% at 50% 0%, color-mix(in oklab, var(--accent) 22%, transparent), transparent 70%); }
  .fade-mask-x { mask-image: linear-gradient(to right, transparent, #000 8%, #000 92%, transparent); }
  .fade-mask-b { mask-image: linear-gradient(to bottom, #000 60%, transparent); }

  /* Marquee */
  .marquee-track { display: flex; width: max-content; animation: marquee var(--marquee-dur, 40s) linear infinite; }
  .marquee-track[data-reverse] { animation-direction: reverse; }
  .marquee:hover .marquee-track[data-pause] { animation-play-state: paused; }
}

@keyframes marquee { from { transform: translateX(0); } to { transform: translateX(-50%); } }
@keyframes spin-slow { to { transform: rotate(360deg); } }
@keyframes float-y { from { transform: translateY(-12px); } to { transform: translateY(12px); } }
@keyframes ken-burns { from { transform: scale(1.08); } to { transform: scale(1.18) translate(-1.5%, -1%); } }
@keyframes pulse-dot { 0%,100% { opacity: 1; } 50% { opacity: .35; } }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .001ms !important; animation-iteration-count: 1 !important; transition-duration: .001ms !important; scroll-behavior: auto !important; }
  .marquee-track { animation: none; }
}
```

---

## 2. Per-archetype emphasis + extra tokens (renderer appends to `:root`)

| Archetype | `--em-color` | `--em-font` | `--em-style` | Notes |
|---|---|---|---|---|
| A_NEON_NOIR | `var(--accent)` | `inherit` | `normal` | |
| B_CINEMATIC | `var(--accent)` | `inherit` | `normal` | keyword lists use `--accent-2` |
| C_RAW_WIRE | `var(--accent)` | `var(--font-mono)` | `normal` | emphasis switches to mono |
| D_MEGA_TYPE | `var(--accent)` | `inherit` | `normal` | |
| E_LUXE_SERIF | `var(--accent)` | `var(--font-serif)` | `italic` | |
| F_SPATIAL_GLOW | `var(--accent)` | `inherit` | `normal` | |
| G_EDITORIAL_LIGHT | `var(--fg)` | `var(--font-serif)` | `italic` | serif italic, same colour |
| H_SWISS_PREMIUM | `var(--accent)` | `inherit` | `normal` | |

---

## 3. `app/layout.tsx` (template — renderer fills `{{…}}`)

```tsx
import type { Metadata } from "next";
import { {{FONT_IMPORTS}} } from "next/font/google"; // deduplicated list, e.g. Space_Grotesk, Inter, JetBrains_Mono
import { Providers } from "@/components/ui/providers";          // "use client" wrapper around <MotionConfig reducedMotion="user">
import "./globals.css";
import { {{NAV_COMPONENT}}, {{FOOTER_COMPONENT}} } from "@/components/sections";
import { SmoothScroll } from "@/components/ui/smooth-scroll";      // only when motion_level === 3
import { CursorFollower } from "@/components/ui/extras";           // only for G_EDITORIAL_LIGHT / B_CINEMATIC with motion 3
import content from "./content.json";

const display = {{DISPLAY_FONT}}({ subsets: ["latin"], weight: {{DISPLAY_WEIGHTS}}, variable: "--ff-display", display: "swap" });
const body    = {{BODY_FONT}}({ subsets: ["latin"], weight: ["400", "500", "600"], variable: "--ff-body", display: "swap" });
const mono    = {{MONO_FONT}}({ subsets: ["latin"], weight: ["400", "500"], variable: "--ff-mono", display: "swap" });
// only if the font pair has a serif:
const serif   = {{SERIF_FONT}}({ subsets: ["latin"], weight: ["400"], style: ["normal", "italic"], variable: "--ff-serif", display: "swap" });

export const metadata: Metadata = {
  title: "{{SITE_TITLE}}",
  description: "{{SITE_DESCRIPTION}}",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${display.variable} ${body.variable} ${mono.variable} ${serif.variable}`}>
      <body>
        <Providers>
          {/* <SmoothScroll /> */}
          {/* <CursorFollower /> */}
          <{{NAV_COMPONENT}} content={content.nav} />
          {children}
          <{{FOOTER_COMPONENT}} content={content.footer} />
        </Providers>
      </body>
    </html>
  );
}
```

```tsx
// components/ui/providers.tsx
"use client";
import { MotionConfig } from "framer-motion";
export function Providers({ children }: { children: React.ReactNode }) {
  return <MotionConfig reducedMotion="user">{children}</MotionConfig>;
}
```

Renderer notes:
- If `body` and `mono` are the same family (e.g. E_LUXE_SERIF uses Manrope for both), still call the loader twice with different `variable` names — allowed by `next/font`. Only the `import {}` list must be deduplicated.
- Fonts with a single weight (`Anton`, `Archivo_Black`, `Instrument_Serif`) must receive `weight: ["400"]`.
- Drop the `serif` line and its class when the pair has no serif.

---

## 4. `components/ui/primitives.tsx`

```tsx
import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import { cn } from "@/lib/cn";
import type { Surface, ImageSlot } from "@/lib/types";

/* ---------- Layout ---------- */
export function Container({ className, children }: { className?: string; children: React.ReactNode }) {
  return <div className={cn("container-x", className)}>{children}</div>;
}

export function Section({
  id, surface = "base", className, children, bleed = false,
}: { id?: string; surface?: Surface; className?: string; children: React.ReactNode; bleed?: boolean }) {
  return (
    <section
      id={id}
      data-surface={surface === "base" ? undefined : surface}
      className={cn("relative", !bleed && "section-y", className)}
    >
      {children}
    </section>
  );
}

/* ---------- Text ---------- */
export function Eyebrow({ children, index, className }: { children: React.ReactNode; index?: string; className?: string }) {
  return (
    <p className={cn("eyebrow flex items-center gap-3 text-muted", className)}>
      {index && <span className="text-accent">{index}</span>}
      {index && <span aria-hidden className="h-px w-8 bg-line-strong" />}
      <span>{children}</span>
    </p>
  );
}

/** Renders "*word*" as an emphasised span (accent colour / serif italic per archetype). */
export function Emphasis({ text }: { text: string }) {
  const parts = text.split(/(\*[^*]+\*)/g);
  return (
    <>
      {parts.map((p, i) =>
        p.startsWith("*") && p.endsWith("*") ? <span key={i} className="em">{p.slice(1, -1)}</span> : <span key={i}>{p}</span>
      )}
    </>
  );
}

type HeadingSize = "mega" | "hero" | "h2" | "h3";
const sizeClass: Record<HeadingSize, string> = {
  mega: "text-mega", hero: "text-hero", h2: "text-h2", h3: "text-h3",
};
export function Heading({
  as: Tag = "h2", size = "h2", text, className,
}: { as?: "h1" | "h2" | "h3" | "p"; size?: HeadingSize; text: string; className?: string }) {
  return <Tag className={cn("display", sizeClass[size], className)}><Emphasis text={text} /></Tag>;
}

/* ---------- Button ---------- */
type ButtonVariant = "primary" | "secondary" | "ghost" | "invert" | "link";
const variants: Record<ButtonVariant, string> = {
  primary:   "bg-accent text-accent-fg hover:brightness-110",
  secondary: "border border-line-strong text-fg hover:bg-fg hover:text-bg",
  ghost:     "text-fg hover:text-accent",
  invert:    "bg-fg text-bg hover:opacity-90",
  link:      "h-auto! px-0! text-fg underline decoration-line-strong underline-offset-[6px] hover:decoration-accent",
};
const sizes = { sm: "h-10 px-4 text-sm", md: "h-12 px-6 text-[15px]", lg: "h-14 px-8 text-base" };

export function Button({
  href, children, variant = "primary", size = "md", arrow = true, className,
}: { href: string; children: React.ReactNode; variant?: ButtonVariant; size?: keyof typeof sizes; arrow?: boolean; className?: string }) {
  return (
    <Link
      href={href}
      className={cn(
        "group inline-flex items-center justify-center gap-3 rounded-btn font-medium whitespace-nowrap",
        "transition-[background-color,color,filter,opacity,transform] duration-300 ease-out-expo active:scale-[.98]",
        sizes[size], variants[variant], className
      )}
    >
      <span>{children}</span>
      {arrow && (
        <span aria-hidden className="relative inline-flex size-[1.1em] overflow-hidden">
          <ArrowUpRight className="size-full transition-transform duration-300 ease-out-expo group-hover:translate-x-full group-hover:-translate-y-full" />
          <ArrowUpRight className="absolute inset-0 size-full -translate-x-full translate-y-full transition-transform duration-300 ease-out-expo group-hover:translate-x-0 group-hover:translate-y-0" />
        </span>
      )}
    </Link>
  );
}

/* ---------- Media (never renders a broken image) ---------- */
export function Media({
  image, ratio = "16/10", className, priority = false, rounded = true, hoverZoom = false,
}: { image?: ImageSlot; ratio?: string; className?: string; priority?: boolean; rounded?: boolean; hoverZoom?: boolean }) {
  return (
    <div className={cn("group/media relative overflow-hidden bg-elev", rounded && "rounded-card", className)} style={{ aspectRatio: ratio }}>
      {image?.src ? (
        <img
          src={image.src}
          alt={image.alt}
          loading={priority ? "eager" : "lazy"}
          className={cn("absolute inset-0 size-full object-cover", hoverZoom && "transition-transform duration-[1.2s] ease-out-expo group-hover/media:scale-105")}
        />
      ) : (
        /* Placeholder: tasteful gradient + grain, labelled for the editor */
        <div className="grain absolute inset-0" role="img" aria-label={image?.alt ?? ""}>
          <div className="absolute inset-0 bg-[radial-gradient(120%_90%_at_15%_10%,color-mix(in_oklab,var(--accent)_38%,transparent),transparent_60%),radial-gradient(90%_80%_at_90%_100%,color-mix(in_oklab,var(--accent-2)_30%,transparent),transparent_60%)]" />
        </div>
      )}
    </div>
  );
}
```

---

## 5. `components/ui/motion.tsx`

```tsx
"use client";
import { useEffect, useRef, useState } from "react";
import { motion, animate, useInView, useSpring, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/cn";

const EASE = [0.22, 1, 0.36, 1] as const;

/* Fade-up when scrolled into view */
export function Reveal({ children, delay = 0, y = 28, className }: { children: React.ReactNode; delay?: number; y?: number; className?: string }) {
  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-10% 0px" }}
      transition={{ duration: 0.9, ease: EASE, delay }}
    >
      {children}
    </motion.div>
  );
}

/* Staggered children */
export function Stagger({ children, className, gap = 0.08 }: { children: React.ReactNode; className?: string; gap?: number }) {
  return (
    <motion.div
      className={className}
      initial="hidden"
      whileInView="show"
      viewport={{ once: true, margin: "-10% 0px" }}
      variants={{ hidden: {}, show: { transition: { staggerChildren: gap } } }}
    >
      {children}
    </motion.div>
  );
}
export function StaggerItem({ children, className }: { children: React.ReactNode; className?: string }) {
  return (
    <motion.div
      className={className}
      variants={{ hidden: { opacity: 0, y: 24 }, show: { opacity: 1, y: 0, transition: { duration: 0.8, ease: EASE } } }}
    >
      {children}
    </motion.div>
  );
}

/* Word-by-word masked reveal. Supports *emphasis*. */
export function SplitWords({
  text, as: Tag = "h1", className, delay = 0, stagger = 0.06, animateOnMount = false,
}: { text: string; as?: "h1" | "h2" | "h3" | "p"; className?: string; delay?: number; stagger?: number; animateOnMount?: boolean }) {
  const tokens = text.split(" ");
  const plain = text.replace(/\*/g, "");
  return (
    <Tag className={className} aria-label={plain}>
      {tokens.map((raw, i) => {
        const isEm = raw.startsWith("*") || raw.endsWith("*");
        const word = raw.replace(/\*/g, "");
        const anim = animateOnMount
          ? { animate: { y: "0%" } }
          : { whileInView: { y: "0%" }, viewport: { once: true, margin: "-5% 0px" } };
        return (
          <span key={i} aria-hidden>
            <span className="inline-block overflow-hidden pb-[0.1em] -mb-[0.1em] align-bottom">
              <motion.span
                className={cn("inline-block", isEm && "em")}
                initial={{ y: "110%" }}
                {...anim}
                transition={{ duration: 1, ease: EASE, delay: delay + i * stagger }}
              >
                {word}
              </motion.span>
            </span>
            {i < tokens.length - 1 && " "}
          </span>
        );
      })}
    </Tag>
  );
}
// Note: emphasis is per word here — write "*Asia-Pacific*", not "*two words*" (use two marked words).

/* Infinite marquee (CSS-driven, pauses on hover) */
export function Marquee({
  children, duration = 40, reverse = false, pauseOnHover = true, gap = 48, className, mask = true,
}: { children: React.ReactNode; duration?: number; reverse?: boolean; pauseOnHover?: boolean; gap?: number; className?: string; mask?: boolean }) {
  const copy = (hidden: boolean) => (
    <div aria-hidden={hidden || undefined} className="flex shrink-0 items-center" style={{ gap, paddingRight: gap }}>
      {children}
    </div>
  );
  return (
    <div className={cn("marquee relative flex overflow-hidden", mask && "fade-mask-x", className)}>
      <div
        className="marquee-track"
        data-reverse={reverse || undefined}
        data-pause={pauseOnHover || undefined}
        style={{ ["--marquee-dur" as string]: `${duration}s` }}
      >
        {copy(false)}
        {copy(true)}
      </div>
    </div>
  );
}

/* Magnetic wrapper — element follows the pointer slightly */
export function Magnetic({ children, strength = 0.35, className }: { children: React.ReactNode; strength?: number; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const x = useSpring(0, { stiffness: 180, damping: 14, mass: 0.4 });
  const y = useSpring(0, { stiffness: 180, damping: 14, mass: 0.4 });
  return (
    <motion.div
      ref={ref}
      className={cn("inline-block", className)}
      style={{ x, y }}
      onPointerMove={(e) => {
        if (e.pointerType !== "mouse" || !ref.current) return;
        const r = ref.current.getBoundingClientRect();
        x.set((e.clientX - (r.left + r.width / 2)) * strength);
        y.set((e.clientY - (r.top + r.height / 2)) * strength);
      }}
      onPointerLeave={() => { x.set(0); y.set(0); }}
    >
      {children}
    </motion.div>
  );
}

/* Number that counts up once in view */
export function Counter({ to, prefix = "", suffix = "", decimals = 0, duration = 1.8 }: { to: number; prefix?: string; suffix?: string; decimals?: number; duration?: number }) {
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useInView(ref, { once: true, margin: "-10% 0px" });
  useEffect(() => {
    if (!inView) return;
    const controls = animate(0, to, {
      duration, ease: EASE,
      onUpdate: (v) => { if (ref.current) ref.current.textContent = `${prefix}${v.toFixed(decimals)}${suffix}`; },
    });
    return () => controls.stop();
  }, [inView, to, prefix, suffix, decimals, duration]);
  return <span ref={ref} aria-label={`${prefix}${to}${suffix}`}>{`${prefix}${(0).toFixed(decimals)}${suffix}`}</span>;
}

/* Cycles through words in place (e.g. CREATE → DISRUPT → DELIVER) */
export function TextCycle({ words, interval = 2200, className }: { words: string[]; interval?: number; className?: string }) {
  const [i, setI] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setI((n) => (n + 1) % words.length), interval);
    return () => clearInterval(t);
  }, [words.length, interval]);
  return (
    <span className={cn("relative inline-grid overflow-hidden align-bottom", className)}>
      <AnimatePresence mode="popLayout" initial={false}>
        <motion.span
          key={words[i]}
          className="inline-block"
          initial={{ y: "100%" }}
          animate={{ y: "0%" }}
          exit={{ y: "-100%" }}
          transition={{ duration: 0.7, ease: EASE }}
        >
          {words[i]}
        </motion.span>
      </AnimatePresence>
    </span>
  );
}
```

---

## 6. `components/ui/extras.tsx`

```tsx
"use client";
import { useEffect, useId, useRef, useState } from "react";
import { motion, useSpring } from "framer-motion";
import { ArrowUpRight } from "lucide-react";
import { cn } from "@/lib/cn";

/* Circular rotating text badge (AJ-style "CONTACT US") */
export function RotatingBadge({
  text = "CONTACT US • CONTACT US • ", href = "#contact", size = 148, wobbly = false, className,
}: { text?: string; href?: string; size?: number; wobbly?: boolean; className?: string }) {
  const id = useId().replace(/:/g, "");
  return (
    <a href={href} aria-label={text.split("•")[0].trim()} className={cn("group relative inline-grid place-items-center text-fg", className)} style={{ width: size, height: size }}>
      {wobbly && (
        <svg viewBox="0 0 100 100" className="absolute inset-0 text-accent" aria-hidden>
          <path d="M50 3c14 1 27 6 36 17s12 23 10 36-9 25-21 32-27 9-40 5S10 79 5 66 1 38 9 26 36 2 50 3z"
                fill="none" stroke="currentColor" strokeWidth="1.2" />
        </svg>
      )}
      <svg viewBox="0 0 100 100" className="absolute inset-0 animate-[spin-slow_16s_linear_infinite]" aria-hidden>
        <defs><path id={`c${id}`} d="M50,50 m-37,0 a37,37 0 1,1 74,0 a37,37 0 1,1 -74,0" /></defs>
        <text className="fill-current text-[8.5px] font-semibold uppercase tracking-[0.22em]">
          <textPath href={`#c${id}`}>{text}</textPath>
        </text>
      </svg>
      <span className="grid size-12 place-items-center rounded-full bg-accent text-accent-fg transition-transform duration-500 ease-out-expo group-hover:scale-110 group-hover:rotate-45">
        <ArrowUpRight className="size-5" />
      </span>
    </a>
  );
}

/* Cursor follower — grows into a labelled disc over [data-cursor="View"] elements */
export function CursorFollower() {
  const x = useSpring(-100, { stiffness: 500, damping: 40, mass: 0.5 });
  const y = useSpring(-100, { stiffness: 500, damping: 40, mass: 0.5 });
  const [label, setLabel] = useState<string | null>(null);
  const last = useRef<string | null>(null);
  useEffect(() => {
    if (!window.matchMedia("(pointer: fine)").matches) return;
    const move = (e: PointerEvent) => {
      x.set(e.clientX); y.set(e.clientY);
      const el = (e.target as HTMLElement).closest<HTMLElement>("[data-cursor]");
      const next = el?.dataset.cursor ?? null;
      if (next !== last.current) { last.current = next; setLabel(next); }
    };
    window.addEventListener("pointermove", move);
    return () => window.removeEventListener("pointermove", move);
  }, [x, y]);
  return (
    <motion.div aria-hidden style={{ x, y }} className="pointer-events-none fixed left-0 top-0 z-[100] hidden md:block">
      <motion.div
        animate={{ width: label ? 96 : 12, height: label ? 96 : 12 }}
        transition={{ type: "spring", stiffness: 300, damping: 25 }}
        className="grid -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full bg-fg text-xs font-medium text-bg"
      >
        {label && <span>{label}</span>}
      </motion.div>
    </motion.div>
  );
}

/* Glowing orb (pure CSS) with pointer parallax — used by HERO-04 / F_SPATIAL_GLOW */
export function Orb({ size = "min(68vw, 640px)", className }: { size?: string; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const rx = useSpring(0, { stiffness: 60, damping: 20 });
  const ry = useSpring(0, { stiffness: 60, damping: 20 });
  useEffect(() => {
    const move = (e: PointerEvent) => {
      rx.set((e.clientX / window.innerWidth - 0.5) * 30);
      ry.set((e.clientY / window.innerHeight - 0.5) * 30);
    };
    window.addEventListener("pointermove", move);
    return () => window.removeEventListener("pointermove", move);
  }, [rx, ry]);
  return (
    <motion.div ref={ref} aria-hidden style={{ x: rx, y: ry, width: size, height: size }} className={cn("pointer-events-none relative", className)}>
      <div className="absolute inset-[-20%] rounded-full bg-[radial-gradient(circle,color-mix(in_oklab,var(--accent)_28%,transparent),transparent_65%)] blur-2xl" />
      <div className="absolute inset-0 animate-[float-y_7s_var(--ease-in-out)_infinite_alternate] rounded-full
                      bg-[radial-gradient(circle_at_32%_28%,#fff_0%,color-mix(in_oklab,var(--accent)_70%,#fff)_10%,var(--accent)_32%,color-mix(in_oklab,var(--accent)_25%,var(--bg))_62%,transparent_72%)]
                      shadow-[0_0_120px_30px_color-mix(in_oklab,var(--accent)_30%,transparent)]" />
      <div className="absolute inset-[18%] rounded-full border border-fg/10 animate-[spin-slow_40s_linear_infinite]" />
    </motion.div>
  );
}

/* Small status dot ("● Available for projects") */
export function StatusDot({ children, className }: { children: React.ReactNode; className?: string }) {
  return (
    <span className={cn("eyebrow inline-flex items-center gap-2", className)}>
      <span className="size-2 rounded-full bg-accent animate-[pulse-dot_1.6s_ease-in-out_infinite]" />
      {children}
    </span>
  );
}
```

---

## 7. `lib/cn.ts` and `lib/color.ts`

```ts
// lib/cn.ts — plain clsx. Do NOT add tailwind-merge (it deletes custom text-* sizes).
export { clsx as cn } from "clsx";
```

```ts
// lib/color.ts — used by the renderer and the QA linter
export function hexToRgb(hex: string) {
  const h = hex.replace("#", "");
  const n = parseInt(h.length === 3 ? h.split("").map(c => c + c).join("") : h, 16);
  return { r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255 };
}
function channel(c: number) { const s = c / 255; return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4); }
export function luminance(hex: string) { const { r, g, b } = hexToRgb(hex); return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b); }
export function contrast(a: string, b: string) {
  const [l1, l2] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (l1 + 0.05) / (l2 + 0.05);
}
/** Pick black or white text for a background. */
export function readableOn(bg: string, dark = "#0B0B0C", light = "#FFFFFF") {
  return contrast(bg, dark) >= contrast(bg, light) ? dark : light;
}
/** Nudge an accent until it reaches a minimum contrast against the page bg. */
export function ensureContrast(accent: string, bg: string, min = 3) {
  let { r, g, b } = hexToRgb(accent);
  const lighten = luminance(bg) < 0.5;
  for (let i = 0; i < 20 && contrast(toHex(r, g, b), bg) < min; i++) {
    const f = lighten ? 1.08 : 0.92;
    r = clamp(lighten ? r * f + 6 : r * f); g = clamp(lighten ? g * f + 6 : g * f); b = clamp(lighten ? b * f + 6 : b * f);
  }
  return toHex(r, g, b);
}
const clamp = (n: number) => Math.max(0, Math.min(255, Math.round(n)));
const toHex = (r: number, g: number, b: number) => "#" + [r, g, b].map(v => v.toString(16).padStart(2, "0")).join("");
```

---

## 8. `lib/types.ts`

```ts
export type Surface = "base" | "elevated" | "inverse" | "accent";

export type ImageSlot = {
  src?: string;          // empty → renderer placeholder
  alt: string;
  image_prompt?: string; // art direction for an image generator / stock search
  sample?: boolean;
};

export type CTA = { label: string; href: string };
export type Link = { label: string; href: string };

export type SectionProps<T> = { content: T; surface?: Surface };
```

---

## 9. Section component contract (every library component follows it)

```tsx
"use client"; // only if it uses state/motion hooks directly
import { Section, Container, Heading, Eyebrow, Button, Media } from "@/components/ui/primitives";
import { Reveal, Stagger, StaggerItem } from "@/components/ui/motion";
import type { SectionProps } from "@/lib/types";

export type XxxContent = { /* exact prop schema — mirrored in catalog.json */ };

export function Xxx({ content, surface = "base" }: SectionProps<XxxContent>) {
  return (
    <Section surface={surface} id={/* optional anchor */ undefined}>
      <Container>{/* … */}</Container>
    </Section>
  );
}
```

1. Colours **only** via token utilities: `bg-bg`, `bg-elev`, `text-fg`, `text-muted`, `text-subtle`, `bg-accent`, `text-accent-fg`, `border-line`, `border-line-strong`, `fg/10` opacity modifiers. Never hex, never `bg-black`, `text-gray-500`, `indigo-*`.
2. Type **only** via `display` + `text-mega|hero|h2|h3|lead`, or `eyebrow`. Body: `text-base`/`text-lg` + `text-muted`.
3. Radius **only** `rounded-card`, `rounded-btn`, `rounded-md`, `rounded-sm`, `rounded-full` (for dots/avatars).
4. Spacing via `Section` (vertical) + `Container` (horizontal). Inside: 4/8-based Tailwind spacing.
5. Every image through `<Media>`; every CTA through `<Button>`.
