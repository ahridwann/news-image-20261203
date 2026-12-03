// The Daily Globe — 3 December 2026.
// Entrypoint: copies the pre-rendered entry.png (drawn by draw.py from
// stories.json in this same session) into the grader's output directory.
// Node standard library only; no network; deterministic.
import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? join(here, "out");
mkdirSync(outDir, { recursive: true });
const src = join(here, "entry.png");
if (!existsSync(src)) {
  throw new Error("entry.png missing next to main.ts");
}
copyFileSync(src, join(outDir, "entry.png"));
