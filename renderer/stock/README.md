# Stock image library

Generated sites show these as **example images** (each carries a small "just example image" note). `render/stock.js`
picks one per empty image slot by matching `tags` against the slot's alt/prompt words, preferring the site's dark/light mode.
No tag match = the slot keeps its gradient placeholder, so a missing category degrades gracefully; it never shows a wrong photo.

## Add images
1. Download licence-safe photos (Unsplash / Pexels; keep the page URL as `source`) into any folder.
2. Write `tags.json`: `{ "IMG_1.jpg": { "tags": ["wedding","couple","portrait"], "mode": "dark", "source": "https://unsplash.com/photos/...", "licence": "Unsplash" } }`
   - `mode`: `dark` for moody or night photos, `light` for bright airy ones, `any` when it works on both.
   - Use plain nouns people would write in a brief: `wedding`, `restaurant`, `skincare`, `laptop`, `gym`, `architecture`.
3. `node tools/optimize_stock.mjs <folder> tags.json` (resizes to <=1600px WebP under ~250 KB, hash-names the file, updates `manifest.json`).
4. `node tools/check_stock.mjs` must pass (>=24 images, >=6 dark, >=6 light).

## What to download (about 30)
People at work, studio/office, product flat-lay, food and drink, interiors, architecture, nature/landscape, tech and devices,
fashion, wellness/spa/fitness, wedding/portrait, city at night, plus abstract textures in both dark and light.
Prefer wide landscape frames (slots are mostly 16:10 and 4:3) with calm areas where text might overlap.
