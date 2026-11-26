import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Background} from '../components/Background';
import {SignalLine} from '../components/Chart';
import {Label} from '../components/Type';
import {Logo, LOGO_ASPECT} from '../brand/Logo';
import {FONT} from '../brand/fonts';
import {B, C, W, ease, mix, progress, springs} from '../brand/tokens';

/**
 * 3-second logo sting. The signal line draws across the frame, climbs like a
 * chart and hands off to the mark; WALLSTREET types in thin, EASY lands heavy.
 */
export const BrandSting: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();

	const logoW = 820;
	const logoH = logoW * LOGO_ASPECT;
	const logoX = (W - logoW) / 2;
	const logoY = 900 - logoH / 2;

	// The line: flat, then a rising tick that ends where the mark sits.
	const lineD = `M 40 ${logoY + logoH * 0.78} L ${logoX - 30} ${logoY + logoH * 0.78} L ${logoX + 40} ${logoY + logoH * 0.15}`;
	const draw = progress(frame, 0, 16, ease.inOut);
	const lineFade = 1 - progress(frame, 16, 8);

	const styler = (part: string, i: number): React.CSSProperties => {
		if (part === 'icon') {
			const p = spring({frame: frame - 12, fps, config: springs.snap});
			return {opacity: Math.min(1, p * 1.4), transform: `scale(${mix(0.6, 1, p)}) translateY(${(1 - p) * 4}px)`};
		}
		if (part === 'word') {
			const p = progress(frame, 20 + i * 1.6, 10);
			return {opacity: p, transform: `translateY(${(1 - p) * 8}px)`};
		}
		const p = spring({frame: frame - (40 + i * 2), fps, config: springs.heavy});
		return {opacity: Math.min(1, p * 2), transform: `scale(${mix(1.35, 1, p)})`};
	};

	const pulse = spring({frame: frame - 44, fps, config: springs.soft});
	const tagline = progress(frame, 58, 14);

	return (
		<AbsoluteFill style={{fontFamily: FONT.display}}>
			<Background glowY={0.47} glowStrength={mix(0.3, 1.25, pulse)} />
			<svg width={W} height={1920} style={{position: 'absolute', inset: 0, opacity: lineFade}}>
				<SignalLine d={lineD} progress={draw} color={C.blueBright} width={5} />
			</svg>
			<div style={{position: 'absolute', left: logoX, top: logoY}}>
				<Logo width={logoW} styler={styler} />
			</div>
			<div
				style={{
					position: 'absolute',
					left: 0,
					width: W,
					top: logoY + logoH + 70,
					display: 'flex',
					justifyContent: 'center',
					opacity: tagline,
					transform: `translateY(${(1 - tagline) * 12}px)`,
				}}
			>
				<Label color={C.mist} size={B.legibility.label}>
					{B.tagline}
				</Label>
			</div>
		</AbsoluteFill>
	);
};
