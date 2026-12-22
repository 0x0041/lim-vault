#!/usr/bin/env node
// Measure where the installed qmd cuts Markdown documents. Read-only: files are read, the chunker of the qmd package is
// called, nothing goes to the index. Use it before and after a change of chunking and compare two shares: chunks that end
// inside a sentence and chunks that start with a lowercase letter (the overlap often begins mid-sentence).
//
// Usage: node chunk-audit.mjs <dir> [--depth N] [--samples N]
//   --depth N    how deep to walk (default 3); names starting with "_" or "." are skipped
//   --samples N  also print the tails of N chunks cut inside a sentence (default 0: the output then holds no note text)
// Environment: QMD_STORE -- path to dist/store.js of the qmd package (default: found from `qmd` on PATH)
import { existsSync, readFileSync, readdirSync, realpathSync, statSync } from "node:fs";
import { delimiter, dirname, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const USAGE = "Usage: node chunk-audit.mjs <dir> [--depth N] [--samples N]   (QMD_STORE=<path to dist/store.js>)";
const fail = (message) => { console.error(message); process.exit(2); };

const opts = { depth: 3, samples: 0 };
let root;
const argv = process.argv.slice(2);
for (let i = 0; i < argv.length; i += 1) {
  const arg = argv[i];
  if (arg === "--help" || arg === "-h") { console.log(USAGE); process.exit(0); }
  if (arg === "--depth" || arg === "--samples") {
    const value = Number(argv[i += 1]);
    if (!Number.isInteger(value) || value < 0) fail(`${arg} needs a whole number\n${USAGE}`);
    opts[arg.slice(2)] = value;
  } else if (root === undefined && !arg.startsWith("-")) root = arg;
  else fail(`unexpected argument: ${arg}\n${USAGE}`);
}
if (!root) fail(USAGE);
if (!existsSync(root) || !statSync(root).isDirectory()) fail(`not a directory: ${root}`);

function findStore() {
  if (process.env.QMD_STORE) return process.env.QMD_STORE;
  for (const dir of (process.env.PATH || "").split(delimiter)) {
    const bin = join(dir, "qmd");
    if (!existsSync(bin)) continue;
    for (let at = dirname(realpathSync(bin)); at !== dirname(at); at = dirname(at)) {
      const store = join(at, "dist", "store.js");
      if (existsSync(store)) return store;
    }
  }
  return null;
}
const store = findStore();
if (!store || !existsSync(store)) fail("qmd not found: set QMD_STORE to dist/store.js of the installed package");
const { chunkDocument } = await import(pathToFileURL(resolve(store)).href);
if (typeof chunkDocument !== "function") fail("this version of qmd does not export chunkDocument");

const files = [];
(function walk(dir, depth) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    if (/^[_.]/.test(entry.name)) continue;
    const path = join(dir, entry.name);
    if (entry.isDirectory()) { if (depth < opts.depth) walk(path, depth + 1); }
    else if (entry.isFile() && entry.name.endsWith(".md")) files.push(path);
  }
})(root, 0);

const SENTENCE_END = /[.!?:;\u2026\u00bb")\]\u201d*`|]$/;
const n = { files: 0, chunks: 0, cut: 0, lower: 0, heading: 0, table: 0, list: 0, pairs: 0, overlap: 0 };
const lengths = [];
const samples = [];
for (const file of files) {
  const text = readFileSync(file, "utf8");
  if (text.length < 200) continue;
  const chunks = chunkDocument(text).map((c) => (typeof c === "string" ? c : c.text ?? c.content ?? "")).filter((c) => c.trim());
  if (!chunks.length) continue;
  n.files += 1;
  let previous = "";
  chunks.forEach((chunk, at) => {
    const body = chunk.trim();
    n.chunks += 1;
    lengths.push(chunk.length);
    // The end of a document is not a cut, whatever character it ends with.
    if (at < chunks.length - 1 && !SENTENCE_END.test(body)) {
      n.cut += 1;
      if (samples.length < opts.samples) samples.push(body.slice(-90));
    }
    if (/^\p{Ll}/u.test(body)) n.lower += 1;
    if (body.startsWith("#")) n.heading += 1;
    if (body.startsWith("|")) n.table += 1;
    if (/^([-*+]|\d+\.)\s/.test(body)) n.list += 1;
    if (previous) {
      n.pairs += 1;
      if (previous.slice(-700).includes(body.slice(0, 100))) n.overlap += 1;
    }
    previous = body;
  });
}

lengths.sort((a, b) => a - b);
const share = (part, whole) => Math.round((100 * part) / Math.max(1, whole));
console.log(JSON.stringify({
  files: n.files,
  chunks: n.chunks,
  length_median: lengths[Math.floor(lengths.length / 2)] ?? 0,
  length_max: lengths.at(-1) ?? 0,
  cut_inside_sentence_pct: share(n.cut, n.chunks),
  starts_lowercase_pct: share(n.lower, n.chunks),
  starts_with_heading_pct: share(n.heading, n.chunks),
  starts_in_table_pct: share(n.table, n.chunks),
  starts_in_list_pct: share(n.list, n.chunks),
  overlap_pct: share(n.overlap, n.pairs),
}, null, 2));
for (const tail of samples) console.log("SAMPLE", JSON.stringify(tail));
