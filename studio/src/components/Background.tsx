import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {BG, C, rgba} from '../brand/tokens';
import {Census} from './Census';

/**
 * "Market floor": deep navy field, a faint dot grid that fades at the edges,
 * an optional brand-blue glow behind the focal point, and live film grain.
 */
export const Background: React.FC<{
	glowY?: number;
	glowStrength?: number;
	glowColor?: string;
	grid?: boolean;
	grain?: boolean;
}> = ({glowY = 0.42, glowStrength = 1, glowColor = rgba(C.blue, BG.glowAlpha), grid = true, grain = true}) => {
	const frame = useCurrentFrame();
	return (
		<AbsoluteFill style={{backgroundColor: C.night}}>
			<AbsoluteFill
				style={{
					background: `radial-gradient(130% 85% at 50% ${glowY * 100}%, ${C.navyRaised} 0%, ${C.navy} 42%, ${C.night} 100%)`,
				}}
			/>
			<AbsoluteFill
				style={{
					opacity: glowStrength,
					background: `radial-gradient(60% 34% at 50% ${glowY * 100}%, ${glowColor} 0%, ${rgba(C.blue, 0)} 70%)`,
				}}
			/>
			{grid ? (
				<AbsoluteFill
					style={{
						backgroundImage: `radial-gradient(circle, ${BG.gridColor} 1.3px, transparent 1.7px)`,
						backgroundSize: '36px 36px',
						backgroundPosition: '18px 18px',
						maskImage: `radial-gradient(75% 55% at 50% ${glowY * 100}%, black 0%, rgba(0,0,0,0.35) 60%, transparent 100%)`,
						WebkitMaskImage: `radial-gradient(75% 55% at 50% ${glowY * 100}%, black 0%, rgba(0,0,0,0.35) 60%, transparent 100%)`,
					}}
				/>
			) : null}
			{grain ? <Grain seed={Math.floor(frame / 2) % 12} /> : null}
			<Census />
		</AbsoluteFill>
	);
};

export const Grain: React.FC<{seed: number; opacity?: number}> = ({seed, opacity = 0.07}) => (
	<AbsoluteFill style={{mixBlendMode: 'overlay', opacity, pointerEvents: 'none'}}>
		<svg width="100%" height="100%">
			<filter id={`grain-${seed}`}>
				<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={seed} stitchTiles="stitch" />
				<feColorMatrix type="saturate" values="0" />
			</filter>
			<rect width="100%" height="100%" filter={`url(#grain-${seed})`} />
		</svg>
	</AbsoluteFill>
);
