// Dev helper: build the fixture version and serve it exactly like production. Prints the preview URL.
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { buildVersion } from "../render/build.js";
import { createPreviewServer } from "../server.js";
import { makeVersion, PROJECT, VERSION } from "../test/fixtures.js";

const buildsDir = mkdtempSync(join(tmpdir(), "wb-demo-"));
await buildVersion({ version: makeVersion(), buildsDir });
createPreviewServer({ buildsDir, appOrigin: "http://localhost:3000" }).listen(Number(process.env.PORT ?? 0), function () {
  console.log(`http://localhost:${this.address().port}/p/${PROJECT}/${VERSION}/`);
});
