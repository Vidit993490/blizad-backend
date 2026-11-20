// Child process: `node render/build_site.mjs <workDir>`. Runs one vite build. Killed by the parent after the timeout.
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const dir = resolve(process.argv[2]);

await build({
  root: dir,
  configFile: false,
  base: "./",
  logLevel: "error",
  plugins: [react(), tailwindcss()],
  resolve: { alias: { "@": join(root, "src") } },
  // assetsInlineLimit 0: small fonts must stay files, because the preview CSP is font-src 'self' (no data: fonts).
  build: { outDir: join(dir, "dist"), emptyOutDir: true, assetsInlineLimit: 0 },
});
