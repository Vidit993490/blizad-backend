// design-library-v2 · new body layouts. Every component re-uses an existing content schema ("same as X-NN"),
// so P3 writes the same json and the Style DNA sampler can swap layouts for free.
import { useState } from "react";
import { motion } from "framer-motion";
import { Section, Container, Button, Media, Emphasis, Eyebrow } from "@/components/ui/primitives";
import { Reveal, SplitWords, Marquee, Stagger, StaggerItem, Counter } from "@/components/ui/motion";
import { RotatingBadge } from "@/components/ui/extras";
import { cn } from "@/lib/cn";
import type { SectionProps } from "@/lib/types";
import {
  SectionHeader, Icon,
  type ServicesAccordionContent, type ServicesBentoContent, type ServicesHoverContent, type WorkGridContent,
  type ManifestoContent, type AboutSplitContent, type StatsRowContent, type TestimonialQuoteContent,
  type ProcessStickyContent, type FaqContent, type CtaBannerContent, type CtaGiantContent, type GalleryContent,
  type LogosMarqueeContent, type PriceListContent, type TeamContent, type ContactLocationContent,
} from "@/components/sections/body/body";

const EASE = [0.22, 1, 0.36, 1] as const;
const pad2 = (n: number) => String(n).padStart(2, "0");

/* ───────────── SERVICES ───────────── */

/* SERVICES-05 · Index table (schema SERVICES-01) — Swiss / legal / consulting. Numbered rows, hairlines, tag column. */
export function ServicesIndexTable({ content, surface }: SectionProps<ServicesAccordionContent>) {
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} align="split" />
        <div className="border-t-[length:var(--border-w)] border-fg">
          {content.items.map((it, i) => (
            <Reveal key={i} delay={i * 0.04}>
              <div className="group grid gap-3 border-b border-line py-7 transition-colors hover:bg-fg/[0.03] md:grid-cols-12 md:gap-8">
                <span className="font-mono text-sm text-accent md:col-span-1">{pad2(i + 1)}</span>
                <h3 className="display text-h3 md:col-span-4">{it.title}</h3>
                <p className="text-muted md:col-span-4">{it.description}</p>
                <ul className="flex flex-wrap content-start gap-x-3 gap-y-1 text-xs uppercase tracking-[0.1em] text-subtle md:col-span-3 md:justify-end">
                  {it.tags.map((t, k1) => <li key={k1}>{t}</li>)}
                </ul>
              </div>
            </Reveal>
          ))}
        </div>
      </Container>
    </Section>
  );
}

/* SERVICES-06 · Chip cards (schema SERVICES-01) — neo-brutal / creator / youth brands. Hard-shadow cards, tag chips. */
export function ServicesChipCards({ content, surface }: SectionProps<ServicesAccordionContent>) {
  const tones = ["bg-accent text-accent-fg", "bg-elev", "bg-accent-2 text-bg", "bg-elev"];
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} />
        <Stagger className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {content.items.map((it, i) => (
            <StaggerItem key={i}>
              <article className={cn("v2-press h-full border-[length:max(2px,var(--border-w))] border-fg p-7 shadow-[6px_6px_0_0_var(--fg)] rounded-[var(--r-md)]", tones[i % tones.length])}>
                <p className="font-mono text-xs opacity-70">{pad2(i + 1)}</p>
                <h3 className="display mt-6 text-2xl">{it.title}</h3>
                <p className="mt-3 opacity-80">{it.description}</p>
                <ul className="mt-6 flex flex-wrap gap-2">{it.tags.map((t, k2) => <li key={k2} className="rounded-full border border-current px-3 py-1 text-xs font-medium">{t}</li>)}</ul>
              </article>
            </StaggerItem>
          ))}
        </Stagger>
      </Container>
    </Section>
  );
}

/* SERVICES-07 · Icon rows (schema SERVICES-02) — clinics, trades, education. Friendly two-column list, big icon discs. */
export function ServicesIconRows({ content, surface }: SectionProps<ServicesBentoContent>) {
  return (
    <Section surface={surface}>
      <Container className="grid gap-14 lg:grid-cols-12">
        <div className="lg:col-span-4">
          <div className="lg:sticky lg:top-32"><SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} /></div>
        </div>
        <Stagger className="grid gap-x-10 gap-y-12 sm:grid-cols-2 lg:col-span-8">
          {content.items.map((it, k3) => (
            <StaggerItem key={k3} className="flex gap-5">
              <span className="grid size-14 shrink-0 place-items-center rounded-full bg-accent/15 text-accent"><Icon name={it.icon} className="size-6" /></span>
              <div><h3 className="text-xl font-semibold">{it.title}</h3><p className="mt-2 text-muted">{it.text}</p></div>
            </StaggerItem>
          ))}
        </Stagger>
      </Container>
    </Section>
  );
}

/* SERVICES-08 · Sticker grid (schema SERVICES-02) — playful DTC / kids / food. Tilted colour tiles, big icons. */
export function ServicesStickerGrid({ content, surface }: SectionProps<ServicesBentoContent>) {
  const tilt = ["-rotate-2", "rotate-1", "rotate-2", "-rotate-1", "rotate-1", "-rotate-2"];
  const tone = ["bg-accent text-accent-fg", "bg-accent-2 text-bg", "bg-elev text-fg"];
  return (
    <Section surface={surface} className="overflow-hidden">
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} align="center" />
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {content.items.map((it, i) => (
            <motion.article key={i} whileHover={{ rotate: 0, scale: 1.03 }} transition={{ type: "spring", stiffness: 300, damping: 18 }}
              className={cn("rounded-[var(--r-lg)] p-8 shadow-[var(--shadow-card)]", tilt[i % tilt.length], tone[i % tone.length])}>
              <Icon name={it.icon} className="size-10" />
              <h3 className="display mt-8 text-2xl">{it.title}</h3>
              <p className="mt-3 opacity-80">{it.text}</p>
            </motion.article>
          ))}
        </div>
      </Container>
    </Section>
  );
}

/* SERVICES-09 · Image cards (schema SERVICES-03) — spas, salons, hotels, studios. Arched/rounded photo cards with captions. */
export function ServicesImageCards({ content, surface }: SectionProps<ServicesHoverContent>) {
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} align="center" />
        <Stagger className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {content.items.map((it, k4) => (
            <StaggerItem key={k4}>
              <a href={it.href ?? "#"} className="group block">
                <Media image={it.image} ratio="3/4" hoverZoom className="rounded-[var(--img-radius)]" />
                <div className="mt-5 flex items-baseline justify-between gap-4">
                  <h3 className="display text-2xl transition-colors group-hover:text-accent">{it.title}</h3>
                  <span className="shrink-0 text-sm text-muted">{it.meta}</span>
                </div>
              </a>
            </StaggerItem>
          ))}
        </Stagger>
      </Container>
    </Section>
  );
}

/* ───────────── WORK ───────────── */

/* WORK-05 · Masonry offset (schema WORK-01) — studios, architects, photographers. Two columns, the right one offset. */
export function WorkMasonry({ content, surface }: SectionProps<WorkGridContent>) {
  const left = content.items.filter((_, i) => i % 2 === 0);
  const right = content.items.filter((_, i) => i % 2 === 1);
  const Card = ({ it, tall }: { it: WorkGridContent["items"][number]; tall: boolean }) => (
    <Reveal>
      <a href={it.href ?? "#"} className="group block" data-cursor="View">
        <Media image={it.image} ratio={tall ? "4/5" : "4/3"} hoverZoom />
        <div className="mt-4 flex items-baseline justify-between gap-4 border-b border-line pb-4">
          <h3 className="text-xl font-medium">{it.title}</h3><span className="text-sm text-muted">{it.client}</span>
        </div>
        {it.metric && <p className="mt-2 font-mono text-xs text-accent">{it.metric}</p>}
      </a>
    </Reveal>
  );
  return (
    <Section surface={surface} id="work">
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} cta={content.cta} align="split" />
        <div className="grid gap-10 md:grid-cols-2 md:gap-14">
          <div className="grid gap-14">{left.map((it, i) => <Card key={i} it={it} tall={i % 2 === 0} />)}</div>
          <div className="grid gap-14 md:pt-40">{right.map((it, i) => <Card key={i} it={it} tall={i % 2 === 1} />)}</div>
        </div>
      </Container>
    </Section>
  );
}

/* WORK-06 · Polaroids (schema WORK-01) — wedding, events, family businesses, travel. Scattered prints, handwritten captions. */
export function WorkPolaroids({ content, surface }: SectionProps<WorkGridContent>) {
  const rot = [-4, 3, -2, 5, -3, 2];
  return (
    <Section surface={surface} id="work" className="overflow-hidden">
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} align="center" />
        <div className="grid grid-cols-2 gap-6 md:grid-cols-3 md:gap-10">
          {content.items.map((it, i) => (
            <motion.a key={i} href={it.href ?? "#"} initial={{ opacity: 0, y: 40, rotate: 0 }} whileInView={{ opacity: 1, y: 0, rotate: rot[i % rot.length] }}
              whileHover={{ rotate: 0, y: -8, zIndex: 10 }} viewport={{ once: true }} transition={{ duration: 0.8, ease: EASE, delay: i * 0.06 }}
              className="relative block bg-[#fdfcf8] p-3 pb-12 text-[#1d1b17] shadow-[0_18px_40px_-18px_rgb(0_0_0/0.45)]">
              <Media image={it.image} ratio="1/1" rounded={false} />
              <p className="absolute bottom-3 left-4 right-4 truncate font-[family-name:var(--font-serif)] text-lg italic">{it.title}</p>
            </motion.a>
          ))}
        </div>
        {content.cta && <div className="mt-16 text-center"><Button href={content.cta.href} variant="secondary">{content.cta.label}</Button></div>}
      </Container>
    </Section>
  );
}

/* ───────────── ABOUT / MANIFESTO ───────────── */

/* ABOUT-03 · Drop-cap column (schema ABOUT-01) — editorial, legal, heritage brands. Book-like column with a drop cap. */
export function ManifestoDropCap({ content, surface }: SectionProps<ManifestoContent>) {
  return (
    <Section surface={surface}>
      <Container className="grid gap-10 md:grid-cols-12">
        <div className="md:col-span-3"><Eyebrow>{content.eyebrow}</Eyebrow></div>
        <Reveal className="md:col-span-7">
          <p className="v2-dropcap font-[family-name:var(--font-serif)] text-[clamp(1.35rem,2.2vw,2rem)] leading-[1.45]"><Emphasis text={content.text} /></p>
          {content.cta && <Button href={content.cta.href} variant="link" className="mt-10">{content.cta.label}</Button>}
        </Reveal>
      </Container>
    </Section>
  );
}

/* ABOUT-04 · Ornament statement (schema ABOUT-01) — luxury, weddings, hotels, spas. Centred serif between ornaments. */
export function ManifestoOrnament({ content, surface }: SectionProps<ManifestoContent>) {
  return (
    <Section surface={surface}>
      <Container className="mx-auto max-w-4xl text-center">
        <p className="eyebrow text-muted">{content.eyebrow}</p>
        <div aria-hidden className="mx-auto my-10 flex items-center justify-center gap-4 text-accent"><span className="h-px w-16 bg-current" />✦<span className="h-px w-16 bg-current" /></div>
        <SplitWords as="p" text={content.text} className="display text-[clamp(1.6rem,3.4vw,3rem)] leading-[1.25]" />
        <div aria-hidden className="mx-auto mt-10 flex items-center justify-center gap-4 text-accent"><span className="h-px w-16 bg-current" />✦<span className="h-px w-16 bg-current" /></div>
        {content.cta && <Button href={content.cta.href} variant="secondary" className="mt-10">{content.cta.label}</Button>}
      </Container>
    </Section>
  );
}

/* ABOUT-05 · Overlap collage (schema ABOUT-02) — founders, family brands, makers. Image with an overlapping fact card. */
export function AboutOverlap({ content, surface }: SectionProps<AboutSplitContent>) {
  return (
    <Section surface={surface}>
      <Container className="grid items-center gap-14 lg:grid-cols-12">
        <div className={cn("relative lg:col-span-6", content.reverse && "lg:order-2")}>
          <Media image={content.image} ratio="4/5" />
          {content.facts && (
            <Reveal className="v2-card absolute -bottom-10 right-4 w-64 p-6 md:-right-10">
              {content.facts.slice(0, 3).map((f, k5) => (
                <div key={k5} className="flex items-baseline justify-between border-b border-line py-2 last:border-0">
                  <span className="text-xs uppercase tracking-[0.12em] text-muted">{f.label}</span><span className="display text-xl">{f.value}</span>
                </div>
              ))}
            </Reveal>
          )}
        </div>
        <div className="lg:col-span-5 lg:col-start-8">
          <Eyebrow>{content.eyebrow}</Eyebrow>
          <SplitWords as="h2" text={content.headline} className="display text-h2 mt-5" />
          <div className="mt-8 space-y-5 text-lead text-muted">{content.paragraphs.map((p, k6) => <Reveal key={k6}><p>{p}</p></Reveal>)}</div>
        </div>
      </Container>
    </Section>
  );
}

/* ───────────── STATS ───────────── */

/* STATS-03 · Blocks (schema STATS-01) — brutal / sport / nonprofits. Bordered colour blocks with giant numbers. */
export function StatsBlocks({ content, surface }: SectionProps<StatsRowContent>) {
  const tone = ["bg-accent text-accent-fg", "bg-bg", "bg-accent-2 text-bg", "bg-bg"];
  return (
    <Section surface={surface}>
      <Container>
        {content.eyebrow && <Eyebrow className="mb-10">{content.eyebrow}</Eyebrow>}
        <div className="grid border-l-[length:max(2px,var(--border-w))] border-t-[length:max(2px,var(--border-w))] border-fg sm:grid-cols-2 lg:grid-cols-4">
          {content.items.map((s, i) => (
            <div key={i} className={cn("border-b-[length:max(2px,var(--border-w))] border-r-[length:max(2px,var(--border-w))] border-fg p-8", tone[i % tone.length])}>
              <p className="display text-[clamp(3rem,6vw,5.5rem)] leading-none"><Counter to={s.value} prefix={s.prefix} suffix={s.suffix} decimals={s.decimals} /></p>
              <p className="mt-4 text-sm font-semibold uppercase tracking-[0.08em]">{s.label}{s.sample && " *"}</p>
            </div>
          ))}
        </div>
      </Container>
    </Section>
  );
}

/* STATS-04 · Serif ledger (schema STATS-01) — luxury, hospitality, legal. Hairline-divided row, large serif numerals. */
export function StatsLedger({ content, surface }: SectionProps<StatsRowContent>) {
  return (
    <Section surface={surface}>
      <Container>
        {content.eyebrow && <p className="eyebrow mb-12 text-center text-muted">{content.eyebrow}</p>}
        <div className="grid divide-line sm:grid-cols-2 sm:divide-x lg:grid-cols-4">
          {content.items.map((s, k7) => (
            <Reveal key={k7} className="px-6 py-6 text-center">
              <p className="font-[family-name:var(--font-serif)] text-[clamp(3rem,5vw,4.75rem)] italic leading-none text-accent"><Counter to={s.value} prefix={s.prefix} suffix={s.suffix} decimals={s.decimals} /></p>
              <p className="mt-4 text-sm text-muted">{s.label}</p>
            </Reveal>
          ))}
        </div>
      </Container>
    </Section>
  );
}

/* ───────────── TESTIMONIALS ───────────── */

/* TESTI-03 · Note cards (schema TESTI-01) — local services, cafés, schools. Tilted sticky-note quotes. */
export function TestimonialNotes({ content, surface }: SectionProps<TestimonialQuoteContent>) {
  const tone = ["bg-accent text-accent-fg", "bg-elev", "bg-accent-2 text-bg"];
  return (
    <Section surface={surface} className="overflow-hidden">
      <Container>
        {content.eyebrow && <p className="eyebrow mb-12 text-center text-muted">{content.eyebrow}</p>}
        <div className="grid gap-8 md:grid-cols-3">
          {content.items.map((t, i) => (
            <Reveal key={i} delay={i * 0.08}>
              <figure className={cn("h-full rounded-[var(--r-md)] p-8 shadow-[0_20px_40px_-24px_rgb(0_0_0/0.4)]", tone[i % tone.length], i % 2 ? "rotate-2" : "-rotate-1")}>
                <blockquote className="text-lg leading-relaxed">“{t.quote}”</blockquote>
                <figcaption className="mt-6 flex items-center gap-3">
                  {t.avatar && <Media image={t.avatar} ratio="1/1" className="size-10 rounded-full!" />}
                  <span><b className="block">{t.name}</b><span className="text-sm opacity-75">{t.role}{t.sample && " · sample"}</span></span>
                </figcaption>
              </figure>
            </Reveal>
          ))}
        </div>
      </Container>
    </Section>
  );
}

/* TESTI-04 · Editorial pull-quote (schema TESTI-01) — premium services. One huge quote, the rest as a small list. */
export function TestimonialEditorial({ content, surface }: SectionProps<TestimonialQuoteContent>) {
  const [lead, ...rest] = content.items;
  return (
    <Section surface={surface}>
      <Container className="grid gap-16 lg:grid-cols-12">
        <figure className="lg:col-span-8">
          <span aria-hidden className="display block text-[9rem] leading-[0.6] text-accent">“</span>
          <SplitWords as="p" text={lead.quote} className="display mt-6 text-[clamp(1.8rem,3.6vw,3.2rem)] leading-[1.15]" />
          <figcaption className="mt-8 text-muted"><b className="text-fg">{lead.name}</b> — {lead.role}</figcaption>
        </figure>
        <div className="space-y-8 lg:col-span-4 lg:border-l lg:border-line lg:pl-10">
          {content.eyebrow && <Eyebrow>{content.eyebrow}</Eyebrow>}
          {rest.map((t, k8) => (
            <Reveal key={k8}><blockquote className="text-muted">“{t.quote}”</blockquote><p className="mt-3 text-sm"><b>{t.name}</b>, {t.role}</p></Reveal>
          ))}
        </div>
      </Container>
    </Section>
  );
}

/* ───────────── PROCESS ───────────── */

/* PROCESS-03 · Connected cards (schema PROCESS-01) — agencies, onboarding, courses. Horizontal steps joined by a line. */
export function ProcessConnected({ content, surface }: SectionProps<ProcessStickyContent>) {
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} cta={content.cta} align="split" />
        <div className="relative grid gap-6 md:grid-flow-col md:auto-cols-fr">
          <div aria-hidden className="absolute left-0 right-0 top-7 hidden h-px bg-line-strong md:block" />
          {content.steps.map((s, i) => (
            <Reveal key={i} delay={i * 0.08} className="relative">
              <span className="relative z-10 grid size-14 place-items-center rounded-full border border-line-strong bg-bg font-mono text-sm">{pad2(i + 1)}</span>
              <h3 className="mt-6 text-xl font-semibold">{s.title}</h3>
              <p className="mt-2 text-muted">{s.text}</p>
              {s.duration && <p className="mt-4 font-mono text-xs text-accent">{s.duration}</p>}
            </Reveal>
          ))}
        </div>
      </Container>
    </Section>
  );
}

/* PROCESS-04 · Receipt (schema PROCESS-01) — food, retail, quirky brands. Steps printed like a till receipt. */
export function ProcessReceipt({ content, surface }: SectionProps<ProcessStickyContent>) {
  return (
    <Section surface={surface}>
      <Container className="grid items-center gap-14 lg:grid-cols-2">
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} />
        <Reveal>
          <div className="mx-auto max-w-md bg-[#fbfaf6] p-8 font-mono text-sm text-[#222] shadow-[0_30px_60px_-30px_rgb(0_0_0/0.5)] [mask-image:linear-gradient(#000,#000),radial-gradient(circle_at_8px_100%,transparent_7px,#000_7.5px)] [mask-size:100%_calc(100%-8px),16px_8px] [mask-position:top,bottom] [mask-repeat:no-repeat,repeat-x]">
            <p className="text-center uppercase tracking-[0.2em]">*** {content.eyebrow} ***</p>
            <div className="my-5 border-t border-dashed border-[#222]/40" />
            {content.steps.map((s, i) => (
              <div key={i} className="py-2">
                <div className="flex gap-2"><span>{pad2(i + 1)}</span><span className="uppercase">{s.title}</span><span className="v2-leaders" /><span>{s.duration ?? "✓"}</span></div>
                <p className="pl-7 text-xs opacity-70">{s.text}</p>
              </div>
            ))}
            <div className="my-5 border-t border-dashed border-[#222]/40" />
            {content.cta && <a href={content.cta.href} className="block text-center uppercase underline">{content.cta.label}</a>}
          </div>
        </Reveal>
      </Container>
    </Section>
  );
}

/* ───────────── FAQ ───────────── */

/* FAQ-02 · Open columns (schema FAQ-01) — editorial / clinics / courses. Every answer visible, two columns, no clicks. */
export function FaqColumns({ content, surface }: SectionProps<FaqContent>) {
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} cta={content.cta} align="split" />
        <div className="columns-1 gap-14 md:columns-2">
          {content.items.map((f, i) => (
            <Reveal key={i} className="mb-10 break-inside-avoid border-t border-line pt-6">
              <p className="font-mono text-xs text-accent">Q{pad2(i + 1)}</p>
              <h3 className="mt-2 text-lg font-semibold">{f.q}</h3>
              <p className="mt-2 text-muted">{f.a}</p>
            </Reveal>
          ))}
        </div>
      </Container>
    </Section>
  );
}

/* ───────────── CTA ───────────── */

/* CTA-04 · Postcard (schema CTA-02) — hospitality, florists, weddings. Bordered card with a stamp and a postmark. */
export function CtaPostcard({ content, surface }: SectionProps<CtaBannerContent>) {
  return (
    <Section surface={surface}>
      <Container>
        <Reveal className="relative mx-auto grid max-w-5xl gap-10 border-[length:max(1px,var(--border-w))] border-line-strong bg-elev p-8 md:grid-cols-[1fr_auto_220px] md:p-14">
          <div>
            <h2 className="display text-h2"><Emphasis text={content.headline} /></h2>
            {content.text && <p className="mt-6 max-w-md text-muted">{content.text}</p>}
          </div>
          <div aria-hidden className="hidden w-px bg-line md:block" />
          <div className="flex flex-col items-start justify-between gap-8">
            <span aria-hidden className="grid size-24 rotate-6 place-items-center border-2 border-dashed border-accent text-center text-[10px] font-bold uppercase leading-tight text-accent">First<br />class<br />✦</span>
            <div className="flex flex-col gap-3">
              <Button href={content.cta.href} className="v2-btn">{content.cta.label}</Button>
              {content.secondary && <Button href={content.secondary.href} variant="link" arrow={false}>{content.secondary.label}</Button>}
            </div>
          </div>
        </Reveal>
      </Container>
    </Section>
  );
}

/* CTA-05 · Split block (schema CTA-02) — bold DTC, gyms, agencies. Accent block with a giant arrow link. */
export function CtaSplitBlock({ content }: SectionProps<CtaBannerContent>) {
  return (
    <section data-surface="accent" className="grid md:grid-cols-[1.4fr_1fr]">
      <div className="px-[var(--gutter)] py-20 md:py-28">
        <h2 className="display text-[clamp(2.6rem,6vw,6rem)] leading-[0.92]"><Emphasis text={content.headline} /></h2>
        {content.text && <p className="mt-6 max-w-md text-muted">{content.text}</p>}
      </div>
      <a href={content.cta.href} className="group flex items-end justify-between gap-6 border-t border-line px-[var(--gutter)] py-12 md:border-l md:border-t-0">
        <span className="text-2xl font-semibold">{content.cta.label}</span>
        <span aria-hidden className="display text-[clamp(5rem,12vw,11rem)] leading-none transition-transform duration-500 ease-out-expo group-hover:-rotate-45">→</span>
      </a>
    </section>
  );
}

/* CTA-06 · Stamp circle (schema CTA-01) — studios, creators, cafés. Centred headline orbiting a rotating badge. */
export function CtaStamp({ content, surface }: SectionProps<CtaGiantContent>) {
  return (
    <Section surface={surface}>
      <Container className="flex flex-col items-center text-center">
        {content.eyebrow && <p className="eyebrow text-muted">{content.eyebrow}</p>}
        <SplitWords as="h2" text={content.headline} className="display mt-6 text-[clamp(3rem,9vw,9rem)] leading-[0.9]" />
        <RotatingBadge text={`${content.cta.label} • ${content.cta.label} • `} href={content.cta.href} size={176} wobbly className="mt-12" />
        {content.email && <a href={`mailto:${content.email}`} className="mt-8 text-muted underline underline-offset-4">{content.email}</a>}
      </Container>
    </Section>
  );
}

/* ───────────── GALLERY ───────────── */

/* GALLERY-02 · Filmstrip (schema GALLERY-01) — photographers, films, travel. Sprocket strip with frame numbers. */
export function GalleryFilmstrip({ content, surface }: SectionProps<GalleryContent>) {
  const holes = <div aria-hidden className="h-3 bg-[radial-gradient(circle,var(--bg)_3px,transparent_3.5px)] bg-[length:18px_12px] bg-repeat-x" />;
  return (
    <Section surface={surface}>
      {(content.eyebrow || content.headline) && (
        <Container className="mb-12">
          {content.eyebrow && <Eyebrow>{content.eyebrow}</Eyebrow>}
          {content.headline && <SplitWords as="h2" text={content.headline} className="display text-h2 mt-4" />}
        </Container>
      )}
      <div className="bg-[#0d0d0d] py-3">
        {holes}
        <Marquee duration={55} gap={12} mask={false} className="py-3">
          {content.images.map((img, i) => (
            <figure key={i} className="w-[min(70vw,420px)] shrink-0">
              <Media image={img} ratio="3/2" rounded={false} />
              <figcaption className="mt-2 font-mono text-[10px] tracking-[0.2em] text-[#f5c518]">{pad2(i + 1)}A ▸ KODAK 400</figcaption>
            </figure>
          ))}
        </Marquee>
        {holes}
      </div>
    </Section>
  );
}

/* GALLERY-03 · Mosaic (schema GALLERY-01) — restaurants, venues, interiors. Asymmetric 3-size grid. */
export function GalleryMosaic({ content, surface }: SectionProps<GalleryContent>) {
  const span = ["md:col-span-2 md:row-span-2", "", "", "md:row-span-2", "md:col-span-2", "", "", "md:col-span-2", ""];
  return (
    <Section surface={surface}>
      <Container>
        {content.headline && <SectionHeader eyebrow={content.eyebrow} headline={content.headline} align="center" />}
        <div className="grid auto-rows-[180px] grid-cols-2 gap-3 md:auto-rows-[220px] md:grid-cols-4">
          {content.images.map((img, i) => (
            <Reveal key={i} delay={(i % 4) * 0.05} className={cn("h-full", span[i % span.length])}>
              <Media image={img} ratio="auto" hoverZoom className="h-full! [aspect-ratio:auto]!" />
            </Reveal>
          ))}
        </div>
      </Container>
    </Section>
  );
}

/* ───────────── LOGOS ───────────── */

/* LOGOS-03 · Word wall (schema LOGOS-01) — when clients have no logo files. Names as a typographic wall. */
export function LogosWordWall({ content, surface }: SectionProps<LogosMarqueeContent>) {
  return (
    <Section surface={surface} className="py-20!">
      <Container className="text-center">
        <p className="eyebrow text-muted">{content.caption}</p>
        <p className="display mx-auto mt-8 max-w-5xl text-[clamp(1.6rem,3.4vw,3rem)] leading-[1.25]">
          {content.logos.map((l, i) => (
            <span key={i}>
              <span className="text-fg/55 transition-colors hover:text-fg">{l.name}</span>
              {i < content.logos.length - 1 && <span aria-hidden className="mx-[0.35em] text-accent">/</span>}
            </span>
          ))}
        </p>
      </Container>
    </Section>
  );
}

/* ───────────── PRICE LIST ───────────── */

/* PRICELIST-02 · Menu board (schema PRICELIST-01) — restaurants, cafés, salons, barbers. Two columns, dotted leaders. */
export function MenuBoard({ content, surface }: SectionProps<PriceListContent>) {
  return (
    <Section surface={surface} id="menu">
      <Container className="max-w-5xl">
        <div className="text-center">
          <Eyebrow className="justify-center">{content.eyebrow}</Eyebrow>
          <SplitWords as="h2" text={content.headline} className="display text-h2 mt-4" />
        </div>
        <div className="mt-16 grid gap-x-16 gap-y-14 md:grid-cols-2">
          {content.categories.map((c, k9) => (
            <Reveal key={k9}>
              <h3 className="display border-b border-line-strong pb-3 text-2xl italic">{c.name}</h3>
              <ul className="mt-5 space-y-5">
                {c.items.map((it, k10) => (
                  <li key={k10}>
                    <div className="flex items-baseline gap-2"><span className="font-medium">{it.name}</span><span className="v2-leaders" /><span className="font-mono text-accent">{it.price}</span></div>
                    {it.description && <p className="mt-1 text-sm text-muted">{it.description}</p>}
                  </li>
                ))}
              </ul>
            </Reveal>
          ))}
        </div>
        {content.note && <p className="mt-14 text-center text-sm italic text-muted">{content.note}</p>}
      </Container>
    </Section>
  );
}

/* ───────────── TEAM ───────────── */

/* TEAM-02 · Name rows (schema TEAM-01) — firms, clinics, studios. Big name list; the portrait appears on hover. */
export function TeamRows({ content, surface }: SectionProps<TeamContent>) {
  const [hover, setHover] = useState<number | null>(null);
  return (
    <Section surface={surface}>
      <Container className="grid gap-12 lg:grid-cols-12">
        <div className="lg:col-span-4">
          <SectionHeader eyebrow={content.eyebrow} headline={content.headline} />
          <div className="relative hidden aspect-[4/5] lg:block">
            {content.members.map((m, i) => (
              <motion.div key={i} className="absolute inset-0" animate={{ opacity: (hover ?? 0) === i ? 1 : 0 }} transition={{ duration: 0.4 }}>
                <Media image={m.image} ratio="4/5" />
              </motion.div>
            ))}
          </div>
        </div>
        <ul className="lg:col-span-7 lg:col-start-6" onMouseLeave={() => setHover(null)}>
          {content.members.map((m, i) => (
            <li key={i} onMouseEnter={() => setHover(i)} className="group flex items-baseline justify-between gap-6 border-b border-line py-6">
              <span className="display text-[clamp(1.6rem,3vw,2.6rem)] transition-transform duration-500 ease-out-expo group-hover:translate-x-3">{m.name}</span>
              <span className="text-sm text-muted">{m.role}</span>
            </li>
          ))}
        </ul>
      </Container>
    </Section>
  );
}

/* ───────────── CONTACT ───────────── */

/* CONTACT-03 · Visit card (schema CONTACT-02) — local shops, clinics, restaurants. Business-card block with hours table. */
export function ContactCard({ content, surface }: SectionProps<ContactLocationContent>) {
  const today = new Date().toLocaleDateString("en-GB", { weekday: "long" }).toLowerCase();
  return (
    <Section surface={surface} id="visit">
      <Container className="grid gap-10 lg:grid-cols-2">
        <div>
          <Eyebrow>{content.eyebrow}</Eyebrow>
          <SplitWords as="h2" text={content.headline} className="display text-h2 mt-5" />
          <p className="mt-8 text-lead">{content.address}</p>
          {content.phone && <a href={`tel:${content.phone.replace(/\s/g, "")}`} className="display mt-4 block text-3xl text-accent">{content.phone}</a>}
          <Button href={content.cta.href} className="v2-btn mt-8">{content.cta.label}</Button>
        </div>
        <Reveal className="v2-card p-8">
          <p className="eyebrow mb-6 text-muted">Opening hours</p>
          <table className="w-full text-left">
            <tbody>
              {content.hours.map((h, k11) => (
                <tr key={k11} className={cn("border-b border-line last:border-0", h.day.toLowerCase().startsWith(today.slice(0, 3)) && "text-accent")}>
                  <th className="py-3 font-medium">{h.day}</th><td className="py-3 text-right font-mono text-sm">{h.time}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <a className="mt-6 inline-block text-sm underline underline-offset-4" href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(content.map_query)}`} target="_blank" rel="noreferrer">Open in Maps ↗</a>
        </Reveal>
      </Container>
    </Section>
  );
}
