import {loadFont as loadHanken} from '@remotion/google-fonts/HankenGrotesk';
import {loadFont as loadPlex} from '@remotion/google-fonts/IBMPlexMono';

const hanken = loadHanken('normal', {
	weights: ['300', '400', '500', '800', '900'],
	subsets: ['latin', 'latin-ext'],
});
loadHanken('italic', {weights: ['300', '800'], subsets: ['latin', 'latin-ext']});

const plex = loadPlex('normal', {
	weights: ['400', '500', '600'],
	subsets: ['latin', 'latin-ext'],
});

export const FONT = {
	display: hanken.fontFamily,
	mono: plex.fontFamily,
};
