// Entry point for the news-image-20261205 make.fun entry.
//
// Runs the Python front-page renderer, checks the PNG it produces is
// really 1024x1024, then copies it to /output/entry.png with mode 0644
// so the make.fun runner can pick it up. Exits 0 on success and
// non-zero with a message on stderr if anything goes wrong.

import { spawnSync } from "node:child_process";
import {
  chmodSync,
  copyFileSync,
  existsSync,
  mkdirSync,
  readFileSync,
} from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const script = join(here, "build_image.py");
const localPng = join(here, "entry.png");
const outDir = "/output";
const outPng = join(outDir, "entry.png");

function fail(message) {
  console.error("main.ts: " + message);
  process.exit(1);
}

if (!existsSync(script)) {
  fail("build_image.py not found next to main.ts");
}

const run = spawnSync("python3", [script], { cwd: here, stdio: "inherit" });
if (run.error) {
  fail("could not start python3: " + run.error.message);
}
if (run.status !== 0) {
  fail("build_image.py exited with status " + run.status);
}

if (!existsSync(localPng)) {
  fail("entry.png was not produced by build_image.py");
}

// Validate the PNG header: width and height are big-endian uint32s at
// bytes 16 and 20 of the IHDR chunk.
const header = readFileSync(localPng, { start: 0, end: 24 });
if (header.length < 24 || header.toString("ascii", 1, 4) !== "PNG") {
  fail("entry.png is not a PNG file");
}
const width = header.readUInt32BE(16);
const height = header.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  fail("entry.png is " + width + "x" + height + ", expected 1024x1024");
}

mkdirSync(outDir, { recursive: true });
copyFileSync(localPng, outPng);
chmodSync(outPng, 0o644);

console.log("entry.png (" + width + "x" + height + ") copied to " + outPng);
