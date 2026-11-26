import React from 'react';
import {Composition, Folder} from 'remotion';
import {Act1, act1Duration, Act1Props} from './act1/Act1';
import {BrandSampler} from './compositions/BrandSampler';
import {BrandSting} from './compositions/BrandSting';
import {STYLE_FRAMES} from './brand/active-frames';
import {Ending} from './components/Ending';
import {B, H, W} from './brand/tokens';

// Each new video registers its compositions here (playbook/07-engineering.md, "New video in the studio"):
// a parent composition that plays its acts in a <Series>, plus one composition per act for fast renders.
// Any frame size works: 1080×1920 (9:16 reels) is the default from brand.json, but a composition can be
// 1920×1080 (16:9), 1080×1350 (4:5 carousels) or anything else; pass its own width and height.

export const RemotionRoot: React.FC = () => (
	<>
		{/* The template act: a neutral demo whose shape a new act copies. It ships synthetic word timings and no audio,
		    so it renders as is; `pipeline.narrate act1 <voice>` gives it a real narration (see act1/timeline.ts). */}
		<Folder name="Template">
			<Composition
				id="Act1"
				component={Act1}
				durationInFrames={act1Duration('demo')}
				fps={30}
				width={W}
				height={H}
				defaultProps={{showSafe: false, voice: 'demo'} as Act1Props}
				calculateMetadata={({props}) => ({durationInFrames: act1Duration(props.voice)})}
			/>
		</Folder>
		<Folder name="Brand">
			<Composition id="BrandSampler" component={BrandSampler} durationInFrames={6 * 60 + 90} fps={B.motion.fps} width={W} height={H} />
			<Composition id="BrandSting" component={BrandSting} durationInFrames={90} fps={B.motion.fps} width={W} height={H} />
			<Composition id="Ending" component={Ending} durationInFrames={195} fps={B.motion.fps} width={W} height={H} defaultProps={{}} />
			{STYLE_FRAMES.map(({id, component}) => (
				<Composition
					key={id}
					id={id}
					component={component}
					durationInFrames={60}
					fps={B.motion.fps}
					width={W}
					height={H}
					defaultProps={{showSafe: false}}
				/>
			))}
		</Folder>
	</>
);
