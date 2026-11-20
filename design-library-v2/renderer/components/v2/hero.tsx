// design-library-v2 · HERO-11 … HERO-22. Each reuses an existing hero schema ("same as HERO-0x"),
// so the copywriter (P3) needs no new fields and a site can be re-skinned without a new LLM call.
import type { CSSProperties } from "react";
import { motion } from "framer-motion";
import { Section, Container, Button, Media, Emphasis, Eyebrow } from "@/components/ui/primitives";
import { Reveal, SplitWords, Marquee, TextCycle } from "@/components/ui/motion";
import { RotatingBadge } from "@/components/ui/extras";
import { cn } from "@/lib/cn";
import type { SectionProps } from "@/lib/types";
import type { HeroStatementContent, HeroSplitContent, HeroClassicalContent, HeroProductContent, HeroMegaContent } from "@/components/sections/hero/hero";
import { PhotoNavScrim } from "./photo-nav";

const EASE = [0.22, 1, 0.36, 1] as const;

function Ctas({ c, className }: { c: { primary: { label: string; href: string }; secondary?: { label: string; href: string } }; className?: string }) {
  return (
    <div className={cn("flex flex-wrap items-center gap-3", className)}>
      <Button href={c.primary.href} size="lg" className="v2-btn">{c.primary.label}</Button>
      {c.secondary && <Button href={c.secondary.href} size="lg" variant="link" arrow={false}>{c.secondary.label}</Button>}
    </div>
  );
}

/* ============================ schema HERO-01 (statement) ============================ */

/* HERO-11 · Editorial cover — magazine/journal. Issue line, enormous left-set headline, lead in a narrow column. */
export function HeroEditorialCover({ content, surface }: SectionProps<HeroStatementContent>) {
  return (
    <Section bleed surface={surface} className="pb-16 pt-32 md:pb-24 md:pt-44">
      <Container>
        <div className="flex items-end justify-between border-b border-line-strong pb-3 text-[11px] uppercase tracking-[0.16em] text-muted">
          <span>{content.eyebrow}</span><span className="max-sm:hidden">{content.proof?.label}</span>
        </div>
        <SplitWords text={content.headline} animateOnMount className="display mt-8 text-[clamp(3.2rem,10.5vw,11rem)] leading-[0.9]" />
        <div className="mt-12 grid gap-8 border-t border-line pt-8 md:grid-cols-12">
          <Reveal delay={0.4} className="md:col-span-5 md:col-start-8">
            <p className="v2-dropcap text-lead text-muted">{content.lead}</p>
            <Ctas c={content} className="mt-8" />
          </Reveal>
        </div>
      </Container>
    </Section>
  );
}

/* HERO-12 · Brutal poster — loud DTC, events, creator tools. Bordered poster grid, sticker proof, hard shadows. */
export function HeroBrutalPoster({ content, surface }: SectionProps<HeroStatementContent>) {
  return (
    <Section bleed surface={surface} className="px-3 pb-10 pt-24">
      <div className="mx-auto grid max-w-[1400px] border-[length:max(2px,var(--border-w))] border-fg md:grid-cols-[1fr_320px]">
        <div className="relative border-fg p-6 md:border-r-[length:max(2px,var(--border-w))] md:p-12">
          <p className="inline-block border-2 border-fg bg-accent-2 px-3 py-1 text-xs font-bold uppercase text-bg">{content.eyebrow}</p>
          <h1 className="display mt-6 text-[clamp(3.4rem,11vw,10rem)] uppercase leading-[0.86]"><Emphasis text={content.headline} /></h1>
          {content.proof && (
            <span className="v2-sticker absolute right-6 top-6 rotate-6 border-2 border-fg max-md:hidden">
              {content.proof.rating && <b className="text-lg">{content.proof.rating}</b>}{content.proof.label}
            </span>
          )}
        </div>
        <div className="flex flex-col">
          <p className="flex-1 border-t-[length:max(2px,var(--border-w))] border-fg p-6 text-lg md:border-t-0">{content.lead}</p>
          <a href={content.primary.href} className="group flex items-center justify-between border-t-[length:max(2px,var(--border-w))] border-fg bg-accent p-6 text-2xl font-bold uppercase text-accent-fg">
            {content.primary.label}<span className="transition-transform group-hover:translate-x-2">→</span>
          </a>
          {content.secondary && <a href={content.secondary.href} className="border-t-[length:max(2px,var(--border-w))] border-fg p-6 font-semibold uppercase hover:bg-fg hover:text-bg">{content.secondary.label}</a>}
        </div>
      </div>
    </Section>
  );
}

/* HERO-13 · Soft centred — wellness, therapy, education. Calm centred type, two soft blobs, avatar proof. */
export function HeroSoftCentered({ content, surface }: SectionProps<HeroStatementContent>) {
  return (
    <Section bleed surface={surface} className="overflow-hidden pb-24 pt-40 md:pb-32 md:pt-52">
      <div aria-hidden className="pointer-events-none absolute -left-40 top-20 size-[520px] rounded-[42%_58%_63%_37%/41%_44%_56%_59%] bg-accent opacity-20 blur-2xl" />
      <div aria-hidden className="pointer-events-none absolute -right-32 bottom-0 size-[460px] rounded-[58%_42%_38%_62%/52%_61%_39%_48%] bg-accent-2 opacity-25 blur-2xl" />
      <Container className="relative flex flex-col items-center text-center">
        <Reveal><span className="rounded-full bg-elev px-4 py-2 text-sm text-muted">{content.eyebrow}</span></Reveal>
        <SplitWords text={content.headline} animateOnMount delay={0.1} className="display text-hero mt-8 max-w-[15ch]" />
        <Reveal delay={0.45}><p className="text-lead mx-auto mt-7 max-w-xl text-muted">{content.lead}</p></Reveal>
        <Reveal delay={0.6}><Ctas c={content} className="mt-10 justify-center" /></Reveal>
        {content.proof && (
          <Reveal delay={0.75} className="mt-12 flex items-center gap-3 rounded-full bg-elev py-2 pl-2 pr-5 text-sm text-muted">
            {content.proof.avatars && <div className="flex -space-x-2">{content.proof.avatars.slice(0, 3).map((a, i) => <Media key={i} image={a} ratio="1/1" className="size-8 rounded-full! border-2 border-bg" />)}</div>}
            {content.proof.rating && <b className="text-fg">★ {content.proof.rating}</b>}<span>{content.proof.label}</span>
          </Reveal>
        )}
      </Container>
    </Section>
  );
}

/* ============================ schema HERO-05 (image) ============================ */

/* HERO-14 · Arch — bakery, spa, boutique hotel, florist. Serif left, arch-cropped portrait right, ticker as list. */
export function HeroArch({ content, surface }: SectionProps<HeroSplitContent>) {
  return (
    <Section bleed surface={surface} className="pb-20 pt-32 md:pt-40">
      <Container className="grid items-center gap-12 md:grid-cols-12">
        <div className="md:col-span-6">
          <Reveal><Eyebrow>{content.eyebrow}</Eyebrow></Reveal>
          <SplitWords text={content.headline} animateOnMount className="display text-hero mt-6" />
          <Reveal delay={0.4}><p className="text-lead mt-7 max-w-md text-muted">{content.lead}</p></Reveal>
          <Reveal delay={0.55}><Ctas c={content} className="mt-9" /></Reveal>
          {content.ticker && (
            <Reveal delay={0.7}><ul className="mt-12 flex flex-wrap gap-x-6 gap-y-2 text-sm text-muted">{content.ticker.map((t, k1) => <li key={k1} className="before:mr-2 before:text-accent before:content-['✿']">{t}</li>)}</ul></Reveal>
          )}
        </div>
        <motion.div className="relative md:col-span-5 md:col-start-8" initial={{ opacity: 0, y: 40 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 1.2, ease: EASE }}>
          <Media image={content.image} ratio="4/5" priority className="rounded-[999px_999px_28px_28px]!" />
          {content.badge_text && <RotatingBadge text={content.badge_text} className="absolute -bottom-8 -left-8 max-md:hidden" />}
        </motion.div>
      </Container>
    </Section>
  );
}

/* HERO-15 · Full bleed — restaurants, real estate, travel, events. Image fills the viewport, headline bottom-left. */
export function HeroFullBleed({ content }: SectionProps<HeroSplitContent>) {
  return (
    <section className="relative flex min-h-[100svh] items-end overflow-hidden text-white">
      <motion.div className="absolute inset-0" initial={{ scale: 1.12 }} animate={{ scale: 1 }} transition={{ duration: 2.2, ease: EASE }}>
        <Media image={content.image} ratio="auto" priority rounded={false} className="size-full! [aspect-ratio:auto]!" />
      </motion.div>
      <div aria-hidden className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/25 to-black/10" />
      <PhotoNavScrim />
      <Container className="relative z-10 grid gap-8 pb-14 md:grid-cols-12 md:pb-20">
        <div className="md:col-span-8">
          <p className="eyebrow text-white/75">{content.eyebrow}</p>
          <SplitWords text={content.headline} animateOnMount delay={0.3} className="display text-hero mt-5" />
        </div>
        <Reveal delay={0.7} className="md:col-span-4 md:self-end">
          <p className="text-white/80">{content.lead}</p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Button href={content.primary.href} className="v2-btn">{content.primary.label}</Button>
            {content.secondary && <Button href={content.secondary.href} variant="invert" arrow={false}>{content.secondary.label}</Button>}
          </div>
        </Reveal>
      </Container>
      {content.ticker && (
        <div className="absolute inset-x-0 bottom-0 z-10 hidden border-t border-white/20 py-3 md:block">
          <Marquee duration={60} mask={false}>{content.ticker.map((t, k2) => <span key={k2} className="eyebrow px-8 text-white/80">{t}</span>)}</Marquee>
        </div>
      )}
    </section>
  );
}

/* HERO-16 · Collage — playful DTC, snacks, kids, creators. Tilted taped photo, sticker words, chunky type. */
export function HeroCollage({ content, surface }: SectionProps<HeroSplitContent>) {
  const tilts = ["-rotate-6", "rotate-3", "-rotate-2", "rotate-6", "-rotate-3", "rotate-2"];
  return (
    <Section bleed surface={surface} className="overflow-hidden pb-20 pt-32">
      <Container className="grid items-center gap-12 md:grid-cols-2">
        <div>
          <Reveal><span className="v2-sticker -rotate-2">{content.eyebrow}</span></Reveal>
          <h1 className="display text-hero mt-6"><Emphasis text={content.headline} /></h1>
          <p className="text-lead mt-6 max-w-md text-muted">{content.lead}</p>
          <Ctas c={content} className="mt-9" />
        </div>
        <div className="relative mx-auto w-full max-w-md">
          <motion.div initial={{ rotate: -14, y: 60, opacity: 0 }} animate={{ rotate: -4, y: 0, opacity: 1 }} transition={{ duration: 1.1, ease: EASE }}
            className="relative bg-elev p-3 pb-14 shadow-[0_30px_60px_-25px_rgb(0_0_0/0.45)]">
            <span aria-hidden className="absolute -top-3 left-1/2 h-7 w-28 -translate-x-1/2 rotate-2 bg-accent-2/70" />
            <Media image={content.image} ratio="4/5" priority rounded={false} />
            {content.badge_text && <p className="absolute bottom-4 left-4 font-[family-name:var(--font-serif)] text-xl italic">{content.badge_text}</p>}
          </motion.div>
          {/* Desktop: stickers hang off the frame edge (-10%..-2%). Phones: the frame is as wide as the screen and the section
              clips overflow, so the same offsets cut stickers off; below md they sit inside the frame at 3%. */}
          {content.ticker?.slice(0, 6).map((t, i) => (
            <motion.span key={i} initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ delay: 0.6 + i * 0.08, type: "spring", stiffness: 300, damping: 14 }}
              className={cn("v2-sticker absolute text-sm [--sx:3%] md:[--sx:var(--sx-md)]", tilts[i], i % 2 ? "bg-accent! text-accent-fg!" : "")}
              style={{ top: `${8 + ((i * 17) % 80)}%`, [i % 2 ? "right" : "left"]: "var(--sx)", "--sx-md": `${-10 + (i % 3) * 4}%` } as CSSProperties}>{t}</motion.span>
          ))}
        </div>
      </Container>
    </Section>
  );
}

/* HERO-17 · Framed print — photographers, galleries, wedding studios. A matted print with caption, headline above. */
export function HeroFramedPrint({ content, surface }: SectionProps<HeroSplitContent>) {
  return (
    <Section bleed surface={surface} className="pb-20 pt-32 md:pt-40">
      <Container className="text-center">
        <Reveal><p className="eyebrow text-muted">{content.eyebrow}</p></Reveal>
        <SplitWords text={content.headline} animateOnMount className="display mx-auto mt-6 max-w-[18ch] text-h2" />
        <motion.figure className="mx-auto mt-14 max-w-4xl" initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 1.3, ease: EASE, delay: 0.2 }}>
          <div className="bg-elev p-[clamp(14px,3vw,40px)] shadow-[0_40px_80px_-40px_rgb(0_0_0/0.35)] ring-1 ring-line">
            <Media image={content.image} ratio="3/2" priority rounded={false} />
          </div>
          <figcaption className="mt-4 flex justify-between text-left text-xs uppercase tracking-[0.14em] text-muted">
            <span>{content.badge_text ?? content.image.alt}</span><span>{content.ticker?.[0]}</span>
          </figcaption>
        </motion.figure>
        <Reveal delay={0.5}><p className="text-lead mx-auto mt-10 max-w-xl text-muted">{content.lead}</p></Reveal>
        <Reveal delay={0.6}><Ctas c={content} className="mt-8 justify-center" /></Reveal>
      </Container>
    </Section>
  );
}

/* HERO-18 · Colour split — fitness, beverages, fashion drops. Solid accent half with type, image half full height. */
export function HeroColorSplit({ content }: SectionProps<HeroSplitContent>) {
  return (
    <section data-surface="accent" className="grid min-h-[100svh] md:grid-cols-2">
      <div className="flex flex-col justify-end px-[var(--gutter)] pb-14 pt-32 md:pb-20">
        <p className="eyebrow">{content.eyebrow}</p>
        <h1 className="display mt-6 text-[clamp(3rem,8vw,8rem)] uppercase leading-[0.88]"><Emphasis text={content.headline} /></h1>
        <p className="mt-8 max-w-md text-lg text-muted">{content.lead}</p>
        <div className="mt-9 flex flex-wrap gap-3">
          <Button href={content.primary.href} size="lg" variant="invert" className="v2-btn">{content.primary.label}</Button>
          {content.secondary && <Button href={content.secondary.href} size="lg" variant="link" arrow={false}>{content.secondary.label}</Button>}
        </div>
      </div>
      <div className="relative min-h-[60svh]">
        <Media image={content.image} ratio="auto" priority rounded={false} className="absolute! inset-0 size-full! [aspect-ratio:auto]!" />
        {content.badge_text && <RotatingBadge text={content.badge_text} className="absolute left-0 top-1/2 -translate-x-1/2 -translate-y-1/2 max-md:hidden" />}
      </div>
    </section>
  );
}

/* HERO-19 · Bento — modern services, SaaS, agencies. Headline tile + image tile + ticker tile + badge tile. */
export function HeroBento({ content, surface }: SectionProps<HeroSplitContent>) {
  return (
    <Section bleed surface={surface} className="pb-16 pt-28">
      <Container className="grid gap-3 md:grid-cols-6 md:grid-rows-[auto_auto]">
        <Reveal className="v2-card flex flex-col justify-between p-8 md:col-span-4 md:row-span-2 md:p-12">
          <p className="eyebrow text-accent">{content.eyebrow}</p>
          <div>
            <h1 className="display text-hero mt-16"><Emphasis text={content.headline} /></h1>
            <p className="text-lead mt-6 max-w-lg text-muted">{content.lead}</p>
            <Ctas c={content} className="mt-8" />
          </div>
        </Reveal>
        <Reveal delay={0.15} className="md:col-span-2"><Media image={content.image} ratio="1/1" priority /></Reveal>
        <Reveal delay={0.25} className="v2-card grid gap-2 p-6 md:col-span-2" >
          {(content.ticker ?? []).slice(0, 4).map((t, i) => (
            <div key={i} className="flex items-center justify-between border-b border-line pb-2 last:border-0"><span className="font-mono text-xs text-muted">0{i + 1}</span><span className="text-sm font-medium">{t}</span></div>
          ))}
          {content.badge_text && <p className="mt-2 rounded-btn bg-accent px-4 py-2 text-center text-sm font-semibold text-accent-fg">{content.badge_text}</p>}
        </Reveal>
      </Container>
    </Section>
  );
}

/* ============================ schema HERO-09 (classical) ============================ */

/* HERO-20 · Magazine split — luxury, interiors, architects, law firms. Large image left, kicker + serif right, hairlines. */
export function HeroMagazine({ content, surface }: SectionProps<HeroClassicalContent>) {
  return (
    <Section bleed surface={surface} className="pt-28 md:pt-32">
      <div className="grid md:grid-cols-12">
        <motion.div className="md:col-span-7" initial={{ clipPath: "inset(0 100% 0 0)" }} animate={{ clipPath: "inset(0 0% 0 0)" }} transition={{ duration: 1.4, ease: EASE }}>
          <Media image={content.image} ratio="4/5" priority rounded={false} className="md:h-[calc(100svh-8rem)] md:[aspect-ratio:auto]!" />
        </motion.div>
        <div className="flex flex-col justify-between border-line px-[var(--gutter)] py-12 md:col-span-5 md:border-l">
          <p className="eyebrow text-muted">{content.kicker}</p>
          <div>
            <SplitWords text={content.headline} animateOnMount delay={0.5} className="display text-h2" />
            <Reveal delay={0.8}><p className="mt-8 max-w-sm text-muted">{content.sub}</p></Reveal>
            <Reveal delay={0.9}><Button href={content.cta.href} variant="secondary" className="v2-btn mt-10">{content.cta.label}</Button></Reveal>
          </div>
        </div>
      </div>
    </Section>
  );
}

/* ============================ schema HERO-10 (product) ============================ */

/* HERO-21 · Window — dev tools, apps, AI products. Screenshot inside OS-window chrome over a grid, key-chip note. */
export function HeroWindow({ content, surface }: SectionProps<HeroProductContent>) {
  return (
    <Section bleed surface={surface} className="overflow-hidden pb-20 pt-32 md:pt-40">
      <div aria-hidden className="grid-lines pointer-events-none absolute inset-0 opacity-60 [mask-image:radial-gradient(70%_60%_at_50%_20%,#000,transparent)]" />
      <Container className="relative">
        <div className="max-w-3xl">
          {content.badge && <Reveal><a href={content.badge.href} className="v2-kbd gap-2 py-1">{content.badge.label}</a></Reveal>}
          <SplitWords text={content.headline} animateOnMount className="display text-hero mt-6" />
          <Reveal delay={0.4}><p className="text-lead mt-6 max-w-xl text-muted">{content.lead}</p></Reveal>
          <Reveal delay={0.5}><Ctas c={content} className="mt-8" /></Reveal>
          {content.note && <p className="mt-4 font-mono text-xs text-subtle">{content.note}</p>}
        </div>
        <motion.div className="v2-window mt-16" initial={{ opacity: 0, y: 60, rotateX: 12 }} animate={{ opacity: 1, y: 0, rotateX: 0 }} transition={{ duration: 1.2, ease: EASE, delay: 0.3 }} style={{ transformPerspective: 1400 }}>
          <div className="bar"><i /><i /><i /><span className="ml-3 font-mono text-xs text-subtle">{content.screenshot.alt}</span></div>
          <Media image={content.screenshot} ratio="16/9" priority rounded={false} />
        </motion.div>
      </Container>
    </Section>
  );
}

/* ============================ schema HERO-03 (mega) ============================ */

/* HERO-22 · Stacked outline — studios, gyms, nightlife. Lines alternate outline/solid; the last line cycles in an accent box. */
export function HeroStackedOutline({ content, surface }: SectionProps<HeroMegaContent>) {
  return (
    <Section bleed surface={surface} className="overflow-hidden pb-16 pt-32">
      <Container>
        <div className="flex justify-between text-xs uppercase tracking-[0.14em] text-muted"><span>{content.meta_left}</span><span>{content.meta_right}</span></div>
        <h1 className="display mt-8 text-[clamp(3.5rem,13vw,13rem)] uppercase leading-[0.85]">
          {content.lines.map((l, i) => (
            <motion.span key={i} className={cn("block", i % 2 === 1 && "v2-outline")} initial={{ x: i % 2 ? 80 : -80, opacity: 0 }} animate={{ x: 0, opacity: 1 }} transition={{ duration: 1, ease: EASE, delay: i * 0.1 }}>{l}</motion.span>
          ))}
          <span className="mt-2 inline-block bg-accent px-[0.12em] text-accent-fg"><TextCycle words={content.cycle_words} /></span>
        </h1>
        <div className="mt-12 flex flex-col justify-between gap-6 border-t border-line pt-6 md:flex-row md:items-end">
          <p className="max-w-md text-lead text-muted">{content.lead}</p>
          <Button href={content.cta.href} size="lg" className="v2-btn">{content.cta.label}</Button>
        </div>
      </Container>
    </Section>
  );
}
