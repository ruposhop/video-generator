import {createContext, useContext} from 'react';
import type {CaptionWord} from '../components/Caption';

/**
 * Word-anchored timing shared by every video. A timeline JSON (written by
 * `python -m pipeline.narrate <act> <voice>`) lists each spoken word with its
 * start/end on the final clock; scenes ask for frames by word, never by seconds.
 */
export type TimelineWord = {i: number; text: string; spoken: string; paragraph: number; start: number; end: number};
export type TimelineData = {
	fps: number;
	duration: number;
	durationInFrames: number;
	vo: {src: string; at: number; from: number; to: number}[];
	words: TimelineWord[];
};

const norm = (s: string) =>
	s
		.toLowerCase()
		.normalize('NFD')
		.replace(/[\u0300-\u036f]/g, '')
		.replace(/[^a-z0-9%,]/g, '')
		.replace(/,$/, '');

export const makeTimeline = (data: TimelineData) => {
	const sec = (s: number) => Math.round(s * data.fps);
	/** The nth occurrence of a spoken word, matched loosely (case, accents, punctuation). */
	const word = (text: string, nth = 0): TimelineWord => {
		const n = norm(text);
		const hit = data.words.filter((w) => norm(w.text) === n)[nth];
		if (!hit) throw new Error(`Word not in timeline: "${text}" #${nth}`);
		return hit;
	};
	/** Frame where the word starts / ends on the final clock. */
	const at = (text: string, nth = 0) => sec(word(text, nth).start);
	const endOf = (text: string, nth = 0) => sec(word(text, nth).end);
	/** Frame where the word `back` positions before `anchor` starts (for words too common to look up). */
	const before = (anchor: string, back: number, nth = 0) => sec(data.words[word(anchor, nth).i - back].start);
	/** Caption words, leaving out index ranges where on-screen type already says the line. */
	const captionWords = (hide: Array<[number, number]>): CaptionWord[] =>
		data.words
			.filter((w) => !hide.some(([a, b]) => w.i >= a && w.i <= b))
			.map((w) => ({text: w.text, startFrame: sec(w.start), endFrame: sec(w.end)}));
	return {TL: data, FPS: data.fps, sec, word, at, endOf, before, captionWords};
};

export type Timeline = ReturnType<typeof makeTimeline>;

const TimelineContext = createContext<Timeline | null>(null);
export const TimelineProvider = TimelineContext.Provider;

export const useTL = (): Timeline => {
	const tl = useContext(TimelineContext);
	if (!tl) throw new Error('useTL() must be used inside <TimelineProvider>');
	return tl;
};
