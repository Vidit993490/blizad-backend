# 05 — Navigation Library (8 variants)

All navs take the same content shape, so the Design Director can swap them freely.

```ts
// shared content schema for every NAV-xx
export type NavContent = {
  brand: string;                         // wordmark text (or logo alt if logoSrc)
  logoSrc?: string;
  links: { label: string; href: string; children?: { label: string; href: string; desc?: string }[] }[]; // 3–6 items
  cta: { label: string; href: string };
  announcement?: { text: string; linkLabel: string; href: string };  // NAV-02 only
  meta?: { location?: string; status?: string; email?: string };     // NAV-05, NAV-06
};
```

**Rules for every nav**
- Max 6 top-level links. Labels 1–2 words. CTA = brief.primary_cta.
- Mobile (< 768px): always collapse into the shared `MobileMenu` (below). Tap targets ≥ 44px.
- `z-50`, and the hero must start underneath it (navs are `fixed`/`absolute`, heroes add their own top padding).
- Never more than one accent element in the nav (usually the CTA).

---

## Shared: `MobileMenu` + `useScrollDirection`

```tsx
// components/sections/nav/shared.tsx
"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { AnimatePresence, motion } from "framer-motion";
import { X } from "lucide-react";
import { Button } from "@/components/ui/primitives";
import type { NavContent } from "./types";

const EASE = [0.22, 1, 0.36, 1] as const;

export function useScrolled(threshold = 24) {
  const [scrolled, set] = useState(false);
  useEffect(() => {
    const f = () => set(window.scrollY > threshold);
    f(); window.addEventListener("scroll", f, { passive: true });
    return () => window.removeEventListener("scroll", f);
  }, [threshold]);
  return scrolled;
}

/** true when the user is scrolling down past `offset` (used to hide navs) */
export function useHideOnScroll(offset = 120) {
  const [hidden, setHidden] = useState(false);
  useEffect(() => {
    let last = window.scrollY;
    const f = () => {
      const y = window.scrollY;
      setHidden(y > offset && y > last);
      last = y;
    };
    window.addEventListener("scroll", f, { passive: true });
    return () => window.removeEventListener("scroll", f);
  }, [offset]);
  return hidden;
}

export function MobileMenu({ open, onClose, content }: { open: boolean; onClose: () => void; content: NavContent }) {
  useEffect(() => {
    document.documentElement.style.overflow = open ? "hidden" : "";
    return () => { document.documentElement.style.overflow = ""; };
  }, [open]);
  return (
    <AnimatePresence>
      {open && (
        <motion.div
          className="fixed inset-0 z-[60] flex flex-col bg-bg px-[var(--gutter)] pb-10 pt-6"
          initial={{ clipPath: "inset(0 0 100% 0)" }}
          animate={{ clipPath: "inset(0 0 0% 0)" }}
          exit={{ clipPath: "inset(0 0 100% 0)" }}
          transition={{ duration: 0.7, ease: EASE }}
        >
          <div className="flex items-center justify-between">
            <span className="display text-xl">{content.brand}</span>
            <button onClick={onClose} aria-label="Close menu" className="grid size-11 place-items-center rounded-full border border-line"><X className="size-5" /></button>
          </div>
          <nav className="mt-16 flex flex-1 flex-col gap-2">
            {content.links.map((l, i) => (
              <motion.div key={l.href} initial={{ y: 40, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ delay: 0.25 + i * 0.06, duration: 0.7, ease: EASE }}>
                <Link href={l.href} onClick={onClose} className="display flex items-baseline gap-4 py-2 text-[clamp(2.5rem,11vw,4rem)]">
                  <span className="eyebrow text-accent">0{i + 1}</span>{l.label}
                </Link>
              </motion.div>
            ))}
          </nav>
          <Button href={content.cta.href} size="lg" className="w-full">{content.cta.label}</Button>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

export function MenuButton({ onClick, className = "" }: { onClick: () => void; className?: string }) {
  return (
    <button onClick={onClick} aria-label="Open menu" className={`group grid size-11 place-items-center rounded-full border border-line ${className}`}>
      <span className="flex w-5 flex-col gap-[5px]">
        <span className="h-px w-full bg-current transition-transform duration-300 group-hover:translate-x-0.5" />
        <span className="h-px w-3/4 bg-current transition-all duration-300 group-hover:w-full" />
      </span>
    </button>
  );
}
```

---

## NAV-01 · Floating Pill
**Inspired by:** Halo Lab / modern SaaS. **Feel:** light, premium, floating glass.
**Best for:** A, F, H, G · SaaS, AI, agencies, startups.
**Layout:** a centred pill (max-w-5xl) 16px from the top; logo left, links centre, CTA right. Background glass that solidifies after scroll.

```tsx
"use client";
import { useState } from "react";
import Link from "next/link";
import { cn } from "@/lib/cn";
import { Button } from "@/components/ui/primitives";
import { MobileMenu, MenuButton, useScrolled } from "./shared";
import type { SectionProps } from "@/lib/types";
import type { NavContent } from "./types";

export function NavFloatingPill({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const scrolled = useScrolled();
  return (
    <header className="fixed inset-x-0 top-4 z-50 px-4">
      <nav className={cn(
        "mx-auto flex h-14 max-w-5xl items-center justify-between rounded-full border border-line pl-5 pr-2 backdrop-blur-xl transition-[background-color,box-shadow] duration-500",
        scrolled ? "bg-bg/80 shadow-[0_10px_40px_-10px_rgb(0_0_0/0.5)]" : "bg-bg/30"
      )}>
        <Link href="/" className="display text-lg">{content.brand}</Link>
        <ul className="hidden items-center gap-1 md:flex">
          {content.links.map((l) => (
            <li key={l.href}>
              <Link href={l.href} className="rounded-full px-4 py-2 text-sm text-muted transition-colors hover:bg-fg/5 hover:text-fg">{l.label}</Link>
            </li>
          ))}
        </ul>
        <div className="flex items-center gap-2">
          <Button href={content.cta.href} size="sm" className="hidden sm:inline-flex">{content.cta.label}</Button>
          <MenuButton onClick={() => setOpen(true)} className="md:hidden" />
        </div>
      </nav>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}
```

---

## NAV-02 · Announcement Bar + Dropdown Bar
**Inspired by:** UnFoldMart (lime announcement strip "New from …", solid nav with Services/Industries/Work dropdowns, "Book a call" pill).
**Best for:** A, H · sites with 5+ pages, agencies with many services, B2B, clinics.
**Layout:** accent strip (dismissible) → sticky solid bar with hover dropdown panels (cards with title + description).

```tsx
"use client";
import { useState } from "react";
import Link from "next/link";
import { ChevronDown, X } from "lucide-react";
import { Button } from "@/components/ui/primitives";
import { MobileMenu, MenuButton } from "./shared";
import type { SectionProps } from "@/lib/types";
import type { NavContent } from "./types";

export function NavAnnouncementBar({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const [showBar, setShowBar] = useState(true);
  return (
    <header className="sticky top-0 z-50">
      {content.announcement && showBar && (
        <div className="relative bg-accent text-accent-fg">
          <Link href={content.announcement.href} className="container-x flex h-10 items-center justify-center gap-2 text-[13px] font-medium">
            <span className="truncate">{content.announcement.text}</span>
            <span className="hidden underline underline-offset-4 sm:inline">{content.announcement.linkLabel} →</span>
          </Link>
          <button onClick={() => setShowBar(false)} aria-label="Dismiss" className="absolute right-3 top-1/2 grid size-7 -translate-y-1/2 place-items-center rounded-full hover:bg-accent-fg/10"><X className="size-4" /></button>
        </div>
      )}
      <nav className="border-b border-line bg-bg/90 backdrop-blur-xl">
        <div className="container-x flex h-[72px] items-center justify-between gap-6">
          <Link href="/" className="display text-2xl">{content.brand}</Link>
          <ul className="hidden items-center gap-1 lg:flex">
            {content.links.map((l) => (
              <li key={l.href} className="group relative">
                <Link href={l.href} className="flex items-center gap-1 rounded-full px-3.5 py-2 text-sm text-fg/85 transition-colors hover:text-fg">
                  {l.label}
                  {l.children && <ChevronDown className="size-3.5 transition-transform duration-300 group-hover:rotate-180" />}
                </Link>
                {l.children && (
                  <div className="invisible absolute left-1/2 top-full w-[min(560px,80vw)] -translate-x-1/2 translate-y-2 pt-3 opacity-0 transition-all duration-300 ease-out-expo group-hover:visible group-hover:translate-y-0 group-hover:opacity-100 group-focus-within:visible group-focus-within:opacity-100">
                    <div className="grid grid-cols-2 gap-1 rounded-card border border-line bg-elev p-2 shadow-2xl">
                      {l.children.map((c) => (
                        <Link key={c.href} href={c.href} className="rounded-md p-4 transition-colors hover:bg-fg/5">
                          <p className="text-sm font-medium">{c.label}</p>
                          {c.desc && <p className="mt-1 text-[13px] leading-snug text-muted">{c.desc}</p>}
                        </Link>
                      ))}
                    </div>
                  </div>
                )}
              </li>
            ))}
          </ul>
          <div className="flex items-center gap-2">
            <Button href={content.cta.href} size="sm" className="hidden sm:inline-flex">{content.cta.label}</Button>
            <MenuButton onClick={() => setOpen(true)} className="lg:hidden" />
          </div>
        </div>
      </nav>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}
```

---

## NAV-03 · Transparent Uppercase (Cinematic)
**Inspired by:** AJ Marketing (transparent over the video, two-line wordmark, UPPERCASE spaced links, active link in accent blue).
**Best for:** B, E · hospitality, creators, media, fashion.
**Behaviour:** transparent at top → solid `bg-bg` after 80px; hides when scrolling down, returns when scrolling up.

```tsx
"use client";
import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import { cn } from "@/lib/cn";
import { MobileMenu, MenuButton, useScrolled, useHideOnScroll } from "./shared";
import type { SectionProps } from "@/lib/types";
import type { NavContent } from "./types";

export function NavCinematic({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const scrolled = useScrolled(80);
  const hidden = useHideOnScroll(200);
  const path = usePathname();
  return (
    <motion.header
      animate={{ y: hidden ? "-100%" : "0%" }}
      transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
      className={cn("fixed inset-x-0 top-0 z-50 transition-colors duration-500", scrolled ? "bg-bg/95" : "bg-transparent")}
    >
      <div className="container-x flex h-20 items-center justify-between">
        <Link href="/" className="leading-none">
          <span className="display block text-2xl">{content.brand.split(" ")[0]}</span>
          {content.brand.split(" ")[1] && <span className="block text-sm font-medium tracking-wide">{content.brand.split(" ").slice(1).join(" ")}</span>}
        </Link>
        <ul className="hidden items-center gap-12 md:flex">
          {content.links.map((l) => (
            <li key={l.href}>
              <Link href={l.href} className={cn(
                "text-xs font-semibold uppercase tracking-[0.14em] transition-colors hover:text-accent",
                path === l.href ? "text-accent" : "text-fg"
              )}>{l.label}</Link>
            </li>
          ))}
          <li><Link href={content.cta.href} className="text-xs font-semibold uppercase tracking-[0.14em] hover:text-accent">{content.cta.label}</Link></li>
        </ul>
        <MenuButton onClick={() => setOpen(true)} className="md:hidden" />
      </div>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </motion.header>
  );
}
```

---

## NAV-04 · Minimal + Fullscreen Menu
**Inspired by:** Dogstudio, Locomotive, BulletProof (logo + one "Menu" button; the menu is a full-screen typographic moment).
**Best for:** A, B, C, D, E, F, G · portfolio-led brands, agencies, studios, events.
**Layout:** logo left; right: optional CTA text link + "Menu" pill. Overlay: inverse surface, giant links with index numbers, hover image preview, contact block.

```tsx
"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { AnimatePresence, motion } from "framer-motion";
import { cn } from "@/lib/cn";
import type { SectionProps } from "@/lib/types";
import type { NavContent } from "./types";

const EASE = [0.22, 1, 0.36, 1] as const;

export function NavFullscreen({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const [hover, setHover] = useState<number | null>(null);
  useEffect(() => { document.documentElement.style.overflow = open ? "hidden" : ""; }, [open]);
  return (
    <>
      <header className="fixed inset-x-0 top-0 z-[70] mix-blend-difference text-white">
        <div className="container-x flex h-20 items-center justify-between">
          <Link href="/" className="display text-xl">{content.brand}</Link>
          <div className="flex items-center gap-6">
            <Link href={content.cta.href} className="hidden text-sm font-medium underline-offset-4 hover:underline sm:block">{content.cta.label}</Link>
            <button onClick={() => setOpen(!open)} aria-expanded={open} className="flex h-11 items-center gap-3 rounded-full border border-white/30 px-5 text-sm font-medium">
              <span className="relative block h-2.5 w-4">
                <span className={cn("absolute left-0 h-px w-full bg-current transition-all duration-500", open ? "top-1/2 rotate-45" : "top-0")} />
                <span className={cn("absolute left-0 h-px w-full bg-current transition-all duration-500", open ? "top-1/2 -rotate-45" : "top-full")} />
              </span>
              {open ? "Close" : "Menu"}
            </button>
          </div>
        </div>
      </header>

      <AnimatePresence>
        {open && (
          <motion.div
            data-surface="inverse"
            className="fixed inset-0 z-[60] overflow-y-auto"
            initial={{ clipPath: "circle(0% at 95% 5%)" }}
            animate={{ clipPath: "circle(150% at 95% 5%)" }}
            exit={{ clipPath: "circle(0% at 95% 5%)" }}
            transition={{ duration: 0.9, ease: EASE }}
          >
            <div className="container-x grid min-h-full grid-cols-1 gap-12 pb-12 pt-32 lg:grid-cols-12">
              <nav className="lg:col-span-8">
                {content.links.map((l, i) => (
                  <motion.div key={l.href} initial={{ y: 60, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ delay: 0.3 + i * 0.07, duration: 0.8, ease: EASE }}>
                    <Link
                      href={l.href}
                      onClick={() => setOpen(false)}
                      onMouseEnter={() => setHover(i)} onMouseLeave={() => setHover(null)}
                      className={cn("display group flex items-baseline gap-5 border-b border-line py-3 text-[clamp(2.75rem,7vw,6.5rem)] transition-opacity duration-300",
                        hover !== null && hover !== i && "opacity-30")}
                    >
                      <span className="eyebrow text-muted">0{i + 1}</span>
                      <span className="transition-transform duration-500 ease-out-expo group-hover:translate-x-4">{l.label}</span>
                    </Link>
                  </motion.div>
                ))}
              </nav>
              <motion.aside className="flex flex-col justify-end gap-8 lg:col-span-4" initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.7 }}>
                {content.meta?.email && (
                  <div><p className="eyebrow text-muted">Say hello</p><a href={`mailto:${content.meta.email}`} className="mt-2 block text-2xl hover:underline">{content.meta.email}</a></div>
                )}
                {content.meta?.location && (
                  <div><p className="eyebrow text-muted">Studio</p><p className="mt-2 text-lg">{content.meta.location}</p></div>
                )}
                <Link href={content.cta.href} onClick={() => setOpen(false)} className="inline-flex h-14 w-fit items-center rounded-btn bg-accent px-8 font-medium text-accent-fg">{content.cta.label}</Link>
              </motion.aside>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
```

---

## NAV-05 · Mono Tech Bar
**Inspired by:** basement.studio (tiny mono uppercase links, "● Online" status, hairline border, everything on a grid).
**Best for:** C, D · dev studios, gaming, web3, streetwear.
**Layout:** 4-column grid: brand · links · status · contact. All text 11–12px mono uppercase.

```tsx
"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { StatusDot } from "@/components/ui/extras";
import { MobileMenu } from "./shared";
import type { SectionProps } from "@/lib/types";
import type { NavContent } from "./types";

function LocalTime() {
  const [t, setT] = useState("");
  useEffect(() => {
    const f = () => setT(new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }));
    f(); const id = setInterval(f, 30_000); return () => clearInterval(id);
  }, []);
  return <span suppressHydrationWarning>{t}</span>;
}

export function NavMonoBar({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-line bg-bg/85 font-mono text-[11px] uppercase tracking-[0.12em] backdrop-blur-md">
      <div className="container-x grid h-12 grid-cols-2 items-center md:grid-cols-4">
        <Link href="/" className="font-display text-base normal-case tracking-tight">{content.brand}<span className="text-accent">.</span></Link>
        <nav className="hidden gap-5 md:flex">
          {content.links.map((l, i) => (
            <Link key={l.href} href={l.href} className="text-muted transition-colors hover:text-fg">
              <span className="text-subtle">[{i + 1}]</span> {l.label}
            </Link>
          ))}
        </nav>
        <div className="hidden items-center gap-4 md:flex">
          <StatusDot>{content.meta?.status ?? "Online"}</StatusDot>
          <span className="text-subtle">{content.meta?.location} · <LocalTime /></span>
        </div>
        <div className="flex justify-end gap-4">
          <Link href={content.cta.href} className="hover:text-accent">{content.cta.label} ↗</Link>
          <button onClick={() => setOpen(true)} className="md:hidden">Menu</button>
        </div>
      </div>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}
```

---

## NAV-06 · Corner Nav
**Inspired by:** Unseen, Obys, editorial portfolios (four corners hold the UI, the centre is free for the work; `mix-blend-difference` keeps it readable on any image).
**Best for:** G, B, C · design studios, photographers, architects, fashion.

```tsx
"use client";
import { useState } from "react";
import Link from "next/link";
import { MobileMenu } from "./shared";
import type { SectionProps } from "@/lib/types";
import type { NavContent } from "./types";

export function NavCorners({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const corner = "fixed z-50 mix-blend-difference text-white text-sm font-medium";
  return (
    <>
      <Link href="/" className={`${corner} left-[var(--gutter)] top-6 display text-lg`}>{content.brand}</Link>
      <nav className={`${corner} right-[var(--gutter)] top-6 hidden gap-6 md:flex`}>
        {content.links.map((l) => (
          <Link key={l.href} href={l.href} className="relative after:absolute after:-bottom-0.5 after:left-0 after:h-px after:w-0 after:bg-current after:transition-all after:duration-300 hover:after:w-full">{l.label}</Link>
        ))}
      </nav>
      <button onClick={() => setOpen(true)} className={`${corner} right-[var(--gutter)] top-6 md:hidden`}>Menu</button>
      <p className={`${corner} bottom-6 left-[var(--gutter)] hidden md:block`}>{content.meta?.location}</p>
      <Link href={content.cta.href} className={`${corner} bottom-6 right-[var(--gutter)] hidden md:block`}>{content.cta.label} →</Link>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </>
  );
}
```

---

## NAV-07 · Centred Logo Split
**Inspired by:** luxury fashion & hospitality houses (links split around a centred wordmark).
**Best for:** E, G, H · luxury, restaurants, hotels, jewellery, real estate.
**Layout:** links (half) · logo centred · links (half) + CTA. Tracked small caps.

```tsx
"use client";
import { useState } from "react";
import Link from "next/link";
import { cn } from "@/lib/cn";
import { MobileMenu, MenuButton, useScrolled } from "./shared";
import type { SectionProps } from "@/lib/types";
import type { NavContent } from "./types";

export function NavCentered({ content }: SectionProps<NavContent>) {
  const [open, setOpen] = useState(false);
  const scrolled = useScrolled(40);
  const half = Math.ceil(content.links.length / 2);
  const item = "text-[11px] font-medium uppercase tracking-[0.28em] text-fg/80 transition-colors hover:text-accent";
  return (
    <header className={cn("fixed inset-x-0 top-0 z-50 transition-all duration-700", scrolled ? "bg-bg/90 backdrop-blur-md py-3" : "py-6")}>
      <div className="container-x grid grid-cols-[1fr_auto_1fr] items-center">
        <nav className="hidden gap-10 md:flex">{content.links.slice(0, half).map((l) => <Link key={l.href} href={l.href} className={item}>{l.label}</Link>)}</nav>
        <MenuButton onClick={() => setOpen(true)} className="md:hidden" />
        <Link href="/" className="display text-center text-2xl tracking-[0.12em] uppercase">{content.brand}</Link>
        <nav className="hidden items-center justify-end gap-10 md:flex">
          {content.links.slice(half).map((l) => <Link key={l.href} href={l.href} className={item}>{l.label}</Link>)}
          <Link href={content.cta.href} className="border-b border-accent pb-1 text-[11px] font-medium uppercase tracking-[0.28em] text-accent">{content.cta.label}</Link>
        </nav>
      </div>
      <MobileMenu open={open} onClose={() => setOpen(false)} content={content} />
    </header>
  );
}
```

---

## NAV-08 · Bottom Dock
**Inspired by:** app-like creator portfolios (a floating dock at the bottom centre; brand stays top-left).
**Best for:** F, G, B · creators, personal brands, single-page portfolios, app launches.
**Behaviour:** dock appears after 300px scroll; highlights the section in view (scroll-spy).

```tsx
"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { AnimatePresence, motion } from "framer-motion";
import { cn } from "@/lib/cn";
import { useScrolled } from "./shared";
import type { SectionProps } from "@/lib/types";
import type { NavContent } from "./types";

export function NavDock({ content }: SectionProps<NavContent>) {
  const show = useScrolled(300);
  const [active, setActive] = useState<string | null>(null);
  useEffect(() => {
    const ids = content.links.map((l) => l.href).filter((h) => h.startsWith("#")).map((h) => h.slice(1));
    const io = new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && setActive("#" + e.target.id)), { rootMargin: "-45% 0px -50% 0px" });
    ids.forEach((id) => { const el = document.getElementById(id); if (el) io.observe(el); });
    return () => io.disconnect();
  }, [content.links]);
  return (
    <>
      <Link href="/" className="fixed left-[var(--gutter)] top-6 z-50 display text-lg">{content.brand}</Link>
      <AnimatePresence>
        {show && (
          <motion.nav
            initial={{ y: 80, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 80, opacity: 0 }}
            transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
            className="fixed bottom-5 left-1/2 z-50 flex -translate-x-1/2 items-center gap-1 rounded-full border border-line bg-elev/80 p-1.5 backdrop-blur-xl"
          >
            {content.links.map((l) => (
              <Link key={l.href} href={l.href} className={cn("relative rounded-full px-4 py-2.5 text-sm transition-colors", active === l.href ? "text-bg" : "text-muted hover:text-fg")}>
                {active === l.href && <motion.span layoutId="dock-pill" className="absolute inset-0 -z-10 rounded-full bg-fg" />}
                {l.label}
              </Link>
            ))}
            <Link href={content.cta.href} className="ml-1 rounded-full bg-accent px-4 py-2.5 text-sm font-medium text-accent-fg">{content.cta.label}</Link>
          </motion.nav>
        )}
      </AnimatePresence>
    </>
  );
}
```
