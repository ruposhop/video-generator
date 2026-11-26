import React from 'react';
import {Series} from 'remotion';
import {BrandSting} from './BrandSting';
import {STYLE_FRAMES} from '../brand/active-frames';

/** All style frames back to back, then the sting: a 15-second feel for the motion language. */
export const BrandSampler: React.FC<{showSafe?: boolean}> = ({showSafe = false}) => (
	<Series>
		{STYLE_FRAMES.map(({id, component: Scene}) => (
			<Series.Sequence key={id} durationInFrames={60}>
				<Scene showSafe={showSafe} />
			</Series.Sequence>
		))}
		<Series.Sequence durationInFrames={90}>
			<BrandSting />
		</Series.Sequence>
	</Series>
);
