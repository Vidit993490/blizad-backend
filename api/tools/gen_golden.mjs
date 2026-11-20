// Generates golden values from the PACK's own TypeScript algorithms (copied verbatim, types stripped).
import { writeFileSync } from "node:fs";
function variationSeed(input) {
  let h = 2166136261;
  for (let i = 0; i < input.length; i++) { h ^= input.charCodeAt(i); h = Math.imul(h, 16777619); }
  return Math.abs(h) % 100;
}
function hexToRgb(hex) { const h = hex.replace("#", ""); const n = parseInt(h.length === 3 ? h.split("").map(c => c + c).join("") : h, 16); return { r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255 }; }
function channel(c) { const s = c / 255; return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4); }
function luminance(hex) { const { r, g, b } = hexToRgb(hex); return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b); }
function contrast(a, b) { const [l1, l2] = [luminance(a), luminance(b)].sort((x, y) => y - x); return (l1 + 0.05) / (l2 + 0.05); }
function readableOn(bg, dark = "#0B0B0C", light = "#FFFFFF") { return contrast(bg, dark) >= contrast(bg, light) ? dark : light; }
const clamp = n => Math.max(0, Math.min(255, Math.round(n)));
const toHex = (r, g, b) => "#" + [r, g, b].map(v => v.toString(16).padStart(2, "0")).join("");
function ensureContrast(accent, bg, min = 3) {
  let { r, g, b } = hexToRgb(accent); const lighten = luminance(bg) < 0.5;
  for (let i = 0; i < 20 && contrast(toHex(r, g, b), bg) < min; i++) { const f = lighten ? 1.08 : 0.92; r = clamp(lighten ? r * f + 6 : r * f); g = clamp(lighten ? g * f + 6 : g * f); b = clamp(lighten ? b * f + 6 : b * f); }
  return toHex(r, g, b);
}
const texts = ["Acme Studio", "Acme Studioagency_marketing", "", "a", "Café Ñandú 日本語", "Rooftop Bar😀", "Blizad", "x".repeat(300), "Dr. Sharma's Dental Clinicheathcare_clinic", "Zebra Zoo"];
const hexes = ["#C8F135", "#0B0B0C", "#FFFFFF", "#2F7BFF", "#FF5C39", "#123456", "#888", "#7CFFCB", "#1A1A1A", "#F5F5F0"];
const out = {
  seed: texts.map(t => [t, variationSeed(t)]),
  contrast: hexes.flatMap(a => hexes.map(b => [a, b, contrast(a, b)])),
  readable: hexes.map(h => [h, readableOn(h)]),
  ensure: hexes.flatMap(a => ["#0B0B0C", "#F5F5F0"].map(b => [a, b, ensureContrast(a, b)])),
};
writeFileSync(process.argv[2], JSON.stringify(out));
console.log("seed cases", out.seed.length, "contrast cases", out.contrast.length);
