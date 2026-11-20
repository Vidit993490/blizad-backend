# BLIZAD — Homepage Redesign Prompt (v3 · Growth Marketplace + Immersive Layer)

> **How to use this file**
> Give this whole file to your coding agent (Claude Code, Cursor, etc.) inside the Blizad Vite repo.
> Also attach these Design Skill Pack files as reference: `04-foundation.md`, `06-hero.md`, `07-sections.md`, `08-footer.md`, `09-motion.md`.
> Paste **§0** first, then the **§13 phase prompts** one at a time. **§3B (the Immersive Layer) is what makes this site extraordinary — do not skip it.** Each phase must ship working, checked code before the next starts.

---

## 0. Master prompt (paste this first)

```text
You are a senior creative developer at an award-winning studio (think Locomotive, Cuberto,
basement.studio, BulletProof, Active Theory). You are redesigning the homepage of Blizad.

WHAT BLIZAD IS: a growth marketplace for businesses. Behind one counter, Blizad offers three aisles:
  1. MARKETING (done-for-you): Meta/Google/LinkedIn ads, social, SEO, GEO & AEO (AI search).
  2. TECH (done-for-you): websites, web apps & marketplaces, website care, hosting.
  3. TOOLS (self-serve): the Blizad Website Builder (AI), the Growth Audit, Blizad Hub CRM, and more to come.
A business can hire the team, commission a build, or use a tool, and mix all three into one "stack".

THE ONE JOB OF THIS PAGE: within 3 seconds a visitor must feel "this is where serious businesses
get everything digital done — and these people have taste". Within 10 seconds they should either
hover an aisle, ask Blizad what they need, or click "Start a project".
The page must feel like an Awwwards Site of the Day: giant confident type, real motion,
restraint in colour, zero template smell. Visitors should feel they have LANDED SOMEWHERE:
an arrival sequence, a living 3D glass lightning bolt that reacts to them and tells the story as
they scroll (it splits into the three aisles, then reunites), a world that changes colour, a
custom cursor, and tactile hovers. That immersive layer is specified in §3B and is mandatory.

Stack: Vite + React + TypeScript + Tailwind CSS v4 + framer-motion + lucide-react + clsx,
plus three + @react-three/fiber + @react-three/drei for the 3D layer (lazy-loaded). No Next.js APIs.

Follow this file exactly: brand + voice (§2), design system (§4), page architecture (§5),
section specs and copy (§6), signature components (§7). Use the attached Design Skill Pack files
for primitives and motion (Section, Container, Eyebrow, Button, Media, Reveal, Stagger,
SplitWords, Marquee, Magnetic, Counter, TextCycle, RotatingBadge, CursorFollower), adapted to Vite (§8).

Non-negotiables:
- Never invent facts, prices, timelines, testimonials, client logos or awards. Everything in §11
  lives in src/content/site.ts as { value, confirmed } and renders only when confirmed is true.
  No "Illustrative", "Placeholder", "to be added" or "coming soon" text without a confirmed status.
- One accent (Blitz Blue) + one spark (yellow). No purple gradients, no default Tailwind colours.
- Flawless at 360, 390, 768, 820, 1024, 1280, 1440 and 1920px wide.
- prefers-reduced-motion respected everywhere.
- Lighthouse mobile: Performance ≥ 90, Accessibility ≥ 95, SEO 100.
Work in the phases of §13. After each phase, run the app, check every viewport, fix, then report.
```

---

## 1. Diagnosis — why the current site isn't extraordinary

Audit of `blizad.vercel.app` (18 Nov 2026):

| # | Problem | Effect |
|---|---|---|
| 1 | **The marketplace idea is invisible.** It reads as "a Raipur agency that also codes". Tools aren't presented as products, services aren't presented as things you can pick. | Visitors don't understand what Blizad *is*. |
| 2 | **Timid hero.** About 43px headline at 1440px, a logo icon jammed mid-sentence, two screens of sticky scroll that only animate a logo outline. | No "wow" in the first 3 seconds. |
| 3 | **Template look.** Navy gradient, default-feeling blue CTA, Plus Jakarta + Inter, a monospace font only for big numbers. | Looks like every SaaS template, which is fatal for a company that sells taste and tech. |
| 4 | **Placeholders are live.** "Illustrative example" testimonials (duplicated), "Placeholder" stats, "Award — to be added", "Portrait coming", "Figures to verify". | Trust collapses exactly where you ask for it. |
| 5 | **No single story.** 15 sections and 15,500px of page: services, SEO explainer, products, testimonials, process, AI pipeline, quiz, founders, CRM teaser and FAQ all compete. | People scroll and leave without one takeaway. |
| 6 | **Breaks at about 800px wide.** Hero copy collapses to one word per line. | Broken on iPads and small laptops. |
| 7 | **Motion without meaning.** Floating chips and a ring don't show anything. | Motion should *demonstrate the marketplace*, not decorate it. |

**The fix in one sentence:** make the three aisles (Marketing, Tech, Tools) the hero itself, let visitors *ask* for what they need and watch Blizad assemble their stack, and cut everything that isn't proof.

---

## 2. Brand concept — "One counter. Every growth move."

Keep the existing line **"Built for momentum."** It's good. Build around it with a lightning/"blitz" energy (Blizad ≈ blitz, and the logo already carries a bolt).

| | |
|---|---|
| **Category** | The growth marketplace: marketing, tech and tools in one place. |
| **Promise** | Everything your business needs to grow online, without juggling five vendors. |
| **Enemy** | Fragmentation: an ad agency, a dev shop, a hosting company and five tools that don't talk to each other. |
| **Personality** | Electric, confident, precise, a little cheeky. Big-company craft with founder-level care. |
| **Proof** | Real numbers from the founders' track record, real products shipped (TuneFry, My Life Choices, SCDM Accelerator), engineering on products for Google and Thomson Reuters, and tools you can try today. |
| **Brand line** | **Built for momentum.** |
| **Hero idea** | **MARKETING. TECH. TOOLS.** One marketplace. |
| **Support lines** | "One counter. Every growth move." · "Hire it, build it or use it yourself." · "Stop juggling vendors. Start compounding." |

### Voice rules
- Short, verb-first, rhythmic (a short line, then one that explains).
- Specific over impressive: "Meta Ads that bring buyers, not clicks" beats "results-driven marketing".
- Honest: no "best", "#1", "award-winning", "guaranteed".
- One wink per section at most.
- Banned: elevate, unlock, unleash, seamless, cutting-edge, empower, leverage, solutions, game-changer, next-level, revolutionize, world-class, one-stop shop, "Welcome to".

---

## 3. Design direction (what we borrow from the examples)

Base archetype: **D_MEGA_TYPE × A_NEON_NOIR** (viewport-wide words on near-black, one electric accent, hairline cards), with one **Spatial Glow** moment and one **Cinematic** moment.

| Borrowed pattern | From | Where it lives on Blizad |
|---|---|---|
| One giant word per line filling the viewport | BulletProof | Hero: **MARKETING. TECH. TOOLS.** |
| Hover a row to reveal floating images, other rows dim | Obys, Cuberto | Hovering an aisle word fans out its offering cards |
| Accent announcement bar + pill CTAs + card fan | UnFoldMart | Nav announcement ("Website Builder is in beta →"); card fans in the hero |
| Rotating circular "Contact us" badge | AJ Marketing | Hero corner: "START A PROJECT •" badge |
| Mono status line "● Online" | basement.studio | Nav and hero: "● Taking projects for December" `TODO(confirm)` |
| Giant outlined marquee band | Locomotive | Marquee of every offering, between hero and proof |
| Glowing light object in deep space | Halo Lab, Active Theory | The glowing bolt in the Blitz Blue manifesto |
| Horizontal pinned work gallery + "View" cursor | Lusion, Cuberto | "Shipped from the Tech aisle" products gallery |
| Giant wordmark footer | basement, UnFoldMart | BLIZAD footer |

**Six signature moves (all mandatory) — plus the Immersive Layer in §3B:**
1. **Aisle Hero:** three viewport-wide words. Hover one and its offerings fan out as cards beside the cursor while the other words dim.
2. **Ask Blizad:** a command bar ("What do you need?") that maps a plain-language goal to offerings and filters the marketplace live.
3. **The Marketplace Shelf:** offerings presented as product cards (aisle stripe, outcome, what's included, status, price/ETA when confirmed) with aisle tabs and goal filters, animated with shared-layout transitions.
4. **Stack Builder demo:** a scripted loop where a goal is typed and Blizad assembles a cross-aisle "stack" like a cart filling up.
5. **Blitz Blue manifesto:** one full-bleed ultramarine section with a glowing bolt and scroll-lit text.
6. **Tools spotlight:** the Website Builder building sites live (Build Stage from the appendix), next to the other tools.

---

## 3B. The Immersive Layer — what makes people feel they've "landed somewhere"

Sections 1–3 make the site *good*. This layer makes it *extraordinary*. Every award site in our reference list has the same four ingredients: **an arrival moment, a living 3D object, one story that carries you down the page, and a world that reacts to you.** Blizad gets all four, built around the bolt in the logo.

### 3B.1 The concept — "The Bolt"

A real-time **3D glass lightning bolt** (refractive, spark-tinted, catching blue and white light) lives in a fixed WebGL layer behind the page, over a slow **electric field** shader. It's the same object all the way down the page and it *tells the brand story by moving*:

| Stage | Where | What the bolt does | What it says |
|---|---|---|---|
| **Arrival** | Preloader | Drawn as a spark-yellow stroke from 0→100%, then the screen cracks open | "Charging up" |
| **Hero** | §6.1 | Floats large behind the right half; tilts toward the cursor; when you hover an aisle word it **tints to that aisle's colour** | "This is alive" |
| **Split** | New pinned scene (§3B.5) | Scroll **splits it into three shards** that fly apart and tint blue / white / spark, landing exactly above three columns: Marketing · Tech · Tools | "One counter, three aisles" |
| **Manifesto** | §6.7 | The shards **snap back into one bolt**, big, on the right, while the whole page turns Blitz Blue | "One team, one plan" |
| **Footer** | §6.13 | Small and slowly spinning above the giant BLIZAD wordmark | "Built for momentum" |

Between those stages the canvas fades out and **stops rendering** (no GPU cost while you read the marketplace).

### 3B.2 The full list of immersive moves

| # | Move | Borrowed from | Spec |
|---|---|---|---|
| I-1 | **Preloader → crack-open reveal** | Dogstudio, Lusion, Locomotive | 1.3s mono counter + bolt stroke draw → spark flash (120ms, 18% opacity) → curtain wipes up. First visit per session only. |
| I-2 | **3D glass bolt + electric field** | Active Theory, Lusion, Halo Lab | §3B.6 code. Transmission glass, chromatic aberration, sparkles, cursor parallax. |
| I-3 | **Split scene** (pinned, 260vh) | Lusion / Active Theory scroll stories | §3B.5. Bolt splits into 3 shards aligned to 3 DOM columns. |
| I-4 | **World tint** | Locomotive, Immersive Garden | The page background *transitions* to Blitz Blue when the manifesto reaches mid-screen, and back after. No hard colour block edges. |
| I-5 | **Site-wide custom cursor** | Cuberto | Spark dot + lagging ring (`mix-blend-difference`). Grows on links; becomes a labelled disc on `data-cursor="Explore" / "Open" / "View" / "Drag"`. Fine pointers only. |
| I-6 | **Letter-roll links & buttons** | Cuberto, Locomotive | Nav links, footer links and button labels roll up letter by letter on hover (14ms stagger). |
| I-7 | **Electric fill on aisle words** | basement-style energy | Hovering MARKETING / TECH / TOOLS sweeps a spark highlight through the letters. |
| I-8 | **Ripple-distort images** | Obys, Lusion | Product screenshots ripple (SVG displacement pulse) and zoom on hover. |
| I-9 | **Living grain** | Dogstudio, AJ Marketing | A full-page film grain that shifts 6 times a second at 6% opacity. |
| I-10 | **Proximity wordmark** | studio footers | Footer BLIZAD letters lift, tilt and flash spark as the cursor nears them. |
| I-11 | **Scramble labels** | basement.studio | Eyebrows and the nav status line scramble on hover (reuse `Scramble` from `09-motion.md` M-25, re-keyed on hover). |

### 3B.3 Extra dependencies

```bash
npm i three @react-three/fiber @react-three/drei
npm i -D @types/three
```
Match versions to your React: **React 18 → `@react-three/fiber@8` + `@react-three/drei@9`**; **React 19 → `@react-three/fiber@9` + `@react-three/drei@10`**. The 3D layer is **lazy-loaded** (a separate chunk, loaded after the preloader), so it never blocks first paint.

### 3B.4 Performance & fallback contract (non-negotiable)

- **Tiers** (`deviceTier()` below): `full` (desktop, ≥ 8 GB, ≥ 6 cores) = transmission glass, DPR ≤ 1.5, 120 sparkles; `lite` (mobile/low-end) = clearcoat material, DPR 1, 40 sparkles, no split animation; `off` (reduced motion, Save-Data, no WebGL) = static SVG bolt with CSS glow (`BoltFallback`).
- The hero always renders `BoltFallback` first; it fades out when WebGL reports ready (`html[data-webgl="on"]`). So LCP is the hero text, never the canvas.
- `frameloop="never"` when no `[data-3d]` section is on screen.
- Target: Lighthouse mobile Performance ≥ 90 still applies. If it drops, reduce sparkles and DPR before cutting anything visible.

### 3B.5 Shared state, tiering, preloader, layer, split scene

```ts
// src/components/immersive/story.ts — mutable, frame-friendly state (read in useFrame, no re-renders)
import type { Aisle } from "@/content/offerings";
export type Stage = "hero" | "split" | "manifesto" | "footer";
export const story = {
  stage: "hero" as Stage,
  split: 0,                                  // 0..1 progress through the split scene
  pointer: { x: 0, y: 0 },                   // -1..1
  hoverAisle: null as Aisle | null,
};

export type Tier = "full" | "lite" | "off";
export function deviceTier(): Tier {
  if (typeof window === "undefined") return "off";
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return "off";
  const nav = navigator as Navigator & { deviceMemory?: number; connection?: { saveData?: boolean } };
  if (nav.connection?.saveData) return "off";
  try { if (!document.createElement("canvas").getContext("webgl2")) return "off"; } catch { return "off"; }
  const lowCpu = (navigator.hardwareConcurrency ?? 8) < 6;
  const lowMem = (nav.deviceMemory ?? 8) < 8;
  if (window.innerWidth < 768 || lowCpu || lowMem) return "lite";
  return "full";
}
```

```tsx
// src/components/immersive/Preloader.tsx — I-1
import { useEffect, useState } from "react";
import { AnimatePresence, motion, animate, useReducedMotion, useMotionValue, useMotionValueEvent } from "framer-motion";

export function Preloader({ onDone }: { onDone: () => void }) {
  const reduce = useReducedMotion();
  const [show, setShow] = useState(() => { try { return !sessionStorage.getItem("blz:arrived"); } catch { return true; } });
  const progress = useMotionValue(0);                 // 0..1, drives the bolt stroke
  const [n, setN] = useState(0);                      // 0..100, drives the counter
  useMotionValueEvent(progress, "change", (v) => setN(Math.round(v * 100)));
  const [flash, setFlash] = useState(false);
  useEffect(() => {
    if (!show || reduce) { setShow(false); onDone(); return; }   // onDone must be idempotent
    const c = animate(progress, 1, {
      duration: 1.3, ease: [0.65, 0, 0.35, 1],
      onComplete: () => { try { sessionStorage.setItem("blz:arrived", "1"); } catch { /* ignore */ } setFlash(true); window.setTimeout(() => setShow(false), 160); },
    });
    return () => c.stop();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return (
    <AnimatePresence onExitComplete={onDone}>
      {show && (
        <motion.div key="pre" className="fixed inset-0 z-[110] grid place-items-center bg-bg"
          exit={{ clipPath: "inset(0 0 100% 0)" }} transition={{ duration: 0.85, ease: [0.65, 0, 0.35, 1] }}>
          <svg viewBox="0 0 100 160" className="w-16 md:w-20" aria-hidden>
            <motion.path d="M58 4 L14 86 H46 L36 156 L86 66 H54 Z" fill="none" stroke="var(--spark)" strokeWidth={3} strokeLinejoin="round"
              style={{ pathLength: progress }} />
          </svg>
          <p className="eyebrow absolute bottom-8 left-[var(--gutter)] text-muted">Built for momentum</p>
          <p className="absolute bottom-8 right-[var(--gutter)] font-mono text-sm tabular-nums text-fg">{String(n).padStart(3, "0")}</p>
          {flash && <motion.div className="absolute inset-0 bg-spark" initial={{ opacity: 0 }} animate={{ opacity: [0, 0.18, 0] }} transition={{ duration: 0.16 }} />}
        </motion.div>
      )}
    </AnimatePresence>
  );
}
```

```tsx
// src/components/immersive/BoltFallback.tsx — static bolt (tier "off" and before WebGL is ready)
export function BoltFallback({ className = "" }: { className?: string }) {
  return (
    <div aria-hidden className={`bolt-fallback pointer-events-none transition-opacity duration-700 ${className}`}>
      <div className="absolute inset-[15%] rounded-full bg-[radial-gradient(circle,color-mix(in_oklab,var(--spark)_30%,transparent),transparent_65%)] blur-2xl" />
      <svg viewBox="0 0 100 160" className="relative h-full w-full drop-shadow-[0_0_40px_color-mix(in_oklab,var(--spark)_55%,transparent)]">
        <defs>
          <linearGradient id="bf" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#FFFFFF" /><stop offset="0.35" stopColor="#E8FF47" /><stop offset="1" stopColor="#2B4BFF" />
          </linearGradient>
        </defs>
        <path d="M58 4 L14 86 H46 L36 156 L86 66 H54 Z" fill="url(#bf)" opacity="0.92" />
      </svg>
    </div>
  );
}
```
Add to `src/index.css`: `html[data-webgl="on"] .bolt-fallback { opacity: 0; }`

```tsx
// src/components/immersive/ImmersiveLayer.tsx — fixed canvas host, stage detection, pointer, pausing
import { lazy, Suspense, useEffect, useState } from "react";
import { story, deviceTier, type Stage, type Tier } from "./story";

const ImmersiveCanvas = lazy(() => import("./ImmersiveCanvas"));

export function ImmersiveLayer({ ready }: { ready: boolean }) {
  const [tier] = useState<Tier>(() => deviceTier());
  const [mount, setMount] = useState(false);
  const [visible, setVisible] = useState(true);

  useEffect(() => {                                   // load the 3D chunk only after the arrival
    if (!ready || tier === "off") return;
    const id = window.setTimeout(() => setMount(true), 250);
    return () => window.clearTimeout(id);
  }, [ready, tier]);

  useEffect(() => {                                   // which [data-3d] section owns the screen?
    const ratios = new Map<HTMLElement, number>();
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) ratios.set(e.target as HTMLElement, e.intersectionRatio);
      let best: HTMLElement | null = null; let max = 0;
      for (const [el, r] of ratios) if (r > max) { max = r; best = el; }
      setVisible(max > 0.02);
      if (best) story.stage = best.dataset["3d"] as Stage;
    }, { threshold: [0, 0.05, 0.15, 0.3, 0.5, 0.75, 1] });
    document.querySelectorAll<HTMLElement>("[data-3d]").forEach((el) => io.observe(el));
    const move = (e: PointerEvent) => { story.pointer.x = (e.clientX / window.innerWidth) * 2 - 1; story.pointer.y = (e.clientY / window.innerHeight) * 2 - 1; };
    window.addEventListener("pointermove", move, { passive: true });
    return () => { io.disconnect(); window.removeEventListener("pointermove", move); };
  }, []);

  return (
    <div aria-hidden className="pointer-events-none fixed inset-0 z-0 transition-opacity duration-700" style={{ opacity: visible ? 1 : 0 }}>
      {mount && tier !== "off" && (
        <Suspense fallback={null}><ImmersiveCanvas lite={tier === "lite"} active={visible} /></Suspense>
      )}
    </div>
  );
}
```

```tsx
// src/components/immersive/SplitScene.tsx — I-3 (pinned 260vh on ≥768px; static list on mobile)
import { useRef } from "react";
import { motion, useScroll, useTransform, useMotionValueEvent } from "framer-motion";
import { AISLES, OFFERINGS, type Aisle } from "@/content/offerings";
import { useMarketplace } from "@/components/marketplace/store";
import { story } from "./story";
import { cn } from "@/lib/cn";

const ORDER: Aisle[] = ["marketing", "tech", "tools"];

export function SplitScene() {
  const ref = useRef<HTMLElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end end"] });
  useMotionValueEvent(scrollYProgress, "change", (v) => { story.split = v; });
  const title = useTransform(scrollYProgress, [0, 0.12, 0.85, 1], [0, 1, 1, 0]);
  const cols = useTransform(scrollYProgress, [0.38, 0.62], [0, 1]);
  const colsY = useTransform(scrollYProgress, [0.38, 0.62], [40, 0]);
  const { goToAisle } = useMarketplace();
  return (
    <>
      <section ref={ref} data-3d="split" className="relative hidden h-[260vh] md:block" aria-label="One counter, three aisles">
        <div className="sticky top-0 flex h-screen flex-col justify-between overflow-hidden pb-14 pt-32">
          <motion.div style={{ opacity: title }} className="container-x text-center">
            <p className="eyebrow text-muted">One counter</p>
            <h2 className="display mt-4 text-h2">Every growth move. <span className="em">Three aisles.</span></h2>
          </motion.div>
          <motion.div style={{ opacity: cols, y: colsY }} className="container-x grid grid-cols-3 gap-8">
            {ORDER.map((a) => (
              <div key={a} className="text-center">
                <p className={cn("display text-h3", AISLES[a].text)}>{AISLES[a].label}</p>
                <p className="mx-auto mt-3 max-w-[30ch] text-muted">{AISLES[a].blurb}</p>
                <p className="mt-4 font-mono text-xs uppercase tracking-[0.12em] text-subtle">
                  {OFFERINGS.filter((o) => o.aisle === a).slice(0, 3).map((o) => o.name).join(" · ")}
                </p>
                <button onClick={() => goToAisle(a)} data-cursor="Explore" className="mt-6 text-sm underline underline-offset-4 hover:text-fg">
                  Explore {AISLES[a].label.toLowerCase()} →
                </button>
              </div>
            ))}
          </motion.div>
        </div>
      </section>
      {/* mobile: no pin, no split — three stacked aisle cards */}
      <section className="container-x section-y grid gap-4 md:hidden">
        <h2 className="display text-h2">Every growth move. <span className="em">Three aisles.</span></h2>
        {ORDER.map((a) => (
          <button key={a} onClick={() => goToAisle(a)} className="rounded-card border border-line bg-elev p-6 text-left">
            <p className={cn("display text-h3", AISLES[a].text)}>{AISLES[a].label}</p>
            <p className="mt-2 text-muted">{AISLES[a].blurb}</p>
          </button>
        ))}
      </section>
    </>
  );
}
```

### 3B.6 The 3D scene — bolt geometry, electric field, shards

```ts
// src/components/immersive/bolt.ts — extruded, bevelled lightning bolt
import * as THREE from "three";
export function makeBoltGeometry(): THREE.ExtrudeGeometry {
  const pts: [number, number][] = [[0.18, 1], [-0.5, -0.08], [-0.06, -0.08], [-0.22, -1], [0.5, 0.14], [0.06, 0.14]];
  const shape = new THREE.Shape();
  shape.moveTo(pts[0][0], pts[0][1]);
  for (const [x, y] of pts.slice(1)) shape.lineTo(x, y);
  shape.closePath();
  const g = new THREE.ExtrudeGeometry(shape, { depth: 0.28, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.045, bevelSegments: 6, curveSegments: 1 });
  g.center();
  g.computeVertexNormals();
  return g;
}
```

```tsx
// src/components/immersive/ImmersiveCanvas.tsx — default export (lazy-loaded chunk)
import { useMemo, useRef } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Environment, Lightformer, MeshTransmissionMaterial, Sparkles } from "@react-three/drei";
import * as THREE from "three";
import { story, type Stage } from "./story";
import { makeBoltGeometry } from "./bolt";

const AISLE = ["marketing", "tech", "tools"] as const;
const COL = {
  marketing: new THREE.Color("#3D5BFF"), tech: new THREE.Color("#FFFFFF"), tools: new THREE.Color("#E8FF47"), spark: new THREE.Color("#E8FF47"),
};
type Pose = { x: number; y: number; s: number };
const POSE: Record<Stage, Pose> = {
  hero: { x: 1.75, y: 0.05, s: 1.3 }, split: { x: 0, y: 0.45, s: 0.8 }, manifesto: { x: 1.9, y: 0, s: 1.1 }, footer: { x: 0, y: 0.95, s: 0.45 },
};
const damp = THREE.MathUtils.damp;

const VERT = /* glsl */ `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const FRAG = /* glsl */ `
  precision highp float;
  uniform float uTime; uniform vec2 uMouse; uniform vec3 uBlue; uniform vec3 uSpark; uniform vec2 uGlow; varying vec2 vUv;
  float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float noise(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f*f*(3.0-2.0*f);
    return mix(mix(hash(i), hash(i+vec2(1,0)), u.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), u.x), u.y); }
  float fbm(vec2 p){ float v = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ v += a*noise(p); p *= 2.02; a *= 0.5; } return v; }
  void main(){
    vec2 uv = vUv*2.0 - 1.0; uv.x *= 1.8;
    float t = uTime * 0.07;
    vec2 q = vec2(fbm(uv*1.3 + t), fbm(uv*1.3 - t + 3.1));
    float f = fbm(uv*2.1 + q*1.9 + uMouse*0.25);
    float bands = abs(sin(f * 16.0));
    float filament = smoothstep(0.16, 0.0, bands) * smoothstep(0.2, 0.75, f);
    float glow = smoothstep(1.25, 0.0, length(uv - uGlow));            // soft blue light behind the bolt
    vec3 col = uBlue * (filament * 1.1 + glow * 0.45) + uSpark * pow(filament, 5.0) * 0.6;
    float vig = smoothstep(1.9, 0.2, length(uv));
    gl_FragColor = vec4(col * vig, clamp(max(filament * 0.95, glow * 0.6) * vig, 0.0, 1.0));
  }`;

function ElectricField() {
  const uniforms = useMemo(() => ({
    uTime: { value: 0 }, uMouse: { value: new THREE.Vector2() }, uGlow: { value: new THREE.Vector2(0.55, 0) },
    uBlue: { value: new THREE.Color("#2B4BFF") }, uSpark: { value: new THREE.Color("#E8FF47") },
  }), []);
  const target = useMemo(() => new THREE.Vector2(), []);
  const glowTarget = useMemo(() => new THREE.Vector2(), []);
  useFrame((_, dt) => {
    uniforms.uTime.value += dt;
    target.set(story.pointer.x, -story.pointer.y);
    uniforms.uMouse.value.lerp(target, 1 - Math.exp(-2.5 * dt));
    const p = POSE[story.stage];                                      // glow follows the bolt's stage position
    glowTarget.set(p.x / 3.4, p.y / 2);
    uniforms.uGlow.value.lerp(glowTarget, 1 - Math.exp(-2 * dt));
  });
  return (
    <mesh position={[0, 0, -3]} scale={[18, 10, 1]}>
      <planeGeometry args={[1, 1]} />
      <shaderMaterial uniforms={uniforms} vertexShader={VERT} fragmentShader={FRAG} transparent depthWrite={false} />
    </mesh>
  );
}

function Shards({ lite }: { lite: boolean }) {
  const geo = useMemo(() => makeBoltGeometry(), []);
  const group = useRef<THREE.Group>(null);
  const s0 = useRef<THREE.Group>(null); const s1 = useRef<THREE.Group>(null); const s2 = useRef<THREE.Group>(null);
  const shards = [s0, s1, s2];
  const { size } = useThree();

  useFrame((state, dt) => {
    const g = group.current; if (!g) return;
    const mobile = size.width < 768;
    const pose = POSE[story.stage];
    const sp = story.stage === "split" && !mobile ? THREE.MathUtils.smoothstep(story.split, 0.05, 0.55) : 0;
    const t = state.clock.elapsedTime;

    g.position.x = damp(g.position.x, mobile ? 0 : pose.x, 3, dt);
    g.position.y = damp(g.position.y, (mobile && story.stage === "hero" ? 1.05 : pose.y) + Math.sin(t * 0.9) * 0.06, 3, dt);
    g.scale.setScalar(damp(g.scale.x, mobile ? pose.s * 0.7 : pose.s, 3, dt));
    g.rotation.y = damp(g.rotation.y, story.pointer.x * 0.45 + Math.sin(t * 0.35) * 0.35 * (1 - sp), 4, dt);
    g.rotation.x = damp(g.rotation.x, story.pointer.y * 0.25, 4, dt);

    // shards land above the three DOM columns: column centre in px → world units → group-local
    const colPx = Math.min(1320, size.width - 96) / 3;
    const off = ((colPx / size.width) * state.viewport.width) / Math.max(g.scale.x, 0.001);
    const k = 1 - Math.exp(-4 * dt);

    shards.forEach((r, i) => {
      const s = r.current; if (!s) return;
      const o = i - 1;
      s.position.x = damp(s.position.x, o * off * sp, 5, dt);
      s.position.z = damp(s.position.z, -Math.abs(o) * 0.06, 5, dt);
      s.rotation.z = damp(s.rotation.z, o * 0.16 * sp, 5, dt);
      s.visible = i === 1 || sp > 0.02;
      const target = sp > 0.5 ? COL[AISLE[i]] : story.hoverAisle ? COL[story.hoverAisle] : COL.spark;
      const [glass, core] = s.children as THREE.Mesh[];
      const gm = glass.material as THREE.MeshPhysicalMaterial;
      (lite ? gm.color : gm.attenuationColor).lerp(target, k);       // glass tint
      (core.material as THREE.MeshBasicMaterial).color.lerp(target, k); // glowing core
    });
  });

  return (
    <group ref={group}>
      <pointLight position={[0, 0, 1.2]} intensity={6} distance={6} color="#E8FF47" />
      {shards.map((r, i) => (
        <group key={AISLE[i]} ref={r}>
          <mesh geometry={geo}>
            {lite ? (
              <meshPhysicalMaterial color="#E8FF47" roughness={0.15} metalness={0.1} clearcoat={1} clearcoatRoughness={0.05}
                transparent opacity={0.85} emissive="#E8FF47" emissiveIntensity={0.25} />
            ) : (
              <MeshTransmissionMaterial color="#FFFFFF" attenuationColor="#E8FF47" attenuationDistance={0.9}
                thickness={0.35} roughness={0.02} ior={1.45} chromaticAberration={0.12} anisotropicBlur={0.1}
                distortion={0.2} distortionScale={0.3} temporalDistortion={0.08} iridescence={0.4} iridescenceIOR={1.3}
                samples={6} resolution={512} backside backsideThickness={0.2} />
            )}
          </mesh>
          {/* lightning trapped inside the glass */}
          <mesh geometry={geo} scale={[0.5, 0.5, 0.3]}>
            <meshBasicMaterial color="#E8FF47" toneMapped={false} />
          </mesh>
        </group>
      ))}
    </group>
  );
}

export default function ImmersiveCanvas({ lite, active }: { lite: boolean; active: boolean }) {
  return (
    <Canvas
      dpr={[1, lite ? 1 : 1.5]}
      frameloop={active ? "always" : "never"}
      gl={{ antialias: !lite, alpha: true, powerPreference: "high-performance" }}
      camera={{ position: [0, 0, 6], fov: 35 }}
      onCreated={() => { document.documentElement.dataset.webgl = "on"; }}
    >
      <ambientLight intensity={0.5} />
      <directionalLight position={[3, 4, 5]} intensity={3} />
      <ElectricField />
      <Shards lite={lite} />
      <Sparkles count={lite ? 40 : 140} scale={[10, 6, 3]} size={2.5} speed={0.3} opacity={0.75} color="#E8FF47" />
      <Environment resolution={lite ? 64 : 256} frames={1}>
        <Lightformer form="rect" intensity={8} position={[0, 3, 3]} scale={[8, 1, 1]} />
        <Lightformer form="rect" intensity={6} color="#2B4BFF" position={[-4, 0, 2]} rotation-y={Math.PI / 2} scale={[6, 2, 1]} />
        <Lightformer form="rect" intensity={5} color="#FFFFFF" position={[4, 1, -1]} rotation-y={-Math.PI / 2} scale={[4, 4, 1]} />
        <Lightformer form="ring" intensity={10} color="#E8FF47" position={[3, -1, 2]} scale={1.5} />
      </Environment>
    </Canvas>
  );
}
```
Notes for the agent:
- The Environment is built from local `Lightformer`s, so **no external HDR download**.
- **Look check (verified in a real browser):** the bolt must read as *lightning trapped in glass*: a glowing spark core inside a refractive shell, over a living blue field. If it ever looks like a dark, flat shape, the core or the lights are missing. Never remove the inner core mesh or the `pointLight`.
- If the glass looks too yellow, raise `attenuationDistance` (1.2–1.6); if it looks too clear, raise `thickness`.
- `#root`, `body > div` and `main` must have **no background** (only `html`/`body` paint `--bg`), otherwise WorldTint and the canvas are hidden. `main` must be `relative z-10`, and sections between the 3D stages keep their own backgrounds, so the canvas sits *behind* content and only shows through transparent sections (hero, split, manifesto, footer).

### 3B.7 Cursor, roll text, ripple media, proximity wordmark, world tint, grain

```tsx
// src/components/immersive/GlobalCursor.tsx — I-5
import { useEffect, useState } from "react";
import { motion, useMotionValue, useSpring } from "framer-motion";

type Mode = { kind: "default" } | { kind: "link" } | { kind: "label"; label: string };
const same = (a: Mode, b: Mode) => a.kind === b.kind && (a.kind !== "label" || (b.kind === "label" && a.label === b.label));

export function GlobalCursor() {
  const x = useMotionValue(-100); const y = useMotionValue(-100);
  const rx = useSpring(x, { stiffness: 260, damping: 28, mass: 0.5 });
  const ry = useSpring(y, { stiffness: 260, damping: 28, mass: 0.5 });
  const [mode, setMode] = useState<Mode>({ kind: "default" });
  const [on, setOn] = useState(false);
  useEffect(() => {
    const fine = window.matchMedia("(pointer: fine)").matches && !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    setOn(fine); if (!fine) return;
    document.documentElement.classList.add("has-cursor");
    const move = (e: PointerEvent) => {
      x.set(e.clientX); y.set(e.clientY);
      const el = (e.target as HTMLElement).closest<HTMLElement>("[data-cursor], a, button, [role=tab], input, textarea, select");
      const next: Mode = el?.dataset.cursor ? { kind: "label", label: el.dataset.cursor }
        : el && !el.matches("input, textarea, select") ? { kind: "link" } : { kind: "default" };
      setMode((m) => (same(m, next) ? m : next));
    };
    window.addEventListener("pointermove", move, { passive: true });
    return () => { window.removeEventListener("pointermove", move); document.documentElement.classList.remove("has-cursor"); };
  }, [x, y]);
  if (!on) return null;
  const size = mode.kind === "label" ? 96 : mode.kind === "link" ? 56 : 34;
  return (
    <>
      <motion.div aria-hidden style={{ x, y }} className="pointer-events-none fixed left-0 top-0 z-[130]">
        <div className="size-1.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-spark" />
      </motion.div>
      <motion.div aria-hidden style={{ x: rx, y: ry }} className="pointer-events-none fixed left-0 top-0 z-[129] mix-blend-difference">
        <motion.div
          animate={{ width: size, height: size, backgroundColor: mode.kind === "label" ? "rgba(245,245,247,1)" : "rgba(245,245,247,0)" }}
          transition={{ type: "spring", stiffness: 300, damping: 26 }}
          className="grid -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full border border-[#F5F5F7]/70 text-[11px] font-medium uppercase tracking-[0.12em] text-[#07070A]"
        >
          {mode.kind === "label" && mode.label}
        </motion.div>
      </motion.div>
    </>
  );
}
```
CSS: `.has-cursor, .has-cursor * { cursor: none !important; } .has-cursor input, .has-cursor textarea { cursor: text !important; }`

```tsx
// src/components/ui/RollText.tsx — I-6. Put `group/roll` on the clickable parent.
import { cn } from "@/lib/cn";
export function RollText({ children, className }: { children: string; className?: string }) {
  const chars = [...children];
  const row = (hidden: boolean) => (
    <span aria-hidden className={cn("flex", hidden && "absolute left-0 top-full")}>
      {chars.map((ch, i) => (
        <span key={i} className="inline-block transition-transform duration-500 ease-out-expo group-hover/roll:-translate-y-full" style={{ transitionDelay: `${i * 14}ms` }}>
          {ch === " " ? " " : ch}
        </span>
      ))}
    </span>
  );
  return (
    <span className={cn("relative inline-flex overflow-hidden", className)} aria-label={children}>
      {row(false)}{row(true)}
    </span>
  );
}
// usage: <a href="/work" className="group/roll"><RollText>Work</RollText></a>
```

```tsx
// src/components/ui/RippleMedia.tsx — I-8 (SVG displacement pulse + zoom)
import { useId, useRef } from "react";
import { animate, useMotionValue, useMotionValueEvent } from "framer-motion";
import { cn } from "@/lib/cn";
export function RippleMedia({ src, alt, ratio = "16/10", className }: { src: string; alt: string; ratio?: string; className?: string }) {
  const id = "rp" + useId().replace(/[^a-zA-Z0-9]/g, "");
  const disp = useRef<SVGFEDisplacementMapElement>(null);
  const scale = useMotionValue(0);
  useMotionValueEvent(scale, "change", (v) => disp.current?.setAttribute("scale", v.toFixed(2)));
  const pulse = async () => {
    await animate(scale, 38, { duration: 0.45, ease: [0.22, 1, 0.36, 1] });
    animate(scale, 0, { duration: 1, ease: [0.22, 1, 0.36, 1] });
  };
  return (
    <div className={cn("group relative overflow-hidden rounded-card bg-elev", className)} style={{ aspectRatio: ratio }} onPointerEnter={pulse} data-cursor="Open">
      <svg className="absolute size-0" aria-hidden>
        <filter id={id}>
          <feTurbulence type="fractalNoise" baseFrequency="0.012 0.03" numOctaves={2} seed={4} />
          <feDisplacementMap ref={disp} in="SourceGraphic" scale={0} xChannelSelector="R" yChannelSelector="G" />
        </filter>
      </svg>
      <img src={src} alt={alt} loading="lazy" style={{ filter: `url(#${id})` }}
        className="absolute inset-0 size-full object-cover transition-transform duration-[1.2s] ease-out-expo group-hover:scale-105" />
    </div>
  );
}
```

```tsx
// src/components/immersive/ProximityWordmark.tsx — I-10
import { useEffect, useRef } from "react";
export function ProximityWordmark({ text }: { text: string }) {
  const letters = useRef<(HTMLSpanElement | null)[]>([]);
  useEffect(() => {
    if (!window.matchMedia("(pointer: fine)").matches || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let raf = 0;
    const move = (e: PointerEvent) => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        for (const el of letters.current) {
          if (!el) continue;
          const r = el.getBoundingClientRect();
          const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
          const k = Math.max(0, 1 - Math.hypot(e.clientX - cx, e.clientY - cy) / 420);
          el.style.transform = `translateY(${-k * 16}%) rotate(${(e.clientX < cx ? -1 : 1) * k * 5}deg)`;
          el.style.color = k > 0.6 ? "var(--spark)" : "";
        }
      });
    };
    window.addEventListener("pointermove", move, { passive: true });
    return () => { window.removeEventListener("pointermove", move); cancelAnimationFrame(raf); };
  }, []);
  return (
    <p aria-label={text} className="display select-none whitespace-nowrap text-center text-[clamp(4rem,19vw,22rem)] leading-[0.8]!">
      {[...text].map((ch, i) => (
        <span key={i} aria-hidden ref={(el) => { letters.current[i] = el; }} className="inline-block transition-[transform,color] duration-300 ease-out-expo">{ch}</span>
      ))}
    </p>
  );
}
```

```tsx
// src/components/immersive/WorldTint.tsx — I-4: sections with data-tint recolour the whole page smoothly
import { useEffect } from "react";
export function WorldTint() {
  useEffect(() => {
    const base = getComputedStyle(document.documentElement).getPropertyValue("--bg").trim() || "#07070A";
    document.body.style.transition = "background-color 900ms cubic-bezier(.22,1,.36,1)";
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) {
        const tint = (e.target as HTMLElement).dataset.tint;
        if (e.isIntersecting && tint) document.body.style.backgroundColor = tint;
        else if (!e.isIntersecting && document.body.style.backgroundColor) document.body.style.backgroundColor = base;
      }
    }, { rootMargin: "-45% 0px -45% 0px" });
    document.querySelectorAll<HTMLElement>("[data-tint]").forEach((el) => io.observe(el));
    return () => io.disconnect();
  }, []);
  return null;
}
```
The manifesto section becomes `<section data-surface="accent" data-tint="#2B4BFF" data-3d="manifesto">` and needs this CSS so it doesn't paint its own block: `[data-surface][data-tint] { background: transparent; }`.

```css
/* I-7 electric fill — add class "electric" to each aisle word link */
.electric:hover, .electric:focus-visible {
  background: linear-gradient(100deg, var(--fg) 0 38%, var(--spark) 50%, var(--fg) 62% 100%);
  background-size: 260% 100%; -webkit-background-clip: text; background-clip: text; color: transparent;
  animation: electric-sweep 1.1s var(--ease-out) forwards;
}
@keyframes electric-sweep { from { background-position: 100% 0; } to { background-position: 0% 0; } }

/* I-9 living grain — add class "grain-live" to <body> */
.grain-live::after { content: ""; position: fixed; inset: -50%; z-index: 90; pointer-events: none; opacity: .06; mix-blend-mode: overlay;
  background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>");
  animation: grain-shift 1s steps(6) infinite; }
@keyframes grain-shift { 0%{transform:translate(0,0)} 20%{transform:translate(-8%,4%)} 40%{transform:translate(6%,-6%)} 60%{transform:translate(-4%,8%)} 80%{transform:translate(8%,2%)} 100%{transform:translate(0,0)} }
@media (prefers-reduced-motion: reduce) { .grain-live::after { animation: none; } .electric:hover { animation: none; background-position: 0 0; } }
```

### 3B.8 How the layer wires into the page

```tsx
// src/pages/Home.tsx (additions to §7.6)
const [ready, setReady] = useState(false);
const arrive = useCallback(() => setReady(true), []);          // idempotent
// …
<MarketplaceProvider>
  <Preloader onDone={arrive} />
  <ImmersiveLayer ready={ready} />        {/* fixed, z-0, behind everything */}
  <WorldTint />
  <GlobalCursor />
  <AnnouncementBar /><Nav />
  <main className="relative z-10">
    <HeroAisles ready={ready} />          {/* <section data-3d="hero"> */}
    <OfferingMarquee />
    <SplitScene />                        {/* data-3d="split" */}
    <ProofNumbers />
    {/* …shelf, stack, tools… */}
    <Manifesto />                         {/* data-3d="manifesto" data-tint="#2B4BFF" */}
    {/* …shipped, how, founders, faq, final cta… */}
  </main>
  <Footer />                              {/* <footer data-3d="footer"> with ProximityWordmark */}
  <AskPalette />
</MarketplaceProvider>
```
Hero entrance animations wait for `ready` (they animate to their final state when `ready` becomes true), but the hero **text is in the DOM from the first paint** for LCP and SEO.

---

## 4. Design system

### 4.1 Fonts (`index.html`)

```html
<link rel="preconnect" href="https://api.fontshare.com" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=clash-display@500,600,700&f[]=general-sans@400,500,600&display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap">
```

| Role | Font | Notes |
|---|---|---|
| Display | **Clash Display** 600/700 | Hero words uppercase 700; headings 600 |
| Body | **General Sans** 400/500 | Replaces Inter |
| Mono | **JetBrains Mono** 400/500 | Eyebrows, status lines, Ask bar, prices |

Remove Plus Jakarta Sans and Inter.

### 4.2 Tokens — top of `src/index.css` (replaces the `:root` block of `04-foundation.md §1`)

```css
:root {
  --bg: #07070A;  --bg-elev: #101015;  --bg-elev-2: #17171E;
  --fg: #F5F5F7;  --fg-muted: #9A9AA5; --fg-subtle: #7E7E8A;   /* muted 7.2:1, subtle 5.0:1 on bg */

  --accent: #2B4BFF;      /* Blitz Blue: CTAs, Marketing aisle, the manifesto section */
  --accent-fg: #FFFFFF;   /* 5.9:1 on Blitz Blue */
  --accent-2: #7B93FF;    /* Blitz Blue tint for TEXT on dark (7.1:1) */
  --spark: #E8FF47;       /* lightning: Tools aisle, live dots, emphasis on blue. Small doses only */

  --inv-bg: #F5F5F7; --inv-fg: #07070A; --inv-muted: #55555E; --inv-elev: #FFFFFF;

  --r-sm: 10px; --r-md: 14px; --r-lg: 22px; --r-btn: 999px;
  --display-weight: 600; --tracking-display: -0.04em; --leading-display: 0.92; --display-case: none;
  --section-y: clamp(96px, 12vw, 184px);
  --em-color: var(--accent-2); --em-font: inherit; --em-style: normal;

  --ff-display: "Clash Display"; --ff-body: "General Sans"; --ff-mono: "JetBrains Mono";
}
[data-surface="accent"] { --em-color: var(--spark); }
```
Add `--color-spark: var(--spark);` to the `@theme inline` block from `04-foundation.md`.

### 4.3 Aisle colour code (the only colour system on the page)

| Aisle | Colour | Usage |
|---|---|---|
| **Marketing** | Blitz Blue tint `text-accent-2` / stripe `bg-accent` | Hero word period, card top stripe, tab dot |
| **Tech** | White `text-fg` / stripe `bg-fg` | Hero word period, card stripe, tab dot |
| **Tools** | Spark `text-spark` / stripe `bg-spark` | Hero word period, card stripe, tab dot, "Live/Beta" badges |

Blitz Blue (`--accent`) never appears as text on dark (3.4:1). Use `--accent-2` for text.

### 4.4 Rules
- Hero words: `text-mega` uppercase Clash Display 700, `leading-[0.84]`. Section H2: `text-h2`. Never smaller.
- Eyebrows: mono caps with an index: `02 — THE MARKETPLACE`.
- Cards: `bg-elev`, 1px `border-line`, `rounded-card`, a 1px aisle stripe on top, **no drop shadows**.
- Grain on the hero, the manifesto and the final CTA only.
- Max content width 1320px; hero words, marquee and work gallery bleed full width.

---

## 5. Page architecture

Storyline: **Arrival (preloader) → Wow (aisles + living bolt) → Momentum (marquee) → Split (one counter, three aisles) → Proof (numbers) → Choose (marketplace) → Ask (stack builder) → Use today (tools) → Why (manifesto) → Shipped (work) → How → Who → FAQ → Action.** About 9,500px total.

| # | Section | Skill-pack base | Purpose |
|---|---|---|---|
| 0 | Announcement + floating nav | NAV-02 bar + NAV-01 pill | Marketplace menu, Ask ⌘K, one CTA |
| 1 | **Aisle Hero** | custom §7.2 + RotatingBadge | Category in 3 words, interactive |
| 2 | Offering marquee (outlined giant text) | CTA-03 / Marquee | Breadth and momentum |
| 2b | **Split scene — one counter, three aisles** (pinned, 3D) | custom §3B.5 | The bolt splits into the three aisles |
| 3 | Proof numbers | STATS-01 | Credibility in 5 seconds |
| 4 | **The Marketplace Shelf** | custom §7.4 | Pick by aisle or goal |
| 5 | **Stack Builder demo** | custom §7.5 | "Tell us the goal, we assemble the stack" |
| 6 | **Tools spotlight** (Website Builder + Growth Audit + Hub) | custom + appendix Build Stage | Self-serve products |
| 7 | **Blitz manifesto** (accent surface) | ABOUT-01 + glowing bolt | Emotional "enemy = fragmentation" moment |
| 8 | Shipped from the Tech aisle | WORK-02 horizontal pinned | Real products |
| 9 | How it works | PROCESS-01 sticky | Pick → Plan → Momentum |
| 10 | Founders: Marketing × Tech | custom split | The two brains behind the marketplace |
| 11 | FAQ | FAQ-01 | Objections |
| 12 | Final CTA | CTA-01 variant + Ask bar | Action |
| 13 | Footer, giant wordmark | FOOTER-01 | Brand moment |

**Remove from the current homepage:** the agency hero; duplicated stats and the "Figures to verify" note; the SEO/GEO/AEO explainer (it becomes one marketplace card); every "Illustrative example" testimonial; the Recognition placeholders; the 5-step growth process (replaced by §6.9); the agency-comparison pipeline diagram; the 3-question quiz (replaced by Ask Blizad); "Portrait coming" cards; and the standalone Blizad Hub section (it becomes a Tools card). Deep-dive content moves to `/marketing`, `/tech` and `/tools`.

---

## 6. Section specs (layout, copy, motion)

All copy lives in `src/content/site.ts`; offerings live in `src/content/offerings.ts` (§7.1).

### 6.0 Announcement + nav
- **Announcement bar** (Spark background, black text, 36px tall, dismissible, remembered in localStorage): `New in Tools: the Blizad Website Builder is in beta — try it free →` `TODO(confirm status)`
- **Floating pill nav** (NAV-01 pattern; glass `bg-bg/40 backdrop-blur-xl border-line`; solid after 24px of scroll):
  - Left: bolt logo + "Blizad".
  - Centre: **Marketplace ▾** · **Work** · **About**. "Marketplace" opens a 3-column mega panel (one column per aisle: offering names with one-line outcomes and the aisle colour dot; footer row "Not sure? Ask Blizad").
  - Right: an **Ask** button showing `⌘K` (opens the Ask command palette, §7.3, as a modal), then the primary pill **Start a project**.
- Mobile: logo, Ask icon button, menu button; the fullscreen menu lists the aisles as giant words.

### 6.1 Aisle Hero
**Layout (≥ 1024px):** `min-h-[100svh]`, `pt-32`, full-bleed.
- Top row (mono, muted): left `BLIZAD — THE GROWTH MARKETPLACE`; right `● Taking projects for December` `TODO(confirm)` (spark pulse dot).
- Centre-left: **AisleHeadline** (§7.2): three lines **MARKETING. / TECH. / TOOLS.**, each period in its aisle colour. Words fill about 70% of the viewport width.
  - Hover or focus a word → the other two dim to 20%, and 3 offering cards from that aisle fan out to the right of the word (rotated −8° / 0° / +8°, staggered 60ms).
  - Click a word → smooth-scroll to the Marketplace with that aisle selected.
- Bottom row, a 12-column grid:
  - Columns 1–5: sub copy.
  - Columns 6–11: **Ask bar** (§7.3, inline variant).
  - Column 12: **RotatingBadge** "START A PROJECT • START A PROJECT •" (wobbly outline in spark).
- Background: the **3D glass bolt** (ImmersiveLayer, §3B) floats behind the right half and tilts toward the cursor; `BoltFallback` shows in the same spot until WebGL is ready (or permanently on tier `off`). The hero `<section>` is transparent and carries `data-3d="hero"`. A `.dot-field` is masked to the right.
- Hovering an aisle word also **tints the 3D bolt** to that aisle's colour (`story.hoverAisle`) and plays the electric fill (I-7).

**Layout (< 1024px):** the words scale to `text-[clamp(3.5rem,19vw,8rem)]`; no hover fans. Instead, three aisle chips appear under the words (tap → marketplace). Ask bar full width; badge hidden under 768px. Never put text side by side under 1024px; this also fixes the current word-per-line bug.

**Copy**
- H1 (accessible name): "Marketing, tech and tools. Built for momentum."
- Visual words: **MARKETING. TECH. TOOLS.**
- Line under the words (display, `text-h3`, muted): **Built for momentum.**
- Sub (text-lead, max 40ch): *One marketplace for everything your business needs to grow online. Hire our team for ads and search, commission a website or app, or use our tools yourself.*
- Ask bar placeholder: `What do you need? — e.g. ` + typewriter cycling: "more leads from Instagram" · "a website for my clinic" · "to show up on ChatGPT" · "an MVP for my marketplace idea" · "faster, safer hosting". Button: **Ask Blizad**.
- Secondary link under the Ask bar: `Or start a project →`.

**Motion (starts when the preloader hands off, `ready === true`):** words rise from masks (0.1s / 0.22s / 0.34s, 1.1s each, expo-out) → periods flash in their aisle colour (a 0.4s flicker) → "Built for momentum." fades in (0.9s) → sub (1.0s) → Ask bar slides up while its border draws (1.1s) → badge spins in (1.3s).

### 6.2 Offering marquee
- Full-bleed band, top and bottom hairlines, `py-8 md:py-12`.
- Two rows, opposite directions (Marquee 50s/60s), giant **outlined** text (`.text-outline`, Clash Display 600, `text-[clamp(3rem,8vw,7rem)]`), separated by bolt icons in their aisle colour:
  - Row 1: `META ADS ⚡ GOOGLE ADS ⚡ SEO ⚡ GEO & AEO ⚡ LINKEDIN ADS ⚡ SOCIAL`
  - Row 2: `WEBSITES ⚡ WEB APPS ⚡ MARKETPLACES ⚡ HOSTING ⚡ WEBSITE BUILDER ⚡ GROWTH AUDIT`
  - Use the lucide `Zap` icon in place of ⚡ in code.
- Hovering a row fills its words with solid colour (transition 400ms) and slows it to half speed.

### 6.3 Proof numbers (STATS-01)
- Eyebrow `01 — TRACK RECORD`. Four counters with dividers: **₹13 Cr+** Google Ads spend managed · **₹5 Cr+** Meta Ads spend managed · **₹1 Cr+** LinkedIn Ads spend managed · **50+** brands worked with.
- Footnote (text-xs subtle, one line): *Founder's cumulative experience over seven years, across roles and engagements.* `TODO(confirm all four numbers + footnote wording)`
- The suffix "Cr+" / "+" is in `--accent-2`.

### 6.4 The Marketplace Shelf (§7.4)
- `id="marketplace"`. Eyebrow `02 — THE MARKETPLACE`. H2: **Pick an aisle. *Or pick a goal.*** Lead: *Every offering is a clear product: what you get, how long it takes, and what it costs. Mix aisles freely; it's one team behind all of them.*
- Controls row:
  - **Aisle tabs:** All · Marketing · Tech · Tools (layoutId pill, aisle dot).
  - **Goal chips:** More leads · More sales · Be found (Google + AI) · Launch something · Speed & reliability.
- When a query arrives from Ask Blizad: a banner `Suggested for "more leads from Instagram"` with a clear (×) button; matched cards get a Blitz Blue ring and a "Suggested" chip, and the rest dim to 35%.
- Grid: 3 columns ≥ 1024px, 2 columns ≥ 640px, 1 column below. Cards animate with `layout` + AnimatePresence when filters change.
- Bottom: `Can't find it? Tell us what you need →` (opens the Ask palette).

### 6.5 Stack Builder demo (§7.5)
- Eyebrow `03 — ASK BLIZAD`. H2: **Tell us the goal. *We assemble the stack.***
- Split: left 5 columns = the scripted conversation (goal typed in mono, then "Reading your goal…"); right 7 columns = the **Stack**, a card list that fills like a cart. Each line: aisle dot, offering name, why it's included (one line), status/ETA if confirmed. A footer row reads `4 offerings · 3 aisles · one team`.
- Loops 3 scenes (café opening, SaaS needing leads, marketplace MVP). Runs only in view.
- CTA under it: **Build my stack** (opens the Ask palette pre-focused).

### 6.6 Tools spotlight
- Eyebrow `04 — TOOLS`. H2: **Use it yourself. *Today.***
- Large feature card (full width, `rounded-card`, `bg-elev`): **Blizad Website Builder** `TODO(status chip: Beta)`, with copy: *Describe your business in one sentence; get a studio-grade website, designed, written and animated.* On the right, the **Build Stage** from the appendix (§A.3), building sites live. CTA: **Try the builder** → `VITE_BUILDER_URL`.
- Two cards below, side by side:
  - **Growth Audit** `TODO(status)`: *Paste your website. Get a clear list of what's costing you customers.* It contains a live inline input (URL field + "Run audit" button) that posts to the existing audit flow.
  - **Blizad Hub** (CRM) `TODO(status: In development)`: *Every lead, reply and follow-up in one place, built for how we already work with you.* CTA: **Join the waitlist** (email field). The mini-visual shows the existing "Lead comes in → Auto-reply → Reply in under a minute" flow as 3 animated steps. Keep "under a minute" only if confirmed.
- Subtle line: `More tools on the way.` (only if true).

### 6.7 Blitz manifesto (`surface="accent"`, full-bleed Blitz Blue)
- No clip-path wipe needed: the world tint *is* the transition. Grain overlay.
- Left 8 columns: ABOUT-01 scroll-lit text (words light up white; *emphasis* in spark):
  *Most businesses juggle an ad agency, a dev shop, a hosting company and five tools that don't talk to each other. Every handover leaks money. Blizad puts *marketing*, *tech* and *tools* behind one counter — one plan, one team, one bill — so every move compounds into *momentum*.*
- Right 4 columns stay empty in the DOM: **the 3D bolt reassembles there** (stage `manifesto`, §3B.1). Section attributes: `data-surface="accent" data-tint="#2B4BFF" data-3d="manifesto"`. The **whole page background transitions** to Blitz Blue via WorldTint (I-4) instead of painting a hard block. On tier `off`, render `BoltFallback` in that column instead.
- Eyebrow `05 — WHY ONE COUNTER` (white at 70%).

### 6.8 Shipped from the Tech aisle (WORK-02, horizontal pinned)
- Eyebrow `06 — SHIPPED`. H2: **Built in the Tech aisle. *Live with real users.***
- Horizontal track (pinned on desktop, snap carousel on mobile), with the `data-cursor="View"` follower:
  1. **TuneFry**: music distribution to 100+ stores. Stack chips: React · Vite · FastAPI · Supabase · Cloudflare R2 · Razorpay.
  2. **My Life Choices**: wellness marketplace (numerology, sessions, retreats, books).
  3. **SCDM Accelerator**: clinical-data innovation platform (submissions → evaluation → pitch day).
  4. End card on Blitz Blue: **Your product, next.** + `Start a project` button.
- Each card: screenshot (16:10) rendered with **RippleMedia** (I-8), name, one-line outcome, 3 "what we built" bullets on hover (desktop) or below (mobile), `Visit site ↗`.
- Under the track: *Engineering experience on products for Google and Thomson Reuters.* (Keep the precise client-engagement wording from the current site.)

### 6.9 How it works (PROCESS-01 sticky)
- Eyebrow `07 — HOW IT WORKS`. H2: **From first message to *momentum*.**
- Steps:
  1. **Pick**: Browse the aisles or ask Blizad. Choose one offering or a full stack.
  2. **Plan**: One strategist maps targets, timelines and budget across every aisle you picked.
  3. **Build & launch**: Campaigns, sites and tools go live, tracked from day one.
  4. **Compound**: Weekly optimisation across marketing and tech, with one report.
- Each step's number lights up in its aisle colour as it scrolls into the centre.

### 6.10 Founders — Marketing × Tech
- Eyebrow `08 — THE TEAM`. H2: **Two brains. *One counter.***
- Layout: two large cards with a giant **×** (Clash Display, `text-mega`, spark) between them on desktop; stacked on mobile with the × rotated.
  - **Sourav Yadav**: Founder & CEO, *the Marketing brain*. Seven years in strategy, performance marketing and brand; Google, Meta and LinkedIn campaigns for 50+ brands. `TODO(confirm)`
  - **Vidit Vaibhav**: Co-founder & CTO, *the Tech brain*. Full-stack engineer with experience on products for Google and Thomson Reuters; built TuneFry, My Life Choices and SCDM Accelerator; certified Claude practitioner.
- Photo if available; otherwise a **designed monogram tile** (initials in Clash Display on the aisle colour: SY on Blitz Blue, VV on white with black text). Never "Portrait coming".
- Testimonials: render a quote strip **only** with real, approved quotes; otherwise omit.

### 6.11 FAQ (FAQ-01)
H2: **Questions, *answered*.** Answers ≤ 45 words, each `TODO(confirm)`:
1. Can I buy just one thing, like only Meta Ads or only a website?
2. Do I own my ad accounts, code and data?
3. How does pricing work across aisles?
4. How fast can you start?
5. Do you guarantee rankings, AI mentions or ROAS? (Honest answer: no, and here's what we do guarantee.)
6. Can the tools be used without hiring the team?

### 6.12 Final CTA
- `min-h-[80svh]`, grain, centred. Mega type: **Let's build *momentum*.** ("momentum" in spark).
- Ask bar (large) + two buttons below: **Start a project** (primary, magnetic) · **Message on WhatsApp** (secondary, `VITE_WHATSAPP_URL`).
- A slow, huge bolt outline in the background at 5% opacity.

### 6.13 Footer (FOOTER-01)
- Tagline: **Built for momentum.** + `Start a project`.
- Columns: **Marketing** (Meta Ads, Google Ads, LinkedIn Ads, Social, SEO, GEO & AEO) · **Tech** (Websites, Web apps & marketplaces, Website care, Hosting) · **Tools** (Website Builder, Growth Audit, Blizad Hub) · **Company** (Work, About, Contact, WhatsApp, Privacy, Terms).
- Bottom: `© 2026 Blizad Digital Private Limited · Raipur, India`, plus the bolt.
- Giant **BLIZAD** wordmark via **ProximityWordmark** (I-10): letters lift, tilt and flash spark near the cursor. The `<footer>` carries `data-3d="footer"`, so the 3D bolt spins small above the wordmark.

---

## 7. Signature components

TypeScript React for Vite. Primitives come from `src/components/ui/` (skill pack, adapted per §8).

### 7.1 `src/content/offerings.ts` — the marketplace data model

```ts
export type Aisle = "marketing" | "tech" | "tools";
export type Goal = "leads" | "sales" | "found" | "launch" | "speed";
export type Confirmable<T> = { value: T; confirmed: boolean };

export type Offering = {
  id: string;
  aisle: Aisle;
  name: string;
  outcome: string;                 // one line, outcome-first
  includes: string[];              // exactly 3
  goals: Goal[];
  keywords: string[];              // for Ask Blizad matching (lowercase)
  status: Confirmable<"live" | "beta" | "soon">;
  price?: Confirmable<string>;     // e.g. "From ₹25,000 / month"
  eta?: Confirmable<string>;       // e.g. "Live in 7 days"
  href: string;
};

export const AISLES: Record<Aisle, { label: string; text: string; stripe: string; blurb: string }> = {
  marketing: { label: "Marketing", text: "text-accent-2", stripe: "bg-accent", blurb: "Ads, social and search that bring buyers, not just clicks." },
  tech:      { label: "Tech",      text: "text-fg",       stripe: "bg-fg",     blurb: "Websites, apps and hosting engineered to production standard." },
  tools:     { label: "Tools",     text: "text-spark",    stripe: "bg-spark",  blurb: "Self-serve products you can use today." },
};

export const GOALS: Record<Goal, string> = {
  leads: "More leads", sales: "More sales", found: "Be found (Google + AI)", launch: "Launch something", speed: "Speed & reliability",
};

const live = (confirmed = false) => ({ value: "live" as const, confirmed });

export const OFFERINGS: Offering[] = [
  { id: "meta-ads", aisle: "marketing", name: "Meta Ads & lead generation", outcome: "Instagram and Facebook campaigns that bring buyers, not just clicks.",
    includes: ["Funnel + creative strategy", "Pixel & CAPI tracking", "Weekly optimisation"], goals: ["leads", "sales"],
    keywords: ["meta", "instagram", "facebook", "leads", "ads", "social", "reels"], status: live(), href: "/marketing/meta-ads" },
  { id: "google-ads", aisle: "marketing", name: "Google Ads", outcome: "Show up the moment someone searches for what you sell.",
    includes: ["Search, PMax & YouTube", "Conversion tracking", "Budget pacing"], goals: ["leads", "sales"],
    keywords: ["google", "search", "ads", "ppc", "youtube", "leads", "sales"], status: live(), href: "/marketing/google-ads" },
  { id: "linkedin-ads", aisle: "marketing", name: "LinkedIn advertising", outcome: "Reach decision-makers by company, role and seniority.",
    includes: ["Account-based targeting", "Lead-gen forms", "B2B reporting"], goals: ["leads"],
    keywords: ["linkedin", "b2b", "saas", "decision", "leads", "enterprise"], status: live(), href: "/marketing/linkedin-ads" },
  { id: "social", aisle: "marketing", name: "Social media marketing", outcome: "A feed people actually stop scrolling for.",
    includes: ["Content calendar", "Creator collaborations", "Community management"], goals: ["leads", "found"],
    keywords: ["social", "instagram", "content", "creator", "influencer", "brand"], status: live(), href: "/marketing/social" },
  { id: "seo-geo-aeo", aisle: "marketing", name: "SEO, GEO & AEO", outcome: "Get named by Google, AI assistants and voice search.",
    includes: ["Technical + local SEO", "AI-answer optimisation", "Content that ranks"], goals: ["found", "leads"],
    keywords: ["seo", "google", "rank", "chatgpt", "ai", "geo", "aeo", "search", "found", "voice", "local"], status: live(), href: "/marketing/seo" },

  { id: "websites", aisle: "tech", name: "Website development", outcome: "Fast, beautiful sites built to convert, not just to exist.",
    includes: ["Design + copy", "Full-stack build", "Analytics & SEO setup"], goals: ["launch", "leads", "sales"],
    keywords: ["website", "site", "landing", "redesign", "clinic", "restaurant", "shop", "ecommerce"], status: live(), href: "/tech/websites" },
  { id: "web-apps", aisle: "tech", name: "Web apps & marketplaces", outcome: "From idea to a production app with payments and admin.",
    includes: ["Product scoping", "React + FastAPI + Supabase", "Payments & dashboards"], goals: ["launch"],
    keywords: ["app", "mvp", "marketplace", "saas", "platform", "dashboard", "startup", "product"], status: live(), href: "/tech/web-apps" },
  { id: "website-care", aisle: "tech", name: "Website management & optimisation", outcome: "Your site stays fast, fresh and converting.",
    includes: ["Speed optimisation", "Monthly updates", "Conversion fixes"], goals: ["speed", "sales"],
    keywords: ["slow", "speed", "update", "maintain", "optimise", "conversion", "fix"], status: live(), href: "/tech/care" },
  { id: "hosting", aisle: "tech", name: "Hosting & monitoring", outcome: "Fast hosting and upkeep, so nothing you launch goes stale.",
    includes: ["Managed hosting + SSL", "Uptime monitoring", "Backups & security"], goals: ["speed"],
    keywords: ["hosting", "server", "down", "uptime", "fast", "secure", "ssl", "domain"], status: live(), href: "/tech/hosting" },

  { id: "website-builder", aisle: "tools", name: "Blizad Website Builder", outcome: "Describe your business; get a studio-grade site in minutes.",
    includes: ["8 design styles", "AI-written copy", "Edit by chatting"], goals: ["launch", "found"],
    keywords: ["website", "builder", "site", "quick", "diy", "cheap", "ai", "launch"], status: { value: "beta", confirmed: false }, href: "/tools/website-builder" },
  { id: "growth-audit", aisle: "tools", name: "Growth Audit", outcome: "Paste your URL. See what's costing you customers.",
    includes: ["Speed + SEO check", "Tracking check", "Prioritised fixes"], goals: ["found", "speed", "leads"],
    keywords: ["audit", "check", "review", "why", "traffic", "slow", "seo"], status: live(), href: "/tools/growth-audit" },
  { id: "blizad-hub", aisle: "tools", name: "Blizad Hub (CRM)", outcome: "Every lead, reply and follow-up in one place.",
    includes: ["Lead inbox", "Auto-replies", "Pipeline view"], goals: ["leads", "sales"],
    keywords: ["crm", "leads", "follow", "pipeline", "whatsapp", "reply", "manage"], status: { value: "soon", confirmed: false }, href: "/tools/hub" },
];

/** Deterministic keyword match for Ask Blizad (no AI call needed for v1). */
export function matchOfferings(query: string, list: Offering[] = OFFERINGS): Offering[] {
  const words = query.toLowerCase().split(/[^a-z0-9&]+/).filter((w) => w.length > 2);
  return list
    .map((o) => ({ o, score: o.keywords.reduce((s, k) => s + (words.some((w) => k.startsWith(w) || w.startsWith(k)) ? 1 : 0), 0) }))
    .filter((x) => x.score > 0)
    .sort((a, b) => b.score - a.score)
    .map((x) => x.o);
}
```
> Every `confirmed: false` status, price and ETA must be confirmed by the founders before it renders (§11). Unconfirmed status → no badge; unconfirmed price → "Custom quote"; unconfirmed ETA → hidden.

### 7.2 `src/components/hero/AisleHeadline.tsx`

```tsx
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/cn";
import { AISLES, OFFERINGS, type Aisle } from "@/content/offerings";
import { useMarketplace } from "@/components/marketplace/store";
import { story } from "@/components/immersive/story";

const ORDER: Aisle[] = ["marketing", "tech", "tools"];
const EASE = [0.22, 1, 0.36, 1] as const;

function Fan({ aisle }: { aisle: Aisle }) {
  const items = OFFERINGS.filter((o) => o.aisle === aisle).slice(0, 3);
  return (
    <div aria-hidden className="pointer-events-none absolute left-[calc(100%+2.5rem)] top-1/2 hidden h-0 w-[300px] lg:block">
      {items.map((o, i) => (
        <motion.div
          key={o.id}
          /* -translate-y-1/2 (CSS `translate`) centres the card; motion only animates numeric x/y/rotate */
          initial={{ opacity: 0, x: -30, rotate: 0, y: 0 }}
          animate={{ opacity: 1, x: i * 46, rotate: (i - 1) * 8, y: (i - 1) * 14 }}
          exit={{ opacity: 0, x: -20, transition: { duration: 0.2 } }}
          transition={{ duration: 0.55, ease: EASE, delay: i * 0.06 }}
          className="absolute left-0 top-0 w-[240px] origin-bottom-left -translate-y-1/2 rounded-card border border-line-strong bg-elev p-5"
          style={{ zIndex: 3 - i }}
        >
          <span className={cn("absolute inset-x-5 top-0 h-px", AISLES[aisle].stripe)} />
          <p className={cn("eyebrow", AISLES[aisle].text)}>{AISLES[aisle].label}</p>
          <p className="mt-3 font-display text-xl font-semibold leading-tight tracking-tight">{o.name}</p>
          <p className="mt-2 text-sm text-muted">{o.outcome}</p>
        </motion.div>
      ))}
    </div>
  );
}

export function AisleHeadline({ ready = true }: { ready?: boolean }) {
  const [hover, setHoverState] = useState<Aisle | null>(null);
  const setHover = (a: Aisle | null) => { setHoverState(a); story.hoverAisle = a; }; // also tints the 3D bolt
  const { goToAisle } = useMarketplace();
  return (
    <h1 className="relative font-display font-bold uppercase leading-[0.84] tracking-[-0.045em]" aria-label="Marketing, tech and tools. Built for momentum.">
      {ORDER.map((aisle, i) => (
        <span key={aisle} className="relative block w-fit">
          <a
            href="#marketplace"
            onClick={(e) => { e.preventDefault(); goToAisle(aisle); }}
            onMouseEnter={() => setHover(aisle)} onMouseLeave={() => setHover(null)}
            onFocus={() => setHover(aisle)} onBlur={() => setHover(null)}
            className={cn("electric block overflow-hidden text-[clamp(3.5rem,19vw,8rem)] outline-none transition-opacity duration-500 lg:text-mega",
              hover && hover !== aisle && "opacity-20")}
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
          <AnimatePresence>{hover === aisle && <Fan aisle={aisle} />}</AnimatePresence>
        </span>
      ))}
    </h1>
  );
}
```
Note: `text-mega` caps at 19rem. At 1440px each word should span about 60–75% of the width; if "MARKETING" overflows at 1024–1279px, use `lg:text-[clamp(5rem,13.5vw,15rem)]` instead of `lg:text-mega`. Verify visually.

### 7.3 Ask Blizad — store, bar and ⌘K palette

```tsx
// src/components/marketplace/store.tsx — tiny context shared by hero, nav palette and marketplace
import { createContext, useContext, useState, useCallback } from "react";
import type { Aisle } from "@/content/offerings";

type Ctx = { aisle: Aisle | "all"; query: string; setAisle: (a: Aisle | "all") => void; setQuery: (q: string) => void;
  goToAisle: (a: Aisle) => void; ask: (q: string) => void; paletteOpen: boolean; setPaletteOpen: (v: boolean) => void };
const MarketplaceCtx = createContext<Ctx | null>(null);

export function MarketplaceProvider({ children }: { children: React.ReactNode }) {
  const [aisle, setAisle] = useState<Aisle | "all">("all");
  const [query, setQuery] = useState("");
  const [paletteOpen, setPaletteOpen] = useState(false);
  const scrollToShelf = () => document.getElementById("marketplace")?.scrollIntoView({ behavior: "smooth", block: "start" });
  const goToAisle = useCallback((a: Aisle) => { setQuery(""); setAisle(a); scrollToShelf(); }, []);
  const ask = useCallback((q: string) => { setAisle("all"); setQuery(q.trim()); setPaletteOpen(false); scrollToShelf(); }, []);
  return <MarketplaceCtx.Provider value={{ aisle, query, setAisle, setQuery, goToAisle, ask, paletteOpen, setPaletteOpen }}>{children}</MarketplaceCtx.Provider>;
}
export function useMarketplace() {
  const v = useContext(MarketplaceCtx);
  if (!v) throw new Error("useMarketplace must be used inside <MarketplaceProvider>");
  return v;
}
```

```tsx
// src/components/marketplace/AskBar.tsx
import { useEffect, useRef, useState } from "react";
import { motion, useAnimationControls } from "framer-motion";
import { Search, Zap } from "lucide-react";
import { cn } from "@/lib/cn";
import { useMarketplace } from "./store";

const EXAMPLES = ["more leads from Instagram", "a website for my clinic", "to show up on ChatGPT", "an MVP for my marketplace idea", "faster, safer hosting"];

function useTypewriter(words: string[], active: boolean) {
  const [text, setText] = useState(""); const [i, setI] = useState(0); const [del, setDel] = useState(false);
  useEffect(() => {
    if (!active) return;
    const full = words[i % words.length]; const done = !del && text === full; const empty = del && text === "";
    const t = setTimeout(() => {
      if (done) setDel(true); else if (empty) { setDel(false); setI((n) => n + 1); }
      else setText(del ? full.slice(0, text.length - 1) : full.slice(0, text.length + 1));
    }, done ? 1700 : empty ? 300 : del ? 20 : 42);
    return () => clearTimeout(t);
  }, [text, del, i, active, words]);
  return text;
}

export function AskBar({ size = "lg", autoFocus = false, className }: { size?: "md" | "lg"; autoFocus?: boolean; className?: string }) {
  const { ask } = useMarketplace();
  const [value, setValue] = useState("");
  const controls = useAnimationControls();
  const ref = useRef<HTMLInputElement>(null);
  const typed = useTypewriter(EXAMPLES, value === "");
  useEffect(() => { if (autoFocus) ref.current?.focus(); }, [autoFocus]);
  return (
    <motion.form
      animate={controls}
      onSubmit={(e) => {
        e.preventDefault();
        if (value.trim().length < 3) { controls.start({ x: [0, -8, 8, -5, 5, 0], transition: { duration: 0.4 } }); ref.current?.focus(); return; }
        ask(value);
      }}
      className={cn("flex w-full items-center gap-2 rounded-btn border border-line-strong bg-fg/[0.04] p-1.5 backdrop-blur-xl transition-[border-color,box-shadow] duration-300 focus-within:border-accent focus-within:shadow-[0_0_0_4px_color-mix(in_oklab,var(--accent)_25%,transparent)]", className)}
    >
      <Search aria-hidden className="ml-4 size-4 shrink-0 text-muted" />
      <label htmlFor="ask" className="sr-only">What do you need?</label>
      <input id="ask" ref={ref} value={value} onChange={(e) => setValue(e.target.value)} autoComplete="off"
        placeholder={`What do you need? — e.g. ${typed}`}
        className={cn("min-w-0 flex-1 bg-transparent px-2 font-mono text-fg outline-none placeholder:text-subtle", size === "lg" ? "h-14 text-[15px]" : "h-12 text-sm")} />
      <button type="submit" className={cn("inline-flex shrink-0 items-center gap-2 rounded-btn bg-accent font-medium text-accent-fg transition hover:brightness-110 active:scale-[.98]", size === "lg" ? "h-14 px-6" : "h-12 px-5 text-sm")}>
        <Zap className="size-4 fill-spark text-spark" /><span className="hidden sm:inline">Ask Blizad</span><span className="sm:hidden">Ask</span>
      </button>
    </motion.form>
  );
}
```

```tsx
// src/components/marketplace/AskPalette.tsx — ⌘K modal with live suggestions
import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { matchOfferings, AISLES } from "@/content/offerings";
import { useMarketplace } from "./store";
import { cn } from "@/lib/cn";

export function AskPalette() {
  const { paletteOpen, setPaletteOpen, ask } = useMarketplace();
  const [q, setQ] = useState("");
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); setPaletteOpen(!paletteOpen); }
      if (e.key === "Escape") setPaletteOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [paletteOpen, setPaletteOpen]);
  const results = q.trim().length > 2 ? matchOfferings(q).slice(0, 5) : [];
  return (
    <AnimatePresence>
      {paletteOpen && (
        <motion.div className="fixed inset-0 z-[80] grid place-items-start bg-bg/70 px-4 pt-[14vh] backdrop-blur-md" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={() => setPaletteOpen(false)}>
          <motion.div role="dialog" aria-modal="true" aria-label="Ask Blizad" onClick={(e) => e.stopPropagation()}
            initial={{ y: 20, scale: 0.98 }} animate={{ y: 0, scale: 1 }} exit={{ y: 10, opacity: 0 }} transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
            className="mx-auto w-full max-w-2xl overflow-hidden rounded-card border border-line-strong bg-elev">
            <form onSubmit={(e) => { e.preventDefault(); if (q.trim()) ask(q); }}>
              <input autoFocus value={q} onChange={(e) => setQ(e.target.value)} placeholder="What do you need? e.g. more leads from Instagram"
                className="h-16 w-full border-b border-line bg-transparent px-6 font-mono text-fg outline-none placeholder:text-subtle" />
            </form>
            <ul className="max-h-[50vh] overflow-y-auto p-2">
              {results.map((o) => (
                <li key={o.id}>
                  <a href={o.href} className="flex items-center gap-4 rounded-md px-4 py-3 hover:bg-fg/5">
                    <span className={cn("size-2 shrink-0 rounded-full", AISLES[o.aisle].stripe)} />
                    <span className="flex-1"><span className="block font-medium">{o.name}</span><span className="block text-sm text-muted">{o.outcome}</span></span>
                    <span className={cn("eyebrow", AISLES[o.aisle].text)}>{AISLES[o.aisle].label}</span>
                  </a>
                </li>
              ))}
              {q.trim().length > 2 && results.length === 0 && (
                <li className="px-4 py-6 text-center text-muted">Nothing matched — <button className="underline" onClick={() => ask(q)}>send it to our team</button> and we'll tell you what fits.</li>
              )}
            </ul>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
```

### 7.4 `src/components/marketplace/MarketplaceShelf.tsx`

```tsx
import { useState } from "react";
import { motion, AnimatePresence, LayoutGroup } from "framer-motion";
import { Check, X, ArrowUpRight } from "lucide-react";
import { cn } from "@/lib/cn";
import { AISLES, GOALS, OFFERINGS, matchOfferings, type Aisle, type Goal, type Offering } from "@/content/offerings";
import { useMarketplace } from "./store";

const STATUS_LABEL = { live: "Live", beta: "Beta", soon: "Coming soon" } as const;

function OfferingCard({ o, suggested, dim }: { o: Offering; suggested: boolean; dim: boolean }) {
  return (
    <motion.article
      layout
      initial={{ opacity: 0, y: 16 }} animate={{ opacity: dim ? 0.35 : 1, y: 0 }} exit={{ opacity: 0, scale: 0.96 }}
      transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
      className={cn("group relative flex flex-col rounded-card border bg-elev p-6 transition-[border-color,translate] duration-300 hover:-translate-y-1",
        suggested ? "border-accent shadow-[0_0_0_1px_var(--accent)]" : "border-line hover:border-line-strong")}
    >
      <span className={cn("absolute inset-x-6 top-0 h-px", AISLES[o.aisle].stripe)} />
      <div className="flex items-center justify-between gap-3">
        <span className={cn("eyebrow", AISLES[o.aisle].text)}>{AISLES[o.aisle].label}</span>
        <span className="flex gap-2">
          {suggested && <span className="rounded-full bg-accent px-2.5 py-1 text-[11px] font-semibold text-accent-fg">Suggested</span>}
          {o.status.confirmed && (
            <span className={cn("rounded-full border px-2.5 py-1 font-mono text-[11px]", o.status.value === "live" ? "border-line text-muted" : "border-spark/40 text-spark")}>
              {STATUS_LABEL[o.status.value]}
            </span>
          )}
        </span>
      </div>
      <h3 className="mt-5 font-display text-2xl font-semibold leading-tight tracking-tight">{o.name}</h3>
      <p className="mt-2 text-muted">{o.outcome}</p>
      <ul className="mb-6 mt-5 space-y-2 text-sm">
        {o.includes.map((x) => <li key={x} className="flex gap-2.5"><Check className="mt-0.5 size-4 shrink-0 text-accent-2" />{x}</li>)}
      </ul>
      <div className="mt-auto flex items-end justify-between gap-4 border-t border-line pt-5">
        <div className="font-mono text-sm">
          <p>{o.price?.confirmed ? o.price.value : "Custom quote"}</p>
          {o.eta?.confirmed && <p className="text-subtle">{o.eta.value}</p>}
        </div>
        <a href={o.href} aria-label={`${o.name} — details`} className="grid size-11 place-items-center rounded-full border border-line transition-all duration-300 group-hover:rotate-45 group-hover:border-accent group-hover:bg-accent group-hover:text-accent-fg">
          <ArrowUpRight className="size-4" />
        </a>
      </div>
    </motion.article>
  );
}

export function MarketplaceShelf() {
  const { aisle, setAisle, query, setQuery, setPaletteOpen } = useMarketplace();
  const [goal, setGoal] = useState<Goal | "all">("all");
  const matched = query ? new Set(matchOfferings(query).map((o) => o.id)) : null;
  const list = OFFERINGS.filter((o) => (aisle === "all" || o.aisle === aisle) && (goal === "all" || o.goals.includes(goal)));
  const tabs: (Aisle | "all")[] = ["all", "marketing", "tech", "tools"];
  return (
    <div>
      <LayoutGroup>
        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div role="tablist" aria-label="Aisles" className="isolate flex w-fit gap-1 rounded-full border border-line bg-elev p-1">
            {tabs.map((t) => (
              <button key={t} role="tab" aria-selected={aisle === t} onClick={() => setAisle(t)}
                className={cn("relative flex items-center gap-2 rounded-full px-4 py-2.5 text-sm transition-colors", aisle === t ? "text-bg" : "text-muted hover:text-fg")}>
                {aisle === t && <motion.span layoutId="aisle-pill" className="absolute inset-0 -z-10 rounded-full bg-fg" />}
                {t !== "all" && <span className={cn("size-1.5 rounded-full", AISLES[t].stripe)} />}
                {t === "all" ? "All" : AISLES[t].label}
              </button>
            ))}
          </div>
          <div className="flex flex-wrap gap-2">
            {(Object.keys(GOALS) as Goal[]).map((g) => (
              <button key={g} onClick={() => setGoal(goal === g ? "all" : g)} aria-pressed={goal === g}
                className={cn("rounded-full border px-3.5 py-2 text-sm transition-colors", goal === g ? "border-accent bg-accent text-accent-fg" : "border-line text-muted hover:text-fg")}>
                {GOALS[g]}
              </button>
            ))}
          </div>
        </div>

        <AnimatePresence>
          {query && (
            <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={{ opacity: 0, height: 0 }} className="overflow-hidden">
              <div className="mt-6 flex items-center justify-between rounded-card border border-accent/50 bg-accent/10 px-5 py-4">
                <p className="text-sm">Suggested for <span className="font-mono text-accent-2">"{query}"</span>{matched && matched.size === 0 && " — no direct match yet; our team will tell you what fits."}</p>
                <button onClick={() => setQuery("")} aria-label="Clear suggestion" className="grid size-8 place-items-center rounded-full hover:bg-fg/10"><X className="size-4" /></button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        <motion.div layout className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <AnimatePresence mode="popLayout">
            {list.map((o) => <OfferingCard key={o.id} o={o} suggested={!!matched?.has(o.id)} dim={!!matched && matched.size > 0 && !matched.has(o.id)} />)}
          </AnimatePresence>
        </motion.div>
      </LayoutGroup>
      <p className="mt-10 text-center text-muted">Can't find it? <button onClick={() => setPaletteOpen(true)} className="text-fg underline underline-offset-4 hover:text-accent-2">Tell us what you need →</button></p>
    </div>
  );
}
```

### 7.5 `src/components/marketplace/StackBuilder.tsx` — the cart-assembly demo

```tsx
import { useEffect, useRef, useState } from "react";
import { motion, AnimatePresence, useInView, useReducedMotion } from "framer-motion";
import { AISLES, OFFERINGS, type Offering } from "@/content/offerings";
import { cn } from "@/lib/cn";

type Scene = { goal: string; picks: { id: string; why: string }[] };
const SCENES: Scene[] = [
  { goal: "I'm opening a café in Raipur and need regulars", picks: [
    { id: "website-builder", why: "A site with your menu, live in minutes" },
    { id: "seo-geo-aeo", why: "Show up for 'cafés near me' and in AI answers" },
    { id: "meta-ads", why: "Reels that bring the first 500 visitors" },
    { id: "hosting", why: "Fast and always up on launch weekend" } ] },
  { goal: "We're a B2B SaaS and need qualified demos", picks: [
    { id: "linkedin-ads", why: "Reach heads of ops at target accounts" },
    { id: "google-ads", why: "Capture high-intent 'software for…' searches" },
    { id: "website-care", why: "Faster pages, better demo conversion" },
    { id: "blizad-hub", why: "Every lead replied to quickly" } ] },
  { goal: "I have a marketplace idea and need an MVP", picks: [
    { id: "web-apps", why: "Production MVP with payments and admin" },
    { id: "hosting", why: "Scales from 10 to 10,000 users" },
    { id: "growth-audit", why: "Launch checklist before you go live" },
    { id: "meta-ads", why: "First buyers and sellers on day one" } ] },
];
const byId = (id: string) => OFFERINGS.find((o) => o.id === id) as Offering;

export function StackBuilder() {
  const ref = useRef<HTMLDivElement>(null);
  const inView = useInView(ref, { margin: "-15% 0px" });
  const reduce = useReducedMotion();
  const [s, setS] = useState(0);
  const [typed, setTyped] = useState("");
  const [count, setCount] = useState(0);
  const [reading, setReading] = useState(false);
  const scene = SCENES[s];

  useEffect(() => {
    if (reduce) { setTyped(scene.goal); setCount(scene.picks.length); return; }
    if (!inView) return;
    const timers: number[] = []; const at = (ms: number, f: () => void) => timers.push(window.setTimeout(f, ms));
    setTyped(""); setCount(0); setReading(false);
    const per = 30;
    for (let k = 1; k <= scene.goal.length; k++) at(k * per, () => setTyped(scene.goal.slice(0, k)));
    const t0 = scene.goal.length * per + 200;
    at(t0, () => setReading(true));
    scene.picks.forEach((_, i) => at(t0 + 900 + i * 550, () => { setReading(false); setCount(i + 1); }));
    at(t0 + 900 + scene.picks.length * 550 + 3200, () => setS((n) => (n + 1) % SCENES.length));
    return () => timers.forEach(clearTimeout);
  }, [s, inView, reduce, scene]);

  const shown = scene.picks.slice(0, count).map((p) => ({ ...p, o: byId(p.id) }));
  const aisles = new Set(shown.map((x) => x.o.aisle)).size;

  return (
    <div ref={ref} className="grid gap-6 lg:grid-cols-12">
      <div className="rounded-card border border-line bg-elev p-6 lg:col-span-5">
        <p className="eyebrow text-subtle">Your goal</p>
        <p className="mt-4 min-h-[4.5rem] font-mono text-lg text-fg"><span className="text-accent-2">›</span> {typed}<span className="ml-0.5 inline-block h-5 w-2 translate-y-1 bg-spark animate-[pulse-dot_0.9s_steps(1)_infinite]" /></p>
        <AnimatePresence>{reading && <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="mt-4 font-mono text-sm text-muted">Reading your goal…</motion.p>}</AnimatePresence>
        <div className="mt-8 flex gap-2">{SCENES.map((_, i) => <span key={i} className={cn("h-1 rounded-full transition-all duration-500", i === s ? "w-10 bg-spark" : "w-5 bg-line-strong")} />)}</div>
      </div>
      <div className="rounded-card border border-line-strong bg-elev p-2 lg:col-span-7">
        <ul className="min-h-[320px]">
          <AnimatePresence initial={false}>
            {shown.map(({ o, why }) => (
              <motion.li key={s + o.id} layout initial={{ opacity: 0, x: 40 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
                className="flex items-center gap-4 border-b border-line px-4 py-4 last:border-0">
                <span className={cn("size-2.5 shrink-0 rounded-full", AISLES[o.aisle].stripe)} />
                <div className="flex-1"><p className="font-medium">{o.name}</p><p className="text-sm text-muted">{why}</p></div>
                <span className={cn("eyebrow hidden sm:block", AISLES[o.aisle].text)}>{AISLES[o.aisle].label}</span>
              </motion.li>
            ))}
          </AnimatePresence>
        </ul>
        <div className="flex items-center justify-between rounded-md bg-fg/5 px-4 py-3 font-mono text-sm">
          <span>{count} offering{count === 1 ? "" : "s"} · {aisles} aisle{aisles === 1 ? "" : "s"} · one team</span>
          <span className={cn("size-2 rounded-full", count === scene.picks.length ? "bg-spark" : "bg-line-strong")} />
        </div>
      </div>
    </div>
  );
}
```
The "why" lines describe what each offering does for a sample goal. They must not promise results ("500 visitors" is framed as an aim; if the founders prefer, change it to "Reels that bring your first visitors").

### 7.6 Page assembly (`src/pages/Home.tsx`)

```tsx
import { MarketplaceProvider } from "@/components/marketplace/store";
import { AskPalette } from "@/components/marketplace/AskPalette";
// … section imports
export default function Home() {
  return (
    <MarketplaceProvider>
      <AnnouncementBar /><Nav />            {/* Nav's Ask button calls setPaletteOpen(true) */}
      <main>
        <HeroAisles />                     {/* §6.1 */}
        <OfferingMarquee />                {/* §6.2 */}
        <ProofNumbers />                   {/* §6.3 */}
        <section id="marketplace">…<MarketplaceShelf /></section> {/* §6.4 */}
        <StackSection />                   {/* §6.5 */}
        <ToolsSpotlight />                 {/* §6.6 uses BuildStage from the appendix */}
        <Manifesto />                      {/* §6.7 surface="accent" */}
        <ShippedGallery />                 {/* §6.8 */}
        <HowItWorks />                     {/* §6.9 */}
        <Founders />                       {/* §6.10 */}
        <Faq />                            {/* §6.11 */}
        <FinalCta />                       {/* §6.12 */}
      </main>
      <Footer />                           {/* §6.13 */}
      <AskPalette />
    </MarketplaceProvider>
  );
}
```

---

## 8. Adapting skill-pack components to Vite

1. Delete every `"use client";`.
2. `next/link` → `<a href>` (anchors) or react-router `Link to`.
3. `usePathname()` → `useLocation().pathname`.
4. No `next/font`: fonts come from `index.html` (§4.1) + `--ff-*` variables.
5. Alias `@` → `src` in `vite.config.ts` and `tsconfig`.
6. Tailwind v4: `npm i tailwindcss @tailwindcss/vite`, add `tailwindcss()` to plugins, put `@import "tailwindcss";` at the top of `src/index.css`.
7. Env vars: `VITE_BUILDER_URL`, `VITE_WHATSAPP_URL`, `VITE_AUDIT_ENDPOINT`.
8. `cn` = plain `clsx` (no tailwind-merge).

---

## 9. Motion rules

- Tempos: hover 300ms · reveal 900ms · hero 1.1s · filter/layout 450ms · theme morph 700ms. Easing `[0.22, 1, 0.36, 1]` everywhere.
- Only one looping demo animates at a time (StackBuilder, BuildStage). Both are `useInView`-gated.
- Lenis smooth scroll on desktop, off on touch.
- **GlobalCursor (I-5) site-wide** on fine pointers: `data-cursor="Explore"` on aisle words and split-scene links, `"Open"` on offering cards and RippleMedia, `"View"` in the Shipped gallery, `"Drag"` on the horizontal track.
- **RollText (I-6)** on nav links, footer links and every Button label. **Scramble (I-11)** on eyebrows on hover.
- The 3D bolt uses damped motion only (no springs that overshoot); it pauses when no `[data-3d]` section is visible.
- Magnetic: the hero badge, the "Start a project" buttons, and the final CTA.
- Reduced motion: words render in place, demos show their final state, marquees stop, no parallax.

---

## 10. SEO & meta

```html
<title>Blizad — The growth marketplace for marketing, tech and tools</title>
<meta name="description" content="Hire Blizad for Meta, Google and LinkedIn ads, SEO, GEO and AEO; commission websites, web apps and hosting; or use our tools like the Blizad Website Builder. One marketplace, built for momentum.">
<meta property="og:title" content="Blizad — Marketing. Tech. Tools.">
<meta property="og:description" content="One marketplace for everything your business needs to grow online.">
<meta property="og:image" content="/og.png"> <!-- 1200×630: near-black, MARKETING. TECH. TOOLS. in Clash Display, periods in blue/white/spark -->
<meta name="theme-color" content="#07070A">
```
- One `h1` (the aisle headline, with its accessible label).
- JSON-LD: `Organization` (Blizad Digital Private Limited, Raipur), plus an `OfferCatalog` of the offerings (names + descriptions; prices only when confirmed).
- Local keywords ("digital marketing agency in Raipur") live on `/marketing` and the footer address, not the hero.

---

## 11. Facts to confirm before publishing (founders)

Store each one as `{ value, confirmed }` in `site.ts` / `offerings.ts`. Unconfirmed items do not render. In dev mode, outline them in red.

| Item | Where |
|---|---|
| Status of each tool (Website Builder beta? Growth Audit live? Hub in development?) | Announcement, shelf badges, Tools spotlight |
| Prices or "from" prices per offering | Shelf cards, JSON-LD |
| ETAs per offering | Shelf cards, Stack Builder |
| "Taking projects for December" | Hero, nav |
| ₹13 Cr+ / ₹5 Cr+ / ₹1 Cr+ / 50+ and the footnote wording | Proof numbers |
| "Reply in under a minute" (Hub) | Tools spotlight |
| FAQ answers (ownership, guarantees, pricing model, start time) | FAQ |
| Real testimonials with permission | Only if available |
| Founder photos | Founders (else monogram tiles) |
| Product screenshots (TuneFry, My Life Choices, SCDM) | Shipped gallery |

---

## 12. Acceptance checklist

**Extraordinary**
- [ ] At 1440px, the first screen is dominated by **MARKETING. TECH. TOOLS.**, with the Ask bar and the rotating badge. Nothing else competes.
- [ ] Hovering each aisle word fans out 3 real offering cards while the other words dim; clicking scrolls to the shelf with that aisle selected.
- [ ] Typing "leads from instagram" in Ask → shelf scrolls into view with Meta Ads suggested and non-matches dimmed.
- [ ] ⌘K / Ctrl+K opens the palette from anywhere; Esc closes it.
- [ ] Stack Builder visibly assembles a 4-item stack within 6 seconds of scrolling into view.
- [ ] The Blitz Blue manifesto feels like a "drop": full-bleed, glowing bolt, scroll-lit text.

**Immersive layer (§3B)**
- [ ] First visit: preloader counts 000→100, the bolt stroke draws, a spark flash, the curtain wipes up — total ≤ 2.2s. Second visit in the same session: no preloader.
- [ ] The 3D glass bolt refracts the electric field, tilts toward the cursor and tints on aisle hover.
- [ ] Split scene: scrolling splits the bolt into three shards that land centred above the Marketing / Tech / Tools columns at 1280, 1440 and 1920px.
- [ ] Manifesto: the bolt reassembles, and the whole page fades to Blitz Blue and back (no hard block edges).
- [ ] Footer: the bolt spins small above the proximity wordmark.
- [ ] GPU idles: with DevTools Performance open, no WebGL frames render while the marketplace shelf fills the screen.
- [ ] Tier `lite` (390px mobile) renders the bolt without transmission and without the split; tier `off` (reduced motion) shows BoltFallback and no canvas at all.
- [ ] Custom cursor states work; native cursor returns on touch devices and in inputs.

**Craft**
- [ ] Fonts: only Clash Display / General Sans / JetBrains Mono (demo fonts only inside the Build Stage).
- [ ] Colours: tokens only; aisle colours exactly as in §4.3; no purple, no default Tailwind palette.
- [ ] No drop shadows on dark cards except the suggested-card ring and the Build Stage glow.
- [ ] Grep finds no: "Illustrative", "Placeholder", "to be added", "Portrait coming", "lorem", or banned words (§2).

**Responsive** (check each): 360 · 390 · 768 · 820 · 1024 · 1280 · 1440 · 1920
- [ ] No horizontal scroll; aisle words never overflow; no word-per-line wrapping; the hero stacks under 1024px.
- [ ] Shelf filters wrap cleanly; cards stay readable at 1 column.
- [ ] The Ask bar button stays visible at 360px.

**Accessibility & performance**
- [ ] Contrast: body ≥ 4.5:1 (muted 7.2:1, subtle 5.0:1), white on Blitz Blue 5.9:1, `--accent-2` text 7.1:1.
- [ ] Keyboard: nav → aisle words (focus shows the fan) → Ask → tabs → chips → cards → CTAs; visible focus rings.
- [ ] The palette is a proper dialog (focus moves in; Esc closes); the tablist has roles; demos have a text alternative.
- [ ] Reduced motion honoured.
- [ ] Lighthouse mobile: Performance ≥ 90, Accessibility ≥ 95, Best Practices ≥ 95, SEO 100; LCP < 2.5s.

---

## 13. Phased build prompts (paste one at a time)

**Phase 1 — Foundation + data**
```text
Read §4, §7.1 and §8 of BLIZAD-REDESIGN-PROMPT.md and the attached 04-foundation.md.
Set up fonts, tokens (src/index.css, add --color-spark), Tailwind v4 via @tailwindcss/vite,
the "@" alias, the skill-pack primitives and motion helpers adapted to Vite, src/content/site.ts
(all copy from §6, with §11 facts as {value, confirmed:false}) and src/content/offerings.ts exactly
as in §7.1. Render a scratch page showing each primitive and every offering name. No console errors.
```

**Phase 2 — Nav, Ask, Hero**
```text
Build §6.0 (announcement + floating nav with the Marketplace mega panel), the Ask system from
§7.3 (store, AskBar, AskPalette with ⌘K), and the Aisle Hero §6.1 using AisleHeadline §7.2 and
RotatingBadge. Verify: hover fans at ≥1024px, chips under 1024px, no overflow at 1024/1280px
(adjust the word size per the note in §7.2), Ask submits to the shelf anchor.
Screenshots at 390px and 1440px.
```

**Phase 2.5 — The Immersive Layer**
```text
Read §3B completely. Install three, @react-three/fiber and @react-three/drei at versions that
match our React version (§3B.3). Build story.ts, Preloader, BoltFallback, ImmersiveLayer (lazy
ImmersiveCanvas), bolt.ts, ImmersiveCanvas, GlobalCursor, RollText, RippleMedia,
ProximityWordmark, WorldTint, the electric-fill and living-grain CSS, and wire them into Home
exactly as in §3B.8. Add data-3d attributes to the hero, split scene, manifesto and footer.
Verify all three tiers (full: desktop Chrome; lite: 390px emulation; off: reduced motion).
Confirm the canvas pauses when off-screen. Report with 3 screenshots (hero, split mid-scroll,
manifesto) and the Lighthouse mobile Performance score.
```

**Phase 3 — Marquee, Proof, Marketplace Shelf**
```text
Build §6.2, the SplitScene (§3B.5), §6.3 and §6.4 with MarketplaceShelf from §7.4. Test: aisle tabs, goal chips, the
query banner from Ask, layout animations when filtering, unconfirmed price → "Custom quote",
unconfirmed status → no badge.
```

**Phase 4 — Stack Builder, Tools spotlight, Manifesto**
```text
Build §6.5 (StackBuilder §7.5), §6.6 (Tools spotlight using BuildStage, MiniSite and themes from
Appendix A) and §6.7 (surface="accent", clip-path wipe, scroll-lit text, glowing bolt with
pointer parallax). Only one looping demo may run at a time (useInView gating).
```

**Phase 5 — Shipped, How, Founders, FAQ, Final CTA, Footer**
```text
Build §6.8 to §6.13. Reuse the existing product screenshots and copy for TuneFry, My Life
Choices and SCDM Accelerator. Founders use monogram tiles unless photos exist. Remove every section
listed under "Remove from the current homepage" in §5; create /marketing, /tech and /tools
routes that hold the deeper agency content.
```

**Phase 6 — Polish & QA**
```text
Go through §12 line by line and fix every failure. Run Lighthouse (mobile) and paste scores.
Grep for banned and placeholder strings. Test keyboard, ⌘K, and reduced motion. Final report:
what changed, screenshots at 390 and 1440px, Lighthouse scores, and the §11 facts still unconfirmed.
```

---

## Appendix A — Website Builder demo components (for the Tools spotlight)

Use these for §6.6. The fictional sample businesses inside the demo are illustrations of the tool's output; never use real company names in them.

### A.1 `src/components/demo/themes.ts` — mini-site design systems (shared by Build Stage, Style Switcher, Edit demo, marquee)

```ts
export type MiniTheme = {
  id: string; label: string; blurb: string;
  bg: string; surface: string; fg: string; muted: string; accent: string; accentFg: string;
  radius: string; btnRadius: string;
  display: string; displayWeight: number; tracking: string; upper: boolean;
  emFont?: string; emItalic?: boolean;
};

export const THEMES: Record<string, MiniTheme> = {
  electric:  { id: "electric",  label: "Electric",  blurb: "Near-black, one electric accent. For agencies, SaaS and startups.",
    bg: "#0B0B0C", surface: "#16161A", fg: "#F4F4F2", muted: "#A1A1A6", accent: "#C8F135", accentFg: "#0B0B0C",
    radius: "16px", btnRadius: "999px", display: "'Space Grotesk'", displayWeight: 700, tracking: "-0.04em", upper: false },
  cinematic: { id: "cinematic", label: "Cinematic", blurb: "Moody, full-bleed, story-led. For cafés, hotels and creators.",
    bg: "#050505", surface: "#121212", fg: "#FFFFFF", muted: "#9A9A9A", accent: "#FF9F1C", accentFg: "#050505",
    radius: "6px", btnRadius: "999px", display: "'Inter Tight'", displayWeight: 800, tracking: "-0.03em", upper: false },
  raw:       { id: "raw",       label: "Raw",       blurb: "Grid lines, mono labels, zero radius. For dev studios and gaming.",
    bg: "#000000", surface: "#0E0E0E", fg: "#E8E8E8", muted: "#8A8A8A", accent: "#FF4D00", accentFg: "#000000",
    radius: "0px", btnRadius: "0px", display: "'Space Grotesk'", displayWeight: 700, tracking: "-0.05em", upper: true, emFont: "'JetBrains Mono'" },
  loud:      { id: "loud",      label: "Loud",      blurb: "Giant condensed type, signal red. For gyms, events and bold brands.",
    bg: "#181713", surface: "#24221C", fg: "#F2EEE6", muted: "#A8A397", accent: "#FF3D2E", accentFg: "#181713",
    radius: "0px", btnRadius: "0px", display: "'Anton'", displayWeight: 400, tracking: "0em", upper: true },
  luxe:      { id: "luxe",      label: "Luxe",      blurb: "Serif, slow, sculptural. For jewellery, fine dining and law.",
    bg: "#070707", surface: "#121110", fg: "#EDE6DA", muted: "#9C9486", accent: "#C8642B", accentFg: "#070707",
    radius: "2px", btnRadius: "0px", display: "'Instrument Serif'", displayWeight: 400, tracking: "-0.02em", upper: false, emFont: "'Instrument Serif'", emItalic: true },
  future:    { id: "future",    label: "Future",    blurb: "Deep space, glowing light. For AI, fintech and deep tech.",
    bg: "#05060A", surface: "#0F1320", fg: "#EEF1F8", muted: "#8C93A6", accent: "#4DE1FF", accentFg: "#05060A",
    radius: "20px", btnRadius: "999px", display: "'Sora'", displayWeight: 600, tracking: "-0.035em", upper: false },
  editorial: { id: "editorial", label: "Editorial", blurb: "Warm paper, huge type, serif accents. For studios, wellness and DTC.",
    bg: "#F3F1EC", surface: "#FFFFFF", fg: "#111111", muted: "#5F5F5F", accent: "#FF4F1F", accentFg: "#FFFFFF",
    radius: "20px", btnRadius: "999px", display: "'Inter Tight'", displayWeight: 500, tracking: "-0.055em", upper: false, emFont: "'Instrument Serif'", emItalic: true },
  clean:     { id: "clean",     label: "Clean",     blurb: "Swiss grid, calm and clear. For clinics, consultants and B2B.",
    bg: "#FFFFFF", surface: "#F6F6F4", fg: "#0A0A0A", muted: "#5C5C5C", accent: "#0F766E", accentFg: "#FFFFFF",
    radius: "8px", btnRadius: "8px", display: "'Inter Tight'", displayWeight: 600, tracking: "-0.035em", upper: false },
};

/** Fonts used by mini-sites — load lazily when a demo scrolls into view. */
export const DEMO_FONTS_HREF =
  "https://fonts.googleapis.com/css2?family=Anton&family=Inter+Tight:wght@500;600;800&family=Instrument+Serif:ital@0;1&family=Sora:wght@600&family=Space+Grotesk:wght@700&display=swap";

export function loadFontsOnce(href: string, when: boolean) {
  // plain function (not a hook) — call it inside useEffect
  if (!when || typeof document === "undefined" || document.querySelector(`link[href="${href}"]`)) return;
  const l = document.createElement("link"); l.rel = "stylesheet"; l.href = href; document.head.appendChild(l);
}
```

### A.2 `src/components/demo/MiniSite.tsx` — the morphing mini website

```tsx
import { motion, AnimatePresence } from "framer-motion";
import type { MiniTheme } from "./themes";

export type MiniContent = {
  brand: string; links: string[]; eyebrow: string; headline: string; sub: string; cta: string;
  cards: { title: string; text: string }[];          // 3
  menu?: { name: string; price: string }[];          // optional extra block (Edit demo)
};
type State = "empty" | "skeleton" | "styled";

function Em({ text, t }: { text: string; t: MiniTheme }) {
  return (
    <>
      {text.split(/(\*[^*]+\*)/g).map((p, i) =>
        p.startsWith("*") ? (
          <span key={i} style={{ color: t.emItalic ? "inherit" : t.accent, fontFamily: t.emFont ?? "inherit", fontStyle: t.emItalic ? "italic" : "normal" }}>{p.slice(1, -1)}</span>
        ) : <span key={i}>{p}</span>
      )}
    </>
  );
}

const T = "transition-[background-color,color,border-color,border-radius,letter-spacing] duration-700 ease-[cubic-bezier(.22,1,.36,1)]";

export function MiniSite({ theme: t, content: c, state = "styled", className = "" }: { theme: MiniTheme; content: MiniContent; state?: State; className?: string }) {
  const styled = state === "styled";
  // skeleton bar — tinted from the theme's text colour so it shows on light AND dark themes
  const block = (w: string, h: string) => <div className="rounded-md" style={{ width: w, height: h, background: "color-mix(in oklab, currentColor 12%, transparent)" }} />;
  return (
    <div className={`relative size-full overflow-hidden ${T} ${className}`} style={{ background: t.bg, color: t.fg, fontFamily: "'General Sans', sans-serif", containerType: "inline-size" }}>
      {/* nav */}
      <div className={`flex items-center justify-between border-b px-[5cqw] py-[2.4cqw] ${T}`} style={{ borderColor: `color-mix(in oklab, ${t.fg} 12%, transparent)` }}>
        {styled ? <span className={T} style={{ fontFamily: t.display, fontWeight: t.displayWeight, fontSize: "2.4cqw", letterSpacing: t.tracking, textTransform: t.upper ? "uppercase" : "none" }}>{c.brand}</span> : block("14cqw", "2cqw")}
        <div className="flex items-center gap-[2.5cqw]">
          {c.links.map((l) => styled ? <span key={l} style={{ fontSize: "1.4cqw", color: t.muted }}>{l}</span> : <div key={l}>{block("7cqw", "1.4cqw")}</div>)}
          <span className={T} style={{ background: styled ? t.accent : "transparent", color: t.accentFg, borderRadius: t.btnRadius, padding: "0.9cqw 2cqw", fontSize: "1.4cqw", fontWeight: 600 }}>{styled ? c.cta : block("9cqw", "1.6cqw")}</span>
        </div>
      </div>

      {/* hero */}
      <div className="px-[5cqw] pt-[6cqw]">
        <AnimatePresence mode="wait">
          {state === "empty" ? null : styled ? (
            <motion.div key={`s-${c.headline}`} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}>
              <p style={{ fontFamily: "'JetBrains Mono', monospace", fontSize: "1.2cqw", letterSpacing: "0.14em", textTransform: "uppercase", color: t.accent }}>{c.eyebrow}</p>
              <h3 className={T} style={{ marginTop: "1.6cqw", fontFamily: t.display, fontWeight: t.displayWeight, letterSpacing: t.tracking, lineHeight: 0.95, fontSize: t.upper ? "8cqw" : "7cqw", textTransform: t.upper ? "uppercase" : "none", maxWidth: "70cqw" }}>
                <Em text={c.headline} t={t} />
              </h3>
              <p style={{ marginTop: "2cqw", fontSize: "1.7cqw", lineHeight: 1.5, color: t.muted, maxWidth: "48cqw" }}>{c.sub}</p>
              <span className={`mt-[3cqw] inline-block ${T}`} style={{ background: t.accent, color: t.accentFg, borderRadius: t.btnRadius, padding: "1.4cqw 3cqw", fontSize: "1.6cqw", fontWeight: 600 }}>{c.cta} →</span>
            </motion.div>
          ) : (
            <motion.div key="sk" className="space-y-[1.6cqw]" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              {block("18cqw", "1.4cqw")}{block("62cqw", "5cqw")}{block("44cqw", "5cqw")}{block("40cqw", "1.6cqw")}{block("14cqw", "3.6cqw")}
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* cards or menu */}
      <div className="absolute inset-x-[5cqw] bottom-[4cqw] grid grid-cols-3 gap-[2cqw]">
        {(c.menu && styled ? c.menu.slice(0, 3).map((m) => ({ title: m.name, text: m.price })) : c.cards).map((card, i) => (
          <motion.div
            key={card.title + i}
            initial={{ opacity: 0, y: 16 }} animate={{ opacity: state === "empty" ? 0 : 1, y: 0 }} transition={{ delay: 0.1 + i * 0.08, duration: 0.6 }}
            className={T}
            style={{ background: t.surface, borderRadius: t.radius, padding: "2cqw", border: `1px solid color-mix(in oklab, ${t.fg} 10%, transparent)` }}
          >
            {styled ? (
              <>
                <p style={{ fontFamily: t.display, fontWeight: t.displayWeight, fontSize: "1.8cqw", textTransform: t.upper ? "uppercase" : "none" }}>{card.title}</p>
                <p style={{ fontSize: "1.25cqw", color: t.muted, marginTop: "0.6cqw" }}>{card.text}</p>
              </>
            ) : <div className="space-y-[0.8cqw]">{block("60%", "1.6cqw")}{block("90%", "1.1cqw")}</div>}
          </motion.div>
        ))}
      </div>
    </div>
  );
}
```
(Sizes use container query units `cqw`, so the mini-site scales perfectly from a 280px thumbnail to a full-width stage.)

### A.3 `src/components/demo/BuildStage.tsx` — the Website Builder's live build loop (Tools spotlight)

```tsx
import { useEffect, useRef, useState } from "react";
import { motion, AnimatePresence, useInView, useReducedMotion } from "framer-motion";
import { MiniSite, type MiniContent } from "./MiniSite";
import { THEMES, DEMO_FONTS_HREF, loadFontsOnce } from "./themes";

type Scene = { prompt: string; slug: string; themeId: keyof typeof THEMES; chips: string[]; content: MiniContent };

export const SCENES: Scene[] = [
  { prompt: "A rooftop cocktail bar in Raipur, moody, live DJ on weekends", slug: "skyline", themeId: "cinematic",
    chips: ["Industry · Bar", "Style · Cinematic", "Sections · 8"],
    content: { brand: "Skyline", links: ["Menu", "Events", "Visit"], eyebrow: "Raipur · Level 12", headline: "Raipur, *after dark*.", sub: "Signature cocktails, city views and DJs every weekend.", cta: "Book a table",
      cards: [{ title: "Signatures", text: "12 house cocktails" }, { title: "Weekends", text: "Live DJ sets" }, { title: "Private", text: "Book the deck" }] } },
  { prompt: "A family dental clinic in Pune, calm and trustworthy", slug: "smilestudio", themeId: "clean",
    chips: ["Industry · Clinic", "Style · Clean", "Sections · 7"],
    content: { brand: "Smile Studio", links: ["Treatments", "Doctors", "Visit"], eyebrow: "Koregaon Park, Pune", headline: "Same-week visits. *Zero drama.*", sub: "Family dentistry with transparent pricing and gentle care.", cta: "Book a visit",
      cards: [{ title: "Check-ups", text: "From 30 minutes" }, { title: "Aligners", text: "Free consult" }, { title: "Kids", text: "Gentle first visits" }] } },
  { prompt: "A skincare brand for sensitive skin, minimal and warm", slug: "kaya", themeId: "editorial",
    chips: ["Industry · DTC", "Style · Editorial", "Sections · 9"],
    content: { brand: "Kaya Botanics", links: ["Shop", "Ritual", "Journal"], eyebrow: "Small-batch skincare", headline: "Skin care with a *point of view*.", sub: "Five ingredients or fewer. Made for skin that reacts.", cta: "Shop the ritual",
      cards: [{ title: "Cleanse", text: "Oat milk wash" }, { title: "Calm", text: "Cica serum" }, { title: "Seal", text: "Barrier balm" }] } },
  { prompt: "A gym that trains athletes, loud and intense", slug: "forge", themeId: "loud",
    chips: ["Industry · Fitness", "Style · Loud", "Sections · 7"],
    content: { brand: "Forge", links: ["Classes", "Coaches", "Join"], eyebrow: "Open 5am — 11pm", headline: "Train *louder*.", sub: "Strength, conditioning and coaches who don't let you coast.", cta: "Join now",
      cards: [{ title: "Strength", text: "6 days a week" }, { title: "HIIT", text: "45-minute blocks" }, { title: "1:1", text: "Personal coaching" }] } },
  { prompt: "An AI tool that answers support tickets", slug: "relay", themeId: "future",
    chips: ["Industry · AI SaaS", "Style · Future", "Sections · 9"],
    content: { brand: "Relay", links: ["Product", "Pricing", "Docs"], eyebrow: "AI support agent", headline: "Support that *resolves* itself.", sub: "Answers 70% of tickets before a human opens them.", cta: "Start free",
      cards: [{ title: "Inbox", text: "Email, chat, WhatsApp" }, { title: "Learns", text: "From your docs" }, { title: "Hands off", text: "To humans, gracefully" }] } },
];

type Phase = "typing" | "thinking" | "skeleton" | "styled";

export function BuildStage({ className = "" }: { className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const inView = useInView(ref, { margin: "-10% 0px" });
  const reduce = useReducedMotion();
  const [s, setS] = useState(0);
  const [phase, setPhase] = useState<Phase>("typing");
  const [typed, setTyped] = useState("");
  const scene = SCENES[s];
  useEffect(() => { loadFontsOnce(DEMO_FONTS_HREF, inView); }, [inView]);

  useEffect(() => {
    if (reduce) { setTyped(scene.prompt); setPhase("styled"); return; }
    if (!inView) return;
    const timers: number[] = [];
    const at = (ms: number, fn: () => void) => timers.push(window.setTimeout(fn, ms));
    setPhase("typing"); setTyped("");
    const per = 32;
    for (let k = 1; k <= scene.prompt.length; k++) at(k * per, () => setTyped(scene.prompt.slice(0, k)));
    const t0 = scene.prompt.length * per + 250;
    at(t0, () => setPhase("thinking"));
    at(t0 + 1200, () => setPhase("skeleton"));
    at(t0 + 2100, () => setPhase("styled"));
    at(t0 + 6200, () => setS((n) => (n + 1) % SCENES.length));
    return () => timers.forEach(clearTimeout);
  }, [s, inView, reduce, scene.prompt]);

  return (
    <div ref={ref} className={`relative overflow-hidden rounded-card border border-line-strong bg-elev shadow-[0_40px_120px_-40px_rgb(43_75_255/0.45)] ${className}`}>
      {/* browser chrome */}
      <div className="flex items-center gap-3 border-b border-line px-4 py-3">
        <div className="flex gap-1.5">{[0, 1, 2].map((i) => <span key={i} className="size-2.5 rounded-full bg-fg/15" />)}</div>
        <div className="flex flex-1 items-center gap-2 truncate rounded-full bg-fg/5 px-3 py-1 font-mono text-xs text-muted">
          <span className={`size-1.5 rounded-full ${phase === "styled" ? "bg-[#3BD671]" : "bg-spark animate-[pulse-dot_1s_ease-in-out_infinite]"}`} />
          {scene.slug}.blizad.site
        </div>
      </div>
      {/* prompt line + thinking chips */}
      <div className="flex min-h-[76px] flex-col justify-center gap-2 border-b border-line px-4 py-3">
        <p className="font-mono text-[13px] text-fg/90"><span className="text-accent-2">›</span> {typed}{phase === "typing" && <span className="ml-0.5 inline-block h-4 w-[7px] translate-y-0.5 bg-spark animate-[pulse-dot_0.9s_steps(1)_infinite]" />}</p>
        <div className="flex flex-wrap gap-1.5">
          <AnimatePresence>
            {phase !== "typing" && scene.chips.map((c, i) => (
              <motion.span key={c} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ delay: i * 0.18 }}
                className="rounded-full border border-line bg-fg/5 px-2.5 py-1 font-mono text-[11px] text-muted">{c}</motion.span>
            ))}
          </AnimatePresence>
        </div>
      </div>
      {/* the site */}
      <div className="aspect-[16/11]">
        <MiniSite theme={THEMES[scene.themeId]} content={scene.content} state={phase === "styled" ? "styled" : phase === "skeleton" ? "skeleton" : "empty"} />
      </div>
      {/* progress */}
      <div className="absolute bottom-0 left-0 h-0.5 bg-spark transition-[width] duration-500" style={{ width: `${((s + (phase === "styled" ? 1 : 0.5)) / SCENES.length) * 100}%` }} />
    </div>
  );
}
```

> The claims inside the demo scenes (e.g. "Answers 70% of tickets") belong to *fictional sample businesses* in the demo. That's fine, but keep the brands clearly fictional and never use real company names.

### A.4 `src/components/demo/StyleSwitcher.tsx` (optional — e.g. on /tools/website-builder)

```tsx
import { useEffect, useRef, useState } from "react";
import { motion, useInView } from "framer-motion";
import { MiniSite, type MiniContent } from "./MiniSite";
import { THEMES, DEMO_FONTS_HREF, loadFontsOnce } from "./themes";
import { cn } from "@/lib/cn";

const ORDER = ["electric", "cinematic", "raw", "loud", "luxe", "future", "editorial", "clean"] as const;
const SAMPLE: MiniContent = {
  brand: "Northwind Coffee", links: ["Menu", "Roastery", "Visit"], eyebrow: "Roasted in small batches",
  headline: "Coffee worth *slowing down* for.", sub: "Single-origin beans, roasted every Tuesday, poured with care.", cta: "Order beans",
  cards: [{ title: "Espresso", text: "House blend, 18g" }, { title: "Pour-over", text: "Rotating origins" }, { title: "Beans", text: "Ships Thursdays" }],
};

export function StyleSwitcher() {
  const ref = useRef<HTMLDivElement>(null);
  const inView = useInView(ref, { margin: "-20% 0px" });
  const [i, setI] = useState(0);
  const [auto, setAuto] = useState(true);
  useEffect(() => { loadFontsOnce(DEMO_FONTS_HREF, inView); }, [inView]);
  useEffect(() => {
    if (!auto || !inView) return;
    const t = setInterval(() => setI((n) => (n + 1) % ORDER.length), 3500);
    return () => clearInterval(t);
  }, [auto, inView]);
  const theme = THEMES[ORDER[i]];
  return (
    <div ref={ref} onPointerEnter={() => setAuto(false)}>
      <div role="tablist" aria-label="Design styles" className="isolate mb-8 flex snap-x gap-1 overflow-x-auto rounded-full border border-line bg-elev p-1 md:mx-auto md:w-fit">
        {ORDER.map((id, k) => (
          <button key={id} role="tab" aria-selected={k === i} onClick={() => { setI(k); setAuto(false); }}
            className={cn("relative shrink-0 snap-start rounded-full px-4 py-2.5 text-sm transition-colors", k === i ? "text-accent-fg" : "text-muted hover:text-fg")}>
            {k === i && <motion.span layoutId="style-pill" className="absolute inset-0 -z-10 rounded-full bg-accent" transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }} />}
            {THEMES[id].label}
          </button>
        ))}
      </div>
      <div className="overflow-hidden rounded-card border border-line-strong">
        <div className="aspect-[4/5] sm:aspect-[16/10] lg:aspect-[16/9]"><MiniSite theme={theme} content={SAMPLE} /></div>
      </div>
      <p className="mt-5 text-center text-muted"><span className="font-medium text-fg">{theme.label}</span> — {theme.blurb}</p>
    </div>
  );
}
```
