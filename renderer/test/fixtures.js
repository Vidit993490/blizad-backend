import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const apiLib = join(dirname(fileURLToPath(import.meta.url)), "../../api/app/library");
const neon = JSON.parse(readFileSync(join(apiLib, "archetypes.json"), "utf8")).A_NEON_NOIR;

export const PROJECT = "11111111-1111-4111-8111-111111111111";
export const VERSION = "22222222-2222-4222-8222-222222222222";

export function makeVersion(over = {}) {
  return {
    id: VERSION,
    project_id: PROJECT,
    build_hash: null,
    plan: {
      archetype: "A_NEON_NOIR",
      theme: { accent: "#C8F135", font_pair: 0, motion_level: 2, mode: "dark" },
      nav: { id: "NAV-01", cta_label: "Book a call" },
      footer: { id: "FOOTER-01" },
      pages: [{ slug: "/", title: "Home", sections: [{ key: "hero", id: "HERO-01", surface: "base", intent: "" }] }],
    },
    // The exact shape api/app/jobs/runner.py version_payload writes: the CSS map is nested under `tokens`.
    tokens: { tokens: { ...neon.tokens, accent: "#C8F135" }, theme: { accent: "#C8F135", mode: "dark" }, seed: 12345, notes: [] },
    content: {
      nav: { brand: "Northwind", links: [{ label: "Work", href: "#work" }, { label: "About", href: "/about" }], cta: { label: "Book a call", href: "#contact" } },
      hero: { eyebrow: "Branding", headline: "Websites for brands that *grow*", lead: "We build premium sites.", primary: { label: "Start", href: "#contact" } },
      footer: { brand: "Northwind", tagline: "Quietly excellent.", columns: [{ title: "Company", links: [{ label: "About", href: "/about" }] }], socials: [{ label: "LinkedIn", href: "https://linkedin.com" }], legal: "© 2026 Northwind" },
    },
    ...over,
  };
}
