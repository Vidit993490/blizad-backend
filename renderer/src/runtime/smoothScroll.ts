// Smooth scrolling for every generated site. Imported by the generated entry in render/page.js, which a test pins,
// so no site can be built without it. Visitors who ask their system for reduced motion keep native scrolling.
import Lenis from "lenis";
import "lenis/dist/lenis.css";

declare global {
  interface Window { __lenis?: Lenis }
}

export function startSmoothScroll(): void {
  if (typeof window === "undefined" || window.__lenis) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const lenis = new Lenis({ lerp: 0.1, wheelMultiplier: 1, smoothWheel: true, anchors: true });
  window.__lenis = lenis;
  const frame = (time: number) => {
    lenis.raf(time);
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}
