import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Background} from '../../components/Background';
import {Caption, staticCaption} from '../../components/Caption';
import {Pt, scale, SignalLine, smoothPath} from '../../components/Chart';
import {Headline, Label} from '../../components/Type';
import {SafeZone} from '../../components/SafeZone';
import {Logo} from '../../brand/Logo';
import {FONT} from '../../brand/fonts';
import {B, C, NUM_TRACKING, SAFE, W, ease, mix, progress, rgba, springs} from '../../brand/tokens';

export type StyleFrameProps = {showSafe: boolean};

const SAFE_W = W - SAFE.left - SAFE.right;
const TOP_LABEL_Y = SAFE.top + 40;

const Frame: React.FC<{children: React.ReactNode; showSafe: boolean; glowY?: number; glowStrength?: number}> = ({
	children,
	showSafe,
	glowY,
	glowStrength,
}) => (
	<AbsoluteFill style={{fontFamily: FONT.display, color: C.white}}>
		<Background glowY={glowY} glowStrength={glowStrength} />
		{children}
		{showSafe ? <SafeZone /> : null}
	</AbsoluteFill>
);

const at = (top: number, extra?: React.CSSProperties): React.CSSProperties => ({
	position: 'absolute',
	left: SAFE.left,
	width: SAFE_W,
	top,
	...extra,
});

/** Reveal from below a mask edge. */
const rise = (p: number, dist = 1): React.CSSProperties => ({
	transform: `translateY(${(1 - p) * 105 * dist}%)`,
	opacity: Math.min(1, p * 1.6),
});

const es = (v: number, decimals = 1) =>
	v.toLocaleString('es-ES', {minimumFractionDigits: decimals, maximumFractionDigits: decimals});

/* ---------- 01 · HOOK: the number ---------- */

// Example figures only (labelled EJEMPLO on screen). In a real video only fact-checked endpoints are drawn,
// with a plain ease between them, never invented wiggles (CD-13).
const plainEase = (from: number, to: number, n = 24) =>
	Array.from({length: n}, (_, i) => from + (to - from) * Math.pow(i / (n - 1), 3.2));
const YIELD_PATH = plainEase(9.625, 15);

export const FrameHook: React.FC<StyleFrameProps> = ({showSafe}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const count = progress(frame, 4, 26, ease.out);
	const value = mix(9.6, 15, count);
	// Snap to the whole number as soon as the formatted value would read "15,0".
	const done = value >= 14.95;
	const land = spring({frame: frame - 28, fps, config: springs.heavy});
	const enter = progress(frame, 0, 16);
	const box = {x0: 150, x1: 900, y0: 1010, y1: 1130};
	const s = scale(box, 9, 15.4);
	const pts: Pt[] = YIELD_PATH.map((v, i) => [s.x(i, YIELD_PATH.length), s.y(v)]);
	const line = progress(frame, 6, 26, ease.inOut);
	const end = pts[pts.length - 1];

	return (
		<Frame showSafe={showSafe} glowY={0.4}>
			<div style={at(TOP_LABEL_Y, {display: 'flex', justifyContent: 'center', opacity: enter})}>
				<Label dot={C.down}>Ejemplo · el dato de hoy</Label>
			</div>
			<div
				style={at(470, {
					display: 'flex',
					justifyContent: 'center',
					alignItems: 'flex-start',
					transform: `scale(${mix(1.06, 1, enter) * (1 + 0.025 * (1 - land) * (done ? 1 : 0))})`,
					filter: `blur(${(1 - enter) * 14}px)`,
					opacity: enter,
				})}
			>
				<span
					style={{
						fontWeight: 900,
						fontSize: done ? B.type.hero.size : B.type.hero.size * 0.68,
						lineHeight: B.type.hero.leading,
						letterSpacing: done ? `${B.type.hero.tracking}em` : NUM_TRACKING,
						fontVariantNumeric: 'tabular-nums',
						backgroundImage: `linear-gradient(180deg, ${C.white} 30%, ${C.mist} 100%)`,
						WebkitBackgroundClip: 'text',
								// Grow the painted box past the tight line box so glyph tops are not sliced off.
								display: 'inline-block',
								padding: '0.16em 0.04em 0.08em',
								margin: '-0.16em -0.04em -0.08em',
						color: 'transparent',
					}}
				>
					{done ? '15' : es(value)}
				</span>
				<span
					style={{
						fontWeight: 300,
						fontSize: (done ? B.type.hero.size : B.type.hero.size * 0.68) * 0.56,
						lineHeight: 1,
						marginTop: B.type.hero.size * 0.06,
						marginLeft: 8,
						color: C.blueBright,
					}}
				>
					%
				</span>
			</div>
			<svg width={W} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
				<defs>
					<linearGradient id="hookArea" x1="0" y1="0" x2="0" y2="1">
						<stop offset="0" stopColor={C.blue} stopOpacity={0.35} />
						<stop offset="1" stopColor={C.blue} stopOpacity={0} />
					</linearGradient>
					<clipPath id="hookReveal">
						<rect x={0} y={0} width={mix(box.x0, box.x1 + 20, line)} height={1920} />
					</clipPath>
				</defs>
				<path
					d={`${smoothPath(pts)} L ${box.x1} ${box.y1 + 40} L ${box.x0} ${box.y1 + 40} Z`}
					fill="url(#hookArea)"
					clipPath="url(#hookReveal)"
				/>
				<SignalLine d={smoothPath(pts)} progress={line} color={C.blueBright} width={6} />
				<circle cx={end[0]} cy={end[1]} r={11 * land} fill={C.white} />
				<circle cx={end[0]} cy={end[1]} r={26 * land} fill="none" stroke={C.blueBright} strokeWidth={3} opacity={0.6 * land} />
			</svg>
			<div style={{position: 'absolute', left: box.x0, top: box.y1 + 60, opacity: enter}}>
				<Label size={B.legibility.label}>Emisión · 9,6%</Label>
			</div>
			<div style={{position: 'absolute', left: box.x1 - 300, width: 300, top: end[1] - 96, display: 'flex', justifyContent: 'flex-end', opacity: land}}>
				<Label size={B.legibility.label} color={C.white}>
					Hoy · 15%
				</Label>
			</div>
			<Caption words={staticCaption('que cuenta la historia.', 3, 54)} />
		</Frame>
	);
};

/* ---------- 02 · STATEMENT: thin → bold ---------- */

export const FrameStatement: React.FC<StyleFrameProps> = ({showSafe}) => {
	const frame = useCurrentFrame();
	const l = [0, 5, 10].map((d) => progress(frame, d, 16));
	const boxP = progress(frame, 16, 14, ease.inOut);
	const rule = progress(frame, 4, 24, ease.inOut);
	return (
		<Frame showSafe={showSafe} glowY={0.46} glowStrength={0.7}>
			<div style={at(TOP_LABEL_Y, {opacity: l[0]})}>
				<Label dot={C.blue}>01 · El número</Label>
			</div>
			<div style={at(660, {paddingLeft: 12})}>
				<div style={{overflow: 'hidden', paddingBottom: 8}}>
					<div style={rise(l[0])}>
						<Headline lines={[{text: 'Ese número es', weight: 'thin', size: 104}]} />
					</div>
				</div>
				<div style={{height: 3, width: `${rule * 100}%`, background: `linear-gradient(90deg, ${C.blueBright}, ${rgba(C.blueBright, 0)})`, margin: '18px 0 34px'}} />
				<div style={{overflow: 'hidden'}}>
					<div style={rise(l[1])}>
						<Headline lines={[{text: 'LA CLAVE', weight: 'black', size: 160}]} />
					</div>
				</div>
				<div style={{position: 'relative', marginTop: 10}}>
					<div
						style={{
							position: 'absolute',
							left: -10, // LEG-5: the box starts at x 66, inside the column
							top: 6,
							height: 160 * 0.98,
							width: 160 * 4.3, // ends ~x 754, well left of the 930 interface edge
							background: C.blue,
							borderRadius: 10,
							transformOrigin: 'left center',
							transform: `scaleX(${boxP})`,
							boxShadow: `0 30px 80px ${rgba(C.blue, 0.45)}`,
						}}
					/>
					<div style={{overflow: 'hidden', position: 'relative'}}>
						<div style={rise(l[2])}>
							<Headline lines={[{text: 'DE TODO.', weight: 'black', size: 160}]} />
						</div>
					</div>
				</div>
			</div>
		</Frame>
	);
};

/* ---------- 03 · CHART: crossing the line ---------- */

const CHART_PATH = plainEase(9.625, 15);

export const FrameChart: React.FC<StyleFrameProps> = ({showSafe}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const box = {x0: 170, x1: 900, y0: 640, y1: 1150};
	const vMin = 8;
	const vMax = 16;
	const s = scale(box, vMin, vMax);
	const pts: Pt[] = CHART_PATH.map((v, i) => [s.x(i, CHART_PATH.length), s.y(v)]);
	const d = smoothPath(pts);
	const thresholdY = s.y(14);
	const grid = progress(frame, 0, 12);
	const line = progress(frame, 4, 34, ease.inOut);
	const th = progress(frame, 12, 18, ease.inOut);
	const end = pts[pts.length - 1];
	const pop = spring({frame: frame - 38, fps, config: springs.snap});
	const head = progress(frame, 0, 16);

	return (
		<Frame showSafe={showSafe} glowY={0.45} glowStrength={0.55}>
			<div style={at(TOP_LABEL_Y, {opacity: head})}>
				<Label dot={C.down}>02 · La línea</Label>
			</div>
			<div style={at(TOP_LABEL_Y + 70, {overflow: 'hidden'})}>
				<div style={rise(head)}>
					<Headline
						lines={[
							{text: 'El ejemplo cruzó', weight: 'thin', size: 84},
							{text: 'LA LÍNEA.', weight: 'black', size: 132},
						]}
					/>
				</div>
			</div>
			<svg width={W} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
				<defs>
					<linearGradient id="chartArea" x1="0" y1="0" x2="0" y2="1">
						<stop offset="0" stopColor={C.blue} stopOpacity={0.32} />
						<stop offset="1" stopColor={C.blue} stopOpacity={0} />
					</linearGradient>
					<clipPath id="belowLine">
						<rect x={0} y={thresholdY} width={W} height={1920} />
					</clipPath>
					<clipPath id="aboveLine">
						<rect x={0} y={0} width={W} height={thresholdY} />
					</clipPath>
					<clipPath id="chartReveal">
						<rect x={0} y={0} width={mix(box.x0, box.x1 + 30, line)} height={1920} />
					</clipPath>
				</defs>
				{[8, 10, 12, 14, 16].map((v) => (
					<g key={v} opacity={grid}>
						<line x1={box.x0} x2={box.x1} y1={s.y(v)} y2={s.y(v)} stroke="rgba(255,255,255,0.08)" strokeWidth={2} />
						<text x={box.x0 - 24} y={s.y(v) + 8} textAnchor="end" fill={C.mist} fontFamily={FONT.mono} fontSize={B.legibility.data}>
							{v}%
						</text>
					</g>
				))}
				<path d={`${d} L ${box.x1} ${box.y1} L ${box.x0} ${box.y1} Z`} fill="url(#chartArea)" clipPath="url(#chartReveal)" />
				<line
					x1={box.x0}
					x2={mix(box.x0, box.x1, th)}
					y1={thresholdY}
					y2={thresholdY}
					stroke={C.down}
					strokeWidth={3}
					strokeDasharray="14 10"
				/>
				<SignalLine d={d} progress={line} color={C.blueBright} clipPath="url(#belowLine)" />
				<SignalLine d={d} progress={line} color={C.down} clipPath="url(#aboveLine)" />
				<circle cx={end[0]} cy={end[1]} r={12 * pop} fill={C.white} />
				<circle cx={end[0]} cy={end[1]} r={30 * pop} fill="none" stroke={C.down} strokeWidth={3} opacity={0.7 * pop} />
			</svg>
			<div style={{position: 'absolute', left: box.x0, top: thresholdY + 16, opacity: th}}>
				<Label size={B.legibility.data} color={C.down}>
					Deuda en problemas
				</Label>
				<div style={{fontFamily: FONT.mono, fontSize: B.legibility.floor, color: C.mist, marginTop: 8, letterSpacing: '0.02em'}}>+10 pts sobre la media</div>
			</div>
			<div
				style={{
					position: 'absolute',
					left: end[0] - 150,
					top: end[1] - 96,
					transform: `scale(${pop})`,
					transformOrigin: '75% 100%',
					background: C.down,
					color: C.white,
					fontFamily: FONT.display,
					fontWeight: 900,
					fontSize: 44,
					padding: '6px 16px',
					borderRadius: 10,
				}}
			>
				15%
			</div>
			<Caption words={staticCaption('encima de esa línea.', 3, 56)} />
		</Frame>
	);
};

/* ---------- 04 · BOARD: the selloff ---------- */

// Fictional example values: a real video draws only fact-checked figures (FC-1).
const SELLOFF: {name: string; pct: number; approx?: boolean}[] = [
	{name: 'Empresa A', pct: -15},
	{name: 'Empresa B', pct: -15},
	{name: 'Empresa C', pct: -12},
	{name: 'Empresa D', pct: -12},
	{name: 'Empresa E', pct: -10},
	{name: 'Empresa F', pct: -10},
	{name: 'Empresa G', pct: -9},
];

export const FrameBoard: React.FC<StyleFrameProps> = ({showSafe}) => {
	const frame = useCurrentFrame();
	const head = progress(frame, 0, 16);
	const rowH = 82;
	const top = 600;
	return (
		<Frame showSafe={showSafe} glowY={0.5} glowStrength={0.35}>
			<div style={at(TOP_LABEL_Y, {opacity: head})}>
				<Label dot={C.down}>03 · La gasolina</Label>
			</div>
			<div style={at(TOP_LABEL_Y + 70, {overflow: 'hidden'})}>
				<div style={rise(head)}>
					<Headline
						lines={[
							{text: 'El resultado:', weight: 'thin', size: 84},
							{text: 'DESPLOME.', weight: 'black', size: 150},
						]}
					/>
				</div>
			</div>
			{SELLOFF.map((r, i) => {
				const p = progress(frame, 8 + i * 3, 16);
				const bar = progress(frame, 12 + i * 3, 22, ease.inOut);
				const shown = Math.round(mix(0, r.pct, bar));
				return (
					<div
						key={r.name}
						style={{
							position: 'absolute',
							left: SAFE.left,
							width: SAFE_W,
							top: top + i * rowH,
							height: rowH,
							display: 'flex',
							alignItems: 'center',
							borderBottom: `1px solid ${C.line}`,
							opacity: p,
							transform: `translateX(${(1 - p) * -40}px)`,
						}}
					>
						<div style={{width: 340, fontSize: 40, fontWeight: 500, color: C.white, letterSpacing: '-0.01em'}}>{r.name}</div>
						<div style={{flex: 1, height: 14, position: 'relative'}}>
							<div
								style={{
									position: 'absolute',
									left: 0,
									top: 0,
									height: 14,
									width: `${(Math.abs(r.pct) / 15) * 100 * bar}%`,
									background: `linear-gradient(90deg, ${rgba(C.down, 0.25)}, ${C.down})`,
									borderRadius: 7,
								}}
							/>
						</div>
						<div
							style={{
								width: 190,
								textAlign: 'right',
								fontFamily: FONT.mono,
								fontWeight: 600,
								fontSize: 44,
								color: C.down,
								fontVariantNumeric: 'tabular-nums',
							}}
						>
							{r.approx ? '≈' : ''}−{Math.abs(shown)}% ▼
						</div>
					</div>
				);
			})}
			<div style={at(top + SELLOFF.length * rowH + 26, {opacity: progress(frame, 34, 14), display: 'flex', justifyContent: 'space-between'})}>
				<Label size={B.legibility.label}>Apuestas baja : alza</Label>
				<Label size={B.legibility.label} color={C.white}>
					≈ 2 : 1
				</Label>
			</div>
			<Caption words={staticCaption('Empresa A −15%.', 2, 56)} />
		</Frame>
	);
};

/* ---------- 05 · QUOTE: the CEO vs. the bonds ---------- */

export const FrameQuote: React.FC<StyleFrameProps> = ({showSafe}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const q = spring({frame, fps, config: springs.soft});
	const t1 = progress(frame, 6, 16);
	const t2 = progress(frame, 12, 18);
	const rule = progress(frame, 22, 18, ease.inOut);
	const slam = spring({frame: frame - 32, fps, config: springs.heavy});
	return (
		<Frame showSafe={showSafe} glowY={0.38} glowStrength={0.5}>
			<div style={at(TOP_LABEL_Y, {opacity: t1})}>
				<Label dot={C.blue}>04 · El veredicto</Label>
			</div>
			<div
				style={at(370, {
					fontWeight: 900,
					fontSize: 300,
					lineHeight: 1,
					color: C.blue,
					transform: `translateY(${(1 - q) * 30}px) scale(${mix(0.85, 1, q)})`,
					transformOrigin: 'left top',
					opacity: q,
				})}
			>
				“
			</div>
			<div style={at(560, {paddingLeft: 8})}>
				<div style={{overflow: 'hidden'}}>
					<div style={rise(t1)}>
						<span style={{fontWeight: 300, fontSize: 70, color: C.white, letterSpacing: '-0.02em', lineHeight: 1.1}}>
							El mercado está actuando
							<br />
							de forma
						</span>
					</div>
				</div>
				<div style={{overflow: 'hidden', marginTop: 6}}>
					<div style={rise(t2)}>
						<span style={{fontStyle: 'italic', fontWeight: 800, fontSize: 150, letterSpacing: '-0.04em', lineHeight: 1.05}}>irracional.</span>
					</div>
				</div>
				<div style={{marginTop: 26, opacity: t2}}>
					<Label size={B.legibility.label}>— Directivo (ejemplo)</Label>
				</div>
			</div>
			<div style={at(1080, {height: 2, background: C.line})}>
				<div style={{height: 2, width: `${rule * 100}%`, background: C.blueBright}} />
			</div>
			<div style={at(1120, {opacity: rule})}>
				<Label>El mercado</Label>
			</div>
			<div
				style={at(1170, {
					transform: `scale(${mix(1.25, 1, slam)})`,
					transformOrigin: 'left center',
					opacity: Math.min(1, slam * 2),
				})}
			>
				<Headline lines={[{text: 'NO LE CREE.', weight: 'black', size: 150}]} />
			</div>
		</Frame>
	);
};

/* ---------- 06 · END CARD ---------- */

export const FrameEndCard: React.FC<StyleFrameProps> = ({showSafe}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const logoIn = (part: string, i: number): React.CSSProperties => {
		const delay = part === 'icon' ? 0 : 6 + i * 1.5;
		const p = spring({frame: frame - delay, fps, config: part === 'icon' ? springs.snap : springs.heavy});
		return {opacity: Math.min(1, p * 1.5), transform: `translateY(${(1 - p) * (part === 'icon' ? 6 : 10)}px) scale(${mix(part === 'icon' ? 0.9 : 1.15, 1, p)})`};
	};
	const h = [0, 5, 10].map((d) => progress(frame, 26 + d, 16));
	const meta = progress(frame, 44, 14);
	return (
		<Frame showSafe={showSafe} glowY={0.38} glowStrength={1.2}>
			<div style={at(600, {display: 'flex', justifyContent: 'center'})}>
				<Logo width={800} styler={(part, i) => logoIn(part, i)} />
			</div>
			<div style={at(820, {display: 'flex', flexDirection: 'column', alignItems: 'center'})}>
				<div style={{overflow: 'hidden'}}>
					<div style={rise(h[0])}>
						<Headline align="center" lines={[{text: 'Aprende a leer', weight: 'thin', size: 92}]} />
					</div>
				</div>
				<div style={{overflow: 'hidden'}}>
					<div style={rise(h[1])}>
						<Headline align="center" lines={[{text: 'ESTAS SEÑALES', weight: 'black', size: 116}]} />
					</div>
				</div>
				<div style={{marginTop: 18, transform: `scale(${mix(0.6, 1, h[2])})`, opacity: h[2]}}>
					<Headline align="center" lines={[{text: 'CADA SEMANA', weight: 'black', size: 116, box: C.blue}]} />
				</div>
			</div>
			<div style={at(1240, {display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18, opacity: meta})}>
				<Label color={C.white}>{B.name}</Label>
				<Label color={C.blueBright} size={B.legibility.label}>
					{B.url}
				</Label>
			</div>
			<div style={at(1410, {display: 'flex', justifyContent: 'center', opacity: meta * 0.85})}>
				<span style={{fontSize: B.legibility.floor, color: C.mist, fontWeight: 400}}>{B.disclaimer}</span>
			</div>
		</Frame>
	);
};

export const STYLE_FRAMES = [
	{id: 'Frame01-Hook', component: FrameHook},
	{id: 'Frame02-Statement', component: FrameStatement},
	{id: 'Frame03-Chart', component: FrameChart},
	{id: 'Frame04-Board', component: FrameBoard},
	{id: 'Frame05-Quote', component: FrameQuote},
	{id: 'Frame06-EndCard', component: FrameEndCard},
] as const;
