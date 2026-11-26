import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, H, W, ease, progress} from '../brand/tokens';

/**
 * The presenter (playbook/05c-presenter.md): our one designed character saying the act's own narration, keyed out of
 * his green backdrop. Every segment comes from the video's record, `src/data/<video>.presenter.json`, written by
 * `pipeline.avatar make`: import it and pass the segment (`presenter.hook`), never a path or a time. The clip sits on
 * the act's clock at the second its audio was cut from, so his lips meet the narration the act already plays; the
 * clip's own sound never plays. Put him above the b-roll and explainers and below the subtitles (before
 * `<Narration />` in the act).
 */
export type PresenterSeg = {
	act: string;
	file: string;
	/** Act second of the clip's first frame. */
	start: number;
	dur: number;
	from: string;
	to: string;
	/** Act seconds of his first word's start and last word's end. */
	speech?: number[];
	/** Act second the next word after the segment starts (the act's end when none): his last subtitle holds until then. */
	until?: number;
	width?: number;
	height?: number;
	/** Seconds the model's lips run late against the slice (measured by pipeline.avatar, 0 under 40 ms); trimmed off the clip's start. */
	offset?: number;
};

/**
 * Where he stands, as a share of the frame width (`scale`), the centre of his clip (`x`, share of W) and how far his
 * clip's bottom edge sits below the frame's bottom (`sink`, px; his body runs out of frame like a real green screen).
 * The trial models put the top of the head at 12–14 % of the clip and the chin near 43 %.
 * - `lower`: the green-screen look. His face sits in the band just above Instagram's bottom UI (head top ≈ y 1070,
 *   chin ≈ y 1430); subtitles move above his head (`PRESENTER_CAPTION`: a one-line chunk at y 962–1038, a two-line
 *   chunk from y 886); the b-roll or explainer above them uses y 230–840 (LEG-5: 40 px clear of the subtitles).
 * - `left` / `right`: the same band, off to one side; an explainer may also use the other side beside him (y 1080–1440).
 * - `full`: a talking head filling the frame (the hook, the close); subtitles stay at y 1310, on his chest.
 * His face never sits in the bottom 440 px or the right 150 px (safe zones), and nothing covers his mouth.
 * `fade` (shares of the clip's height): in the band layouts his clip's sides sit inside the frame, and his shoulders
 * reach them, so his body fades into the navy ground from below his chest instead of ending in two straight edges.
 */
export const PRESENTER_LAYOUTS = {
	lower: {scale: 0.6, x: 0.5, sink: 170, fade: [0.5, 0.74]},
	left: {scale: 0.6, x: 0.32, sink: 170, fade: [0.5, 0.74]},
	right: {scale: 0.6, x: 0.62, sink: 170, fade: [0.5, 0.74]},
	full: {scale: 1.08, x: 0.5, sink: 260, fade: null},
} as const;
type Place = {scale: number; x: number; sink: number; fade: readonly [number, number] | null};
export type PresenterLayout = keyof typeof PRESENTER_LAYOUTS | Place;

export type CaptionPlace = {y: number; grow: 'center' | 'down' | 'up'};
/**
 * Subtitles while he is on screen: above his head in the band layouts, growing upward so a second line never reaches
 * his hair (a subtitle over his mouth hides it); on his chest at full frame. An exception to LEG-5's y 1310 (PRE-6).
 */
export const PRESENTER_CAPTION: Record<keyof typeof PRESENTER_LAYOUTS, CaptionPlace> = {
	lower: {y: 1000, grow: 'up'},
	left: {y: 1000, grow: 'up'},
	right: {y: 1000, grow: 'up'},
	full: {y: 1310, grow: 'down'},
};

/**
 * Where the act's subtitles go on this frame: `PRESENTER_CAPTION` from his first word to the start of the next word
 * after his last (so the move lands on a subtitle chunk boundary, never under a chunk still held on screen), `fallback`
 * otherwise. The act's <Narration> passes the result to <Caption centerY grow>.
 */
export const presenterCaption = (frame: number, fps: number, spans: Array<[PresenterSeg, PresenterLayout]>, fallback: CaptionPlace): CaptionPlace => {
	for (const [seg, layout] of spans) {
		const a = Math.round((seg.speech?.[0] ?? seg.start) * fps);
		const b = Math.round((seg.until ?? seg.start + seg.dur) * fps);
		if (frame >= a && frame < b) {
			return typeof layout === 'string' ? PRESENTER_CAPTION[layout] : fallback;
		}
	}
	return fallback;
};

/**
 * Whether he is rising on this frame (his clip's start → his first word): the act's <Narration> shows no subtitle then,
 * because the chunk still held from before him would sit over his rising head at y 1310 (Anthropic act 6, L-130).
 */
export const presenterRising = (frame: number, fps: number, spans: Array<[PresenterSeg, PresenterLayout]>) =>
	spans.some(([seg]) => frame >= Math.round(seg.start * fps) && frame < Math.round((seg.speech?.[0] ?? seg.start) * fps));

const ENTER = 9; // frames: he rises into place over the quiet kept before his first word (pipeline.avatar PRE)
const EXIT = 10; // and sinks out over the quiet after his last (POST)

export const Presenter: React.FC<{
	seg: PresenterSeg;
	layout?: PresenterLayout;
	/** 'rise' slides him up from below; 'cut' is there from his first frame (an act that opens on him after a join). */
	enter?: 'rise' | 'cut';
	exit?: 'sink' | 'cut';
	/** A navy fade at the bottom of the frame behind him, so he stands on something and the Instagram UI stays calm. */
	ground?: boolean;
	/**
	 * Act second at which his sink starts, when it should start before the clip's last frames: on a warning line his
	 * resting smile after the last word reads against it, so he goes down as he says it (Anthropic act 5 critic,
	 * PRE-7). Default: the sink fills the clip's last frames.
	 */
	sinkFrom?: number;
}> = ({seg, layout = 'lower', enter = 'rise', exit = 'sink', ground = true, sinkFrom}) => {
	const {fps} = useVideoConfig();
	const late = seg.offset ?? 0;
	// Late lips: skip the clip's first frames. Early lips (never seen yet): start the clip that much later.
	const from = Math.round((seg.start + Math.max(0, -late)) * fps);
	const len = Math.round(seg.dur * fps);
	return (
		<Sequence from={from} durationInFrames={len} layout="none" name={`presenter:${seg.from}→${seg.to}`}>
			<Body
				seg={seg}
				len={len}
				trim={Math.round(Math.max(0, late) * fps)}
				layout={layout}
				enter={enter}
				exit={exit}
				ground={ground}
				sinkAt={sinkFrom === undefined ? undefined : Math.round(sinkFrom * fps) - from}
			/>
		</Sequence>
	);
};

const Body: React.FC<{seg: PresenterSeg; len: number; trim: number; layout: PresenterLayout; enter: 'rise' | 'cut'; exit: 'sink' | 'cut'; ground: boolean; sinkAt?: number}> = ({
	seg,
	len,
	trim,
	layout,
	enter,
	exit,
	ground,
	sinkAt,
}) => {
	const frame = useCurrentFrame();
	const L: Place = typeof layout === 'string' ? PRESENTER_LAYOUTS[layout] : layout;
	const mask = L.fade ? `linear-gradient(180deg, #000 ${L.fade[0] * 100}%, transparent ${L.fade[1] * 100}%)` : undefined;
	const w = W * L.scale;
	const h = w * ((seg.height ?? 1920) / (seg.width ?? 1080));
	const inP = enter === 'cut' ? 1 : progress(frame, 0, ENTER, ease.inOut);
	// the last rendered frame is len - 1: the sink completes there, not one frame after it
	// the sink completes one frame before the sequence ends (a 25 fps clip can end a frame early on the 30 fps clock)
	const sinkStart = Math.min(len - EXIT - 1, Math.max(ENTER, sinkAt ?? Infinity));
	const outP = exit === 'cut' ? 0 : progress(frame, sinkStart, EXIT - 1, ease.inOut);
	const dy = (1 - inP) * h * 0.3 + outP * h * 0.3;
	const shown = inP * (1 - outP);
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			{ground ? (
				<div
					style={{
						position: 'absolute',
						left: 0,
						right: 0,
						bottom: 0,
						height: 620,
						background: `linear-gradient(180deg, transparent 0%, ${C.night}cc 70%, ${C.night} 100%)`,
						opacity: shown,
					}}
				/>
			) : null}
			<div
				style={{
					position: 'absolute',
					left: W * L.x - w / 2,
					top: H + L.sink - h,
					width: w,
					height: h,
					transform: `translateY(${dy}px)`,
					// opacity follows the eased move itself: ×3 on the way in and a squared fade on the way out put the whole
					// change into one or two frames, a visible pop (Anthropic act 6 critic)
					opacity: inP * (1 - outP),
					maskImage: mask,
					WebkitMaskImage: mask,
				}}
			>
				<OffthreadVideo src={staticFile(seg.file)} transparent muted trimBefore={trim || undefined} style={{width: '100%', height: '100%'}} />
			</div>
		</AbsoluteFill>
	);
};
