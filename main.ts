// Saturday 5 December 2026, as one newspaper image.
//
// The image itself is entry.png, drawn by generate.py in this repository
// (Pillow, deterministic, no network): a US F-16 down near the Strait of
// Hormuz with its pilot rescued off Oman; a tunnel fire killing 26 in
// Fujian; a missile hitting a Kyiv mall; hostages taken at Pakistan's
// Reko Diq mine; a blast killing five at Russia's Sarov centre; floods
// swamping Gaza's tent camps; Papua unrest reaching 62 dead; plus a world
// map with numbered pins and a ticker of four more stories. All this file
// does is place that picture at the output path the grader reads.
//
// Run it outside the grader's container with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const out = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(out, { recursive: true });
writeFileSync(join(out, 'entry.png'),
  readFileSync(new URL('./entry.png', import.meta.url)));
