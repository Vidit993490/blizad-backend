import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { request } from "node:http";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createPreviewServer } from "../server.js";
import { PROJECT, VERSION } from "./fixtures.js";

let server, port, buildsDir;
const get = (path, method = "GET") =>
  new Promise((resolve, reject) => {
    // http.request keeps the raw path, so "../" and encoded tricks reach the server unnormalised.
    const req = request({ host: "127.0.0.1", port, path, method }, (res) => {
      let body = ""; res.on("data", (d) => (body += d)); res.on("end", () => resolve({ status: res.statusCode, headers: res.headers, body }));
    });
    req.on("error", reject); req.end();
  });

before(async () => {
  buildsDir = mkdtempSync(join(tmpdir(), "wb-srv-"));
  mkdirSync(join(buildsDir, PROJECT, VERSION, "assets"), { recursive: true });
  writeFileSync(join(buildsDir, PROJECT, VERSION, "index.html"), "<h1>site</h1>");
  writeFileSync(join(buildsDir, PROJECT, VERSION, "assets/app.js"), "1");
  writeFileSync(join(buildsDir, "secret.txt"), "TOP SECRET");
  writeFileSync(join(buildsDir, PROJECT, "other.txt"), "sibling");
  server = createPreviewServer({ buildsDir, appOrigin: "https://app.example.com" });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  port = server.address().port;
});
after(() => server.close());

test("serves index and assets with MIME, nosniff and frame-ancestors for the app origin only", async () => {
  const r = await get(`/p/${PROJECT}/${VERSION}/`);
  assert.equal(r.status, 200);
  assert.equal(r.body, "<h1>site</h1>");
  assert.match(r.headers["content-type"], /text\/html/);
  assert.equal(r.headers["x-content-type-options"], "nosniff");
  assert.match(r.headers["content-security-policy"], /frame-ancestors https:\/\/app\.example\.com/);
  assert.match(r.headers["content-security-policy"], /default-src 'none'/);
  const js = await get(`/p/${PROJECT}/${VERSION}/assets/app.js`);
  assert.match(js.headers["content-type"], /javascript/);
  assert.match(js.headers["cache-control"], /immutable/);
});

test("path traversal never leaves the version directory", async () => {
  for (const p of [
    `/p/${PROJECT}/${VERSION}/../../secret.txt`, `/p/${PROJECT}/${VERSION}/..%2f..%2fsecret.txt`, `/p/${PROJECT}/${VERSION}/%2e%2e/%2e%2e/secret.txt`,
    `/p/${PROJECT}/${VERSION}/..\..\secret.txt`, `/p/${PROJECT}/${VERSION}/assets/../../other.txt`, `/p/${PROJECT}/${VERSION}/%00`, `/p/${PROJECT}/${VERSION}/..%5c..%5csecret.txt`,
  ]) {
    const r = await get(p);
    assert.ok(![200].includes(r.status) && !r.body.includes("TOP SECRET") && !r.body.includes("sibling"), `${p} -> ${r.status}`);
  }
});

test("rejects non-uuid ids, other methods and unknown routes", async () => {
  assert.equal((await get(`/p/..%2f/${VERSION}/`)).status, 404);
  assert.equal((await get(`/p/${PROJECT}/nope/`)).status, 404);
  assert.equal((await get(`/p/${PROJECT}/${VERSION}/`, "POST")).status, 405);
  assert.equal((await get(`/p/${PROJECT}/${VERSION}/missing.js`)).status, 404);
  assert.equal((await get(`/`)).status, 404);
  assert.equal((await get(`/health`)).status, 200);
});
