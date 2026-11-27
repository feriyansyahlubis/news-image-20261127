// news-image-20261127: a Node 22 (standard library only) entry that copies
// the broadsheet image drawn for Friday 27 November 2026 to the output
// directory. The image is the entry.png beside this file; the program
// validates it before and after the copy so the gate's whole-file rules
// (PNG signature, IHDR header, dimensions at most 1024x1024, size at most
// 1 MiB, chunk chain complete through IEND) are checked on every run.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
// /output:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const MAX_BYTES = 1048576;
const MAX_DIM = 1024;

// CRC-32 (IEEE, polynomial 0xedb88320) over a Buffer, for PNG chunk checks.
const CRC_TABLE = Array.from({ length: 256 }, (_, n) => {
  let c = n;
  for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  return c >>> 0;
});

function crc32(buf) {
  let crc = 0xffffffff;
  for (const byte of buf) crc = CRC_TABLE[(crc ^ byte) & 0xff] ^ (crc >>> 8);
  return (crc ^ 0xffffffff) >>> 0;
}

function readU32(buf, off) {
  return buf.readUInt32BE(off);
}

// Validate a whole PNG in memory: signature, IHDR size, every chunk's
// length/CRC, and a terminating IEND chunk. Throws on the first problem.
function validatePng(buf, label) {
  if (buf.length < 8 || !buf.subarray(0, 8).equals(
      Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]))) {
    throw new Error(`${label}: not a PNG (bad signature)`);
  }
  if (buf.length > MAX_BYTES) {
    throw new Error(`${label}: ${buf.length} bytes exceeds 1 MiB`);
  }
  let off = 8;
  let seenIhdr = false;
  let seenIend = false;
  while (off + 8 <= buf.length) {
    const len = readU32(buf, off);
    const type = buf.toString('latin1', off + 4, off + 8);
    if (off + 12 + len > buf.length) {
      throw new Error(`${label}: chunk ${type} overruns the file`);
    }
    const stored = readU32(buf, off + 8 + len);
    const actual = crc32(buf.subarray(off + 4, off + 8 + len));
    if (stored !== actual) {
      throw new Error(`${label}: chunk ${type} has a bad CRC`);
    }
    if (type === 'IHDR') {
      seenIhdr = true;
      const width = readU32(buf, off + 8);
      const height = readU32(buf, off + 12);
      if (width > MAX_DIM || height > MAX_DIM || width === 0 || height === 0) {
        throw new Error(`${label}: dimensions ${width}x${height} out of range`);
      }
    }
    if (type === 'IEND') {
      seenIend = true;
      if (off + 12 + len !== buf.length) {
        throw new Error(`${label}: trailing bytes after IEND`);
      }
      break;
    }
    off += 12 + len;
  }
  if (!seenIhdr) throw new Error(`${label}: missing IHDR chunk`);
  if (!seenIend) throw new Error(`${label}: missing IEND chunk`);
}

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

const bytes = readFileSync(source);
validatePng(bytes, 'entry.png');
mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
validatePng(readFileSync(target), 'output/entry.png');
const size = statSync(target).size;
if (size !== bytes.length) {
  throw new Error(`output size ${size} differs from source ${bytes.length}`);
}
console.log(`wrote ${target} (${size} bytes)`);
