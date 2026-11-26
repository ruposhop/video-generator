import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {B, C, ON_ACCENT, SAFE, W, rgba, springs} from '../brand/tokens';
import {FONT} from '../brand/fonts';

export type CaptionWord = {text: string; startFrame: number; endFrame?: number};

const isNumber = (t: string) => /\d/.test(t);
const isNegative = (t: string) => /^[−-]\s?\d/.test(t);
const endsPhrase = (t: string) => /[.,;:?!»”…]$/.test(t);
const endsSentence = (t: string) => /[.?!…][»”]?$/.test(t);

/*
 * Chunking rules, mirrored in pipeline/srt.py (keep the two in sync): at most `maxWords` shown words, a break after
 * punctuation or a pause; a name is never split ("Wall | Street Easy", HSBC reel); a trailing run of articles,
 * prepositions and conjunctions moves to the next chunk ("caída de 36%… en"); a lone sentence-final word joins the
 * sentence it ends ("gana." had joined the next act's "Nuestra visión…").
 */
const GAP_FRAMES = 20;
const FUNCTION_WORDS = new Set(['a', 'al', 'de', 'del', 'el', 'en', 'la', 'las', 'los', 'lo', 'un', 'una', 'unos', 'unas', 'y', 'o', 'e', 'que', 'con', 'por', 'para', 'sin', 'sobre', 'entre', 'desde', 'como', 'si', 'tu', 'tus', 'su', 'sus', 'mi', 'se', 'le', 'no', 'hasta', 'hacia', 'ni', 'cerca', 'todo', 'toda', 'tan', 'mismo', 'te', 'me', 'frente', 'más', 'dos', 'tres', 'cuatro', 'cinco', 'doce', 'otro', 'otra', 'ese', 'esa', 'esos', 'esas', 'este', 'esta', 'estos', 'estas', 'nuestro', 'nuestra', 'nuestros', 'nuestras', 'ya']);
const NAMES = new Set(['wall|street', 'street|easy', 'trading|room', 'washington|post', 'new|york', 'york|times', 'casa|blanca', 'estados|unidos', 'inteligencia|artificial', 'são|paulo', 'banco|central', 'flávio|bolsonaro', 'cuentas|públicas', 'itaú|unibanco', 'mercado|libre', 'mercado|pago', 'ahorro|invertido', 'hay|que', 'ajustes|contables', 'ritmo|previsto', 'buena|fama', 'dar|frutos', 'iphone|18pro', 'john|ternus', 'la|bolsa', 'diez|elecciones', 'medio|término', 'morgan|stanley', 'goldman|sachs', 'sk|hynix', 'habían|sumado', 'el|covid', 'oportunidad|generacional']);
/** A date is a name too: "4 | de octubre" never splits (Lula reel). */
const MONTHS = new Set(['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']);
const isDay = (t: string) => /^\d{1,2}$/.test(t);
const UNITS = new Set(['días', 'años', 'meses', 'semanas', 'veces', 'puntos']);
/** Longer names glue only as a whole, so "de" alone never glues to "petróleo" (Brent reel). */
const NAME_RUNS = [['reserva', 'estratégica', 'de', 'petróleo'], ['centros', 'de', 'datos'], ['bolsa', 'de', 'são', 'paulo'], ['banco', 'do', 'brasil'], ['empresa', 'por', 'empresa'], ['volumen', 'de', 'operaciones'], ['a', 'través', 'de'], ['investigación', 'y', 'desarrollo'], ['salir', 'a', 'bolsa'], ['caja', 'e', 'inversiones'], ['sala', 'de', 'trading'], ['flujo', 'de', 'caja', 'libre'], ['riesgo', 'de', 'seguridad'], ['el', 'año', 'que', 'viene'], ['fabricantes', 'de', 'chips'], ['van', 'a', 'caer'], ['casi', 'todos', 'los', 'trimestres'], ['pero', 'no', 'con', 'lo', 'segundo'], ['y', 'el', 'informe', 'de', 'empleo'], ['cámara', 'de', 'representantes'], ['salió', 'muy', 'mal'], ['dejar', 'de', 'subir'], ['volvió', 'a', 'subir'], ['ronda', 'el', '70'], ['va', 'a', 'rendir'], ['apuestas', 'a', 'la', 'baja'], ['apuesta', 'a', 'la', 'baja'], ['una', 'de', 'cada', 'cinco'], ['volver', 'a', 'comprar'], ['subió', 'casi', '5'], ['cayó', 'casi', '7'], ['datos', 'con', 'luz'], ['70', 'u', '80'], ['es', 'muy', 'alta'], ['del', 'trabajo', 'feo'], ['salió', 'a', 'bolsa'], ['subió', 'su', 'pronóstico'], ['que', 'las', 'de', 'entonces'], ['miles', 'de', 'millones'], ['último', 'trimestre'], ['todavía', 'más'], ['le', 'generó'], ['al', 'menos', 'de', 'corto', 'plazo'], ['y', 'aun', 'con', 'esta', 'caída'], ['antes', 'de', 'terminar'], ['al', 'cierre', 'de', 'octubre'], ['fin', 'de', 'junio'], ['estrecho', 'de', 'ormuz'], ['la', 'fed', 'en', 'diciembre']];
const core = (t: string) => t.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
// "{100.000 millones de dólares|…}" shows 4 words; a time's "p. m." counts with it ("2:00 p. m.," is 1: fed28 reel)
const shown = (w: CaptionWord) => w.text.replace(/\s([ap])\.\s?m\./g, '$1m').split(' ').length;
const size = (c: CaptionWord[]) => c.reduce((s, w) => s + shown(w), 0);
/** Whether words j and j + 1 belong to one name. */
const glued = (words: CaptionWord[], j: number) => {
	if (j < 0 || j + 1 >= words.length) return false;
	const a = core(words[j].text);
	const b = core(words[j + 1].text);
	if (NAMES.has(`${a}|${b}`)) return true;
	// a figure rides with its unit: "150 | días" split a number from its noun (gigantes reel)
	if (/^\d[\d.,]*$/.test(a) && UNITS.has(b)) return true;
	// "casi" rides with its figure: "se desplomó casi | 30%." read as "almost collapsed" (semana2 reel)
	if (a === 'casi' && /^\d/.test(b)) return true;
	if (isDay(a) && b === 'de' && MONTHS.has(core(words[j + 2]?.text ?? ''))) return true;
	if (a === 'de' && MONTHS.has(b) && isDay(core(words[j - 1]?.text ?? ''))) return true;
	return NAME_RUNS.some((run) => run.some((r, k) => k + 1 < run.length && r === a && run[k + 1] === b && run.every((x, m) => core(words[j - k + m]?.text ?? '') === x)));
};
/** Index runs of a chunk's words that belong to one name, so the layout keeps each run on one line. */
const groupRuns = (chunk: CaptionWord[]) =>
	chunk.reduce<number[][]>((runs, _, i) => {
		if (i > 0 && glued(chunk, i - 1)) runs[runs.length - 1].push(i);
		else runs.push([i]);
		return runs;
	}, []);
const nameSize = (words: CaptionWord[], i: number) => {
	let j = i;
	while (j + 1 < words.length && glued(words, j)) j++;
	return size(words.slice(i, j + 1));
};
const functionRun = (c: CaptionWord[]) => {
	let n = 0;
	for (let k = c.length - 1; k >= 0 && FUNCTION_WORDS.has(core(c[k].text)) && !endsPhrase(c[k].text); k--) n++;
	return n;
};
const endOf = (w: CaptionWord) => w.endFrame ?? w.startFrame;

/** Groups words into subtitle chunks (rules above). */
export const chunkWords = (words: CaptionWord[], maxWords = B.captions.maxWords): CaptionWord[][] => {
	const chunks: CaptionWord[][] = [];
	let cur: CaptionWord[] = [];
	words.forEach((w, i) => {
		const gap = i > 0 && w.startFrame - endOf(words[i - 1]) > GAP_FRAMES;
		const insideName = glued(words, i - 1);
		if (cur.length && !insideName && (gap || size(cur) + nameSize(words, i) > maxWords)) {
			let run = functionRun(cur);
			// never carry part of a name away from the rest of it ("a través | de sus plataformas", Lula part 2)
			while (run > 0 && glued(cur, cur.length - run - 1)) run--;
			let carry: CaptionWord[] = [];
			if (!gap && run && cur.length > run && run + nameSize(words, i) <= maxWords) {
				carry = cur.slice(-run);
				cur = cur.slice(0, -run);
			}
			chunks.push(cur);
			cur = carry;
		}
		cur.push(w);
		if (endsPhrase(w.text) && !glued(words, i)) {
			chunks.push(cur);
			cur = [];
		}
	});
	if (cur.length) chunks.push(cur);
	return rebalance(mergeSingles(chunks, maxWords), maxWords);
};

/**
 * A two-word cue on screen under 0,6 s takes the previous cue's last word ("La mejora tiene | que llegar | en los plazos"
 * held "que llegar" 0,40 s; now "La mejora | tiene que llegar", Oracle reel), when that cue keeps 2+ words, doesn't end
 * a phrase or a name there and wouldn't end on a function word. Keep in sync with pipeline/srt.py.
 */
const SHORT_FRAMES = 18;
const rebalance = (cs: CaptionWord[][], maxWords: number): CaptionWord[][] => {
	for (let k = 1; k < cs.length; k++) {
		const a = cs[k - 1];
		const b = cs[k];
		if (size(b) !== 2 || a.length < 3 || size(b) + 1 > maxWords) continue;
		const until = k + 1 < cs.length ? cs[k + 1][0].startFrame : endOf(b[b.length - 1]);
		if (until - b[0].startFrame >= SHORT_FRAMES || b[0].startFrame - endOf(a[a.length - 1]) > GAP_FRAMES) continue;
		// never split a number from its noun ("unos 20 | clientes")
		if (endsPhrase(a[a.length - 1].text) || glued(a, a.length - 2) || FUNCTION_WORDS.has(core(a[a.length - 2].text)) || isNumber(a[a.length - 2].text)) continue;
		cs[k - 1] = a.slice(0, -1);
		cs[k] = [a[a.length - 1], ...b];
	}
	return cs;
};

/**
 * A lone word that isn't a number ("Hoy,", "decir:") reads as a flash, so it joins a neighbour when they are close
 * in time: the sentence it ends if it ends one, otherwise the chunk it starts. Lone numbers stay alone: they are
 * punches. Keep in sync with pipeline/srt.py.
 */
const mergeSingles = (chunks: CaptionWord[][], maxWords: number): CaptionWord[][] => {
	const out: CaptionWord[][] = [];
	const close = (a: CaptionWord, b: CaptionWord) => b.startFrame - endOf(a) <= GAP_FRAMES;
	for (let i = 0; i < chunks.length; i++) {
		const c = chunks[i];
		const next = chunks[i + 1];
		const prev = out[out.length - 1];
		if (c.length === 1 && shown(c[0]) === 1 && !isNumber(c[0].text)) {
			// a join never makes a fifth word: "y cuánto financiamiento adicional necesita." and "pagarlos, primero mira el
			// negocio." were 5-word cues (Anthropic reel); a word that can't join takes the previous chunk's tail below
			const toPrev = !!prev && size(prev) < maxWords && close(prev[prev.length - 1], c[0]) && !endsSentence(prev[prev.length - 1].text) && !/[:;]$/.test(prev[prev.length - 1].text);
			// never across a sentence end ("dos." had joined "¿Qué significa…", Brent reel)
			const toNext = !!next && size(next) < maxWords && close(c[0], next[0]) && !endsSentence(c[0].text) && !/[:;]$/.test(c[0].text);
			if (endsSentence(c[0].text) && toPrev) {
				prev.push(c[0]);
				continue;
			}
			if (toNext) {
				chunks[i + 1] = [c[0], ...next];
				continue;
			}
			if (toPrev) {
				prev.push(c[0]);
				continue;
			}
			// A sentence's last word left alone behind a full chunk ("después, uno de los otros | dos.") takes the
			// chunk's tail with it instead ("después, uno | de los otros dos."), never ending the first on a function word.
			// also a clause's last word before a colon or semicolon ("Y falta una última | distinción:", Lula part 2) or a
			// comma ("Para entender | cómo piensa pagarlos,", Anthropic reel)
			if ((endsSentence(c[0].text) || /[:;,]$/.test(c[0].text)) && prev && close(prev[prev.length - 1], c[0]) && !endsSentence(prev[prev.length - 1].text)) {
				// a full chunk gives one word when its second-to-last isn't a function word, so both cues keep 2+ words
				// ("que está | invirtiendo todavía más." flashed "que está" for 0,35 s; now "que está invirtiendo |
				// todavía más.", Oracle reel)
				let move = size(prev) >= maxWords && prev.length >= 3 && !FUNCTION_WORDS.has(core(prev[prev.length - 2].text)) ? 1 : 2;
				while (prev.length - move > 1 && FUNCTION_WORDS.has(core(prev[prev.length - move - 1].text))) move++;
				const tail = prev.slice(-move);
				// taking the tail would leave one word flashing alone ("y | de todo el año.", "a | las grandes empresas
				// estadounidenses.", fed28 reel): the whole chunk takes the last word instead, as a fifth word
				if (size(prev.slice(0, -move)) === 1 && size(prev) + 1 <= maxWords + 1 && !prev.some((w) => endsPhrase(w.text))) {
					prev.push(c[0]);
					continue;
				}
				if (prev.length - move >= 1 && size(tail) + 1 <= maxWords && !tail.some((w) => endsPhrase(w.text)) && !glued(prev, prev.length - move - 1)) {
					out[out.length - 1] = prev.slice(0, -move);
					out.push([...tail, c[0]]);
					continue;
				}
			}
			// last resort: a lone word that can join nothing else rides with the next chunk even as a fifth word, rather than
			// flash alone or cross a clause end ("equipos y centros de datos,", "pagas por lo que usas.", Anthropic reel)
			if (next && size(next) <= maxWords && close(c[0], next[0]) && !endsSentence(c[0].text) && !/[:;,]$/.test(c[0].text)) {
				chunks[i + 1] = [c[0], ...next];
				continue;
			}
		}
		out.push(c);
	}
	return out;
};

/** Off turns every <Caption> below it off: a lab that lays a presenter over a finished act draws its own subtitles above him. */
export const CaptionsOn = React.createContext(true);

/**
 * Word-by-word subtitle. Shows the current chunk, puts the spoken word in a
 * brand-blue box, colours numbers, and pops each word as it lands.
 */

export const Caption: React.FC<{words: CaptionWord[]; centerY?: number; holdFrames?: number; grow?: 'center' | 'down' | 'up'}> = ({
	words,
	centerY = B.captions.centerY,
	holdFrames = 12,
	// 'down': the first line stays centred on centerY and a second line grows below it, so a two-line chunk never
	// reaches up into objects that end just above the subtitles (semana's week board ends at y 1230). One-line
	// chunks sit exactly where 'center' puts them.
	// 'up': the last line stays centred on centerY and a first line grows above it, so a two-line chunk never reaches
	// down into what sits just below the subtitles (the presenter's head, PRE-6).
	grow = 'center',
}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const on = React.useContext(CaptionsOn);
	const cap = B.captions;
	const chunks = chunkWords(words);
	if (!on) return null;
	const chunk = [...chunks].reverse().find((c) => frame >= c[0].startFrame);
	if (!chunk) return null;
	const last = chunk[chunk.length - 1];
	const next = chunks[chunks.indexOf(chunk) + 1];
	const lastEnd = (last.endFrame ?? last.startFrame + 10) + holdFrames;
	if (frame > lastEnd && (!next || frame < next[0].startFrame)) return null;
	const active = chunk.reduce((acc, w, i) => (frame >= w.startFrame ? i : acc), 0);
	const exit = Math.max(0, Math.min(1, (frame - lastEnd + 6) / 6));

	return (
		<div
			data-census="caption"
			style={{
				position: 'absolute',
				left: SAFE.left,
				width: W - SAFE.left - SAFE.right,
				top: grow === 'down' ? centerY - (cap.size * 1.12) / 2 : grow === 'up' ? centerY + (cap.size * 1.12) / 2 : centerY,
				transform: grow === 'down' ? undefined : grow === 'up' ? 'translateY(-100%)' : 'translateY(-50%)',
				display: 'flex',
				flexWrap: 'wrap',
				justifyContent: 'center',
				columnGap: cap.size * 0.26,
				rowGap: cap.size * 0.1,
				fontFamily: FONT.display,
				fontWeight: cap.weight,
				fontSize: cap.size,
				letterSpacing: `${cap.tracking}em`,
				lineHeight: 1.12,
				textShadow: cap.shadow,
				opacity: 1 - exit,
			}}
		>
			{groupRuns(chunk).map((run) => (
				// a name never wraps inside a cue's two lines ("Estados | Unidos", semana2 reel): glued words share one item
				<span key={`g-${chunk[run[0]].startFrame}-${run[0]}`} style={{display: 'inline-flex', columnGap: cap.size * 0.26, whiteSpace: 'nowrap'}}>
					{run.map((i) => {
						const w = chunk[i];
				const spoken = i <= active;
				const isActive = i === active && frame <= (w.endFrame ?? Infinity) + 4;
				const pop = spring({frame: frame - w.startFrame, fps, config: springs.snap});
				const color = isNegative(w.text) ? C.down : isActive ? ON_ACCENT : isNumber(w.text) ? C.blueBright : C.white;
				return (
					<span
						key={`${w.startFrame}-${i}`}
						style={{
							position: 'relative',
							display: 'inline-block',
							color,
							opacity: spoken ? 1 : 0.38,
							transform: `translateY(${spoken ? (1 - pop) * 10 : 0}px)`,
						}}
					>
						{isActive ? (
							<span
								style={{
									position: 'absolute',
									inset: `-${cap.size * 0.04}px -${cap.activeWord.padX}px -${cap.size * 0.06}px`,
									background: isNegative(w.text) ? C.downDeep : C.blue,
									borderRadius: cap.activeWord.radius,
									transform: `scale(${0.86 + 0.14 * pop})`,
									zIndex: -1,
									boxShadow: `0 10px 30px ${rgba(C.blue, 0.35)}`,
								}}
							/>
						) : null}
						{w.text}
					</span>
				);
					})}
				</span>
			))}
		</div>
	);
};

/** Helper for still frames: evenly spaced word timings ending on `activeIndex` at `atFrame`. */
export const staticCaption = (text: string, activeIndex: number, atFrame: number): CaptionWord[] =>
	text.split(' ').map((t, i) => ({text: t, startFrame: atFrame - (activeIndex - i) * 6, endFrame: atFrame - (activeIndex - i) * 6 + 5 + (i === activeIndex ? 30 : 0)}));
