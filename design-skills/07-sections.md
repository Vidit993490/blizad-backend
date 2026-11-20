# 07 — Body Section Library (29 sections)

Same imports as `06-hero.md`, plus:

```tsx
import { useState, useRef } from "react";
import { motion, AnimatePresence, useScroll, useTransform, useSpring, type MotionValue } from "framer-motion";
import * as Icons from "lucide-react";
import { Counter } from "@/components/ui/motion";
import { cn } from "@/lib/cn";
```

**Shared section header** (used by most sections, keeps rhythm consistent):

```tsx
export function SectionHeader({ eyebrow, index, headline, lead, cta, align = "left" }:
  { eyebrow?: string; index?: string; headline: string; lead?: string; cta?: CTA; align?: "left" | "split" | "center" }) {
  if (align === "split") return (
    <div className="mb-16 grid gap-8 md:mb-24 md:grid-cols-12 md:items-end">
      <div className="md:col-span-7">
        {eyebrow && <Reveal><Eyebrow index={index}>{eyebrow}</Eyebrow></Reveal>}
        <SplitWords as="h2" text={headline} className="display text-h2 mt-5" />
      </div>
      <div className="flex flex-col items-start gap-6 md:col-span-4 md:col-start-9">
        {lead && <Reveal delay={0.2}><p className="text-lead text-muted">{lead}</p></Reveal>}
        {cta && <Reveal delay={0.3}><Button href={cta.href} variant="secondary">{cta.label}</Button></Reveal>}
      </div>
    </div>
  );
  return (
    <div className={cn("mb-14 max-w-3xl md:mb-20", align === "center" && "mx-auto text-center")}>
      {eyebrow && <Reveal><Eyebrow index={index} className={align === "center" ? "justify-center" : ""}>{eyebrow}</Eyebrow></Reveal>}
      <SplitWords as="h2" text={headline} className="display text-h2 mt-5" />
      {lead && <Reveal delay={0.2}><p className="text-lead mt-6 text-muted">{lead}</p></Reveal>}
    </div>
  );
}
```

**Allowed icon names** (the copywriter may only use these strings): `Sparkles, Target, LineChart, Megaphone, Palette, Code2, Search, Bot, Rocket, Layers, ShieldCheck, Zap, Globe, Users, Camera, PenTool, Package, HeartPulse, Stethoscope, Scale, Building2, Utensils, Dumbbell, GraduationCap, Leaf, Clock, MapPin, Phone, Mail, Star, Award, Gem, Wand2, Cpu, Database, Lock, Truck, Wrench, Home`.

```tsx
export function Icon({ name, className }: { name: string; className?: string }) {
  const C = (Icons as unknown as Record<string, React.ComponentType<{ className?: string }>>)[name] ?? Icons.Sparkles;
  return <C className={className} />;
}
```

---

## LOGOS-01 · Logo Marquee
**Inspired by:** UnFoldMart / Halo Lab client strips. **Family:** marquee. **All archetypes.**
Logos without `src` render as tasteful wordmarks (never fake image logos).

```tsx
export type LogosMarqueeContent = { caption: string; logos: { name: string; src?: string }[] }; // 6–14

export function LogosMarquee({ content, surface }: SectionProps<LogosMarqueeContent>) {
  return (
    <Section surface={surface} className="py-14! md:py-20!">
      <Container><p className="eyebrow mb-10 text-center text-subtle">{content.caption}</p></Container>
      <Marquee duration={45} gap={72}>
        {content.logos.map((l) => l.src
          ? <img key={l.name} src={l.src} alt={l.name} className="h-7 w-auto opacity-60 grayscale transition hover:opacity-100 hover:grayscale-0 md:h-8" />
          : <span key={l.name} className="display text-2xl whitespace-nowrap text-subtle transition-colors hover:text-fg md:text-3xl">{l.name}</span>)}
      </Marquee>
    </Section>
  );
}
```

## LOGOS-02 · Logo Tiles + Rating
**Inspired by:** UnFoldMart ("Trusted by 250+ brands" + Clutch rating card + tiled logo grid with hairlines + "Featured on" row). **Family:** grid. **A, F, H, G.**

```tsx
export type LogosTilesContent = {
  headline: string;                                  // "Trusted by 250+ brands"
  rating?: { score: string; label: string };          // "4.9", "rating on Clutch"
  logos: { name: string; src?: string }[];           // 8 or 12
  featured_in?: string[];                            // ["afaqs.com", "brandequity.com"]
};

export function LogosTiles({ content, surface }: SectionProps<LogosTilesContent>) {
  return (
    <Section surface={surface}>
      <Container>
        <div className="mb-10 flex flex-wrap items-end justify-between gap-6">
          <Heading text={content.headline} size="h3" />
          {content.rating && (
            <div className="flex items-center gap-3 rounded-card border border-line bg-elev px-5 py-3">
              <span className="display text-3xl">{content.rating.score}</span>
              <span className="flex text-accent">{Array.from({ length: 5 }).map((_, i) => <Icons.Star key={i} className="size-4 fill-current" />)}</span>
              <span className="text-sm text-muted">{content.rating.label}</span>
            </div>
          )}
        </div>
        <Stagger className="grid grid-cols-2 border-l border-t border-line sm:grid-cols-3 lg:grid-cols-6">
          {content.logos.map((l) => (
            <StaggerItem key={l.name} className="group grid aspect-[3/2] place-items-center border-b border-r border-line p-6 transition-colors hover:bg-fg/[0.03]">
              {l.src
                ? <img src={l.src} alt={l.name} className="max-h-9 w-auto opacity-60 grayscale transition group-hover:opacity-100 group-hover:grayscale-0" />
                : <span className="display text-xl text-subtle transition-colors group-hover:text-fg">{l.name}</span>}
            </StaggerItem>
          ))}
        </Stagger>
        {content.featured_in && (
          <p className="mt-8 flex flex-wrap gap-x-8 gap-y-2 text-sm text-subtle">
            <span>Featured on</span>{content.featured_in.map((f) => <span key={f} className="text-muted">{f}</span>)}
          </p>
        )}
      </Container>
    </Section>
  );
}
```

---

## STATS-01 · Big Numbers Row
**Family:** stats. **All archetypes.** Numbers count up; unit/suffix in accent.

```tsx
export type StatsRowContent = {
  eyebrow?: string;
  items: { value: number; prefix?: string; suffix?: string; decimals?: number; label: string; sample?: boolean }[]; // 3–4
};

export function StatsRow({ content, surface }: SectionProps<StatsRowContent>) {
  return (
    <Section surface={surface}>
      <Container>
        {content.eyebrow && <Reveal><Eyebrow className="mb-12">{content.eyebrow}</Eyebrow></Reveal>}
        <Stagger className="grid grid-cols-2 gap-y-12 md:grid-cols-4">
          {content.items.map((s) => (
            <StaggerItem key={s.label} className="border-l border-line pl-6">
              <p className="display text-h2">
                {s.prefix}<Counter to={s.value} decimals={s.decimals} /><span className="text-accent">{s.suffix}</span>
              </p>
              <p className="mt-3 max-w-[18ch] text-sm text-muted">{s.label}</p>
            </StaggerItem>
          ))}
        </Stagger>
      </Container>
    </Section>
  );
}
```

## STATS-02 · Statement + Numbers
**Family:** stats. **All archetypes.** Big claim left, 2×2 numbers right.

```tsx
export type StatsSplitContent = { eyebrow: string; headline: string; text: string; items: StatsRowContent["items"] }; // items: 4

export function StatsSplit({ content, surface }: SectionProps<StatsSplitContent>) {
  return (
    <Section surface={surface}>
      <Container className="grid gap-16 lg:grid-cols-12">
        <div className="lg:col-span-6">
          <Reveal><Eyebrow>{content.eyebrow}</Eyebrow></Reveal>
          <SplitWords as="h2" text={content.headline} className="display text-h2 mt-5" />
          <Reveal delay={0.2}><p className="text-lead mt-6 text-muted">{content.text}</p></Reveal>
        </div>
        <Stagger className="grid grid-cols-2 gap-px overflow-hidden rounded-card border border-line bg-line lg:col-span-6">
          {content.items.map((s) => (
            <StaggerItem key={s.label} className="bg-bg p-8">
              <p className="display text-h2">{s.prefix}<Counter to={s.value} decimals={s.decimals} /><span className="text-accent">{s.suffix}</span></p>
              <p className="mt-2 text-sm text-muted">{s.label}</p>
            </StaggerItem>
          ))}
        </Stagger>
      </Container>
    </Section>
  );
}
```

---

## ABOUT-01 · Scroll-lit Manifesto
**Inspired by:** award-site "reading" sections — a big paragraph whose words light up as you scroll. **Family:** statement. **All archetypes** (E: slower, G: serif emphasis).

```tsx
export type ManifestoContent = { eyebrow: string; text: string; cta?: CTA }; // text 35–70 words, *emphasis* allowed

function LitWord({ word, progress, range }: { word: string; progress: MotionValue<number>; range: [number, number] }) {
  const opacity = useTransform(progress, range, [0.15, 1]);
  const isEm = word.startsWith("*") || word.endsWith("*");
  return <motion.span style={{ opacity }} className={isEm ? "em" : undefined}>{word.replace(/\*/g, "")} </motion.span>;
}

export function Manifesto({ content, surface }: SectionProps<ManifestoContent>) {
  const ref = useRef<HTMLParagraphElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start 0.85", "end 0.4"] });
  const words = content.text.split(" ");
  return (
    <Section surface={surface}>
      <Container className="grid gap-10 lg:grid-cols-12">
        <div className="lg:col-span-3"><Eyebrow>{content.eyebrow}</Eyebrow></div>
        <div className="lg:col-span-9">
          <p ref={ref} className="display text-[clamp(1.75rem,3.6vw,3.5rem)] leading-[1.12]!" aria-label={content.text.replace(/\*/g, "")}>
            {words.map((w, i) => <LitWord key={i} word={w} progress={scrollYProgress} range={[i / words.length, (i + 1) / words.length]} />)}
          </p>
          {content.cta && <Reveal className="mt-12"><Button href={content.cta.href} variant="secondary">{content.cta.label}</Button></Reveal>}
        </div>
      </Container>
    </Section>
  );
}
```

## ABOUT-02 · Split Story + Image
**Family:** split. **All archetypes.**

```tsx
export type AboutSplitContent = {
  eyebrow: string; headline: string; paragraphs: string[]; // 2–3 short paragraphs
  image: ImageSlot; facts?: { label: string; value: string }[]; // 2–4
  reverse?: boolean;
};

export function AboutSplit({ content, surface }: SectionProps<AboutSplitContent>) {
  return (
    <Section surface={surface}>
      <Container className="grid items-center gap-12 lg:grid-cols-12 lg:gap-20">
        <Reveal className={cn("lg:col-span-5", content.reverse && "lg:order-2")}>
          <Media image={content.image} ratio="4/5" hoverZoom />
        </Reveal>
        <div className="lg:col-span-7">
          <Reveal><Eyebrow>{content.eyebrow}</Eyebrow></Reveal>
          <SplitWords as="h2" text={content.headline} className="display text-h2 mt-5" />
          <div className="mt-8 space-y-5 text-lg text-muted">
            {content.paragraphs.map((p, i) => <Reveal key={i} delay={0.15 + i * 0.1}><p>{p}</p></Reveal>)}
          </div>
          {content.facts && (
            <dl className="mt-10 grid grid-cols-2 gap-6 border-t border-line pt-8">
              {content.facts.map((f) => <div key={f.label}><dt className="text-sm text-muted">{f.label}</dt><dd className="display mt-1 text-h3">{f.value}</dd></div>)}
            </dl>
          )}
        </div>
      </Container>
    </Section>
  );
}
```

---

## SERVICES-01 · Numbered Accordion
**Inspired by:** studio service lists (Sine, Instrument). **Family:** list. **All archetypes.**

```tsx
export type ServicesAccordionContent = {
  eyebrow: string; headline: string; lead?: string;
  items: { title: string; description: string; tags: string[] }[]; // 4–7
};

export function ServicesAccordion({ content, surface }: SectionProps<ServicesAccordionContent>) {
  const [open, setOpen] = useState<number | null>(0);
  return (
    <Section surface={surface} id="services">
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} align="split" />
        <ul className="border-t border-line">
          {content.items.map((s, i) => {
            const isOpen = open === i;
            return (
              <li key={s.title} className="border-b border-line">
                <button onClick={() => setOpen(isOpen ? null : i)} aria-expanded={isOpen} className="group grid w-full grid-cols-[3rem_1fr_auto] items-center gap-4 py-7 text-left md:grid-cols-[6rem_1fr_auto] md:py-9">
                  <span className="eyebrow text-subtle">{String(i + 1).padStart(2, "0")}</span>
                  <span className="display text-h3 transition-transform duration-500 ease-out-expo group-hover:translate-x-2">{s.title}</span>
                  <span className={cn("grid size-10 place-items-center rounded-full border border-line transition-all duration-500", isOpen && "rotate-45 bg-accent text-accent-fg border-accent")}><Icons.Plus className="size-4" /></span>
                </button>
                <AnimatePresence initial={false}>
                  {isOpen && (
                    <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: "auto", opacity: 1 }} exit={{ height: 0, opacity: 0 }} transition={{ duration: 0.5, ease: EASE }} className="overflow-hidden">
                      <div className="grid gap-6 pb-9 md:grid-cols-[6rem_1fr]">
                        <span />
                        <div className="grid gap-6 md:grid-cols-2">
                          <p className="text-lg text-muted">{s.description}</p>
                          <div className="flex flex-wrap content-start gap-2">{s.tags.map((t) => <span key={t} className="rounded-full border border-line px-3 py-1.5 text-sm">{t}</span>)}</div>
                        </div>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </li>
            );
          })}
        </ul>
      </Container>
    </Section>
  );
}
```

## SERVICES-02 · Bento Grid
**Family:** grid. **All archetypes.** Asymmetric 6-col grid; cards have a pointer-following glow.

```tsx
export type ServicesBentoContent = {
  eyebrow: string; headline: string; lead?: string;
  items: { title: string; text: string; icon: string; image?: ImageSlot }[]; // 4–6 (first 2 are large)
};

function GlowCard({ children, className }: { children: React.ReactNode; className?: string }) {
  return (
    <div
      onPointerMove={(e) => {
        const r = e.currentTarget.getBoundingClientRect();
        e.currentTarget.style.setProperty("--mx", `${e.clientX - r.left}px`);
        e.currentTarget.style.setProperty("--my", `${e.clientY - r.top}px`);
      }}
      className={cn("group relative overflow-hidden rounded-card border border-line bg-elev p-8 transition-colors duration-500 hover:border-line-strong", className)}
    >
      <div aria-hidden className="pointer-events-none absolute inset-0 opacity-0 transition-opacity duration-500 group-hover:opacity-100 bg-[radial-gradient(400px_circle_at_var(--mx)_var(--my),color-mix(in_oklab,var(--accent)_14%,transparent),transparent_60%)]" />
      <div className="relative">{children}</div>
    </div>
  );
}

const BENTO_SPANS = ["md:col-span-4 md:row-span-2", "md:col-span-2 md:row-span-2", "md:col-span-2", "md:col-span-2", "md:col-span-2", "md:col-span-6"];

export function ServicesBento({ content, surface }: SectionProps<ServicesBentoContent>) {
  return (
    <Section surface={surface} id="services">
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} />
        <Stagger className="grid auto-rows-[minmax(220px,auto)] gap-4 md:grid-cols-6">
          {content.items.map((s, i) => (
            <StaggerItem key={s.title} className={BENTO_SPANS[i] ?? "md:col-span-2"}>
              <GlowCard className="flex h-full flex-col justify-between gap-10">
                <span className="grid size-12 place-items-center rounded-md bg-fg/5 text-accent"><Icon name={s.icon} className="size-6" /></span>
                {i === 0 && s.image && <Media image={s.image} ratio="16/9" className="my-2" />}
                <div>
                  <h3 className="display text-h3">{s.title}</h3>
                  <p className="mt-3 max-w-md text-muted">{s.text}</p>
                </div>
              </GlowCard>
            </StaggerItem>
          ))}
        </Stagger>
      </Container>
    </Section>
  );
}
```

## SERVICES-03 · Hover-reveal List
**Inspired by:** Obys / Cuberto (huge rows; an image floats next to the cursor on hover; other rows dim). **Family:** list. **G, B, C, D, E.**

```tsx
export type ServicesHoverContent = {
  eyebrow: string; headline: string;
  items: { title: string; meta: string; href?: string; image: ImageSlot }[]; // 4–7
};

export function ServicesHover({ content, surface }: SectionProps<ServicesHoverContent>) {
  const [active, setActive] = useState<number | null>(null);
  const x = useSpring(0, { stiffness: 250, damping: 30 });
  const y = useSpring(0, { stiffness: 250, damping: 30 });
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} />
        <ul
          className="relative border-t border-line"
          onPointerMove={(e) => { const r = e.currentTarget.getBoundingClientRect(); x.set(e.clientX - r.left); y.set(e.clientY - r.top); }}
          onPointerLeave={() => setActive(null)}
        >
          {content.items.map((s, i) => (
            <li key={s.title} onPointerEnter={() => setActive(i)} className={cn("border-b border-line transition-opacity duration-500", active !== null && active !== i && "opacity-30")}>
              <a href={s.href ?? "#"} data-cursor="View" className="flex items-baseline justify-between gap-6 py-6 md:py-8">
                <span className="display text-[clamp(2rem,5.5vw,5rem)]">{s.title}</span>
                <span className="shrink-0 text-sm text-muted">{s.meta}</span>
              </a>
            </li>
          ))}
          <motion.div aria-hidden style={{ x, y }} className="pointer-events-none absolute left-0 top-0 z-10 hidden md:block">
            <AnimatePresence>
              {active !== null && (
                <motion.div key={active} initial={{ opacity: 0, scale: 0.6, rotate: -6 }} animate={{ opacity: 1, scale: 1, rotate: 0 }} exit={{ opacity: 0, scale: 0.6 }} transition={{ duration: 0.4, ease: EASE }} className="-translate-x-1/2 -translate-y-1/2">
                  <Media image={content.items[active].image} ratio="4/3" className="w-[320px]" />
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        </ul>
      </Container>
    </Section>
  );
}
```

## SERVICES-04 · Sticky Stacking Cards
**Family:** stack. **All archetypes** (motion ≥ 2). Cards pin on top of each other; earlier cards scale down.

```tsx
export type ServicesStackContent = {
  eyebrow: string; headline: string;
  items: { title: string; text: string; bullets: string[]; image: ImageSlot }[]; // 3–5
};

function StackCard({ item, i, total, progress }: { item: ServicesStackContent["items"][number]; i: number; total: number; progress: MotionValue<number> }) {
  const scale = useTransform(progress, [i / total, 1], [1, 1 - (total - i) * 0.04]);
  return (
    <div className="sticky top-24 h-[80vh] min-h-[520px] pt-[calc(var(--i)*28px)]" style={{ ["--i" as string]: i }}>
      <motion.article style={{ scale }} className="grid h-full origin-top gap-8 overflow-hidden rounded-card border border-line bg-elev p-8 md:grid-cols-2 md:p-12">
        <div className="flex flex-col justify-between">
          <span className="eyebrow text-accent">{String(i + 1).padStart(2, "0")} / {String(total).padStart(2, "0")}</span>
          <div>
            <h3 className="display text-h2">{item.title}</h3>
            <p className="text-lead mt-5 text-muted">{item.text}</p>
            <ul className="mt-8 space-y-3">{item.bullets.map((b) => <li key={b} className="flex gap-3"><Icons.Check className="mt-1 size-4 shrink-0 text-accent" />{b}</li>)}</ul>
          </div>
        </div>
        <Media image={item.image} ratio="auto" className="h-full min-h-[240px]" />
      </motion.article>
    </div>
  );
}

export function ServicesStack({ content, surface }: SectionProps<ServicesStackContent>) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end end"] });
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} />
        <div ref={ref} className="relative">
          {content.items.map((it, i) => <StackCard key={it.title} item={it} i={i} total={content.items.length} progress={scrollYProgress} />)}
        </div>
      </Container>
    </Section>
  );
}
```

---

## FEATURES-01 · Tabs + Screenshot
**Family:** tabs. **A, F, H.** For SaaS/AI products.

```tsx
export type FeatureTabsContent = {
  eyebrow: string; headline: string;
  tabs: { label: string; title: string; text: string; image: ImageSlot }[]; // 3–5
};

export function FeatureTabs({ content, surface }: SectionProps<FeatureTabsContent>) {
  const [i, setI] = useState(0);
  const t = content.tabs[i];
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} align="center" />
        <div role="tablist" className="isolate mx-auto mb-10 flex w-fit flex-wrap justify-center gap-1 rounded-full border border-line bg-elev p-1">
          {content.tabs.map((tab, k) => (
            <button key={tab.label} role="tab" aria-selected={k === i} onClick={() => setI(k)} className={cn("relative rounded-full px-5 py-2.5 text-sm transition-colors", k === i ? "text-accent-fg" : "text-muted hover:text-fg")}>
              {k === i && <motion.span layoutId="tab-pill" className="absolute inset-0 -z-10 rounded-full bg-accent" transition={{ duration: 0.5, ease: EASE }} />}
              {tab.label}
            </button>
          ))}
        </div>
        <div className="grid items-center gap-10 lg:grid-cols-12">
          <AnimatePresence mode="wait">
            <motion.div key={i} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -16 }} transition={{ duration: 0.4, ease: EASE }} className="lg:col-span-4">
              <h3 className="display text-h3">{t.title}</h3>
              <p className="text-lead mt-4 text-muted">{t.text}</p>
            </motion.div>
          </AnimatePresence>
          <div className="lg:col-span-8">
            <AnimatePresence mode="wait">
              <motion.div key={i} initial={{ opacity: 0, scale: 0.97 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.97 }} transition={{ duration: 0.5, ease: EASE }}
                className="rounded-card border border-line-strong bg-elev p-2">
                <Media image={t.image} ratio="16/10" />
              </motion.div>
            </AnimatePresence>
          </div>
        </div>
      </Container>
    </Section>
  );
}
```

---

## WORK-01 · Case Study Grid
**Family:** grid. **All archetypes.** Two columns, the right column offset down for rhythm.

```tsx
export type WorkGridContent = {
  eyebrow: string; headline: string; cta?: CTA;
  items: { title: string; client: string; tags: string[]; metric?: string; image: ImageSlot; href?: string }[]; // 4 or 6
};

export function WorkGrid({ content, surface }: SectionProps<WorkGridContent>) {
  return (
    <Section surface={surface} id="work">
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} cta={content.cta} align="split" />
        <div className="grid gap-x-8 gap-y-16 md:grid-cols-2">
          {content.items.map((w, i) => (
            <Reveal key={w.title} delay={(i % 2) * 0.1} className={cn(i % 2 === 1 && "md:mt-32")}>
              <a href={w.href ?? "#"} data-cursor="View" className="group block">
                <div className="relative">
                  <Media image={w.image} ratio={i % 3 === 0 ? "4/5" : "4/3"} hoverZoom />
                  {w.metric && <span className="absolute left-4 top-4 rounded-full bg-accent px-3 py-1.5 text-sm font-semibold text-accent-fg">{w.metric}</span>}
                </div>
                <div className="mt-5 flex items-start justify-between gap-4">
                  <div>
                    <h3 className="display text-h3 transition-colors group-hover:text-accent">{w.title}</h3>
                    <p className="mt-1 text-muted">{w.client}</p>
                  </div>
                  <div className="flex flex-wrap justify-end gap-2">{w.tags.map((t) => <span key={t} className="rounded-full border border-line px-3 py-1 text-xs text-muted">{t}</span>)}</div>
                </div>
              </a>
            </Reveal>
          ))}
        </div>
      </Container>
    </Section>
  );
}
```

## WORK-02 · Horizontal Pinned Gallery
**Family:** horizontal. **A, B, C, D, F, G** (motion ≥ 2). Vertical scroll drives a horizontal track. Mobile falls back to a snap carousel.

```tsx
export type WorkHorizontalContent = WorkGridContent;

export function WorkHorizontal({ content, surface }: SectionProps<WorkHorizontalContent>) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end end"] });
  const x = useTransform(scrollYProgress, [0, 1], ["0%", `-${(content.items.length - 1) * 72}vw`]);
  return (
    <Section surface={surface} bleed>
      <div ref={ref} className="relative hidden md:block" style={{ height: `${content.items.length * 80}vh` }}>
        <div className="sticky top-0 flex h-screen flex-col justify-center overflow-hidden">
          <Container className="mb-10 flex items-end justify-between">
            <div><Eyebrow>{content.eyebrow}</Eyebrow><Heading text={content.headline} className="mt-4" /></div>
            {content.cta && <Button href={content.cta.href} variant="secondary">{content.cta.label}</Button>}
          </Container>
          <motion.div style={{ x }} className="flex gap-8 pl-[var(--gutter)]">
            {content.items.map((w) => (
              <a key={w.title} href={w.href ?? "#"} data-cursor="View" className="group w-[64vw] shrink-0">
                <Media image={w.image} ratio="16/9" hoverZoom />
                <div className="mt-5 flex justify-between"><h3 className="display text-h3">{w.title}</h3><span className="text-muted">{w.client}</span></div>
              </a>
            ))}
          </motion.div>
        </div>
      </div>
      <div className="section-y md:hidden">
        <Container className="mb-8"><Eyebrow>{content.eyebrow}</Eyebrow><Heading text={content.headline} className="mt-4" /></Container>
        <div className="flex snap-x snap-mandatory gap-4 overflow-x-auto px-[var(--gutter)]">
          {content.items.map((w) => (
            <a key={w.title} href={w.href ?? "#"} className="w-[82vw] shrink-0 snap-center">
              <Media image={w.image} ratio="4/5" /><h3 className="display mt-4 text-h3">{w.title}</h3>
            </a>
          ))}
        </div>
      </div>
    </Section>
  );
}
```

## WORK-03 · Alternating Feature Rows
**Family:** split. **All archetypes.** Big image one side, story + metric the other; sides alternate.

```tsx
export type WorkRowsContent = {
  eyebrow: string; headline: string;
  items: { title: string; text: string; metric?: string; metric_label?: string; image: ImageSlot; cta?: CTA }[]; // 2–4
};

export function WorkRows({ content, surface }: SectionProps<WorkRowsContent>) {
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} />
        <div className="space-y-24 md:space-y-36">
          {content.items.map((w, i) => (
            <div key={w.title} className="grid items-center gap-10 md:grid-cols-12">
              <Reveal className={cn("md:col-span-7", i % 2 === 1 && "md:order-2")}><Media image={w.image} ratio="4/3" hoverZoom /></Reveal>
              <div className="md:col-span-5">
                <Reveal><span className="eyebrow text-subtle">{String(i + 1).padStart(2, "0")}</span></Reveal>
                <SplitWords as="h3" text={w.title} className="display text-h2 mt-4" />
                <Reveal delay={0.2}><p className="text-lead mt-5 text-muted">{w.text}</p></Reveal>
                {w.metric && (
                  <Reveal delay={0.3} className="mt-8 border-l-2 border-accent pl-5">
                    <p className="display text-h2">{w.metric}</p><p className="text-sm text-muted">{w.metric_label}</p>
                  </Reveal>
                )}
                {w.cta && <Reveal delay={0.4} className="mt-8"><Button href={w.cta.href} variant="link" arrow={false}>{w.cta.label}</Button></Reveal>}
              </div>
            </div>
          ))}
        </div>
      </Container>
    </Section>
  );
}
```

## WORK-04 · Card Fan (as a body section)
Reuse `HeroCardFan` with `as="h2"` semantics: register `WORK-04 → HeroCardFan` and render it with `surface` support and normal section padding (`pt-24` instead of `pt-36`). Content schema = `HeroCardFanContent`.

---

## PROCESS-01 · Sticky Steps
**Family:** steps. **All archetypes.** Title pinned left; steps scroll on the right, each lighting up its number.

```tsx
export type ProcessStickyContent = {
  eyebrow: string; headline: string; lead: string; cta?: CTA;
  steps: { title: string; text: string; duration?: string }[]; // 3–6
};

export function ProcessSticky({ content, surface }: SectionProps<ProcessStickyContent>) {
  return (
    <Section surface={surface}>
      <Container className="grid gap-16 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <div className="lg:sticky lg:top-32">
            <Eyebrow>{content.eyebrow}</Eyebrow>
            <SplitWords as="h2" text={content.headline} className="display text-h2 mt-5" />
            <p className="text-lead mt-6 text-muted">{content.lead}</p>
            {content.cta && <div className="mt-8"><Button href={content.cta.href}>{content.cta.label}</Button></div>}
          </div>
        </div>
        <ol className="lg:col-span-6 lg:col-start-7">
          {content.steps.map((s, i) => (
            <motion.li key={s.title} initial={{ opacity: 0.25 }} whileInView={{ opacity: 1 }} viewport={{ margin: "-40% 0px -40% 0px" }} transition={{ duration: 0.5 }}
              className="grid grid-cols-[4rem_1fr] gap-4 border-t border-line py-10">
              <span className="display text-h3 text-accent">{String(i + 1).padStart(2, "0")}</span>
              <div>
                <div className="flex flex-wrap items-baseline justify-between gap-3"><h3 className="display text-h3">{s.title}</h3>{s.duration && <span className="eyebrow text-subtle">{s.duration}</span>}</div>
                <p className="mt-3 text-lg text-muted">{s.text}</p>
              </div>
            </motion.li>
          ))}
        </ol>
      </Container>
    </Section>
  );
}
```

## PROCESS-02 · Horizontal Timeline
**Family:** steps. **All archetypes.** A progress line fills as the row enters.

```tsx
export type ProcessTimelineContent = ProcessStickyContent;

export function ProcessTimeline({ content, surface }: SectionProps<ProcessTimelineContent>) {
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} />
        <div className="relative">
          <div className="absolute left-0 right-0 top-[11px] hidden h-px bg-line md:block" />
          <motion.div initial={{ scaleX: 0 }} whileInView={{ scaleX: 1 }} viewport={{ once: true, margin: "-20% 0px" }} transition={{ duration: 1.6, ease: EASE }}
            className="absolute left-0 right-0 top-[11px] hidden h-px origin-left bg-accent md:block" />
          <Stagger className="grid gap-10 md:grid-cols-4" gap={0.15}>
            {content.steps.map((s, i) => (
              <StaggerItem key={s.title}>
                <span className="relative z-10 grid size-6 place-items-center rounded-full border border-accent bg-bg"><span className="size-2 rounded-full bg-accent" /></span>
                <p className="eyebrow mt-6 text-subtle">Step {i + 1}{s.duration ? ` · ${s.duration}` : ""}</p>
                <h3 className="display mt-3 text-h3">{s.title}</h3>
                <p className="mt-3 text-muted">{s.text}</p>
              </StaggerItem>
            ))}
          </Stagger>
        </div>
      </Container>
    </Section>
  );
}
```

---

## TESTI-01 · Big Quote Switcher
**Family:** quote. **All archetypes.**

```tsx
export type TestimonialQuoteContent = { eyebrow?: string; items: { quote: string; name: string; role: string; avatar?: ImageSlot; sample?: boolean }[] }; // 2–5, quote ≤ 40 words

export function TestimonialQuote({ content, surface }: SectionProps<TestimonialQuoteContent>) {
  const [i, setI] = useState(0);
  const t = content.items[i];
  return (
    <Section surface={surface}>
      <Container className="max-w-5xl!">
        {content.eyebrow && <Eyebrow className="mb-10">{content.eyebrow}</Eyebrow>}
        <Icons.Quote className="mb-8 size-10 text-accent" />
        <AnimatePresence mode="wait">
          <motion.figure key={i} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -20 }} transition={{ duration: 0.5, ease: EASE }}>
            <blockquote className="display text-[clamp(1.75rem,3.4vw,3.25rem)] leading-[1.15]!">“{t.quote}”</blockquote>
            <figcaption className="mt-10 flex items-center gap-4">
              {t.avatar && <Media image={t.avatar} ratio="1/1" className="size-14 rounded-full!" />}
              <div><p className="font-medium">{t.name}</p><p className="text-sm text-muted">{t.role}</p></div>
            </figcaption>
          </motion.figure>
        </AnimatePresence>
        {content.items.length > 1 && (
          <div className="mt-12 flex items-center gap-3">
            {content.items.map((_, k) => (
              <button key={k} onClick={() => setI(k)} aria-label={`Testimonial ${k + 1}`} className={cn("h-1 rounded-full transition-all duration-500", k === i ? "w-12 bg-accent" : "w-6 bg-line-strong hover:bg-fg/40")} />
            ))}
          </div>
        )}
      </Container>
    </Section>
  );
}
```

## TESTI-02 · Review Marquee Wall
**Family:** marquee. **A, B, D, F, G.** Two rows moving in opposite directions.

```tsx
export type TestimonialWallContent = { eyebrow: string; headline: string; items: TestimonialQuoteContent["items"] }; // 6–12, quote ≤ 30 words

function ReviewCard({ t }: { t: TestimonialQuoteContent["items"][number] }) {
  return (
    <figure className="w-[360px] shrink-0 rounded-card border border-line bg-elev p-7">
      <div className="flex gap-0.5 text-accent">{Array.from({ length: 5 }).map((_, i) => <Icons.Star key={i} className="size-4 fill-current" />)}</div>
      <blockquote className="mt-4 leading-relaxed">“{t.quote}”</blockquote>
      <figcaption className="mt-6 flex items-center gap-3">
        {t.avatar && <Media image={t.avatar} ratio="1/1" className="size-10 rounded-full!" />}
        <div><p className="text-sm font-medium">{t.name}</p><p className="text-xs text-muted">{t.role}</p></div>
      </figcaption>
    </figure>
  );
}

export function TestimonialWall({ content, surface }: SectionProps<TestimonialWallContent>) {
  const half = Math.ceil(content.items.length / 2);
  return (
    <Section surface={surface}>
      <Container><SectionHeader eyebrow={content.eyebrow} headline={content.headline} align="center" /></Container>
      <div className="space-y-4">
        <Marquee duration={60} gap={16}>{content.items.slice(0, half).map((t) => <ReviewCard key={t.name} t={t} />)}</Marquee>
        <Marquee duration={60} gap={16} reverse>{content.items.slice(half).map((t) => <ReviewCard key={t.name} t={t} />)}</Marquee>
      </div>
    </Section>
  );
}
```

---

## PRICING-01 · Tiers + Billing Toggle
**Family:** pricing. **A, F, H, G.**

```tsx
export type PricingContent = {
  eyebrow: string; headline: string; lead?: string;
  currency: string;                                    // "$", "₹", "€"
  yearly_discount_label?: string;                      // "Save 20%"
  plans: { name: string; price_monthly: number | string; price_yearly?: number | string; period: string; description: string; features: string[]; cta: CTA; featured?: boolean }[]; // 2–4
};

export function Pricing({ content, surface }: SectionProps<PricingContent>) {
  const hasYearly = content.plans.some((p) => p.price_yearly !== undefined);
  const [yearly, setYearly] = useState(false);
  return (
    <Section surface={surface} id="pricing">
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} lead={content.lead} align="center" />
        {hasYearly && (
          <div className="mx-auto mb-12 flex w-fit items-center gap-1 rounded-full border border-line bg-elev p-1 text-sm">
            {["Monthly", "Yearly"].map((l, k) => (
              <button key={l} onClick={() => setYearly(k === 1)} className={cn("rounded-full px-5 py-2 transition-colors", yearly === (k === 1) ? "bg-fg text-bg" : "text-muted")}>
                {l}{k === 1 && content.yearly_discount_label && <span className="ml-2 text-accent">{content.yearly_discount_label}</span>}
              </button>
            ))}
          </div>
        )}
        <Stagger className={cn("grid gap-4", content.plans.length === 2 ? "md:grid-cols-2 max-w-4xl mx-auto" : content.plans.length === 4 ? "md:grid-cols-2 lg:grid-cols-4" : "md:grid-cols-3")}>
          {content.plans.map((p) => {
            const price = yearly && p.price_yearly !== undefined ? p.price_yearly : p.price_monthly;
            return (
              <StaggerItem key={p.name} className={cn("relative flex flex-col rounded-card border p-8", p.featured ? "border-accent bg-elev shadow-[0_0_0_1px_var(--accent),0_30px_80px_-30px_color-mix(in_oklab,var(--accent)_45%,transparent)]" : "border-line")}>
                {p.featured && <span className="absolute -top-3 left-8 rounded-full bg-accent px-3 py-1 text-xs font-semibold text-accent-fg">Most popular</span>}
                <h3 className="text-lg font-medium">{p.name}</h3>
                <p className="mt-2 text-sm text-muted">{p.description}</p>
                <p className="mt-8 flex items-baseline gap-1">
                  <span className="display text-h2">{typeof price === "number" ? `${content.currency}${price}` : price}</span>
                  <span className="text-sm text-muted">{p.period}</span>
                </p>
                <ul className="mt-8 flex-1 space-y-3 text-sm">{p.features.map((f) => <li key={f} className="flex gap-3"><Icons.Check className="size-4 shrink-0 text-accent" />{f}</li>)}</ul>
                <Button href={p.cta.href} variant={p.featured ? "primary" : "secondary"} className="mt-10 w-full">{p.cta.label}</Button>
              </StaggerItem>
            );
          })}
        </Stagger>
      </Container>
    </Section>
  );
}
```

## PRICELIST-01 · Menu / Price List
**Family:** list. **All archetypes.** Restaurants, salons, gyms (class lists), clinics (treatments).

```tsx
export type PriceListContent = {
  eyebrow: string; headline: string; note?: string;
  categories: { name: string; items: { name: string; description?: string; price: string }[] }[]; // 2–4 categories, 3–8 items each
};

export function PriceList({ content, surface }: SectionProps<PriceListContent>) {
  const [cat, setCat] = useState(0);
  const c = content.categories[cat];
  return (
    <Section surface={surface} id="menu">
      <Container className="max-w-5xl!">
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} align="center" />
        <div className="mb-12 flex flex-wrap justify-center gap-6 border-b border-line">
          {content.categories.map((k, i) => (
            <button key={k.name} onClick={() => setCat(i)} className={cn("relative pb-4 text-sm uppercase tracking-[0.18em] transition-colors", i === cat ? "text-fg" : "text-muted hover:text-fg")}>
              {k.name}{i === cat && <motion.span layoutId="cat-line" className="absolute inset-x-0 -bottom-px h-px bg-accent" />}
            </button>
          ))}
        </div>
        <AnimatePresence mode="wait">
          <motion.ul key={cat} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.4 }} className="grid gap-x-16 gap-y-8 md:grid-cols-2">
            {c.items.map((it) => (
              <li key={it.name}>
                <div className="flex items-baseline gap-3">
                  <span className="display text-xl">{it.name}</span>
                  <span aria-hidden className="flex-1 translate-y-[-4px] border-b border-dotted border-line-strong" />
                  <span className="font-medium text-accent">{it.price}</span>
                </div>
                {it.description && <p className="mt-1 text-sm text-muted">{it.description}</p>}
              </li>
            ))}
          </motion.ul>
        </AnimatePresence>
        {content.note && <p className="mt-12 text-center text-sm text-subtle">{content.note}</p>}
      </Container>
    </Section>
  );
}
```

---

## TEAM-01 · Portrait Grid
**Family:** grid. **All archetypes.** Grayscale portraits that warm to colour on hover.

```tsx
export type TeamContent = { eyebrow: string; headline: string; members: { name: string; role: string; image: ImageSlot }[] }; // 3–8

export function Team({ content, surface }: SectionProps<TeamContent>) {
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} />
        <Stagger className="grid grid-cols-2 gap-x-4 gap-y-10 md:grid-cols-4">
          {content.members.map((m) => (
            <StaggerItem key={m.name} className="group">
              <Media image={m.image} ratio="3/4" className="grayscale transition-[filter] duration-700 group-hover:grayscale-0" />
              <p className="mt-4 font-medium">{m.name}</p><p className="text-sm text-muted">{m.role}</p>
            </StaggerItem>
          ))}
        </Stagger>
      </Container>
    </Section>
  );
}
```

## GALLERY-01 · Parallax Gallery
**Family:** gallery. **B, E, G, H, D.** Three columns moving at different speeds.

```tsx
export type GalleryContent = { eyebrow?: string; headline?: string; images: ImageSlot[] }; // 6 or 9

function ParallaxCol({ images, speed, progress }: { images: ImageSlot[]; speed: number; progress: MotionValue<number> }) {
  const y = useTransform(progress, [0, 1], [0, speed]);
  return <motion.div style={{ y }} className="flex flex-col gap-4">{images.map((im, i) => <Media key={i} image={im} ratio={i % 2 ? "4/5" : "3/4"} hoverZoom />)}</motion.div>;
}

export function Gallery({ content, surface }: SectionProps<GalleryContent>) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] });
  const cols = [0, 1, 2].map((c) => content.images.filter((_, i) => i % 3 === c));
  return (
    <Section surface={surface} className="overflow-hidden">
      <Container>
        {content.headline && <SectionHeader eyebrow={content.eyebrow} headline={content.headline} align="center" />}
        <div ref={ref} className="grid grid-cols-2 gap-4 md:grid-cols-3">
          <ParallaxCol images={cols[0]} speed={-80} progress={scrollYProgress} />
          <ParallaxCol images={cols[1]} speed={80} progress={scrollYProgress} />
          <div className="hidden md:block"><ParallaxCol images={cols[2]} speed={-140} progress={scrollYProgress} /></div>
        </div>
      </Container>
    </Section>
  );
}
```

## BLOG-01 · Latest Posts
**Family:** grid. **All archetypes.**

```tsx
export type BlogContent = { eyebrow: string; headline: string; cta?: CTA; posts: { title: string; category: string; date: string; image: ImageSlot; href: string }[] }; // 3

export function Blog({ content, surface }: SectionProps<BlogContent>) {
  return (
    <Section surface={surface}>
      <Container>
        <SectionHeader eyebrow={content.eyebrow} headline={content.headline} cta={content.cta} align="split" />
        <Stagger className="grid gap-8 md:grid-cols-3">
          {content.posts.map((p) => (
            <StaggerItem key={p.title}>
              <a href={p.href} className="group block">
                <Media image={p.image} ratio="4/3" hoverZoom />
                <p className="eyebrow mt-5 text-subtle">{p.category} · {p.date}</p>
                <h3 className="mt-3 text-xl font-medium leading-snug transition-colors group-hover:text-accent">{p.title}</h3>
              </a>
            </StaggerItem>
          ))}
        </Stagger>
      </Container>
    </Section>
  );
}
```

---

## FAQ-01 · Sticky Title + Accordion
**Family:** accordion. **All archetypes.**

```tsx
export type FaqContent = { eyebrow: string; headline: string; lead?: string; cta?: CTA; items: { q: string; a: string }[] }; // 5–8

export function Faq({ content, surface }: SectionProps<FaqContent>) {
  const [open, setOpen] = useState<number | null>(null);
  return (
    <Section surface={surface} id="faq">
      <Container className="grid gap-12 lg:grid-cols-12">
        <div className="lg:col-span-4"><div className="lg:sticky lg:top-32">
          <Eyebrow>{content.eyebrow}</Eyebrow>
          <Heading text={content.headline} className="mt-5" />
          {content.lead && <p className="mt-6 text-muted">{content.lead}</p>}
          {content.cta && <div className="mt-8"><Button href={content.cta.href} variant="secondary">{content.cta.label}</Button></div>}
        </div></div>
        <ul className="lg:col-span-7 lg:col-start-6">
          {content.items.map((f, i) => (
            <li key={f.q} className="border-b border-line">
              <button onClick={() => setOpen(open === i ? null : i)} aria-expanded={open === i} className="flex w-full items-center justify-between gap-6 py-6 text-left text-lg font-medium">
                {f.q}<Icons.ChevronDown className={cn("size-5 shrink-0 transition-transform duration-500", open === i && "rotate-180 text-accent")} />
              </button>
              <AnimatePresence initial={false}>
                {open === i && (
                  <motion.div initial={{ height: 0 }} animate={{ height: "auto" }} exit={{ height: 0 }} transition={{ duration: 0.4, ease: EASE }} className="overflow-hidden">
                    <p className="pb-6 pr-10 text-muted">{f.a}</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </li>
          ))}
        </ul>
      </Container>
    </Section>
  );
}
```

---

## CTA-01 · Giant Type + Magnetic Button
**Inspired by:** studio sign-offs ("Let's talk" filling the screen, a round magnetic button). **Family:** cta. **All archetypes.**

```tsx
export type CtaGiantContent = { eyebrow?: string; headline: string; cta: CTA; email?: string }; // headline ≤ 5 words

export function CtaGiant({ content, surface }: SectionProps<CtaGiantContent>) {
  return (
    <Section surface={surface} className="overflow-hidden">
      <Container className="relative">
        {content.eyebrow && <Reveal><Eyebrow>{content.eyebrow}</Eyebrow></Reveal>}
        <SplitWords as="h2" text={content.headline} className="display text-mega mt-6" stagger={0.08} />
        <div className="mt-12 flex flex-col items-start justify-between gap-10 border-t border-line pt-10 md:flex-row md:items-center">
          {content.email && <a href={`mailto:${content.email}`} className="text-h3 display underline decoration-line-strong underline-offset-8 transition-colors hover:decoration-accent">{content.email}</a>}
          <Magnetic strength={0.5}>
            <a href={content.cta.href} className="grid size-40 place-items-center rounded-full bg-accent text-center font-medium text-accent-fg transition-transform duration-500 ease-out-expo hover:scale-105 md:size-48">
              <span className="flex flex-col items-center gap-2">{content.cta.label}<Icons.ArrowUpRight className="size-6" /></span>
            </a>
          </Magnetic>
        </div>
      </Container>
    </Section>
  );
}
```

## CTA-02 · Accent Banner
**Family:** cta. **All archetypes.** Use with `surface="accent"`.

```tsx
export type CtaBannerContent = { headline: string; text?: string; cta: CTA; secondary?: CTA };

export function CtaBanner({ content, surface = "accent" }: SectionProps<CtaBannerContent>) {
  return (
    <Section surface={surface}>
      <Container className="grid items-end gap-10 md:grid-cols-12">
        <div className="md:col-span-8">
          <SplitWords as="h2" text={content.headline} className="display text-h2" />
          {content.text && <Reveal delay={0.2}><p className="text-lead mt-6 max-w-xl text-muted">{content.text}</p></Reveal>}
        </div>
        <Reveal delay={0.3} className="flex flex-wrap gap-3 md:col-span-4 md:justify-end">
          <Button href={content.cta.href} variant="invert" size="lg">{content.cta.label}</Button>
          {content.secondary && <Button href={content.secondary.href} variant="link" arrow={false}>{content.secondary.label}</Button>}
        </Reveal>
      </Container>
    </Section>
  );
}
```

## CTA-03 · Marquee CTA
**Family:** marquee. **B, C, D, G, A.** The whole band is a link; giant text scrolls; hovering slows it and flips colours.

```tsx
export type CtaMarqueeContent = { marquee_text: string; cta: CTA }; // "Let's work together —"

export function CtaMarquee({ content, surface }: SectionProps<CtaMarqueeContent>) {
  return (
    <Section surface={surface} bleed>
      <a href={content.cta.href} aria-label={content.cta.label} className="group block border-y border-line py-10 transition-colors duration-500 hover:bg-accent hover:text-accent-fg md:py-16">
        <Marquee duration={22} mask={false} gap={56}>
          <span className="display flex items-center gap-14 text-mega whitespace-nowrap">
            {content.marquee_text}<Icons.ArrowUpRight className="size-[0.6em] transition-transform duration-500 group-hover:rotate-45" />
          </span>
        </Marquee>
      </a>
    </Section>
  );
}
```

---

## CONTACT-01 · Form + Details
**Family:** form. **All archetypes.** Client-side validation, success state. Wire `action` to your backend.

```tsx
export type ContactFormContent = {
  eyebrow: string; headline: string; lead: string;
  budget_options?: string[];                    // ["< $10k", "$10–25k", "$25–50k", "$50k+"]
  details: { email?: string; phone?: string; address?: string };
  submit_label: string; success_message: string;
};

export function ContactForm({ content, surface }: SectionProps<ContactFormContent>) {
  const [sent, setSent] = useState(false);
  const [budget, setBudget] = useState<string | null>(null);
  const field = "w-full border-b border-line-strong bg-transparent py-4 text-lg outline-none transition-colors placeholder:text-subtle focus:border-accent";
  return (
    <Section surface={surface} id="contact">
      <Container className="grid gap-16 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <Eyebrow>{content.eyebrow}</Eyebrow>
          <SplitWords as="h2" text={content.headline} className="display text-h2 mt-5" />
          <p className="text-lead mt-6 text-muted">{content.lead}</p>
          <dl className="mt-12 space-y-6">
            {content.details.email && <div><dt className="eyebrow text-subtle">Email</dt><dd className="mt-2 text-xl"><a href={`mailto:${content.details.email}`} className="hover:text-accent">{content.details.email}</a></dd></div>}
            {content.details.phone && <div><dt className="eyebrow text-subtle">Phone</dt><dd className="mt-2 text-xl"><a href={`tel:${content.details.phone}`} className="hover:text-accent">{content.details.phone}</a></dd></div>}
            {content.details.address && <div><dt className="eyebrow text-subtle">Studio</dt><dd className="mt-2 text-xl">{content.details.address}</dd></div>}
          </dl>
        </div>
        <div className="lg:col-span-6 lg:col-start-7">
          {sent ? (
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="rounded-card border border-line bg-elev p-10">
              <Icons.CheckCircle2 className="size-10 text-accent" /><p className="display mt-6 text-h3">{content.success_message}</p>
            </motion.div>
          ) : (
            <form onSubmit={(e) => { e.preventDefault(); if (e.currentTarget.checkValidity()) setSent(true); }} className="space-y-2">
              <input required name="name" placeholder="Your name" className={field} autoComplete="name" />
              <input required type="email" name="email" placeholder="Email address" className={field} autoComplete="email" />
              <input name="company" placeholder="Company (optional)" className={field} autoComplete="organization" />
              {content.budget_options && (
                <fieldset className="py-6">
                  <legend className="mb-4 text-sm text-muted">Budget</legend>
                  <div className="flex flex-wrap gap-2">
                    {content.budget_options.map((b) => (
                      <button type="button" key={b} onClick={() => setBudget(b)} className={cn("rounded-full border px-4 py-2 text-sm transition-colors", budget === b ? "border-accent bg-accent text-accent-fg" : "border-line hover:border-line-strong")}>{b}</button>
                    ))}
                  </div>
                </fieldset>
              )}
              <textarea required name="message" rows={4} placeholder="Tell us about the project" className={cn(field, "resize-none")} />
              <div className="pt-8"><button type="submit" className="inline-flex h-14 items-center gap-3 rounded-btn bg-accent px-8 font-medium text-accent-fg transition hover:brightness-110">{content.submit_label}<Icons.ArrowRight className="size-4" /></button></div>
            </form>
          )}
        </div>
      </Container>
    </Section>
  );
}
```

## CONTACT-02 · Location + Hours
**Family:** split. **All archetypes.** Local businesses: clinics, restaurants, salons, gyms.

```tsx
export type ContactLocationContent = {
  eyebrow: string; headline: string;
  address: string; map_query: string;                 // "Koregaon Park, Pune"
  hours: { day: string; time: string }[];
  phone?: string; cta: CTA;
};

export function ContactLocation({ content, surface }: SectionProps<ContactLocationContent>) {
  return (
    <Section surface={surface} id="visit">
      <Container className="grid gap-12 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <Eyebrow>{content.eyebrow}</Eyebrow>
          <Heading text={content.headline} className="mt-5" />
          <p className="mt-8 flex gap-3 text-lg"><Icons.MapPin className="mt-1 size-5 shrink-0 text-accent" />{content.address}</p>
          {content.phone && <p className="mt-3 flex gap-3 text-lg"><Icons.Phone className="mt-1 size-5 shrink-0 text-accent" /><a href={`tel:${content.phone}`} className="hover:underline">{content.phone}</a></p>}
          <dl className="mt-10 divide-y divide-line border-y border-line">
            {content.hours.map((h) => <div key={h.day} className="flex justify-between py-3"><dt className="text-muted">{h.day}</dt><dd className="font-medium">{h.time}</dd></div>)}
          </dl>
          <div className="mt-10"><Button href={content.cta.href} size="lg">{content.cta.label}</Button></div>
        </div>
        <Reveal className="lg:col-span-7">
          <div className="h-full min-h-[420px] overflow-hidden rounded-card border border-line">
            <iframe title={`Map: ${content.address}`} loading="lazy" className="size-full min-h-[420px] grayscale-[0.6] contrast-[1.05]"
              src={`https://www.google.com/maps?q=${encodeURIComponent(content.map_query)}&output=embed`} />
          </div>
        </Reveal>
      </Container>
    </Section>
  );
}
```
