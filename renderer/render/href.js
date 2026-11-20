import { RenderError } from "./errors.js";

const ALLOWED_SCHEMES = new Set(["http:", "https:", "mailto:", "tel:"]);

/** Allow in-page anchors, site-relative paths and a short list of schemes. Everything else (javascript:, data:, ...) is refused. */
export function assertSafeUrl(value, where) {
  if (typeof value !== "string") throw new RenderError(`${where}: url must be a string`);
  const v = value.trim();
  if (v === "") return v;
  if (/[\u0000-\u001f\u007f\s]/.test(v)) throw new RenderError(`${where}: url contains whitespace or control characters`);
  if (v.startsWith("#") || (v.startsWith("/") && !v.startsWith("//"))) return v;
  let parsed;
  try {
    parsed = new URL(v);
  } catch {
    throw new RenderError(`${where}: not a valid url`);
  }
  if (!ALLOWED_SCHEMES.has(parsed.protocol)) throw new RenderError(`${where}: scheme ${parsed.protocol} is not allowed`);
  return v;
}

/** Walk content and validate every href/src. Throws on the first bad one. Returns the same object. */
export function assertSafeContent(node, path = "content") {
  if (Array.isArray(node)) node.forEach((item, i) => assertSafeContent(item, `${path}[${i}]`));
  else if (node && typeof node === "object") {
    for (const [k, v] of Object.entries(node)) {
      if ((k === "href" || k === "src") && typeof v === "string") assertSafeUrl(v, `${path}.${k}`);
      else assertSafeContent(v, `${path}.${k}`);
    }
  }
  return node;
}
