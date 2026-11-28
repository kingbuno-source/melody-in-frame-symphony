/**
 * Entry runner for the Melody in Frame bounty.
 *
 * Copies entry.png (which lives next to this file) into the output
 * directory and checks the copy byte for byte, so every run writes
 * exactly the same bytes. Node 22, standard library only.
 *
 *   MAKEFUN_OUTPUT_DIR=out node main.ts
 *
 * Without MAKEFUN_OUTPUT_DIR the output goes to /output.
 */

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "entry.png");
const targetDir = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? "/output");
const targetPath = join(targetDir, "entry.png");

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

let original: Buffer;
try {
  original = readFileSync(sourcePath);
} catch {
  fail(`entry image not found at ${sourcePath}`);
}

if (original.length === 0) {
  fail(`entry image at ${sourcePath} is empty`);
}

try {
  mkdirSync(targetDir, { recursive: true });
  writeFileSync(targetPath, original);
} catch (err) {
  fail(`could not write ${targetPath}: ${(err as Error).message}`);
}

const written = readFileSync(targetPath);
if (!written.equals(original)) {
  fail(`bytes written to ${targetPath} do not match ${sourcePath}`);
}

console.log(`wrote ${targetPath} (${written.length} bytes)`);
