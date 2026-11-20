// Serves built previews: GET /p/:project/:version/*  (static files only, nothing dynamic).
import { createReadStream, statSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join, normalize, sep } from "node:path";
import { resolve } from "node:path";

const UUID = "[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}";
const ROUTE = new RegExp(`^/p/(${UUID})/(${UUID})(/.*)?$`);
const MIME = {
  ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
  ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".avif": "image/avif",
  ".woff2": "font/woff2", ".woff": "font/woff", ".ico": "image/x-icon", ".txt": "text/plain; charset=utf-8",
};

function headers(appOrigin) {
  return {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Robots-Tag": "noindex, nofollow", // generated demo sites are never search results
    // Only the app may frame a preview. (X-Frame-Options cannot name an origin, frame-ancestors can.)
    "Content-Security-Policy": [
      "default-src 'none'", "script-src 'self'", "style-src 'self' 'unsafe-inline'", "img-src 'self' https: data:",
      "font-src 'self'", "media-src 'self' https:", "connect-src 'none'", "base-uri 'none'", "form-action 'none'",
      `frame-ancestors ${appOrigin || "'none'"}`,
    ].join("; "),
  };
}

export function createPreviewServer({ buildsDir, appOrigin }) {
  const base = resolve(buildsDir);
  const common = headers(appOrigin);
  return createServer((req, res) => {
    const send = (status, text) => { res.writeHead(status, { ...common, "Content-Type": "text/plain; charset=utf-8" }); res.end(text); };
    if (req.method !== "GET" && req.method !== "HEAD") return send(405, "method not allowed");
    const path = new URL(req.url, "http://x").pathname;
    if (path === "/health") return send(200, "ok");
    const m = ROUTE.exec(path);
    if (!m) return send(404, "not found");
    let rel;
    try { rel = decodeURIComponent(m[3] ?? "/"); } catch { return send(400, "bad path"); }
    if (rel.includes("\0")) return send(400, "bad path");
    const root = join(base, m[1], m[2]);
    const file = normalize(join(root, rel.endsWith("/") ? `${rel}index.html` : rel));
    if (file !== root && !file.startsWith(root + sep)) return send(404, "not found"); // path traversal
    try {
      if (!statSync(file).isFile()) return send(404, "not found");
    } catch { return send(404, "not found"); }
    const immutable = file.includes(`${sep}assets${sep}`);
    res.writeHead(200, {
      ...common,
      "Content-Type": MIME[extname(file)] ?? "application/octet-stream",
      "Cache-Control": immutable ? "public, max-age=31536000, immutable" : "no-cache",
    });
    if (req.method === "HEAD") return res.end();
    createReadStream(file).pipe(res);
  });
}

if (process.argv[1]?.endsWith("server.js")) {
  const port = Number(process.env.PORT ?? 8787);
  createPreviewServer({ buildsDir: process.env.BUILDS_DIR ?? "./builds", appOrigin: process.env.APP_ORIGIN }).listen(port, () =>
    console.log(`preview server on :${port}`),
  );
}
