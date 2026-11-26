import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Headline, Label} from '../../components/Type';
import {C, SAFE, progress} from '../../brand/tokens';
import {useTL} from '../timeline';

/** Paragraph 1: the label moves on frame one; the headline lands on "ancla", its bold line on "palabra". */
export const Intro: React.FC = () => {
	const frame = useCurrentFrame();
	const {at} = useTL();
	const pLabel = progress(frame, 0, 14);
	const pThin = progress(frame, at('ancla') - 4, 14);
	const pBold = progress(frame, at('palabra') - 4, 14);
	const out = 1 - progress(frame, at('Un', 1) - 8, 10);
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{position: 'absolute', left: SAFE.left, top: 560, opacity: pLabel, transform: `translateY(${(1 - pLabel) * 20}px)`}}>
				<Label dot={C.blue}>Acto de demostración</Label>
			</div>
			<Headline
				style={{position: 'absolute', left: SAFE.left, top: 680}}
				lines={[
					{text: 'CADA CAMBIO', weight: 'thin', size: 104, style: {opacity: pThin}},
					{text: 'SIGUE A UNA', weight: 'thin', size: 104, style: {opacity: pThin}},
					{text: 'PALABRA', weight: 'black', size: 168, style: {opacity: pBold, transform: `translateY(${(1 - pBold) * 30}px)`}},
				]}
			/>
		</AbsoluteFill>
	);
};
