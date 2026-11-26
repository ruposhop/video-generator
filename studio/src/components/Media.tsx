import React from 'react';
import {Img, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {C, ease, progress, rgba} from '../brand/tokens';
import {FONT} from '../brand/fonts';

/**
 * Real logos and photos on screen (playbook/05b-sourced-media.md). Every file and credit comes from the video's
 * record, `src/data/<video>.media.json`, written by `pipeline.media`: import it and pass the item, never retype a
 * path or a credit (`import media from '../data/<video>.media.json'`, then `media.trump`).
 */
export type MediaItem = {
	file: string;
	kind: string;
	credit: string;
	credit_required: boolean;
	width: number | null;
	height: number | null;
	/** Width ÷ height (a vector's viewBox): size a logo's box with it (pipeline.media, L-162). Records before 2026-10-30 lack it. */
	aspect?: number | null;
};

/**
 * A real photo filling its box, with an optional slow push (CD-17: 4–8 % per beat, then hold). Nothing that changes
 * what the photo shows and no grade that singles a person out (MED-1, MED-4). A cut-out (`<name>-cut`) takes
 * `fit="contain"`: it sits on the box's bottom edge, so size the box to the image's aspect (item.width / height) and
 * add `fade` (the share of the box's height that fades out at the bottom) unless its crop line leaves the frame: the
 * original photo's straight crop edge floating mid-frame looks cheap. `focus` is the point the push closes in on (and,
 * with `cover`, the part of the photo kept), as fractions of the box; `start` and `dur` are frames on the caller's clock.
 */
export const Photo: React.FC<{
	item: MediaItem;
	start?: number;
	dur?: number;
	push?: number;
	focus?: [number, number];
	fit?: 'cover' | 'contain';
	fade?: number;
	style?: React.CSSProperties;
}> = ({item, start = 0, dur = 120, push = 0.05, focus = [0.5, 0.4], fit = 'cover', fade = 0, style}) => {
	const frame = useCurrentFrame();
	const scale = 1 + push * progress(frame, start, dur, ease.inOut);
	const origin = `${focus[0] * 100}% ${focus[1] * 100}%`;
	// A contained cut-out stands on the bottom edge, where the fade is.
	const position = fit === 'contain' ? '50% 100%' : origin;
	const mask = fade > 0 ? `linear-gradient(180deg, #000 ${(1 - fade) * 100}%, transparent 100%)` : undefined;
	return (
		<div style={{position: 'relative', overflow: 'hidden', maskImage: mask, WebkitMaskImage: mask, ...style}}>
			<Img
				src={staticFile(item.file)}
				style={{width: '100%', height: '100%', objectFit: fit, objectPosition: position, transform: `scale(${scale})`, transformOrigin: origin}}
			/>
		</div>
	);
};

/**
 * A stock clip (`--kind clip`: Pexels, Pixabay), muted, filling its box. Like a photo it keeps what it shows: no
 * grade beyond the one the video applies to all its footage. `trimBefore` and `rate` as in `<OffthreadVideo>`.
 */
export const Clip: React.FC<{item: MediaItem; trimBefore?: number; rate?: number; style?: React.CSSProperties}> = ({
	item,
	trimBefore,
	rate = 1,
	style,
}) => (
	<div style={{position: 'relative', overflow: 'hidden', ...style}}>
		<OffthreadVideo src={staticFile(item.file)} muted trimBefore={trimBefore} playbackRate={rate} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
	</div>
);

/**
 * The credit a licence asks for (MED-3), at the 36 px floor on a navy plate so it reads over any photo. When
 * `credit_required`, it is on screen for as long as the photo is. Place it on the photo's own edge, inside the safe
 * zones and clear of the subtitle band (subtitles centre on y 1310, LEG-5); it is a source line, never a headline.
 */
export const Credit: React.FC<{item: MediaItem; style?: React.CSSProperties}> = ({item, style}) => (
	<div
		data-census="credit"
		style={{
			display: 'inline-block',
			fontFamily: FONT.display,
			fontWeight: 500,
			fontSize: 36,
			lineHeight: 1.2,
			color: C.mist,
			background: rgba(C.night, 0.78),
			padding: '6px 14px',
			borderRadius: 6,
			whiteSpace: 'nowrap',
			...style,
		}}
	>
		{item.credit}
	</div>
);

/**
 * A company's logo as it ships: never recoloured, stretched or redrawn (MED-4). The plate gives it the clear space
 * its own guidelines ask for: `paper` for a dark or coloured logo, `navy` or `none` for a white one on our ground.
 * Simple Icons glyphs carry no fill and render black: always `paper`.
 */
export const LogoChip: React.FC<{
	item: MediaItem;
	height: number;
	plate?: 'paper' | 'navy' | 'none';
	style?: React.CSSProperties;
}> = ({item, height, plate = 'paper', style}) => (
	<div
		style={{
			display: 'inline-flex',
			alignItems: 'center',
			justifyContent: 'center',
			padding: plate === 'none' ? 0 : height * 0.45,
			background: plate === 'paper' ? C.paper : plate === 'navy' ? C.navyRaised : 'transparent',
			borderRadius: height * 0.3,
			...style,
		}}
	>
		<Img src={staticFile(item.file)} style={{height, width: 'auto', display: 'block'}} />
	</div>
);
