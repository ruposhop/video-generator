import React from 'react';
import {evolvePath} from '@remotion/paths';

export type Pt = [number, number];

/** Smooth Catmull-Rom spline through points, as an SVG path. */
export const smoothPath = (pts: Pt[], tension = 0.5): string => {
	if (pts.length < 2) return '';
	let d = `M ${pts[0][0]} ${pts[0][1]}`;
	for (let i = 0; i < pts.length - 1; i++) {
		const p0 = pts[i - 1] ?? pts[i];
		const p1 = pts[i];
		const p2 = pts[i + 1];
		const p3 = pts[i + 2] ?? p2;
		const c1: Pt = [p1[0] + ((p2[0] - p0[0]) / 6) * tension * 2, p1[1] + ((p2[1] - p0[1]) / 6) * tension * 2];
		const c2: Pt = [p2[0] - ((p3[0] - p1[0]) / 6) * tension * 2, p2[1] - ((p3[1] - p1[1]) / 6) * tension * 2];
		d += ` C ${c1[0]} ${c1[1]} ${c2[0]} ${c2[1]} ${p2[0]} ${p2[1]}`;
	}
	return d;
};

/** Maps data values into a pixel box. */
export const scale = (box: {x0: number; x1: number; y0: number; y1: number}, vMin: number, vMax: number) => ({
	x: (i: number, n: number) => box.x0 + (i / (n - 1)) * (box.x1 - box.x0),
	y: (v: number) => box.y1 - ((v - vMin) / (vMax - vMin)) * (box.y1 - box.y0),
});

/** A line that draws itself; the brand's "signal". */
export const SignalLine: React.FC<{
	d: string;
	progress: number;
	color: string;
	width?: number;
	glow?: boolean;
	clipPath?: string;
}> = ({d, progress, color, width = 6, glow = true, clipPath}) => {
	const evolved = evolvePath(Math.max(0.0001, progress), d);
	return (
		<g clipPath={clipPath}>
			{glow ? (
				<path
					d={d}
					fill="none"
					stroke={color}
					strokeWidth={width * 3.2}
					strokeLinecap="round"
					strokeLinejoin="round"
					opacity={0.22}
					style={{filter: 'blur(10px)'}}
					strokeDasharray={evolved.strokeDasharray}
					strokeDashoffset={evolved.strokeDashoffset}
				/>
			) : null}
			<path
				d={d}
				fill="none"
				stroke={color}
				strokeWidth={width}
				strokeLinecap="round"
				strokeLinejoin="round"
				strokeDasharray={evolved.strokeDasharray}
				strokeDashoffset={evolved.strokeDashoffset}
			/>
		</g>
	);
};
