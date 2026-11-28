/**
 * Entry runner for the Melody in Frame bounty.
 *
 * Copies entry.png (which lives next to this file) into the output
 * directory and checks the copy byte for byte, so every run writes
 * exactly the same bytes. Before writing it validates the image
 * against the bounty caps — a real PNG, 1024x1024, under 1 MiB —
 * and prints a verification report for the written file.
 * Node 22, standard library only.
 *
 *   MAKEFUN_OUTPUT_DIR=out node main.ts
 *
 * Without MAKEFUN_OUTPUT_DIR the output goes to /output.
 */

import { createHash } from "node:crypto";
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

// The bounty caps the entry image at 1 MiB, and judges it at small
// size, so the file must be a real 1024x1024 PNG before anything
// is written. The PNG signature is 8 bytes; the first chunk must
// be IHDR, whose first two 4-byte big-endian fields are width and
// height.
const MAX_BYTES = 1024 * 1024;
if (original.length >= MAX_BYTES) {
  fail(`entry image is ${original.length} bytes, over the 1 MiB cap`);
}

function pngDimensions(buf: Buffer): { width: number; height: number } {
  const signature = Buffer.from([
    0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
  ]);
  if (buf.length < 33 || !buf.subarray(0, 8).equals(signature)) {
    fail(`entry image at ${sourcePath} is not a PNG file`);
  }
  if (buf.toString("ascii", 12, 16) !== "IHDR") {
    fail(`entry image at ${sourcePath} has no IHDR chunk`);
  }
  return {
    width: buf.readUInt32BE(16),
    height: buf.readUInt32BE(20),
  };
}

const { width, height } = pngDimensions(original);
if (width !== 1024 || height !== 1024) {
  fail(`entry image is ${width}x${height}, expected 1024x1024`);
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

const digest = createHash("sha256").update(written).digest("hex");
console.log(
  `verified ${targetPath}: ${width}x${height} PNG, ${written.length} bytes, sha256 ${digest}`,
);
