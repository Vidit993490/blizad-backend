// design-library-v2 · FOOTER-06 … FOOTER-11. All take the shared FooterContent.
import Link from "@/lib/link";
import { Container, Button } from "@/components/ui/primitives";
import { Marquee } from "@/components/ui/motion";
import { cn } from "@/lib/cn";
import type { SectionProps } from "@/lib/types";
import type { FooterContent } from "@/components/sections/footer/types";

const year = new Date().getFullYear();

function Columns({ c, className, title = "text-xs uppercase tracking-[0.14em] text-muted" }: { c: FooterContent; className?: string; title?: string }) {
  return (
    <div className={cn("grid grid-cols-2 gap-10 md:grid-cols-4", className)}>
      {c.columns.map((col, k1) => (
        <div key={k1}>
          <p className={title}>{col.title}</p>
          <ul className="mt-4 space-y-2.5">{col.links.map((l, k2) => <li key={k2}><Link href={l.href} className="hover:text-accent">{l.label}</Link></li>)}</ul>
        </div>
      ))}
    </div>
  );
}

function Legal({ c, className }: { c: FooterContent; className?: string }) {
  return (
    <div className={cn("flex flex-col justify-between gap-4 text-sm text-muted md:flex-row", className)}>
      <span>{c.legal}</span>
      <span className="flex gap-6">{c.legal_links?.map((l, k3) => <Link key={k3} href={l.href} className="hover:text-fg">{l.label}</Link>)}</span>
    </div>
  );
}

/* FOOTER-06 · Broadsheet — editorial, law, consulting. Masthead brand, ruled columns, small caps legal. */
export function FooterBroadsheet({ content }: SectionProps<FooterContent>) {
  return (
    <footer className="pt-20">
      <Container>
        <div className="border-y-[3px] border-double border-line-strong py-6 text-center">
          <p className="display text-[clamp(2.4rem,7vw,5.5rem)] leading-none">{content.brand}</p>
          {content.tagline && <p className="mt-3 font-[family-name:var(--font-serif)] italic text-muted">{content.tagline}</p>}
        </div>
        <div className="grid gap-10 py-12 md:grid-cols-[1fr_2fr]">
          <div className="space-y-2 text-sm">
            {content.address && <p>{content.address}</p>}
            {content.phone && <p>{content.phone}</p>}
            {content.email && <a href={`mailto:${content.email}`} className="underline underline-offset-4">{content.email}</a>}
          </div>
          <Columns c={content} className="md:divide-x md:divide-line [&>div]:md:pl-6" />
        </div>
        <Legal c={content} className="border-t border-line py-6 uppercase tracking-[0.1em] text-[11px]" />
      </Container>
    </footer>
  );
}

/* FOOTER-07 · Brutal blocks — neo-brutal DTC, creator tools. Bordered grid; the CTA block is solid accent. */
export function FooterBlocks({ content }: SectionProps<FooterContent>) {
  const b = "border-[length:max(2px,var(--border-w))] border-fg";
  return (
    <footer className="px-3 pb-3 pt-16">
      <div className={cn("mx-auto grid max-w-[1400px] md:grid-cols-4", b)}>
        {/* min-w-0 + fluid size: an uppercase wide-display brand ("AESTHETICA SHOP") was wider than a 390px phone, and a
            grid cell never shrinks below its content, so the whole page scrolled sideways. anywhere = last resort for one huge word. */}
        <div className="min-w-0 border-fg p-8 md:col-span-2 md:border-r-[length:max(2px,var(--border-w))]">
          <p className="display text-[clamp(1.75rem,8vw,3rem)] uppercase leading-none [overflow-wrap:anywhere]">{content.brand}</p>
          {content.tagline && <p className="mt-4 max-w-sm text-lg">{content.tagline}</p>}
        </div>
        {content.cta ? (
          <a href={content.cta.href} className="group flex items-end justify-between border-t-[length:max(2px,var(--border-w))] border-fg bg-accent p-8 text-2xl font-bold uppercase text-accent-fg md:col-span-2 md:border-t-0">
            {content.cta.label}<span className="transition-transform group-hover:translate-x-2">→</span>
          </a>
        ) : <div className="md:col-span-2" />}
        {content.columns.map((col, k4) => (
          <div key={k4} className="border-t-[length:max(2px,var(--border-w))] border-fg p-8 md:[&:not(:last-child)]:border-r-[length:max(2px,var(--border-w))]">
            <p className="font-mono text-xs font-bold uppercase">{col.title}</p>
            <ul className="mt-4 space-y-2">{col.links.map((l, k5) => <li key={k5}><Link href={l.href} className="font-semibold hover:underline">{l.label}</Link></li>)}</ul>
          </div>
        ))}
        <div className="flex flex-wrap gap-2 border-t-[length:max(2px,var(--border-w))] border-fg p-6 md:col-span-4">
          {content.socials.map((s, k6) => <a key={k6} href={s.href} className="v2-press border-2 border-fg bg-bg px-4 py-2 text-sm font-bold uppercase shadow-[3px_3px_0_0_var(--fg)]">{s.label}</a>)}
          <span className="ml-auto self-center text-sm">{content.legal}</span>
        </div>
      </div>
    </footer>
  );
}

/* FOOTER-08 · Big contact — clinics, trades, restaurants. Phone and email set huge; hours/address beside. */
export function FooterBigContact({ content }: SectionProps<FooterContent>) {
  return (
    <footer data-surface="inverse" className="pt-20">
      <Container>
        <p className="eyebrow text-muted">{content.tagline ?? content.brand}</p>
        <div className="mt-6 grid gap-6 md:grid-cols-2">
          {content.phone && <a href={`tel:${content.phone.replace(/\s/g, "")}`} className="display text-[clamp(2.2rem,5vw,4.5rem)] leading-none hover:text-accent">{content.phone}</a>}
          {content.email && <a href={`mailto:${content.email}`} className="display break-all text-[clamp(1.6rem,3.6vw,3.2rem)] leading-tight hover:text-accent">{content.email}</a>}
        </div>
        {content.address && <p className="mt-6 max-w-md text-muted">{content.address}</p>}
        {content.cta && <Button href={content.cta.href} size="lg" className="v2-btn mt-10">{content.cta.label}</Button>}
        <Columns c={content} className="mt-20 border-t border-line pt-12" />
        <div className="mt-12 flex flex-wrap gap-5 text-sm">{content.socials.map((s, k7) => <a key={k7} href={s.href} className="underline underline-offset-4">{s.label}</a>)}</div>
        <Legal c={content} className="mt-8 border-t border-line py-6" />
      </Container>
    </footer>
  );
}

/* FOOTER-09 · Colour curtain — DTC, events, creators. Full accent background, outlined wordmark marquee, pill socials. */
export function FooterCurtain({ content }: SectionProps<FooterContent>) {
  return (
    <footer data-surface="accent" className="overflow-hidden pt-16">
      <Container className="grid gap-12 md:grid-cols-[1.2fr_2fr]">
        <div>
          {content.tagline && <p className="display text-3xl">{content.tagline}</p>}
          <div className="mt-8 flex flex-wrap gap-2">{content.socials.map((s, k8) => <a key={k8} href={s.href} className="rounded-full border border-current px-4 py-2 text-sm font-medium hover:bg-fg hover:text-bg">{s.label}</a>)}</div>
        </div>
        <Columns c={content} title="text-xs font-bold uppercase tracking-[0.1em]" className="md:grid-cols-3" />
      </Container>
      <Marquee duration={30} mask={false} className="mt-16">
        <span className="display v2-outline px-6 text-[clamp(5rem,16vw,15rem)] uppercase leading-none">{content.brand} ✦</span>
      </Marquee>
      <Container><Legal c={content} className="border-t border-line py-6" /></Container>
    </footer>
  );
}

/* FOOTER-10 · Card sitemap — friendly SaaS, education, wellness. Each column is a soft rounded card. */
export function FooterCards({ content }: SectionProps<FooterContent>) {
  return (
    <footer className="pb-6 pt-20">
      <Container>
        <div className="flex flex-col justify-between gap-8 md:flex-row md:items-end">
          <div><p className="display text-4xl">{content.brand}</p>{content.tagline && <p className="mt-3 max-w-sm text-muted">{content.tagline}</p>}</div>
          {content.cta && <Button href={content.cta.href} className="v2-btn">{content.cta.label}</Button>}
        </div>
        <div className="mt-12 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {content.columns.map((col, k9) => (
            <div key={k9} className="rounded-[var(--r-lg)] bg-elev p-6">
              <p className="text-sm font-semibold">{col.title}</p>
              <ul className="mt-4 space-y-2 text-sm text-muted">{col.links.map((l, k10) => <li key={k10}><Link href={l.href} className="hover:text-fg">{l.label}</Link></li>)}</ul>
            </div>
          ))}
        </div>
        <div className="mt-6 flex flex-col justify-between gap-4 rounded-[var(--r-lg)] bg-elev px-6 py-4 text-sm text-muted md:flex-row">
          <span>{content.legal}</span>
          <span className="flex gap-5">{content.socials.map((s, k11) => <a key={k11} href={s.href} className="hover:text-fg">{s.label}</a>)}</span>
        </div>
      </Container>
    </footer>
  );
}

/* FOOTER-11 · Signature — luxury, weddings, hotels, jewellery. Centred serif brand, italic tagline, ornament, few links. */
export function FooterSignature({ content }: SectionProps<FooterContent>) {
  const links = content.columns.flatMap((c) => c.links).slice(0, 6);
  return (
    <footer className="pb-10 pt-24 text-center">
      <Container>
        <p className="display text-[clamp(2.6rem,6vw,5rem)] leading-none">{content.brand}</p>
        {content.tagline && <p className="mt-4 font-[family-name:var(--font-serif)] text-xl italic text-muted">{content.tagline}</p>}
        <div aria-hidden className="mx-auto my-10 flex items-center justify-center gap-4 text-accent"><span className="h-px w-20 bg-current" />✦<span className="h-px w-20 bg-current" /></div>
        <ul className="flex flex-wrap justify-center gap-x-8 gap-y-3 text-sm uppercase tracking-[0.14em]">{links.map((l, k12) => <li key={k12}><Link href={l.href} className="hover:text-accent">{l.label}</Link></li>)}</ul>
        {(content.email || content.phone) && <p className="mt-8 text-muted">{[content.email, content.phone].filter(Boolean).join("  ·  ")}</p>}
        <div className="mt-8 flex justify-center gap-6 text-sm">{content.socials.map((s, k13) => <a key={k13} href={s.href} className="underline-offset-4 hover:underline">{s.label}</a>)}</div>
        <p className="mt-12 text-xs text-subtle">{content.legal || `© ${year} ${content.brand}`}</p>
      </Container>
    </footer>
  );
}
