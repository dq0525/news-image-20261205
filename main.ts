// News-image entry for Saturday 5 December 2026 (Node 22, standard library
// only). The picture sits beside this file as entry.png: a dense one-page
// newspaper summary of the day's world news, drawn by generate.py in this
// repository. A US F-16 goes down near the Strait of Hormuz and its pilot is
// rescued off Oman; a tunnel fire kills 26 in Fujian, China; a Russian
// missile hits a Kyiv mall; hostages are seized at Pakistan's Reko Diq mine;
// a blast kills five at Russia's Sarov nuclear centre; floods swamp Gaza's
// tent camps; Papua unrest reaches 62 dead — plus a schematic world map with
// numbered pins and a ticker of four more stories. This program copies that
// picture to the output directory.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync } from 'node:fs';
import { join } from 'node:path';

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(new URL('./entry.png', import.meta.url), join(outDir, 'entry.png'));
