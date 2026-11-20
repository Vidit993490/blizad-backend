import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pruneBuilds } from "../tools/prune_builds.mjs";

const A = "11111111-1111-4111-8111-111111111111", B = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb";

test("removes exactly the listed projects and ignores anything that is not a uuid", () => {
  const dir = mkdtempSync(join(tmpdir(), "wb-prune-"));
  for (const id of [A, B]) { mkdirSync(join(dir, id, "v1"), { recursive: true }); writeFileSync(join(dir, id, "v1", "index.html"), "x"); }
  const outside = mkdtempSync(join(tmpdir(), "wb-outside-"));
  writeFileSync(join(outside, "keep.txt"), "x");
  const res = pruneBuilds(dir, [A, "", "../" + outside, "..", B.toUpperCase()]);
  assert.deepEqual(res, { removed: 1, skipped: 3 });
  assert.ok(!existsSync(join(dir, A)) && existsSync(join(dir, B)));
  assert.ok(existsSync(join(outside, "keep.txt")));
});
