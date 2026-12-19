import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import data from '../public/data.json';

// 沿用 CH2 已接受的 B 深色配色與亮綠焦點。
export const C = {
	bg: '#201D31',
	surface: '#373249',
	ink: '#F4F0FF',
	muted: '#C4BDD5',
	dim: '#847B97',
	focus: '#D8EF8A',
	onFocus: '#201D31',
	warn: '#FF8A8A',
};
export const FONT = 'PingFang TC';
export const MONO = 'SF Mono, Menlo, monospace';
export const W = 1600;
export const H = 900;
export const FPS = 25;

type Seg = {focus: number[];dur: number; gap: number; starts: number[]; lines: string[]; start: number};
export const D = data as unknown as {total: number; segs: Record<string, Seg>; ex: any; shots: Record<string, {focus: {x: number; y: number; w: number; h: number}[]}>};
export const seg = (n: number) => D.segs[String(n)];

/** 第 n 段第 i 句旁白開始後 frac 比例處的段內秒數。 */
export const ct = (n: number, i: number, frac = 0) => {
	const s = seg(n);
	const a = s.starts[i];
	const b = i + 1 < s.starts.length ? s.starts[i + 1] : s.dur;
	return a + frac * (b - a);
};

/** 段內秒數（各段以 Sequence 包住，frame 從 0 起算）。 */
export const useT = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	return f / fps;
};

const EASE = Easing.bezier(0.33, 0, 0.2, 1);
export const ramp = (t: number, t0: number, d = 0.45, a = 0, b = 1) =>
	interpolate(t, [t0, t0 + d], [a, b], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE});

/** 關鍵值：每個時間點開始，以 d 秒緩動到新值。 */
export const track = (t: number, keys: [number, number][], d = 0.55) => {
	let v = keys[0][1];
	for (const [time, next] of keys.slice(1)) v = v + (next - v) * ramp(t, time, d);
	return v;
};

/** 目前生效的鍵（最後一個 time <= t）。 */
export const pick = <T,>(t: number, keys: [number, T][]) => {
	let v = keys[0][1];
	for (const [time, val] of keys) if (t >= time) v = val;
	return v;
};

export const Stage: React.FC<{children: React.ReactNode}> = ({children}) => (
	<AbsoluteFill style={{background: C.bg, fontFamily: FONT, color: C.ink}}>{children}</AbsoluteFill>
);

/** 上方標題列（CH2 樣式：小寫英文分類＋大標＋細線）。 */
export const Header: React.FC<{kicker: string; title: string; t: number; t0?: number}> = ({kicker, title, t, t0 = 0}) => {
	const o = ramp(t, t0, 0.4);
	return (
		<div style={{position: 'absolute', left: 80, top: 38, right: 80, opacity: o, transform: `translateY(${(1 - o) * 12}px)`}}>
			<div style={{fontSize: 18, letterSpacing: 3, color: C.muted, fontWeight: 600}}>{kicker}</div>
			<div style={{fontSize: 44, fontWeight: 800, marginTop: 6}}>{title}</div>
			<div style={{height: 2, background: C.dim, marginTop: 14, width: 760}} />
		</div>
	);
};

/** 亮綠說明框：焦點的文字說明。 */
export const Callout: React.FC<{text: string; x: number; y: number; o?: number; anchor?: 'left' | 'center'; size?: number}> = ({text, x, y, o = 1, anchor = 'left', size = 36}) => (
	<div
		style={{
			position: 'absolute',
			left: x,
			top: y,
			transform: `${anchor === 'center' ? 'translateX(-50%) ' : ''}translateY(${(1 - o) * 10}px)`,
			opacity: o,
			background: C.focus,
			color: C.onFocus,
			fontSize: size,
			fontWeight: 800,
			padding: '12px 24px',
			borderRadius: 10,
			whiteSpace: 'nowrap',
			boxShadow: '0 10px 30px rgba(0,0,0,.35)',
		}}
	>
		{text}
	</div>
);

/** 字幕：每句旁白一條，燒在畫面下方。 */
export const Subtitles: React.FC<{n: number}> = ({n}) => {
	const t = useT();
	const s = seg(n);
	let i = -1;
	for (let k = 0; k < s.starts.length; k++) if (t >= s.starts[k]) i = k;
	if (i < 0 || t > s.dur + 0.15) return null;
	return (
		<div style={{position: 'absolute', left: 0, right: 0, top: 812, textAlign: 'center', fontSize: 38, fontWeight: 700, color: C.ink, textShadow: '0 2px 8px rgba(0,0,0,.6)'}}>
			{s.lines[i]}
		</div>
	);
};

