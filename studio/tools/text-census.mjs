// Logs the visible text of a composition, frame by frame, for pipeline.text_load (CD-24). Bundles src/index.ts,
// renders without taking screenshots (imageFormat "none") with input props {census: true}, so components/Census.tsx
// (mounted by <Background>) prints one CENSUS line per frame; writes them as JSON.
// Usage (from studio/): node tools/text-census.mjs <compositionId> <out.json> [--every 15] [--frames 120,450,…]
import {bundle} from '@remotion/bundler';
import {renderFrames, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const studio = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [, , id, out, ...rest] = process.argv;
const flag = (name) => (rest.includes(name) ? rest[rest.indexOf(name) + 1] : null);
const every = Number(flag('--every') ?? 15);
const frames = flag('--frames')?.split(',').map(Number);

const serveUrl = await bundle({entryPoint: path.join(studio, 'src/index.ts'), publicDir: path.join(studio, 'public')});
const inputProps = {census: true};
const composition = await selectComposition({serveUrl, id, inputProps});
const seen = {};
await renderFrames({
	serveUrl,
	composition,
	inputProps,
	imageFormat: 'none',
	outputDir: null,
	...(frames ? {frames} : {everyNthFrame: every}),
	chromiumOptions: {gl: 'angle'},
	onStart: () => {},
	onFrameUpdate: (done) => {
		if (done % 60 === 0) process.stderr.write(`census ${done} frames\n`);
	},
	onBrowserLog: (log) => {
		if (!log.text.startsWith('CENSUS ')) return;
		const {f, t} = JSON.parse(log.text.slice(7));
		seen[f] = t;
	},
});
fs.writeFileSync(out, JSON.stringify({id, fps: composition.fps, durationInFrames: composition.durationInFrames, frames: seen}));
process.stderr.write(`census: ${Object.keys(seen).length} frames → ${out}\n`);
// The bundle is a full copy of public/ in %TEMP% (L-221); pipeline.clean_temp sweeps up any Windows won't release yet.
try {
	fs.rmSync(serveUrl, {recursive: true, force: true, maxRetries: 5, retryDelay: 200});
} catch {}
