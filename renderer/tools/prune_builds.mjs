// Usage: <project ids, one per line> | node tools/prune_builds.mjs
// Deletes BUILDS_DIR/<project id> for each id on stdin. Pair with api/tools/prune_guest.py, which deletes the database
// rows and prints the ids it removed:   python tools/prune_guest.py 24 | node tools/prune_builds.mjs
// Only strict UUIDs are accepted, so a malformed line can never name a path outside BUILDS_DIR.
import { rmSync, existsSync } from "node:fs";
import { join, resolve } from "node:path";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

export function pruneBuilds(buildsDir, ids) {
  const base = resolve(buildsDir);
  let removed = 0, skipped = 0;
  for (const raw of ids) {
    const id = raw.trim();
    if (!id) continue;
    if (!UUID.test(id)) { skipped++; continue; }
    const dir = join(base, id);
    if (existsSync(dir)) { rmSync(dir, { recursive: true, force: true }); removed++; }
  }
  return { removed, skipped };
}

if (process.argv[1]?.endsWith("prune_builds.mjs")) {
  let input = "";
  for await (const chunk of process.stdin) input += chunk;
  const { removed, skipped } = pruneBuilds(process.env.BUILDS_DIR ?? "./builds", input.split(/\r?\n/));
  console.log(`removed ${removed} build folder(s)${skipped ? `, ignored ${skipped} malformed line(s)` : ""}`);
}
