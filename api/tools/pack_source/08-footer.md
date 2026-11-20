# 08 — Footer Library (5 variants)

A premium footer is a final "moment", not a link dump. All variants share one content schema:

```ts
export type FooterContent = {
  brand: string;
  tagline?: string;                                   // ≤ 12 words
  cta?: { label: string; href: string };              // usually the primary CTA again
  email?: string; phone?: string; address?: string;
  columns: { title: string; links: { label: string; href: string }[] }[]; // 2–4 columns, ≤ 6 links each
  socials: { label: string; href: string }[];         // "Instagram", "LinkedIn", "X", "Behance", "YouTube"
  legal: string;                                      // "© 2026 Brand Ltd. All rights reserved."
  legal_links?: { label: string; href: string }[];    // Privacy, Terms
  status?: string;                                    // FOOTER-05: "Available for Q1 2027"
  location?: string;                                  // FOOTER-05: "Buenos Aires"
};
```

Imports assumed: `Link from "next/link"`, `motion, useScroll, useTransform` from framer-motion, primitives (`Container`, `Button`, `Eyebrow`), `Magnetic`, `StatusDot`, `ArrowUpRight` from lucide-react, `cn`.

**Rules**
- Footer surface: dark archetypes use `base` (or `elevated`); light archetypes may use `inverse` for drama (FOOTER-03 does it automatically).
- The legal line is always `text-subtle text-sm`.
- Social links are text links ("Instagram ↗"), not icon soup — it reads more premium.

---

## FOOTER-01 · Giant Wordmark
**Inspired by:** UnFoldMart / basement / studio sites that end with the brand name spanning the full width.
**Archetypes:** A, C, D, F, G.

```tsx
export function FooterWordmark({ content }: { content: FooterContent }) {
  return (
    <footer className="relative overflow-hidden border-t border-line pt-20">
      <Container className="grid gap-12 md:grid-cols-12">
        <div className="md:col-span-5">
          {content.tagline && <p className="display text-h3 max-w-sm">{content.tagline}</p>}
          {content.cta && <div className="mt-8"><Button href={content.cta.href}>{content.cta.label}</Button></div>}
        </div>
        <div className="grid grid-cols-2 gap-8 sm:grid-cols-3 md:col-span-7">
          {content.columns.map((c) => (
            <div key={c.title}>
              <p className="eyebrow mb-5 text-subtle">{c.title}</p>
              <ul className="space-y-3">{c.links.map((l) => <li key={l.href}><Link href={l.href} className="text-muted transition-colors hover:text-fg">{l.label}</Link></li>)}</ul>
            </div>
          ))}
          <div>
            <p className="eyebrow mb-5 text-subtle">Social</p>
            <ul className="space-y-3">{content.socials.map((s) => <li key={s.href}><a href={s.href} target="_blank" rel="noreferrer" className="text-muted transition-colors hover:text-fg">{s.label} ↗</a></li>)}</ul>
          </div>
        </div>
      </Container>
      <Container className="mt-20 flex flex-wrap items-center justify-between gap-4 text-sm text-subtle">
        <span>{content.legal}</span>
        <span className="flex gap-6">{content.legal_links?.map((l) => <Link key={l.href} href={l.href} className="hover:text-fg">{l.label}</Link>)}</span>
      </Container>
      <motion.p
        aria-hidden
        initial={{ y: "40%", opacity: 0 }} whileInView={{ y: "0%", opacity: 1 }} viewport={{ once: true }} transition={{ duration: 1.4, ease: [0.22, 1, 0.36, 1] }}
        className="display mt-6 select-none whitespace-nowrap text-center leading-[0.78]! text-[clamp(4rem,19vw,22rem)] translate-y-[12%]"
      >
        {content.brand}
      </motion.p>
    </footer>
  );
}
```
Tip: if the brand name is long (> 9 characters), the renderer lowers the clamp max: `text-[clamp(3rem,13vw,16rem)]`.

---

## FOOTER-02 · CTA-merged Footer
**Inspired by:** AJ Marketing / Dogstudio / agency footers that open with "Have a project in mind?" and a huge email link.
**Archetypes:** A, B, D, E, G, H.

```tsx
export function FooterCta({ content }: { content: FooterContent }) {
  return (
    <footer className="border-t border-line pt-24">
      <Container>
        <Eyebrow>{content.tagline ?? "Have a project in mind?"}</Eyebrow>
        {content.email && (
          <a href={`mailto:${content.email}`} className="group display mt-6 inline-flex items-center gap-4 text-h2 break-all">
            <span className="bg-[linear-gradient(currentColor,currentColor)] bg-[length:0%_2px] bg-left-bottom bg-no-repeat transition-[background-size] duration-700 ease-out-expo group-hover:bg-[length:100%_2px]">{content.email}</span>
            <ArrowUpRight className="size-[0.7em] text-accent transition-transform duration-500 group-hover:rotate-45" />
          </a>
        )}
        <div className="mt-20 grid gap-10 border-t border-line pt-12 sm:grid-cols-2 md:grid-cols-4">
          <div>
            <p className="display text-xl">{content.brand}</p>
            {content.address && <p className="mt-4 whitespace-pre-line text-sm text-muted">{content.address}</p>}
            {content.phone && <a href={`tel:${content.phone}`} className="mt-2 block text-sm text-muted hover:text-fg">{content.phone}</a>}
          </div>
          {content.columns.slice(0, 2).map((c) => (
            <div key={c.title}>
              <p className="eyebrow mb-5 text-subtle">{c.title}</p>
              <ul className="space-y-3 text-sm">{c.links.map((l) => <li key={l.href}><Link href={l.href} className="text-muted hover:text-fg">{l.label}</Link></li>)}</ul>
            </div>
          ))}
          <div>
            <p className="eyebrow mb-5 text-subtle">Follow</p>
            <ul className="space-y-3 text-sm">{content.socials.map((s) => <li key={s.href}><a href={s.href} target="_blank" rel="noreferrer" className="text-muted hover:text-fg">{s.label} ↗</a></li>)}</ul>
          </div>
        </div>
        <div className="mt-16 flex flex-wrap items-center justify-between gap-4 border-t border-line py-8 text-sm text-subtle">
          <span>{content.legal}</span>
          <button onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })} className="hover:text-fg">Back to top ↑</button>
        </div>
      </Container>
    </footer>
  );
}
```
(Mark this file `"use client"` because of the back-to-top button.)

---

## FOOTER-03 · Rounded Card Reveal
**Inspired by:** Cuberto / Immersive Garden / Locomotive (the page lifts away to reveal a dark rounded footer card underneath; the card itself is inset from the edges).
**Archetypes:** G, B, E, F.
**How the reveal works:** `main` gets `relative z-10 bg-bg` and a bottom margin equal to the footer height; the footer is `fixed bottom-0 z-0`. The renderer adds `className="relative z-10 bg-bg"` to `<main>` when FOOTER-03 is chosen.

```tsx
"use client";
import { useEffect, useRef, useState } from "react";

export function FooterReveal({ content }: { content: FooterContent }) {
  const ref = useRef<HTMLElement>(null);
  const [h, setH] = useState(0);
  useEffect(() => {
    const ro = new ResizeObserver(([e]) => setH(e.contentRect.height));
    if (ref.current) ro.observe(ref.current);
    return () => ro.disconnect();
  }, []);
  return (
    <>
      <div aria-hidden style={{ height: h }} />
      <footer ref={ref} data-surface="inverse" className="fixed inset-x-0 bottom-0 z-0 bg-transparent! p-3 md:p-4">
        <div className="rounded-[calc(var(--r-lg)+8px)] bg-bg px-[var(--gutter)] pb-8 pt-16 md:pt-24">
          <div className="grid gap-12 md:grid-cols-12">
            <div className="md:col-span-7">
              <p className="display text-h2 max-w-[14ch]">{content.tagline ?? "Let's make something worth noticing."}</p>
              {content.cta && (
                <Magnetic className="mt-10">
                  <a href={content.cta.href} className="inline-flex h-16 items-center gap-3 rounded-btn bg-accent px-9 text-lg font-medium text-accent-fg">{content.cta.label}<ArrowUpRight className="size-5" /></a>
                </Magnetic>
              )}
            </div>
            <div className="grid grid-cols-2 gap-8 md:col-span-5">
              {content.columns.slice(0, 2).map((c) => (
                <div key={c.title}>
                  <p className="eyebrow mb-5 text-subtle">{c.title}</p>
                  <ul className="space-y-3">{c.links.map((l) => <li key={l.href}><Link href={l.href} className="text-muted hover:text-fg">{l.label}</Link></li>)}</ul>
                </div>
              ))}
            </div>
          </div>
          <div className="mt-20 flex flex-wrap items-end justify-between gap-6 border-t border-line pt-8">
            <div className="flex flex-wrap gap-6">{content.socials.map((s) => <a key={s.href} href={s.href} target="_blank" rel="noreferrer" className="text-sm hover:text-accent">{s.label}</a>)}</div>
            <span className="text-sm text-subtle">{content.legal}</span>
          </div>
        </div>
      </footer>
    </>
  );
}
```
Note: on mobile, if the footer is taller than the viewport, drop the fixed behaviour: add `max-md:static` to the footer and hide the spacer with `md:block hidden`.

---

## FOOTER-04 · Minimal Line
**Inspired by:** Swiss/corporate sites — one confident row, nothing extra.
**Archetypes:** H, E. **Best for:** clinics, law, simple one-page sites.

```tsx
export function FooterMinimal({ content }: { content: FooterContent }) {
  const links = content.columns.flatMap((c) => c.links).slice(0, 6);
  return (
    <footer className="border-t border-line">
      <Container className="flex flex-col gap-8 py-12 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="display text-xl">{content.brand}</p>
          {content.tagline && <p className="mt-1 text-sm text-muted">{content.tagline}</p>}
        </div>
        <nav className="flex flex-wrap gap-x-8 gap-y-3 text-sm">{links.map((l) => <Link key={l.href} href={l.href} className="text-muted hover:text-fg">{l.label}</Link>)}</nav>
        <div className="flex flex-col gap-1 text-sm text-muted md:items-end">
          {content.phone && <a href={`tel:${content.phone}`} className="hover:text-fg">{content.phone}</a>}
          {content.email && <a href={`mailto:${content.email}`} className="hover:text-fg">{content.email}</a>}
        </div>
      </Container>
      <Container className="flex flex-wrap justify-between gap-4 border-t border-line py-6 text-xs text-subtle">
        <span>{content.legal}</span>
        <span className="flex gap-6">{content.legal_links?.map((l) => <Link key={l.href} href={l.href} className="hover:text-fg">{l.label}</Link>)}</span>
      </Container>
    </footer>
  );
}
```

---

## FOOTER-05 · Mono Grid
**Inspired by:** basement.studio (everything on a hairline grid, mono uppercase, status dot, local time, giant outlined brand).
**Archetypes:** C, D.

```tsx
"use client";
export function FooterMono({ content }: { content: FooterContent }) {
  return (
    <footer className="border-t border-line font-mono text-xs uppercase tracking-[0.12em]">
      <div className="grid grid-cols-2 md:grid-cols-4">
        <div className="border-b border-r border-line p-6">
          <StatusDot>{content.status ?? "Available"}</StatusDot>
          {content.location && <p className="mt-4 text-subtle">{content.location}</p>}
        </div>
        {content.columns.slice(0, 2).map((c) => (
          <div key={c.title} className="border-b border-r border-line p-6">
            <p className="mb-4 text-subtle">[{c.title}]</p>
            <ul className="space-y-2">{c.links.map((l) => <li key={l.href}><Link href={l.href} className="hover:text-accent">→ {l.label}</Link></li>)}</ul>
          </div>
        ))}
        <div className="border-b border-line p-6">
          <p className="mb-4 text-subtle">[Social]</p>
          <ul className="space-y-2">{content.socials.map((s) => <li key={s.href}><a href={s.href} target="_blank" rel="noreferrer" className="hover:text-accent">{s.label} ↗</a></li>)}</ul>
        </div>
      </div>
      {content.email && (
        <a href={`mailto:${content.email}`} className="block border-b border-line p-6 text-center font-display text-[clamp(1.5rem,5vw,4rem)] normal-case tracking-tight transition-colors hover:bg-accent hover:text-accent-fg">
          {content.email}
        </a>
      )}
      <p aria-hidden className="text-outline select-none overflow-hidden whitespace-nowrap px-4 pt-6 text-center font-display text-[clamp(4rem,20vw,24rem)] leading-[0.8] normal-case text-fg/40">{content.brand}</p>
      <div className="flex justify-between border-t border-line p-6 text-subtle"><span>{content.legal}</span><span>Made with care</span></div>
    </footer>
  );
}
```
