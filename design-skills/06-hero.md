# 06 — Hero Library (10 variants)

The hero is 70% of the first impression. Every variant here has: **one focal element**, **oversized type**, **one primary CTA**, and **an entrance choreography** (nothing just "appears").

Common imports (assumed in every snippet):

```tsx
"use client";
import { useRef } from "react";
import { motion, useScroll, useTransform } from "framer-motion";
import { Section, Container, Heading, Eyebrow, Button, Media, Emphasis } from "@/components/ui/primitives";
import { Reveal, SplitWords, Marquee, TextCycle, Magnetic, Stagger, StaggerItem } from "@/components/ui/motion";
import { RotatingBadge, Orb, StatusDot } from "@/components/ui/extras";
import type { SectionProps, ImageSlot, CTA } from "@/lib/types";
const EASE = [0.22, 1, 0.36, 1] as const;
```

**Hero rules**
- Headline ≤ 9 words (≤ 4 for HERO-03 lines). 1–2 `*emphasis*` words max.
- Lead ≤ 28 words. One primary CTA, optional secondary.
- Top padding clears the nav: `pt-36 md:pt-44` (navs are fixed).
- Heroes are always `surface="base"`.
- Entrance order: eyebrow (0s) → headline words (0.1s, stagger 0.06) → lead (0.5s) → CTAs (0.65s) → proof/visual (0.8s).

---

## HERO-01 · Statement Center
**Inspired by:** UnFoldMart hero (accent mono eyebrow, huge centred statement, short paragraph, pill CTA + secondary, Clutch-style proof).
**Archetypes:** A, F, H. **Best for:** agencies, SaaS, B2B, education.

```tsx
export type HeroStatementContent = {
  eyebrow: string;                       // "UNFOLD — BRANDING · WEB · SEO"
  headline: string;                      // "Branding, websites and *AI search* for brands that grow"
  lead: string;
  primary: CTA; secondary?: CTA;
  proof?: { rating?: string; label: string; avatars?: ImageSlot[] }; // "4.9", "rated on Clutch by 250+ brands"
};

export function HeroStatement({ content }: SectionProps<HeroStatementContent>) {
  return (
    <Section bleed className="overflow-hidden pb-24 pt-36 md:pb-32 md:pt-48">
      <div aria-hidden className="glow-top pointer-events-none absolute inset-x-0 top-0 h-[70vh]" />
      <div aria-hidden className="grid-lines fade-mask-b pointer-events-none absolute inset-0 opacity-40 [mask-image:radial-gradient(60%_60%_at_50%_30%,#000,transparent)]" />
      <Container className="relative flex flex-col items-center text-center">
        <Reveal><p className="eyebrow text-accent">{content.eyebrow}</p></Reveal>
        <SplitWords text={content.headline} animateOnMount delay={0.1} className="display text-hero mt-6 max-w-[14ch] md:max-w-[16ch]" />
        <Reveal delay={0.5}><p className="text-lead mt-8 max-w-2xl text-muted">{content.lead}</p></Reveal>
        <Reveal delay={0.65} className="mt-10 flex flex-wrap items-center justify-center gap-3">
          <Button href={content.primary.href} size="lg">{content.primary.label}</Button>
          {content.secondary && <Button href={content.secondary.href} size="lg" variant="secondary" arrow={false}>{content.secondary.label}</Button>}
        </Reveal>
        {content.proof && (
          <Reveal delay={0.8} className="mt-12 flex items-center gap-4 text-sm text-muted">
            {content.proof.avatars && (
              <div className="flex -space-x-3">
                {content.proof.avatars.slice(0, 4).map((a, i) => <Media key={i} image={a} ratio="1/1" className="size-9 rounded-full! border-2 border-bg" />)}
              </div>
            )}
            {content.proof.rating && <span className="display text-2xl text-fg">{content.proof.rating}</span>}
            <span className="max-w-[22ch] text-left leading-snug">{content.proof.label}</span>
          </Reveal>
        )}
      </Container>
    </Section>
  );
}
```

---

## HERO-02 · Cinematic Video + Statement
**Inspired by:** AJ Marketing (full-screen video, wordmark blurs in from heavy blur, then a white statement section with the key word in accent, a keyword list in orange, and a rotating "Contact us" badge).
**Archetypes:** B, E, D. **Best for:** creators, hospitality, marketing agencies with footage, fashion, events.
**No video?** Pass only `poster` → slow Ken-Burns zoom on the image.

```tsx
export type HeroCinematicContent = {
  video_src?: string;                    // mp4/webm URL from the user ONLY — never invent
  poster: ImageSlot;
  wordmark: string;                      // big centred brand mark, e.g. "#AJ"
  statement: {
    headline: string;                    // "Solving your marketing challenges in the *Asia-Pacific*."
    lead: string;
    keywords_intro?: string;             // "We deliver authentic stories in:"
    keywords?: string[];                 // ["Singapore","Japan","Korea", ...] → rendered in accent-2
    badge_text?: string;                 // "CONTACT US • CONTACT US • "
    cta: CTA;
  };
};

export function HeroCinematic({ content }: SectionProps<HeroCinematicContent>) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end start"] });
  const scale = useTransform(scrollYProgress, [0, 1], [1, 1.15]);
  const dim = useTransform(scrollYProgress, [0, 1], [0.35, 0.85]);
  const s = content.statement;
  return (
    <>
      <section ref={ref} className="relative h-[100svh] min-h-[600px] overflow-hidden">
        <motion.div style={{ scale }} className="absolute inset-0">
          {content.video_src ? (
            <video className="size-full object-cover" src={content.video_src} poster={content.poster.src} autoPlay muted loop playsInline aria-hidden />
          ) : (
            <div className="size-full animate-[ken-burns_22s_ease-in-out_infinite_alternate]"><Media image={content.poster} rounded={false} className="size-full" ratio="auto" priority /></div>
          )}
        </motion.div>
        <motion.div style={{ opacity: dim }} className="absolute inset-0 bg-black" />
        <div className="grain absolute inset-0" />
        <div className="relative grid h-full place-items-center">
          <motion.h1
            initial={{ opacity: 0, filter: "blur(28px)", scale: 1.12 }}
            animate={{ opacity: 1, filter: "blur(0px)", scale: 1 }}
            transition={{ duration: 2.2, ease: EASE, delay: 0.2 }}
            className="display text-mega text-white"
          >
            {content.wordmark}
          </motion.h1>
        </div>
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 2 }} className="absolute bottom-8 left-1/2 -translate-x-1/2 eyebrow text-white/70">
          Scroll
          <span className="mx-auto mt-3 block h-10 w-px origin-top animate-[pulse-dot_1.8s_ease-in-out_infinite] bg-white/60" />
        </motion.div>
      </section>

      <Section surface="inverse" className="overflow-hidden">
        <Container className="relative grid gap-12 lg:grid-cols-12">
          <div className="lg:col-span-9">
            <SplitWords as="h2" text={s.headline} className="display text-hero" stagger={0.05} />
            <Reveal delay={0.3}><p className="text-lead mt-10 max-w-2xl text-muted">{s.lead}</p></Reveal>
            {s.keywords && (
              <Reveal delay={0.45} className="mt-8 max-w-3xl">
                {s.keywords_intro && <p className="text-lead">{s.keywords_intro}</p>}
                <p className="text-lead mt-2 font-semibold text-accent-2">{s.keywords.join(", ")}.</p>
              </Reveal>
            )}
            <Reveal delay={0.6} className="mt-10"><Button href={s.cta.href} variant="invert" size="lg">{s.cta.label}</Button></Reveal>
          </div>
          <div className="flex items-start justify-end lg:col-span-3">
            <RotatingBadge text={s.badge_text} href={s.cta.href} wobbly size={170} />
          </div>
        </Container>
      </Section>
    </>
  );
}
```

---

## HERO-03 · Mega Word Stack
**Inspired by:** BulletProof ("CREATE" filling the viewport), Studio Dumbar (massive type).
**Archetypes:** D, C, G. **Best for:** branding agencies, fitness, events, bold DTC.

```tsx
export type HeroMegaContent = {
  lines: string[];                       // 2–3 lines, ≤ 2 words each: ["Create", "desire", "through"]
  cycle_words: string[];                 // replaces the LAST line, cycling: ["disruption","culture","noise"]
  meta_left: string;                     // "Independent creative agency — London"
  meta_right: string;                    // "Est. 2014"
  lead: string;
  cta: CTA;
};

export function HeroMega({ content }: SectionProps<HeroMegaContent>) {
  return (
    <Section bleed className="flex min-h-[100svh] flex-col justify-between overflow-hidden pb-10 pt-28">
      <Container className="flex justify-between eyebrow text-muted">
        <span>{content.meta_left}</span><span>{content.meta_right}</span>
      </Container>
      <div className="px-[var(--gutter)]">
        <h1 className="display text-mega" aria-label={[...content.lines, content.cycle_words[0]].join(" ")}>
          {content.lines.map((l, i) => (
            <span key={i} className="block overflow-hidden" aria-hidden>
              <motion.span className="block" initial={{ y: "105%" }} animate={{ y: "0%" }} transition={{ duration: 1.1, ease: EASE, delay: 0.1 + i * 0.12 }}>{l}</motion.span>
            </span>
          ))}
          <span className="block overflow-hidden text-accent" aria-hidden>
            <motion.span className="block" initial={{ y: "105%" }} animate={{ y: "0%" }} transition={{ duration: 1.1, ease: EASE, delay: 0.1 + content.lines.length * 0.12 }}>
              <TextCycle words={content.cycle_words} interval={2400} />
            </motion.span>
          </span>
        </h1>
      </div>
      <Container className="grid items-end gap-8 md:grid-cols-12">
        <Reveal delay={0.8} className="md:col-span-5"><p className="text-lead text-muted">{content.lead}</p></Reveal>
        <Reveal delay={0.9} className="md:col-span-7 md:justify-self-end"><Magnetic><Button href={content.cta.href} size="lg">{content.cta.label}</Button></Magnetic></Reveal>
      </Container>
    </Section>
  );
}
```

---

## HERO-04 · Glow Orb
**Inspired by:** Halo Lab (a glowing light held in a dark blue space, headline below, three "team" columns at the bottom), Active Theory (immersive 3D feel).
**Archetypes:** F, A. **Best for:** AI, SaaS, fintech, deep tech.

```tsx
export type HeroOrbContent = {
  eyebrow?: string;
  headline: string;                      // "Support that *resolves* itself"
  lead: string;
  primary: CTA; secondary?: CTA;
  pillars: { title: string; text: string }[]; // exactly 3
};

export function HeroOrb({ content }: SectionProps<HeroOrbContent>) {
  return (
    <Section bleed className="relative min-h-[100svh] overflow-hidden pb-16 pt-32">
      <div aria-hidden className="dot-field absolute inset-0 opacity-40 [mask-image:radial-gradient(70%_60%_at_50%_40%,#000,transparent)]" />
      <div className="pointer-events-none absolute left-1/2 top-[8%] -translate-x-1/2">
        <motion.div initial={{ opacity: 0, scale: 0.8 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 2, ease: EASE }}>
          <Orb />
        </motion.div>
      </div>
      <Container className="relative flex min-h-[calc(100svh-12rem)] flex-col items-center justify-end text-center">
        {content.eyebrow && <Reveal delay={0.6}><span className="eyebrow rounded-full border border-line bg-fg/5 px-4 py-2 backdrop-blur">{content.eyebrow}</span></Reveal>}
        <SplitWords text={content.headline} animateOnMount delay={0.7} className="display text-hero mt-6 max-w-[15ch]" />
        <Reveal delay={1.1}><p className="text-lead mx-auto mt-6 max-w-xl text-muted">{content.lead}</p></Reveal>
        <Reveal delay={1.25} className="mt-9 flex flex-wrap justify-center gap-3">
          <Button href={content.primary.href} size="lg">{content.primary.label}</Button>
          {content.secondary && <Button href={content.secondary.href} size="lg" variant="secondary" arrow={false}>{content.secondary.label}</Button>}
        </Reveal>
        <Stagger className="mt-20 grid w-full gap-6 border-t border-line pt-8 text-left sm:grid-cols-3">
          {content.pillars.map((p) => (
            <StaggerItem key={p.title}>
              <p className="font-medium">{p.title}</p>
              <p className="mt-1 text-sm text-muted">{p.text}</p>
            </StaggerItem>
          ))}
        </Stagger>
      </Container>
    </Section>
  );
}
```

---

## HERO-05 · Split Editorial + Rotating Badge
**Inspired by:** AJ Marketing's statement block (headline + tall portrait image + rotating badge) and editorial studio layouts.
**Archetypes:** B, E, G, H. **Best for:** clinics, consultants, wellness, real estate, photographers — any business with one great photo.

```tsx
export type HeroSplitContent = {
  eyebrow: string;
  headline: string;
  lead: string;
  primary: CTA; secondary?: CTA;
  image: ImageSlot;                      // portrait 4:5
  badge_text?: string;
  ticker?: string[];                     // 4–8 short keywords for the bottom marquee
};

export function HeroSplit({ content }: SectionProps<HeroSplitContent>) {
  return (
    <Section bleed className="overflow-hidden pt-32 md:pt-40">
      <Container className="grid items-end gap-12 lg:grid-cols-12">
        <div className="pb-4 lg:col-span-7">
          <Reveal><Eyebrow>{content.eyebrow}</Eyebrow></Reveal>
          <SplitWords text={content.headline} animateOnMount delay={0.1} className="display text-hero mt-6" />
          <Reveal delay={0.5}><p className="text-lead mt-8 max-w-xl text-muted">{content.lead}</p></Reveal>
          <Reveal delay={0.65} className="mt-10 flex flex-wrap gap-3">
            <Button href={content.primary.href} size="lg">{content.primary.label}</Button>
            {content.secondary && <Button href={content.secondary.href} size="lg" variant="link" arrow={false}>{content.secondary.label}</Button>}
          </Reveal>
        </div>
        <div className="relative lg:col-span-5">
          <motion.div initial={{ clipPath: "inset(100% 0 0 0)" }} animate={{ clipPath: "inset(0% 0 0 0)" }} transition={{ duration: 1.4, ease: EASE, delay: 0.3 }}>
            <Media image={content.image} ratio="4/5" priority />
          </motion.div>
          {content.badge_text && (
            <div className="absolute -left-10 bottom-10 hidden md:block">
              <RotatingBadge text={content.badge_text} href={content.primary.href} className="rounded-full bg-bg" />
            </div>
          )}
        </div>
      </Container>
      {content.ticker && (
        <div className="mt-16 border-y border-line py-5">
          <Marquee duration={30}>
            {content.ticker.map((t) => (
              <span key={t} className="display flex items-center gap-12 text-h3 whitespace-nowrap">{t}<span className="size-2 rounded-full bg-accent" /></span>
            ))}
          </Marquee>
        </div>
      )}
    </Section>
  );
}
```

---

## HERO-06 · Card Fan (case-study arc)
**Inspired by:** UnFoldMart ("One team for your brand, packs, website and AI search." under an arc of tilted colourful case-study cards with big metrics like "5X", "200%", "15,000+").
**Archetypes:** A, F, D. **Best for:** agencies with results, SaaS with customer stories. Also usable as a body section (`WORK-04`).

```tsx
export type HeroCardFanContent = {
  eyebrow?: string;
  headline: string;                      // shown under the fan
  lead?: string;
  cta?: CTA;
  cards: { client: string; metric: string; label: string; image?: ImageSlot }[]; // 5–9 cards
};

export function HeroCardFan({ content }: SectionProps<HeroCardFanContent>) {
  const n = content.cards.length;
  return (
    <Section bleed className="overflow-hidden pb-24 pt-36 md:pt-44">
      {/* Desktop arc */}
      <div className="relative mx-auto hidden h-[440px] max-w-6xl md:block">
        {content.cards.map((c, i) => {
          const t = i - (n - 1) / 2;                 // -3 … 3
          const rotate = t * 7;
          const y = Math.abs(t) * Math.abs(t) * 14;  // parabola
          const x = t * 128;
          return (
            <motion.article
              key={c.client}
              /* Tailwind v4 -translate-x-1/2 uses the CSS `translate` property, so it composes with motion's transform */
              className="absolute top-10 w-[220px] -translate-x-1/2 origin-bottom cursor-pointer"
              style={{ left: `calc(50% + ${x}px)`, zIndex: 10 - Math.abs(Math.round(t)) }}
              initial={{ opacity: 0, y: 200, rotate: 0 }}
              animate={{ opacity: 1, y, rotate }}
              whileHover={{ y: y - 36, rotate: rotate * 0.6, scale: 1.06, zIndex: 20 }}
              transition={{ duration: 1.1, ease: EASE, delay: 0.2 + Math.abs(t) * 0.08 }}
            >
              <div className="relative overflow-hidden rounded-card border border-line shadow-[0_30px_60px_-20px_rgb(0_0_0/0.6)]">
                <Media image={c.image} ratio="3/4" rounded={false} />
                <div className="absolute inset-0 bg-gradient-to-t from-black/85 via-black/20 to-transparent" />
                <div className="absolute inset-x-0 bottom-0 p-5 text-white">
                  <p className="display text-5xl text-accent">{c.metric}</p>
                  <p className="mt-1 text-sm font-medium">{c.label}</p>
                  <p className="mt-3 eyebrow text-white/60">{c.client}</p>
                </div>
              </div>
            </motion.article>
          );
        })}
      </div>
      {/* Mobile: horizontal snap scroll */}
      <div className="flex snap-x snap-mandatory gap-4 overflow-x-auto px-[var(--gutter)] pb-4 md:hidden">
        {content.cards.map((c) => (
          <article key={c.client} className="relative w-[70vw] shrink-0 snap-center overflow-hidden rounded-card">
            <Media image={c.image} ratio="3/4" rounded={false} />
            <div className="absolute inset-0 bg-gradient-to-t from-black/85 to-transparent" />
            <div className="absolute inset-x-0 bottom-0 p-5 text-white">
              <p className="display text-5xl text-accent">{c.metric}</p><p className="text-sm">{c.label}</p>
            </div>
          </article>
        ))}
      </div>
      <Container className="mt-16 text-center">
        {content.eyebrow && <Reveal><p className="eyebrow text-accent">{content.eyebrow}</p></Reveal>}
        <SplitWords as="h1" text={content.headline} className="display text-h2 mx-auto mt-4 max-w-[18ch]" />
        {content.lead && <Reveal delay={0.3}><p className="text-lead mx-auto mt-6 max-w-xl text-muted">{content.lead}</p></Reveal>}
        {content.cta && <Reveal delay={0.45} className="mt-8"><Button href={content.cta.href} size="lg">{content.cta.label}</Button></Reveal>}
      </Container>
    </Section>
  );
}
```

---

## HERO-07 · Wireframe Terminal
**Inspired by:** basement.studio (pure black, white wireframe imagery, tiny mono status lines, uppercase statement, red accents).
**Archetypes:** C. **Best for:** dev studios, gaming, web3, hackathons.

```tsx
export type HeroTerminalContent = {
  label: string;                         // "[ BASEMENT ] DIGITAL STUDIO"
  headline: string;                      // "We make *cool* shit that performs"
  lines: string[];                       // 3–5 terminal lines: "> shipping 40+ launches / yr"
  image: ImageSlot;                      // wireframe / monochrome render
  cta: CTA;
  tags: string[];                        // ["WEB", "3D", "BRAND", "GAMES"]
};

export function HeroTerminal({ content }: SectionProps<HeroTerminalContent>) {
  return (
    <Section bleed className="grid-lines relative min-h-[100svh] overflow-hidden pt-24">
      <div className="absolute inset-0 opacity-70 [mask-image:radial-gradient(70%_70%_at_60%_40%,#000,transparent)]">
        <Media image={content.image} rounded={false} className="size-full grayscale contrast-150" ratio="auto" priority />
      </div>
      <div aria-hidden className="pointer-events-none absolute inset-0 bg-[repeating-linear-gradient(0deg,transparent_0_2px,rgb(0_0_0/0.25)_2px_3px)]" />
      <Container className="relative flex min-h-[calc(100svh-6rem)] flex-col justify-between pb-10">
        <div className="flex items-center justify-between eyebrow text-muted">
          <span>{content.label}</span>
          <StatusDot>Online</StatusDot>
        </div>
        <div>
          <SplitWords text={content.headline} animateOnMount className="display text-hero max-w-[12ch]" stagger={0.05} />
          <div className="mt-10 grid gap-10 md:grid-cols-12">
            <div className="font-mono text-sm text-muted md:col-span-6">
              {content.lines.map((l, i) => (
                <motion.p key={i} initial={{ opacity: 0, x: -8 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.8 + i * 0.35, duration: 0.3 }}>
                  {l}{i === content.lines.length - 1 && <span className="ml-1 inline-block h-4 w-2 translate-y-0.5 animate-[pulse-dot_1s_steps(1)_infinite] bg-accent" />}
                </motion.p>
              ))}
            </div>
            <div className="flex flex-col items-start gap-6 md:col-span-6 md:items-end">
              <div className="flex flex-wrap gap-2">{content.tags.map((t) => <span key={t} className="eyebrow border border-line-strong px-3 py-2">{t}</span>)}</div>
              <Button href={content.cta.href} size="lg">{content.cta.label}</Button>
            </div>
          </div>
        </div>
      </Container>
    </Section>
  );
}
```

---

## HERO-08 · Marquee Headline
**Inspired by:** Locomotive & Cuberto (a giant line of type scrolling across the viewport, small intro text, one media element).
**Archetypes:** G, B, C, D. **Best for:** design studios, DTC, creators, architecture.

```tsx
export type HeroMarqueeContent = {
  intro: string;                         // "Independent design studio crafting brands with a point of view."
  marquee_text: string;                  // "Brand — Digital — Motion —"
  cta: CTA;
  image: ImageSlot;                      // landscape or square
  meta: string[];                        // 2–3 small facts: ["Lisbon / Remote", "Since 2016"]
};

export function HeroMarquee({ content }: SectionProps<HeroMarqueeContent>) {
  return (
    <Section bleed className="flex min-h-[100svh] flex-col justify-between overflow-hidden pb-12 pt-32">
      <Container className="grid gap-8 md:grid-cols-12">
        <Reveal className="md:col-span-5"><p className="text-lead">{content.intro}</p></Reveal>
        <Reveal delay={0.15} className="flex flex-col gap-1 text-sm text-muted md:col-span-3 md:col-start-10 md:text-right">
          {content.meta.map((m) => <span key={m}>{m}</span>)}
        </Reveal>
      </Container>
      <motion.div initial={{ opacity: 0, y: 60 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 1.4, ease: EASE, delay: 0.2 }} className="my-10">
        <Marquee duration={28} mask={false} pauseOnHover={false} gap={64}>
          <h1 className="display text-mega whitespace-nowrap"><Emphasis text={content.marquee_text} /></h1>
        </Marquee>
      </motion.div>
      <Container className="grid items-end gap-8 md:grid-cols-12">
        <Reveal delay={0.5} className="md:col-span-4"><Magnetic><Button href={content.cta.href} size="lg">{content.cta.label}</Button></Magnetic></Reveal>
        <Reveal delay={0.6} className="md:col-span-4 md:col-start-9">
          <div data-cursor="View"><Media image={content.image} ratio="4/3" hoverZoom /></div>
        </Reveal>
      </Container>
    </Section>
  );
}
```

---

## HERO-09 · Classical Serif
**Inspired by:** The Creed (Renaissance render on black, big serif statement, burnt-orange emphasis, slow reveal).
**Archetypes:** E. **Best for:** luxury, jewellery, fine dining, law, premium real estate.

```tsx
export type HeroClassicalContent = {
  image: ImageSlot;                      // sculpture / chiaroscuro still life
  kicker: string;                        // "THE CREED — BRAND HOUSE"
  headline: string;                      // "We don't just build brands. We build *beliefs*."
  sub: string;
  cta: CTA;
};

export function HeroClassical({ content }: SectionProps<HeroClassicalContent>) {
  const ref = useRef<HTMLElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], ["0%", "18%"]);
  return (
    <section ref={ref} className="relative h-[100svh] min-h-[640px] overflow-hidden">
      <motion.div style={{ y }} className="absolute inset-0">
        <motion.div initial={{ scale: 1.15, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ duration: 3, ease: EASE }} className="size-full">
          <Media image={content.image} rounded={false} className="size-full" ratio="auto" priority />
        </motion.div>
      </motion.div>
      <div className="absolute inset-0 bg-[radial-gradient(80%_70%_at_50%_45%,transparent,var(--bg)_92%)]" />
      <div className="absolute inset-x-0 bottom-0 h-1/2 bg-gradient-to-t from-bg to-transparent" />
      <div className="relative flex h-full flex-col items-center justify-end px-[var(--gutter)] pb-[12vh] text-center">
        <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.8, duration: 1.6 }} className="text-[11px] uppercase tracking-[0.35em] text-muted">{content.kicker}</motion.p>
        <SplitWords text={content.headline} animateOnMount delay={1} stagger={0.09} className="display text-hero mt-6 max-w-[16ch]" />
        <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 2, duration: 1.6 }} className="text-lead mt-8 max-w-lg text-muted">{content.sub}</motion.p>
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 2.3, duration: 1.6 }} className="mt-10">
          <Button href={content.cta.href} variant="link" arrow={false} className="text-[12px] uppercase tracking-[0.3em]">{content.cta.label}</Button>
        </motion.div>
        <span aria-hidden className="mt-12 h-16 w-px bg-gradient-to-b from-accent-2 to-transparent" />
      </div>
    </section>
  );
}
```

---

## HERO-10 · Product Showcase
**Inspired by:** premium SaaS launches (pill announcement, centred headline, product UI that tilts from 3D to flat as you scroll, glow beneath).
**Archetypes:** A, F, H. **Best for:** SaaS, AI tools, apps, fintech.

```tsx
export type HeroProductContent = {
  badge?: { label: string; href: string };   // "New: Agents 2.0 →"
  headline: string;
  lead: string;
  primary: CTA; secondary?: CTA;
  screenshot: ImageSlot;                     // 16:10 product UI
  note?: string;                             // "Free 14-day trial · No card required"
};

export function HeroProduct({ content }: SectionProps<HeroProductContent>) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "center center"] });
  const rotateX = useTransform(scrollYProgress, [0, 1], [24, 0]);
  const scale = useTransform(scrollYProgress, [0, 1], [0.9, 1]);
  return (
    <Section bleed className="overflow-hidden pb-24 pt-36 md:pt-44">
      <div aria-hidden className="glow-top pointer-events-none absolute inset-x-0 top-0 h-[60vh]" />
      <Container className="relative text-center">
        {content.badge && (
          <Reveal>
            <a href={content.badge.href} className="inline-flex items-center gap-2 rounded-full border border-line bg-fg/5 px-4 py-1.5 text-sm text-muted transition-colors hover:text-fg">
              <span className="size-1.5 rounded-full bg-accent" />{content.badge.label}
            </a>
          </Reveal>
        )}
        <SplitWords text={content.headline} animateOnMount delay={0.1} className="display text-hero mx-auto mt-6 max-w-[15ch]" />
        <Reveal delay={0.5}><p className="text-lead mx-auto mt-6 max-w-2xl text-muted">{content.lead}</p></Reveal>
        <Reveal delay={0.65} className="mt-9 flex flex-wrap justify-center gap-3">
          <Button href={content.primary.href} size="lg">{content.primary.label}</Button>
          {content.secondary && <Button href={content.secondary.href} size="lg" variant="secondary" arrow={false}>{content.secondary.label}</Button>}
        </Reveal>
        {content.note && <Reveal delay={0.75}><p className="mt-4 text-sm text-subtle">{content.note}</p></Reveal>}
      </Container>
      <div ref={ref} className="container-x mt-20 [perspective:1600px]">
        <motion.div style={{ rotateX, scale }} className="relative origin-top">
          <div aria-hidden className="absolute -inset-x-10 -bottom-10 top-1/3 rounded-full bg-accent/25 blur-[100px]" />
          <div className="relative rounded-card border border-line-strong bg-elev p-2 shadow-2xl">
            <Media image={content.screenshot} ratio="16/10" className="rounded-[calc(var(--r-lg)-6px)]!" priority />
          </div>
        </motion.div>
      </div>
    </Section>
  );
}
```
