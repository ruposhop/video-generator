import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Headline, Label} from '../../components/Type';
import {C, SAFE, progress} from '../../brand/tokens';
import {useTL} from '../timeline';

/** Paragraph 3: the question, then the answer stamps in on "recalculan". */
export const Close: React.FC = () => {
	const frame = useCurrentFrame();
	const {at} = useTL();
	const pQ = progress(frame, at('¿Y', 1) - 4, 12);
	const pA = progress(frame, at('recalculan') - 4, 14);
	const pOk = progress(frame, at('sitio.') - 4, 12);
	return (
		<AbsoluteFill>
			<Headline
				style={{position: 'absolute', left: SAFE.left, top: 560, opacity: pQ}}
				lines={[
					{text: '¿Y SI CAMBIAS', weight: 'thin', size: 104},
					{text: 'LA VOZ?', weight: 'black', size: 168},
				]}
			/>
			<Headline
				style={{position: 'absolute', left: SAFE.left, top: 960, opacity: pA, transform: `translateY(${(1 - pA) * 24}px)`}}
				lines={[{text: 'SE RECALCULA', weight: 'black', size: 112, box: C.blue}]}
			/>
			<div style={{position: 'absolute', left: SAFE.left, top: 1130, opacity: pOk}}>
				<Label dot={C.up}>Todo sigue en su sitio</Label>
			</div>
		</AbsoluteFill>
	);
};
