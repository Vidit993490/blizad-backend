// Heroes with a photo behind the fixed nav (HERO-15 full bleed; v1 HERO-02 cinematic via an extract_pack patch).
// Render <PhotoNavScrim /> as a direct child of the hero's positioned root. It does two things:
//   1. a top scrim (black/45 -> transparent over ~30% of the hero, .v2-top-scrim in v2.css), so light photos stay dark under the nav;
//   2. while the hero sits under the nav, marks the page's <header> with data-on-photo, which v2.css turns into white nav text.
// Navs that bring their own readable surface (pill, bar, scrolled background) are left alone, and so is an open mobile menu.
import { useEffect, useRef } from "react";

export function PhotoNavScrim() {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const hero = ref.current?.parentElement;
    const header = document.querySelector<HTMLElement>("header");
    if (!hero || !header) return;
    let frame = 0;
    let settle = 0;
    const update = () => {
      frame = 0;
      const r = hero.getBoundingClientRect();
      const menuOpen = document.documentElement.style.overflow === "hidden"; // MobileMenu locks scroll while open
      const over = r.top <= 1 && r.bottom > header.getBoundingClientRect().bottom && !menuOpen && !hasOwnSurface(header);
      header.toggleAttribute("data-on-photo", over);
    };
    const schedule = () => {
      if (!frame) frame = requestAnimationFrame(update);
      window.clearTimeout(settle);
      settle = window.setTimeout(update, 700); // re-check once the nav's own background transition has finished
    };
    const watch = new MutationObserver(schedule); // nav class flips (scrolled state) and the mobile menu mounting
    watch.observe(header, { subtree: true, childList: true, attributes: true, attributeFilter: ["class"] });
    watch.observe(document.documentElement, { attributes: true, attributeFilter: ["style"] });
    schedule();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    return () => {
      watch.disconnect();
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", schedule);
      cancelAnimationFrame(frame);
      window.clearTimeout(settle);
      header.removeAttribute("data-on-photo");
    };
  }, []);
  return <div ref={ref} aria-hidden className="v2-top-scrim" />;
}

/** True when any box between the nav's first link and the header is at least half opaque: the nav already has a surface. */
function hasOwnSurface(header: HTMLElement): boolean {
  for (let el: Element | null = header.querySelector("a") ?? header; el; el = el.parentElement) {
    if (alpha(getComputedStyle(el).backgroundColor) >= 0.5) return true;
    if (el === header) break;
  }
  return false;
}

/** Alpha of a computed colour: rgb()/rgba() legacy syntax and the slash syntax modern engines return for color-mix(). */
function alpha(color: string): number {
  if (color === "transparent") return 0;
  const inner = color.slice(color.indexOf("(") + 1, color.lastIndexOf(")"));
  const slash = inner.split("/")[1];
  if (slash !== undefined) return slash.trim().endsWith("%") ? parseFloat(slash) / 100 : parseFloat(slash);
  const parts = inner.split(",");
  return color.startsWith("rgba") && parts.length === 4 ? parseFloat(parts[3]) : 1;
}
