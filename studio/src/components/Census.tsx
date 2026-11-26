import React, {useLayoutEffect, useRef} from 'react';
import {getInputProps, Internals, useVideoConfig} from 'remotion';

/**
 * Text census for `pipeline.text_load` (CD-24). Off unless the render's input props carry `census: true`
 * (`studio/tools/text-census.mjs` sets it). Then, once per frame, it logs every visible text run in the DOM as
 * `CENSUS {"f": frame, "t": [[text, x, y, w, h, px, opacity, tag], …]}`: the box in frame px, the effective type size
 * (computed size × the scale of every transform above it, which `pipeline.lint_text` can't see) and the opacity of
 * the whole ancestor chain; runs mostly clipped away by an `overflow: hidden` ancestor are left out (it can't see a run
 * covered by an opaque box drawn over it). Runs whose ancestor carries `data-census="<tag>"` keep that tag (`caption`, `credit`), so
 * the tool can leave subtitles and licence credits out of a frame's reading load.
 * Mounted by <Background>, which is on every frame of every reel; the absolute frame keeps two acts from logging twice.
 * Boxes are measured from the composition's outermost container: Remotion parks it off screen until it is ready.
 */
let enabled: boolean | null = null;
const isOn = () => (enabled ??= Boolean((getInputProps() as {census?: boolean}).census));

type Run = [string, number, number, number, number, number, number, string];

const collect = (x0: number, y0: number, w: number, h: number): Run[] => {
	const out: Run[] = [];
	const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
	const range = document.createRange();
	for (let node = walker.nextNode(); node; node = walker.nextNode()) {
		const text = (node.textContent ?? '').replace(/\s+/g, ' ').trim();
		const el = node.parentElement;
		if (!text || !el || el.closest('script,style')) continue;
		range.selectNodeContents(node);
		const r = range.getBoundingClientRect();
		// opacity of the whole chain, and the share of the run left inside every clipping ancestor (overflow hidden)
		let opacity = 1;
		let [cl, ct, cr, cb] = [r.left, r.top, r.right, r.bottom];
		for (let e: Element | null = el; e && e !== document.body && opacity > 0.02; e = e.parentElement) {
			const cs = getComputedStyle(e);
			opacity = cs.display === 'none' || cs.visibility === 'hidden' ? 0 : opacity * Number(cs.opacity);
			if (cs.overflow !== 'visible' && e !== el) {
				const b = e.getBoundingClientRect();
				[cl, ct, cr, cb] = [Math.max(cl, b.left), Math.max(ct, b.top), Math.min(cr, b.right), Math.min(cb, b.bottom)];
			}
		}
		const shown = r.width * r.height > 0 ? (Math.max(0, cr - cl) * Math.max(0, cb - ct)) / (r.width * r.height) : 0;
		if (opacity < 0.1 || shown < 0.5) continue;
		const x = r.left - x0;
		const y = r.top - y0;
		if (r.width < 2 || x + r.width < 0 || y + r.height < 0 || x > w || y > h) continue;
		const size = parseFloat(getComputedStyle(el).fontSize);
		let scale = 1;
		if (el instanceof SVGGraphicsElement) {
			const m = el.getScreenCTM();
			if (m) scale = Math.hypot(m.a, m.b);
		} else if (el instanceof HTMLElement && el.offsetWidth > 0) {
			scale = el.getBoundingClientRect().width / el.offsetWidth;
		}
		const tag = el.closest('[data-census]')?.getAttribute('data-census') ?? '';
		out.push([text, Math.round(x), Math.round(y), Math.round(r.width), Math.round(r.height), Math.round(size * scale * 10) / 10, Math.round(opacity * 100) / 100, tag]);
	}
	return out;
};

declare global {
	interface Window {
		__censusFrame?: number;
	}
}

export const Census: React.FC = () => {
	const frame = Internals.useTimelinePosition();
	const {width, height} = useVideoConfig();
	const ref = useRef<HTMLDivElement>(null);
	useLayoutEffect(() => {
		if (!isOn() || !ref.current || window.__censusFrame === frame) return;
		window.__censusFrame = frame;
		let root: HTMLElement = ref.current;
		while (root.parentElement && root.parentElement !== document.body) root = root.parentElement;
		const o = root.getBoundingClientRect();
		console.log('CENSUS ' + JSON.stringify({f: frame, t: collect(o.left, o.top, width, height)}));
	}, [frame, width, height]);
	return isOn() ? <div ref={ref} /> : null;
};
