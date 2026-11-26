import {Easing, interpolate} from 'remotion';
import brand from '../../../brand/brand.json';

export const B = brand;
export const C = brand.color;
export const SAFE = brand.formats.reel.safe;
export const W = brand.formats.reel.width;
export const H = brand.formats.reel.height;

const bz = (b: number[]) => Easing.bezier(b[0], b[1], b[2], b[3]);

export const ease = {
	out: bz(brand.motion.easing.out),
	inOut: bz(brand.motion.easing.inOut),
	in: bz(brand.motion.easing.in),
	settle: bz(brand.motion.easing.settle),
};

export const springs = brand.motion.spring;

// Optional per-brand keys (a light-ground brand adds them; the dark brands don't need them).
const extra = brand as unknown as {color: Record<string, string>; background?: {glowAlpha?: number; gridColor?: string}; logo: {onGround?: string}};
/** Text on the accent box (`blue`): `color.onAccent` when the brand sets it, else its main text colour. */
export const ON_ACCENT = extra.color.onAccent ?? brand.color.white;
/** Background tweaks: glow strength of the accent glow (0.3 by default) and the grid dot colour. */
export const BG = {
	glowAlpha: extra.background?.glowAlpha ?? 0.3,
	gridColor: extra.color[extra.background?.gridColor ?? ''] ?? 'rgba(255,255,255,0.085)',
};
/** True when the logo is drawn in its own colours on the ground (no one-colour white version). */
export const LOGO_ORIGINAL_ON_GROUND = extra.logo.onGround === 'original';

/** 0→1 progress over [start, start+dur] frames, clamped, with a brand easing. */
export const progress = (
	frame: number,
	start: number,
	dur: number,
	easing: (t: number) => number = ease.out,
) =>
	interpolate(frame, [start, start + dur], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
		easing,
	});

export const mix = (a: number, b: number, t: number) => a + (b - a) * t;

/** A brand colour (#RRGGBB) at an alpha: glows, shadows and plates follow brand.json, never a literal. */
export const rgba = (hex: string, alpha: number) => {
	const n = parseInt(hex.slice(1, 7), 16);
	return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${alpha})`;
};

/**
 * Spanish number formatting for the screen (NUM-1): decimal comma and a thousands point on every
 * number. Plain `toLocaleString('es-ES')` leaves 4-digit numbers ungrouped ("1000", not "1.000").
 */
export const esNumber = (v: number, decimals = 0) =>
	v.toLocaleString('es-ES', {
		minimumFractionDigits: decimals,
		maximumFractionDigits: decimals,
		useGrouping: 'always' as unknown as boolean,
	});

/** LatAm style (decimal point, thousands comma: 1,234.5) for scripts written that way (NUM-1, Black Saturday). */
export const latNumber = (v: number, decimals = 0) =>
	v.toLocaleString('es-MX', {
		minimumFractionDigits: decimals,
		maximumFractionDigits: decimals,
		useGrouping: 'always' as unknown as boolean,
	});

/**
 * Letter spacing for heavy numbers that carry a decimal point or comma: display tracking (−0.04 em and
 * tighter) crushes the separator until "−6.5%" reads as "65" on a phone (LEG-9).
 */
export const NUM_TRACKING = '-0.012em';

/** Signed percentage with a real minus sign (NUM-4), in either number style. */
export const pct = (v: number, decimals = 1, fmt: (v: number, d?: number) => string = latNumber) =>
	`${v < 0 ? '−' : v > 0 ? '+' : ''}${fmt(Math.abs(v), decimals)}%`;
