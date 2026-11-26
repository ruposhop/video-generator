// Prints the burned-in subtitle chunks (components/Caption.tsx `chunkWords`) of every timeline in src/data as JSON,
// so pipeline.caption_parity can compare them with pipeline/srt.py (CAP-1: both chunkers must agree).
// Usage (from studio/): node tools/caption-chunks.mjs > chunks.json
import {build} from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const studio = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const cache = path.join(studio, 'node_modules/.cache');
fs.mkdirSync(cache, {recursive: true});
const entry = path.join(cache, 'caption-entry.ts');
fs.writeFileSync(entry, `export {chunkWords} from '${path.join(studio, 'src/components/Caption').replace(/\\/g, '/')}';\n`);
// The bundle lives inside studio/ so that react and remotion resolve from studio/node_modules.
const bundle = path.join(cache, 'caption-chunks.mjs');
await build({entryPoints: [entry], bundle: true, format: 'esm', platform: 'node', outfile: bundle, external: ['react', 'react-dom', 'remotion', '@remotion/*'], logLevel: 'error'});
const {chunkWords} = await import(pathToFileURL(bundle).href);

const dataDir = path.join(studio, 'src/data');
const out = {};
for (const f of fs.readdirSync(dataDir).filter((f) => f.includes('.timeline.')).sort()) {
	const tl = JSON.parse(fs.readFileSync(path.join(dataDir, f), 'utf8'));
	const words = tl.words.map((w) => ({text: w.text, startFrame: Math.round(w.start * tl.fps), endFrame: Math.round(w.end * tl.fps)}));
	out[f] = chunkWords(words).map((c) => c.map((w) => w.text).join(' '));
}
process.stdout.write(JSON.stringify(out));
