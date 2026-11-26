import demo from '../data/act1.timeline.demo.json';
import type {TimelineData} from '../lib/timeline';

export {makeTimeline, TimelineProvider, useTL} from '../lib/timeline';
export type {Timeline, TimelineWord as TWord} from '../lib/timeline';

/**
 * Demo act: one timeline per narrator, same script. `demo` holds synthetic word timings and no audio, so the
 * act renders out of the box. `pipeline.narrate act1 <voice>` writes `../data/act1.timeline.<voice>.json`:
 * import it here and add it to VOICES to hear the act with a real voice.
 */
export const VOICES: Record<'demo', TimelineData> = {demo};
export type Voice = keyof typeof VOICES;
