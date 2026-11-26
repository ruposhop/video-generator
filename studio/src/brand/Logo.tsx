import React from 'react';
import {LOGO_DATA as logo} from './active-assets';
import {FONT} from './active-assets';

/**
 * The brand logo, drawn from the active brand's `studio/src/brands/<slug>/logo-paths.json` (written by the brand-setup skill from brand/logo/*.svg): a viewBox
 * and named parts at an offset, each a list of SVG paths. The kit ships a placeholder whose wordmark is a line of
 * text; a real logo is paths only. Split the mark ("icon") from the wordmark so stings can animate them apart.
 * Per-part, per-index styles let compositions animate the logo piece by piece.
 *
 * Colour: pass `color` (and `iconColor`) for a one-colour version, e.g. white on the dark ground. Leave `color` out
 * to draw each path in its own `fill` from the JSON, which keeps a multi-colour logo exactly as it ships (BR-4).
 */
type LogoPath = {d: string; transform?: string; fill?: string};
type LogoPart = {
	name: string;
	x?: number;
	y?: number;
	paths?: LogoPath[];
	text?: string;
	fontSize?: number;
	fontWeight?: number;
	letterSpacing?: number;
};
type LogoData = {viewBox: [number, number, number, number]; iconViewBox: [number, number, number, number]; parts: LogoPart[]};

const data = logo as unknown as LogoData;

/** Height over width of the whole logo, for layouts that place things under it. */
export const LOGO_ASPECT = data.viewBox[3] / data.viewBox[2];

export type LogoStyler = (part: string, index: number) => React.CSSProperties | undefined;

const piece: React.CSSProperties = {transformBox: 'fill-box', transformOrigin: '50% 100%'};
const WHITE = '#FFFFFF';

const Part: React.FC<{part: LogoPart; fill?: string; styler?: LogoStyler}> = ({part, fill, styler}) => (
	<g transform={`translate(${part.x ?? 0} ${part.y ?? 0})`}>
		{(part.paths ?? []).map((p, i) => (
			<g key={i} style={{...piece, ...styler?.(part.name, i)}}>
				<path d={p.d} transform={p.transform} fill={fill ?? p.fill ?? WHITE} />
			</g>
		))}
		{part.text ? (
			<g style={{...piece, ...styler?.(part.name, 0)}}>
				<text
					fill={fill ?? WHITE}
					fontFamily={FONT.display}
					fontSize={part.fontSize}
					fontWeight={part.fontWeight}
					letterSpacing={part.letterSpacing}
				>
					{part.text}
				</text>
			</g>
		) : null}
	</g>
);

const box = (v: number[]) => v.join(' ');

export const Logo: React.FC<{
	width: number;
	color?: string;
	iconColor?: string;
	styler?: LogoStyler;
	style?: React.CSSProperties;
}> = ({width, color, iconColor, styler, style}) => (
	<svg viewBox={box(data.viewBox)} width={width} height={width * LOGO_ASPECT} style={{overflow: 'visible', ...style}}>
		{data.parts.map((p) => (
			<Part key={p.name} part={p} fill={p.name === 'icon' ? (iconColor ?? color) : color} styler={styler} />
		))}
	</svg>
);

/** The mark on its own (the part named "icon"). */
export const LogoIcon: React.FC<{
	size: number;
	color?: string;
	styler?: LogoStyler;
	style?: React.CSSProperties;
}> = ({size, color, styler, style}) => {
	const icon = data.parts.find((p) => p.name === 'icon');
	const [, , vw, vh] = data.iconViewBox;
	return (
		<svg viewBox={box(data.iconViewBox)} width={size} height={(size * vh) / vw} style={{overflow: 'visible', ...style}}>
			{icon ? <Part part={{...icon, x: 0, y: 0}} fill={color} styler={styler} /> : null}
		</svg>
	);
};
