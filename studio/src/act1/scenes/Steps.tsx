import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Label} from '../../components/Type';
import {FONT} from '../../brand/fonts';
import {B, C, SAFE, W, progress, rgba} from '../../brand/tokens';
import {useTL} from '../timeline';

const STEPS: {word: string; nth: number; label: string}[] = [
	{word: 'guion,', nth: 0, label: 'Guion'},
	{word: 'voz', nth: 0, label: 'Voz'},
	{word: 'animación.', nth: 0, label: 'Animación'},
];

/** Paragraph 2: the number lands on "3", each card on its own word. */
export const Steps: React.FC = () => {
	const frame = useCurrentFrame();
	const {at} = useTL();
	const pIn = progress(frame, at('Un', 1) - 4, 12);
	const pNum = progress(frame, at('3') - 3, 12);
	const out = 1 - progress(frame, at('¿Y', 1) - 8, 10);
	const colW = W - SAFE.left - SAFE.right;
	return (
		<AbsoluteFill style={{opacity: Math.min(pIn, out)}}>
			<div style={{position: 'absolute', left: SAFE.left, top: 380, display: 'flex', alignItems: 'baseline', gap: 28}}>
				<span
					style={{
						fontFamily: FONT.display,
						fontWeight: B.type.hero.weight,
						fontSize: 300,
						lineHeight: B.type.hero.leading,
						letterSpacing: `${B.type.hero.tracking}em`,
						color: C.blue,
						opacity: pNum,
						transform: `scale(${0.8 + 0.2 * pNum})`,
						transformOrigin: 'left bottom',
					}}
				>
					3
				</span>
				<Label size={44} style={{opacity: pNum}}>pasos</Label>
			</div>
			{STEPS.map((s, i) => {
				const p = progress(frame, at(s.word, s.nth) - 4, 12);
				return (
					<div
						key={s.label}
						style={{
							position: 'absolute',
							left: SAFE.left,
							top: 760 + i * 170,
							width: colW,
							height: 140,
							borderRadius: 20,
							background: rgba(C.navyRaised, 0.9),
							border: `2px solid ${rgba(C.blue, 0.35)}`,
							display: 'flex',
							alignItems: 'center',
							gap: 32,
							padding: '0 36px',
							boxSizing: 'border-box',
							opacity: p,
							transform: `translateX(${(1 - p) * 60}px)`,
						}}
					>
						<span style={{fontFamily: FONT.mono, fontSize: 48, color: C.blue}}>{i + 1}</span>
						<span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 64, color: C.white}}>{s.label}</span>
					</div>
				);
			})}
		</AbsoluteFill>
	);
};
