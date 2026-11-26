import React from 'react';
import {B, C, ON_ACCENT} from '../brand/tokens';
import {FONT} from '../brand/fonts';

/** Mono, upper-case, letter-spaced label with an optional status dot. */
export const Label: React.FC<{
	children: React.ReactNode;
	color?: string;
	dot?: string;
	size?: number;
	style?: React.CSSProperties;
}> = ({children, color = C.mist, dot, size = B.type.label.size, style}) => (
	<div
		style={{
			fontFamily: FONT.mono,
			fontWeight: 500,
			fontSize: size,
			letterSpacing: `${B.type.label.tracking}em`,
			textTransform: 'uppercase',
			color,
			display: 'flex',
			alignItems: 'center',
			gap: size * 0.6,
			whiteSpace: 'nowrap',
			...style,
		}}
	>
		{dot ? (
			<span
				style={{
					width: size * 0.42,
					height: size * 0.42,
					borderRadius: '50%',
					background: dot,
					boxShadow: `0 0 ${size * 0.6}px ${dot}`,
				}}
			/>
		) : null}
		{children}
	</div>
);

export type HeadlineLine = {
	text: string;
	weight: 'thin' | 'black';
	size?: number;
	color?: string;
	box?: string;
	style?: React.CSSProperties;
};

/**
 * The thin → bold system, taken from the logo (WALLSTREET thin, EASY bold):
 * light weight sets context, heavy weight carries the point.
 */
export const Headline: React.FC<{
	lines: HeadlineLine[];
	align?: 'left' | 'center';
	lineStyle?: (i: number) => React.CSSProperties;
	style?: React.CSSProperties;
}> = ({lines, align = 'left', lineStyle, style}) => (
	<div style={{display: 'flex', flexDirection: 'column', alignItems: align === 'left' ? 'flex-start' : 'center', ...style}}>
		{lines.map((l, i) => {
			const thin = l.weight === 'thin';
			const size = l.size ?? (thin ? B.type.displayThin.size : B.type.display.size);
			// Accented capitals (SÁBADO) rise above cap height and broke out of the box's top edge.
			const accentTop = l.box && /[ÁÉÍÓÚÜÑ]/.test(l.text) ? 0.16 : 0.02;
			return (
				<div key={i} style={{overflow: 'visible', ...lineStyle?.(i)}}>
					<span
						style={{
							display: 'inline-block',
							fontFamily: thin ? FONT.display : ((FONT as Record<string, string>)[(B.type.display as {font?: string}).font ?? 'display'] ?? FONT.display),
							fontWeight: thin ? B.font.weights.thin : B.font.weights.black,
							fontSize: size,
							lineHeight: thin ? 1.05 : 0.92,
							letterSpacing: `${thin ? B.type.displayThin.tracking : B.type.display.tracking}em`,
							color: l.color ?? (l.box ? ON_ACCENT : thin ? C.mist : C.white),
							background: l.box,
							// The box starts at the column edge (LEG-5: nothing inside the 64 px left margin), so boxed
							// text sits indented by the padding instead of the box bleeding into the margin.
							padding: l.box ? `${size * accentTop}px ${size * 0.09}px ${size * 0.05}px` : undefined,
							borderRadius: l.box ? size * 0.06 : undefined,
							whiteSpace: 'nowrap',
							...l.style,
						}}
					>
						{l.text}
					</span>
				</div>
			);
		})}
	</div>
);
