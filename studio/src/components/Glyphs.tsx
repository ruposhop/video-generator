import React from 'react';

/**
 * "≥" and "≤" drawn as glyphs. Hanken Grotesk and IBM Plex Mono as loaded from Google Fonts (latin, latin-ext subsets)
 * have no U+2265 / U+2264, so the browser falls back to a thin system glyph that reads as ">" / "<" at 390 px (Oracle
 * reel, act 4's builder; LEG-12). The same subsets also lack "≈" (U+2248) and the ▲▼ triangles, which fall back to system
 * fonts too: check them on a phone grab. Use `<Geq />` / `<Leq />` inline before the figure; they take the figure's
 * colour (currentColor) and size (em-based); `w` is the stroke weight in the 66×72 box (13 ≈ Hanken 900).
 */
const CmpGlyph: React.FC<{w?: number; flip?: boolean}> = ({w = 13, flip = false}) => (
	<svg viewBox="0 0 66 72" style={{display: 'inline-block', width: '0.62em', height: '0.68em', marginRight: '0.2em', verticalAlign: 'baseline', overflow: 'visible'}}>
		<polyline points={flip ? '58,6 16,24 58,42' : '8,6 50,24 8,42'} fill="none" stroke="currentColor" strokeWidth={w} strokeLinejoin="miter" strokeLinecap="butt" />
		<line x1={flip ? 14 : 8} y1={65} x2={flip ? 58 : 52} y2={65} stroke="currentColor" strokeWidth={w} strokeLinecap="butt" />
	</svg>
);
export const Geq: React.FC<{w?: number}> = ({w}) => <CmpGlyph w={w} />;
export const Leq: React.FC<{w?: number}> = ({w}) => <CmpGlyph w={w} flip />;
