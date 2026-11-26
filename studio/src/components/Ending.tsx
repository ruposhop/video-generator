import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Background} from './Background';
import {Headline, Label} from './Type';
import {Logo, LOGO_ASPECT} from '../brand/Logo';
import {FONT} from '../brand/fonts';
import {B, C, LOGO_ORIGINAL_ON_GROUND, W, mix, progress, springs} from '../brand/tokens';

/**
 * The end card every complete video closes on (CD-19): the logo, the call to action in the thin→bold system with the
 * brand box on its payoff (BR-3), the brand line and URL, and the legal notice on screen (never narrated, FC-6). All
 * copy comes from brand.json (`endCard`, `url`, `disclaimer`); a script's own legal wording overrides the disclaimer.
 * Play it as the last <Series.Sequence> of the parent composition, about 5–6,5 s, so the notice holds ≥ 3,5 s.
 * No real image, flag or other company's logo here (MED-4), and no open "?" beside the call to action.
 */
/**
 * `copy` overrides the brand's end-card lines for one video whose audience the default doesn't fit (e.g. a welcome video
 * for people who already joined, where the brand's "¡ÚNETE!" makes no sense). Logo, layout and motion stay the brand's.
 */
export type EndCopy = Partial<{setup: string; payoff: string; close: string; line: string}>;
export const Ending: React.FC<{legal?: string[]; copy?: EndCopy}> = ({legal, copy}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const card = {...B.endCard, ...copy};
	const logoW = Math.min(640, 260 / LOGO_ASPECT);
	const logoTop = 350;
	const ctaTop = logoTop + logoW * LOGO_ASPECT + 90;
	const tagTop = ctaTop + (card.close ? 350 : 270);
	const styler = (part: string, i: number): React.CSSProperties => {
		if (part === 'icon') {
			const p = spring({frame: frame + 2, fps, config: springs.snap});
			return {opacity: Math.min(1, p * 1.4), transform: `scale(${mix(0.6, 1, p)})`};
		}
		const p = spring({frame: frame - (8 + i * 2), fps, config: springs.heavy});
		return {opacity: Math.min(1, p * 2), transform: `scale(${mix(1.2, 1, p)})`};
	};
	const ask = progress(frame, 18, 12);
	const box = spring({frame: frame - 26, fps, config: springs.heavy});
	const tag = progress(frame, 34, 14);
	const notice = progress(frame, 8, 10);
	const glow = progress(frame, 0, 18);
	return (
		<AbsoluteFill style={{fontFamily: FONT.display, color: C.white}}>
			<Background glowY={mix(0.45, 0.3, glow)} glowStrength={mix(0.35, 1, glow)} grid={false} />
			<div style={{position: 'absolute', left: (W - logoW) / 2, top: logoTop}}>
				<Logo width={logoW} color={LOGO_ORIGINAL_ON_GROUND ? undefined : C.white} styler={styler} />
			</div>
			<div style={{position: 'absolute', left: 0, width: W, top: ctaTop, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
				<div style={{fontWeight: 300, fontSize: 64, letterSpacing: '-0.02em', opacity: ask}}>{card.setup}</div>
				<div style={{opacity: Math.min(1, box * 2), transform: `scale(${mix(0.9, 1, box)})`}}>
					<Headline align="center" lines={[{text: card.payoff, weight: 'black', size: 104, box: C.blue}]} />
				</div>
				{card.close ? <div style={{fontWeight: 800, fontSize: 64, letterSpacing: '-0.02em', opacity: ask}}>{card.close}</div> : null}
			</div>
			<div style={{position: 'absolute', left: 0, width: W, top: tagTop, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14, opacity: tag}}>
				{card.line ? (
					<Label size={B.legibility.label} color={C.white}>
						{card.line}
					</Label>
				) : null}
				<Label size={B.legibility.label} color={C.mist}>
					{B.url}
				</Label>
			</div>
			<div
				style={{
					position: 'absolute',
					left: 64,
					width: W - 128 - 86,
					top: tagTop + 160,
					textAlign: 'center',
					fontSize: B.legibility.field,
					lineHeight: 1.25,
					color: C.mist,
					opacity: notice,
				}}
			>
				{(legal ?? [B.disclaimer]).map((l) => (
					<div key={l}>{l}</div>
				))}
			</div>
		</AbsoluteFill>
	);
};
