import React from 'react';
import {AbsoluteFill} from 'remotion';
import {H, SAFE, W} from '../brand/tokens';
import {FONT} from '../brand/fonts';

/** Debug overlay: where Instagram's Reels UI covers the frame. Never rendered in finals. */
export const SafeZone: React.FC = () => {
	const zone: React.CSSProperties = {
		position: 'absolute',
		background: 'repeating-linear-gradient(45deg, rgba(255,77,94,0.20) 0 14px, rgba(255,77,94,0.08) 14px 28px)',
		border: '2px dashed rgba(255,77,94,0.7)',
		color: '#FFB3BA',
		fontFamily: FONT.mono,
		fontSize: 24, // texture: debug overlay, never in a final render
		letterSpacing: '0.12em',
		display: 'flex',
		alignItems: 'center',
		justifyContent: 'center',
		textTransform: 'uppercase',
	};
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			<div style={{...zone, left: 0, top: 0, width: W, height: SAFE.top}}>Interfaz de Instagram</div>
			<div style={{...zone, left: 0, top: H - SAFE.bottom, width: W, height: SAFE.bottom}}>Usuario · texto · audio</div>
			<div
				style={{
					...zone,
					right: 0,
					top: SAFE.top,
					width: SAFE.right,
					height: H - SAFE.top - SAFE.bottom,
					writingMode: 'vertical-rl',
				}}
			>
				Botones
			</div>
		</AbsoluteFill>
	);
};
