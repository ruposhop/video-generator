import React, {useMemo} from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {Background} from '../components/Background';
import {Caption} from '../components/Caption';
import {SafeZone} from '../components/SafeZone';
import {FONT} from '../brand/fonts';
import {C} from '../brand/tokens';
import {makeTimeline, TimelineProvider, Voice, VOICES} from './timeline';
import {Intro} from './scenes/Intro';
import {Steps} from './scenes/Steps';
import {Close} from './scenes/Close';

/** Renders children only inside [from, to): scenes keep the absolute clock. */
const Span: React.FC<{from: number; to: number; children: React.ReactNode}> = ({from, to, children}) => {
	const frame = useCurrentFrame();
	return frame >= from && frame < to ? <>{children}</> : null;
};

const Sfx: React.FC<{name: string; at: number; volume: number}> = ({name, at: from, volume}) => (
	<Sequence from={Math.max(0, from)} layout="none" name={`sfx:${name}`}>
		<Audio src={staticFile(`act1/sfx/${name}.mp3`)} volume={volume} />
	</Sequence>
);

/**
 * `withAudio` plays the music bed and effects from `work/act1/audio.json`
 * (`pipeline.audio_assets` writes them to `public/act1/`); off by default so the demo renders with no assets.
 */
export type Act1Props = {showSafe: boolean; voice: Voice; withAudio?: boolean};

export const act1Duration = (voice: Voice) => VOICES[voice].durationInFrames;

/** The template act: three scenes, every change anchored to a spoken word with `at('word')`. */
export const Act1: React.FC<Act1Props> = ({showSafe, voice, withAudio = false}) => {
	const tl = useMemo(() => makeTimeline(VOICES[voice]), [voice]);
	const {TL, at, captionWords, sec} = tl;
	const total = TL.durationInFrames;
	// Paragraph starts: common words like "un" or "y" occur earlier, so look them up by paragraph, not by text.
	const paraStart = (p: number) => sec(TL.words.find((w) => w.paragraph === p)!.start);
	const fUn = paraStart(1);
	const fQ = paraStart(2);

	return (
		<TimelineProvider value={tl}>
			<AbsoluteFill style={{fontFamily: FONT.display, color: C.white, backgroundColor: C.night}}>
				<Background glowY={0.42} />

				<Span from={0} to={fUn + 4}>
					<Intro />
				</Span>
				<Span from={fUn - 4} to={fQ + 4}>
					<Steps />
				</Span>
				<Span from={fQ - 4} to={total}>
					<Close />
				</Span>

				<Caption words={captionWords([])} />
				{showSafe ? <SafeZone /> : null}

				{/* narration: each segment's `from` point lands at `at` on the final clock (none in the demo timeline) */}
				{TL.vo.map((s, i) => (
					<Sequence key={i} from={sec(s.at)} durationInFrames={sec(s.to - s.from)} layout="none" name={`vo:${i}`}>
						<Audio src={staticFile(s.src)} trimBefore={sec(s.from)} durationInFrames={sec(s.to - s.from)} />
					</Sequence>
				))}

				{withAudio ? (
					<>
						<Audio src={staticFile('act1/music.mp3')} volume={0.08} />
						<Sfx name="ping" at={at('palabra')} volume={0.5} />
						<Sfx name="card" at={at('guion,')} volume={0.6} />
						<Sfx name="card" at={at('voz', 0)} volume={0.6} />
						<Sfx name="card" at={at('animación.')} volume={0.6} />
						<Sfx name="whoosh" at={fQ - 6} volume={0.45} />
					</>
				) : null}
			</AbsoluteFill>
		</TimelineProvider>
	);
};
