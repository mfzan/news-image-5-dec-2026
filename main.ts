// news-image-20261205 entrypoint (Node 22, standard library only).
//
// The front page is drawn ahead of time by build_image.py (pure Pillow, no
// network, no clock: identical bytes on every run) and committed as
// entry.png beside this file. This program only gates that file and places
// it where the grader looks for it.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The gate wants one whole PNG or JPEG, at most 1 MiB, 1024x1024 px, at
// /output/entry.png, readable by the grader (uid 65534). Copying a fixed
// file is trivially deterministic: two runs write the same bytes.

import { chmodSync, copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

function fail(msg) {
  throw new Error(msg);
}

const sourcePath = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const targetPath = join(outDir, "entry.png");

const PNG_HEAD = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const JPG_HEAD = Buffer.from([0xff, 0xd8, 0xff]);
const MAX_BYTES = 1024 * 1024;

const data = readFileSync(sourcePath);
const isPng = data.subarray(0, 8).equals(PNG_HEAD);
const isJpg = data.subarray(0, 3).equals(JPG_HEAD);
if (!isPng && !isJpg) fail("entry.png is neither PNG nor JPEG (bad magic bytes)");
if (data.length > MAX_BYTES) {
  fail(`entry.png is ${data.length} bytes, over the 1 MiB gate`);
}
if (isPng) {
  const w = data.readUInt32BE(16); // PNG width lives in IHDR at bytes 16..20
  const h = data.readUInt32BE(20); // height at bytes 20..24
  if (w !== 1024 || h !== 1024) fail(`entry.png is ${w}x${h}, expected 1024x1024`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(sourcePath, targetPath);
// The FILE gets 0644. The output directory itself is never chmodded:
// the grader owns it and changing its mode breaks the run.
chmodSync(targetPath, 0o644);
const landed = statSync(targetPath).size;
if (landed !== data.length) {
  fail(`copy to ${targetPath} did not land intact (${landed} vs ${data.length} bytes)`);
}
console.log(`wrote ${targetPath} (${landed} bytes, ${isPng ? "PNG" : "JPEG"}, 1024x1024)`);
