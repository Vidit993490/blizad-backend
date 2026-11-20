// design-library-v2 · NAV-09 … NAV-16. All take the shared NavContent (no new copy fields).
import { useState } from "react";
import Link from "@/lib/link";
import { cn } from "@/lib/cn";
import { Button } from "@/components/ui/primitives";
import { StatusDot } from "@/components/ui/extras";
import { MobileMenu, MenuButton, useScrolled, useHideOnScroll } from "@/components/sections/nav/shared";
import type { SectionProps } from "@/lib/types";
import type { NavContent } from "@/components/sections/nav/types";

function Brand({ content, className }: { content: NavContent; className?: string }) {
  return (
    <Link href="/" className={cn("display shrink-0 text-xl leading-none", className)}>
      {content.logoSrc ? <img src={content.logoSrc} alt={content.brand} className="h-7 w-auto" /> : content.brand}
    </Link>
  );
}

/* NAV-09 · Split centre — boutique / fashion / hospitality. Links split around a centred wordmark. */
export function NavSplitCenter({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const scrolled = useScrolled();
  const half = Math.ceil(content.links.length / 2);
  const link = "text-[13px] tracking-[0.08em] uppercase text-fg/80 transition-colors hover:text-accent";
  return (
    <header className={cn("fixed inset-x-0 top-0 z-50 transition-[background-color,border-color] duration-500", scrolled ? "border-b border-line bg-bg/90 backdrop-blur" : "border-b border-transparent")}>
      <nav className="container-x grid h-20 grid-cols-[1fr_auto_1fr] items-center gap-6">
        <ul className="hidden items-center gap-7 md:flex">
          {content.links.slice(0, half).map((l, k1) => <li key={k1}><Link href={l.href} className={link}>{l.label}</Link></li>)}
        </ul>
        <MenuButton onClick={() => setOpen(true)} className="md:hidden" />
        <Brand content={content} className="text-center text-2xl tracking-[0.02em]" />
        <div className="flex items-center justify-end gap-7">
          <ul className="hidden items-center gap-7 md:flex">
            {content.links.slice(half).map((l, k2) => <li key={k2}><Link href={l.href} className={link}>{l.label}</Link></li>)}
          </ul>
          <Link href={content.cta.href} className="text-[13px] uppercase tracking-[0.08em] underline decoration-accent underline-offset-[6px] max-sm:hidden">{content.cta.label}</Link>
        </div>
      </nav>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}

/* NAV-10 · Brutal bar — thick borders, boxed links, hard-shadow CTA (neo-brutalist DTC, creator tools). */
export function NavBrutal({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  return (
    <header className="fixed inset-x-0 top-3 z-50 px-3">
      <nav className="mx-auto flex h-16 max-w-[1400px] items-stretch overflow-hidden border-[length:max(2px,var(--border-w))] border-fg bg-bg">
        <Brand content={content} className="flex items-center px-5 text-2xl" />
        <ul className="hidden flex-1 md:flex">
          {content.links.map((l, k3) => (
            <li key={k3} className="flex border-l-[length:max(2px,var(--border-w))] border-fg">
              <Link href={l.href} className="flex items-center px-5 text-sm font-semibold uppercase transition-colors hover:bg-accent hover:text-accent-fg">{l.label}</Link>
            </li>
          ))}
        </ul>
        <div className="ml-auto flex items-center gap-2 border-l-[length:max(2px,var(--border-w))] border-fg px-3">
          <Link href={content.cta.href} className="v2-press inline-flex h-10 items-center border-2 border-fg bg-accent px-4 text-sm font-bold uppercase text-accent-fg shadow-[3px_3px_0_0_var(--fg)] max-sm:hidden">{content.cta.label}</Link>
          <MenuButton onClick={() => setOpen(true)} className="rounded-none! border-2! border-fg! md:hidden" />
        </div>
      </nav>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}

/* NAV-11 · Masthead — newspaper / magazine / law-firm. Meta row, big centred wordmark, ruled link row. Not fixed. */
export function NavMasthead({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const date = new Date().toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  return (
    <header className="relative z-50 bg-bg">
      <div className="container-x flex h-9 items-center justify-between border-b border-line text-[11px] uppercase tracking-[0.12em] text-muted">
        <span>{content.meta?.location ?? date}</span>
        <span className="max-sm:hidden">{content.meta?.status ?? content.meta?.email ?? ""}</span>
        <Link href={content.cta.href} className="text-fg underline underline-offset-4">{content.cta.label}</Link>
      </div>
      <div className="container-x flex items-center justify-between py-5 md:justify-center md:py-8">
        <Link href="/" className="display text-[clamp(2.2rem,7vw,5.5rem)] leading-none">{content.brand}</Link>
        <MenuButton onClick={() => setOpen(true)} className="md:hidden" />
      </div>
      <nav className="container-x hidden md:block">
        <ul className="flex justify-center gap-10 border-y-[3px] border-double border-line-strong py-3">
          {content.links.map((l, k4) => <li key={k4}><Link href={l.href} className="text-sm font-medium uppercase tracking-[0.1em] hover:text-accent">{l.label}</Link></li>)}
        </ul>
      </nav>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}

/* NAV-12 · Side rail — architecture / portfolio / gallery. Fixed vertical rail on desktop, plain bar on mobile.
   Sections should leave the left 72px clear: the rail sits over the page margin (gutter ≥ 48px). */
export function NavRail({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  return (
    <>
      <aside className="fixed inset-y-0 left-0 z-50 hidden w-[72px] flex-col items-center justify-between border-r border-line bg-bg py-6 lg:flex">
        <Link href="/" className="display v2-vertical text-lg tracking-[0.04em]">{content.brand}</Link>
        <ul className="flex flex-col items-center gap-6">
          {content.links.map((l, i) => (
            <li key={i}><Link href={l.href} className="v2-vertical text-xs uppercase tracking-[0.16em] text-muted hover:text-fg"><span className="text-accent">0{i + 1}</span> {l.label}</Link></li>
          ))}
        </ul>
        <Link href={content.cta.href} aria-label={content.cta.label} className="grid size-11 place-items-center rounded-full bg-accent text-accent-fg">→</Link>
      </aside>
      <header className="fixed inset-x-0 top-0 z-50 flex h-16 items-center justify-between border-b border-line bg-bg/90 px-[var(--gutter)] backdrop-blur lg:hidden">
        <Brand content={content} />
        <MenuButton onClick={() => setOpen(true)} />
      </header>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </>
  );
}

/* NAV-13 · Ticker — DTC / events / festivals. A looping announcement ticker above a simple bar. */
export function NavTicker({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const hidden = useHideOnScroll();
  const items = [content.announcement?.text, content.meta?.status, content.meta?.location, content.cta.label].filter(Boolean) as string[];
  const row = [...items, ...items, ...items];
  return (
    <header className={cn("fixed inset-x-0 top-0 z-50 transition-transform duration-500 ease-out-expo", hidden && "-translate-y-9")}>
      <div className="marquee overflow-hidden bg-accent py-2 text-accent-fg">
        <div className="marquee-track" style={{ ["--marquee-dur" as string]: "28s" }}>
          {[0, 1].map((k, k5) => (
            <div key={k5} className="flex shrink-0 items-center" aria-hidden={k === 1 || undefined}>
              {row.map((t, i) => <span key={i} className="eyebrow px-6">✦ {t}</span>)}
            </div>
          ))}
        </div>
      </div>
      <nav className="flex h-16 items-center justify-between border-b border-line bg-bg px-[var(--gutter)]">
        <Brand content={content} />
        <ul className="hidden items-center gap-8 md:flex">
          {content.links.map((l, k6) => <li key={k6}><Link href={l.href} className="text-sm font-medium hover:text-accent">{l.label}</Link></li>)}
        </ul>
        <div className="flex items-center gap-2">
          <Button href={content.cta.href} size="sm" className="v2-btn max-sm:hidden">{content.cta.label}</Button>
          <MenuButton onClick={() => setOpen(true)} className="md:hidden" />
        </div>
      </nav>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}

/* NAV-14 · Segmented — friendly SaaS / education / wellness apps. Links live in one soft segmented control. */
export function NavSegmented({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);
  return (
    <header className="fixed inset-x-0 top-0 z-50 bg-bg/80 backdrop-blur-lg">
      <nav className="container-x flex h-20 items-center justify-between gap-6">
        <Brand content={content} />
        <ul className="hidden items-center gap-1 rounded-full bg-elev p-1.5 md:flex" onMouseLeave={() => setActive(-1)}>
          {content.links.map((l, i) => (
            <li key={i}>
              <Link href={l.href} onMouseEnter={() => setActive(i)}
                className={cn("block rounded-full px-4 py-2 text-sm font-medium transition-colors", active === i ? "bg-bg text-fg shadow-[0_2px_8px_-2px_rgb(0_0_0/0.15)]" : "text-muted")}>{l.label}</Link>
            </li>
          ))}
        </ul>
        <div className="flex items-center gap-2">
          <Button href={content.cta.href} size="sm" arrow={false} className="v2-btn max-sm:hidden">{content.cta.label}</Button>
          <MenuButton onClick={() => setOpen(true)} className="md:hidden" />
        </div>
      </nav>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}

/* NAV-15 · Utility two-tier — clinics / trades / legal / real estate. Contact facts first, booking CTA always visible. */
export function NavUtility({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const scrolled = useScrolled(40);
  const m = content.meta ?? {};
  return (
    <header className="fixed inset-x-0 top-0 z-50">
      <div className={cn("overflow-hidden bg-fg text-bg transition-[height] duration-500", scrolled ? "h-0" : "h-10")}>
        <div className="container-x flex h-10 items-center justify-between text-[13px]">
          <span className="flex items-center gap-2"><StatusDot>{m.status ?? "Open today"}</StatusDot></span>
          <span className="flex items-center gap-6">
            {m.location && <span className="max-md:hidden">{m.location}</span>}
            {m.email && <a href={`mailto:${m.email}`} className="underline-offset-4 hover:underline">{m.email}</a>}
          </span>
        </div>
      </div>
      <nav className="border-b border-line bg-bg">
        <div className="container-x flex h-[72px] items-center justify-between gap-3 sm:gap-6">
          {/* Phones: the always-visible CTA + menu button keep their width, so the brand gives way (truncates) instead of
              pushing the row past 390px. max-sm: variants win over Brand's base shrink-0 because cn() has no tailwind-merge. */}
          <Brand content={content} className="min-w-0 max-sm:shrink max-sm:truncate" />
          <ul className="hidden items-center gap-7 lg:flex">
            {content.links.map((l, k7) => <li key={k7}><Link href={l.href} className="text-[15px] font-medium text-fg/80 hover:text-accent">{l.label}</Link></li>)}
          </ul>
          <div className="flex shrink-0 items-center gap-2">
            <Button href={content.cta.href} size="md" className="v2-btn max-sm:h-10 max-sm:px-4">{content.cta.label}</Button>
            <MenuButton onClick={() => setOpen(true)} className="lg:hidden" />
          </div>
        </div>
      </nav>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}

/* NAV-16 · Index — Swiss studio / dev tools. Mono numbered links, status dot, no button chrome. */
export function NavIndex({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  return (
    <header className="fixed inset-x-0 top-0 z-50 mix-blend-difference text-white">
      <nav className="grid h-16 grid-cols-2 items-center px-[var(--gutter)] md:grid-cols-4">
        <Link href="/" className="font-mono text-sm uppercase tracking-[0.08em]">{content.brand}</Link>
        <span className="hidden font-mono text-xs uppercase md:block">{content.meta?.status ? <StatusDot>{content.meta.status}</StatusDot> : content.meta?.location}</span>
        <ul className="hidden gap-5 font-mono text-xs uppercase md:flex">
          {content.links.map((l, i) => <li key={i}><Link href={l.href} className="hover:underline">({String(i + 1).padStart(2, "0")}) {l.label}</Link></li>)}
        </ul>
        <div className="flex justify-end">
          <Link href={content.cta.href} className="font-mono text-xs uppercase underline underline-offset-4 max-md:hidden">{content.cta.label} ↗</Link>
          <MenuButton onClick={() => setOpen(true)} className="border-white/40 md:hidden" />
        </div>
      </nav>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}
