// Building blocks for styles 18-30. Use inside <Art> or <Paper>, in 1080x1920 units; times are seconds.
import React from "react";
import { AbsoluteFill } from "remotion";
import { INDIC, Stage } from "./kit";
import { bounce, mix, ramp, useT } from "./styles";

/** The same number every time for the same i: a video must not flicker. */
export const rnd = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
/** Whole letters, so that Telugu and Kannada signs are never cut apart while typing. */
const letters = (s: string): string[] => [...new (Intl as any).Segmenter("te", { granularity: "grapheme" }).segment(s)].map((q: any) => q.segment);
const MARKER = `"Anek Latin", ${INDIC}`;

/** Full-frame drawing area in one plain colour. grain: fine paper specks. */
export const Paper: React.FC<React.PropsWithChildren<{ color?: string; grain?: string; dark?: boolean }>> = ({ color = "#FBFAF6", grain, dark, children }) => (
  <Stage><AbsoluteFill style={{ background: color }}><svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute" }} fontFamily={INDIC}>
    {grain && Array.from({ length: 420 }, (_, i) => <circle key={i} cx={rnd(i) * 1080} cy={rnd(i + 900) * 1920} r={0.8 + rnd(i + 70) * 1.8} fill={grain} opacity={0.35} />)}
    {children}
    {dark && <><defs><radialGradient id="vig" cy=".4" r=".85"><stop offset=".55" stopOpacity={0} /><stop offset="1" stopOpacity={0.6} /></radialGradient></defs><rect width={1080} height={1920} fill="url(#vig)" /></>}
  </svg></AbsoluteFill></Stage>);

/** One line of text that pops in. */
export const Say: React.FC<{ text: string; x: number; y: number; at?: number; until?: number; size?: number; color?: string; weight?: number; tilt?: number; edge?: string; font?: string }> = ({ text, x, y, at = 0, until = 1e9, size = 80, color = "#14141A", weight = 800, tilt = 0, edge, font }) => {
  const t = useT(), s = bounce(t, at);
  return s <= 0 || t > until ? null : <text transform={`translate(${x} ${y}) rotate(${tilt}) scale(${s})`} textAnchor="middle" dominantBaseline="central" fontSize={size} fontWeight={weight} fill={color} stroke={edge} strokeWidth={edge ? size * 0.16 : 0} strokeLinejoin="round" paintOrder="stroke" fontFamily={font}>{text}</text>;
};

/** Speech bubble. Its tail points to `to`. Long text wraps at width w. */
export const Bubble: React.FC<{ text: string; x: number; y: number; w?: number; h?: number; to: [number, number]; at?: number; until?: number; size?: number }> = ({ text, x, y, w = 420, h = 170, to, at = 0, until = 1e9, size = 54 }) => {
  const t = useT(), s = bounce(t, at), dx = to[0] - x, side = Math.max(-w * 0.3, Math.min(w * 0.3, dx * 0.5)), foot = to[1] > y ? h / 2 : -h / 2;
  return s <= 0 || t > until ? null : <g transform={`translate(${to[0]} ${to[1]}) scale(${s}) translate(${-to[0]} ${-to[1]})`}>
    <g fill="#fff" stroke="#14141A" strokeWidth={7} strokeLinejoin="round"><rect x={x - w / 2} y={y - h / 2} width={w} height={h} rx={36} />
      <path d={`M${x + side - 30} ${y + foot}L${to[0]} ${to[1]}L${x + side + 30} ${y + foot}`} /></g><rect x={x + side - 27} y={y + foot - 8} width={54} height={16} fill="#fff" />
    <foreignObject x={x - w / 2} y={y - h / 2} width={w} height={h}><div style={{ height: "100%", display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", fontSize: size, fontWeight: 700, lineHeight: 1.2, color: "#14141A" }}>{text}</div></foreignObject></g>;
};

// ---- stick figures (stick-maths, stick-comedy) ----
// Angles in degrees from straight down: upper arm, forearm (left, right), thigh, shin (left, right), body lean. Positive goes to the right.
const POSE = {
  stand: [-14, -8, 14, 8, -9, -6, 9, 6, 0], shrug: [-52, -122, 52, 122, -9, -6, 9, 6, 0], point: [-20, -10, 84, 92, -10, -6, 12, 8, 0], think: [-30, 34, 26, 158, -8, -5, 10, 6, -3],
  cheer: [-122, -152, 122, 152, -18, -10, 18, 10, 0], push: [66, 88, 78, 96, -34, -20, 22, -14, 14], lift: [-150, -178, 150, 178, -14, -6, 14, 6, 0], sit: [-10, 60, 10, 66, 72, 4, 84, 8, -4], fear: [-150, -20, 150, 20, -20, -2, 20, 2, -5],
} as const;
export type Pose = keyof typeof POSE | "walk" | "run";
const pose = (p: Pose, t: number): number[] => {
  if (p !== "walk" && p !== "run") return [...POSE[p]];
  const k = p === "run" ? 13 : 8, a = Math.sin(t * k), w = p === "run" ? 46 : 27;
  return [-a * w, -a * w + 26, a * w, a * w + 26, a * w, a * w - 12 - 22 * Math.max(0, Math.cos(t * k)), -a * w, -a * w - 12 - 22 * Math.max(0, -Math.cos(t * k)), p === "run" ? 12 : 4];
};
export type Mood = "none" | "happy" | "sad" | "shock" | "smug" | "angry";
/** Stick figure standing with its feet at x, y (y may move: x can be a function of time). About 400 high at s=1.
 *  acts: what it does from which moment. left: faces left. hair, hat: own SVG, drawn around the head centre (radius 62). hold: SVG in the right hand. */
export const Stick: React.FC<{ x: number | ((t: number) => number); y: number | ((t: number) => number); s?: number; color?: string; face?: string; mood?: Mood; acts?: { at: number; pose: Pose }[]; left?: boolean; talk?: boolean; thick?: number; hair?: React.ReactNode; hold?: React.ReactNode }> = ({ x, y, s = 1, color = "#14141A", face = "#fff", mood = "happy", acts = [{ at: 0, pose: "stand" }], left, talk, thick = 11, hair, hold }) => {
  const t = useT();
  let i = 0;
  while (i < acts.length - 1 && t >= acts[i + 1].at) i++;
  const now = pose(acts[i].pose, t), old = i ? pose(acts[i - 1].pose, t) : now, p = i ? ramp(t, acts[i].at, acts[i].at + 0.22) : 1;
  const a = now.map((v, j) => mix(old[j], v, p) + (j < 4 ? 1.6 * Math.sin(t * 2.3 + j) : 0));
  const step = (o: number[], deg: number, len: number) => [o[0] + Math.sin((deg * Math.PI) / 180) * len, o[1] + Math.cos((deg * Math.PI) / 180) * len];
  const hip = [0, 0], neck = step(hip, 180 - a[8], 135), head = step(neck, 180 - a[8] * 1.3, 62), sh = step(hip, 180 - a[8], 118);
  const arm = (u: number, f: number) => { const e = step(sh, u, 62); return [e, step(e, f, 62)]; }, leg = (u: number, f: number) => { const k = step(hip, u, 78); return [k, step(k, f, 78)]; };
  const [le, lh] = arm(a[0], a[1]), [re, rh] = arm(a[2], a[3]), [lk, lf] = leg(a[4], a[5]), [rk, rf] = leg(a[6], a[7]);
  const floor = Math.max(lf[1], rf[1]), L = (...q: number[][]) => "M" + q.map((c) => c.map((n) => n.toFixed(1)).join(" ")).join("L");
  const X = typeof x === "function" ? x(t) : x, Y = typeof y === "function" ? y(t) : y, open = talk ? 5 + 15 * Math.abs(Math.sin(t * 11) * Math.sin(t * 4.3)) : 0, blink = t % 2.9 > 2.78 ? 0.12 : 1;
  return <g transform={`translate(${X} ${Y}) scale(${left ? -s : s} ${s}) translate(0 ${-floor})`} stroke={color} strokeWidth={thick} strokeLinecap="round" strokeLinejoin="round" fill="none">
    <path d={L(hip, lk, lf)} /><path d={L(hip, rk, rf)} /><path d={L(sh, le, lh)} /><path d={L(hip, neck)} />
    <g transform={`translate(${head[0]} ${head[1]}) rotate(${a[8]})`}><circle r={62} fill={face} />
      {mood !== "none" && <g fill={color} stroke="none"><ellipse cx={-14} cy={-10} rx={mood === "shock" ? 10 : 7} ry={(mood === "shock" ? 13 : 10) * blink} /><ellipse cx={26} cy={-10} rx={mood === "shock" ? 10 : 7} ry={(mood === "shock" ? 13 : 10) * blink} /></g>}
      {(mood === "angry" || mood === "smug") && <path d={mood === "angry" ? "M-30 -36L-4 -24M42 -36L16 -24" : "M-28 -28H-2M14 -38L40 -32"} strokeWidth={thick * 0.6} />}
      {mood !== "none" && (talk || mood === "shock" ? <ellipse cx={8} cy={26} rx={15} ry={talk ? open : 15} fill="#B5303C" strokeWidth={thick * 0.5} /> : <path d={mood === "sad" || mood === "angry" ? "M-12 32Q8 16 28 32" : mood === "smug" ? "M-8 26Q14 32 30 16" : "M-14 20Q8 42 30 20"} strokeWidth={thick * 0.6} />)}
      {hair}</g>
    <path d={L(sh, re, rh)} />{hold && <g transform={`translate(${rh[0]} ${rh[1]})`}>{hold}</g>}</g>;
};
/** Face, arms and legs for any shape: a country, a coin, a virus. Draw the shape around 0,0 as children; r: size of the face, about half the height; reach: where the arms start, about half the width. */
export const Alive: React.FC<React.PropsWithChildren<{ x: number; y: number; r?: number; reach?: number; s?: number; mood?: Mood; at?: number; walk?: boolean; talk?: boolean; ink?: string }>> = ({ x, y, r = 130, reach = r * 0.8, s = 1, mood = "happy", at = -1, walk, talk, ink = "#14141A", children }) => {
  const t = useT(), k = s * Math.max(0.001, bounce(t, at)), a = walk ? Math.sin(t * 10) : 0, w = 1 + 0.02 * Math.sin(t * 3 + x), up = talk ? 8 * Math.abs(Math.sin(t * 9)) : 0, wave = 14 * Math.sin(t * 5 + x);
  const fist = mood === "angry" || mood === "shock";
  return <g transform={`translate(${x} ${y - up}) scale(${k * w} ${k / w})`} stroke={ink} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" fill="none">
    <path d={`M${-r * 0.3} ${r * 0.6}V${r * 1.25}l${-26 + a * 34} ${44 - Math.max(0, a) * 24}h-26M${r * 0.3} ${r * 0.6}V${r * 1.25}l${26 - a * 34} ${44 - Math.max(0, -a) * 24}h26`} />
    <path d={fist ? `M${-reach} ${r * 0.1}l-46 -62l${16 + wave} -56M${reach} ${r * 0.1}l46 -62l${-16 - wave} -56` : `M${-reach} ${r * 0.1}l-40 40l${-14 + wave} 56M${reach} ${r * 0.1}l40 40l${14 - wave} 56`} />
    {children}<g fill="#fff" strokeWidth={6}><circle cx={-r * 0.26} cy={-r * 0.1} r={r * 0.17} /><circle cx={r * 0.26} cy={-r * 0.1} r={r * 0.17} /></g>
    <g fill={ink} stroke="none"><circle cx={-r * 0.22} cy={-r * 0.08} r={r * 0.075} /><circle cx={r * 0.3} cy={-r * 0.08} r={r * 0.075} /></g>
    {mood === "angry" && <path d={`M${-r * 0.5} ${-r * 0.42}L${-r * 0.1} ${-r * 0.26}M${r * 0.5} ${-r * 0.42}L${r * 0.1} ${-r * 0.26}`} />}
    {talk || mood === "shock" ? <ellipse cy={r * 0.36} rx={r * 0.13} ry={talk ? r * (0.05 + 0.13 * Math.abs(Math.sin(t * 11))) : r * 0.16} fill="#8E1F2B" strokeWidth={6} /> : <path d={mood === "sad" || mood === "angry" ? `M${-r * 0.18} ${r * 0.42}Q0 ${r * 0.26} ${r * 0.18} ${r * 0.42}` : `M${-r * 0.2} ${r * 0.3}Q0 ${r * 0.5} ${r * 0.2} ${r * 0.3}`} strokeWidth={8} />}</g>;
};
/** Outline of one country from GeoJSON as a path around 0,0, w wide: its largest piece only. For <Alive>. */
export const countryShape = (geo: any, name: string, w: number, nameKey = "name"): string => {
  const g = geo.features.find((f: any) => f.properties?.[nameKey] === name)?.geometry;
  if (!g) throw new Error(`No country called ${name} in this map file`);
  const area = (r: number[][]) => Math.abs(r.reduce((s, c, i) => { const n = r[(i + 1) % r.length]; return s + c[0] * n[1] - n[0] * c[1]; }, 0));
  const r = (g.type === "Polygon" ? [g.coordinates] : g.coordinates).map((q: any) => q[0]).sort((a: any, b: any) => area(b) - area(a))[0];
  const Y = (lat: number) => (-Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360)) * 180) / Math.PI, xs = r.map((c: number[]) => c[0]), ys = r.map((c: number[]) => Y(c[1]));
  const [a, b, c, d] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)], k = w / (b - a);
  return "M" + xs.map((q: number, i: number) => `${((q - (a + b) / 2) * k).toFixed(1)} ${((ys[i] - (c + d) / 2) * k).toFixed(1)}`).join("L") + "Z";
};
/** Messages arriving on a phone. me: sent from this phone. */
export const Phone: React.FC<{ x: number; y: number; s?: number; name: string; chat: { text: string; at: number; me?: boolean }[] }> = ({ x, y, s = 1, name, chat }) => {
  const t = useT();
  return <g transform={`translate(${x} ${y}) scale(${s * Math.max(0.001, bounce(t, 0))}) rotate(-2)`}><rect x={-235} y={-400} width={470} height={800} rx={56} fill="#17171C" /><rect x={-212} y={-376} width={424} height={752} rx={36} fill="#EEF1F6" />
    <path d="M-212 -340a36 36 0 0 1 36 -36H176a36 36 0 0 1 36 36V-276H-212Z" fill="#2D6CDF" /><text y={-312} textAnchor="middle" fontSize={44} fontWeight={800} fill="#fff">{name}</text>
    {chat.map((c, i) => { const p = bounce(t, c.at); return p <= 0 ? null : <foreignObject key={i} x={-196} y={-250 + i * 128} width={392} height={124}><div style={{ display: "flex", justifyContent: c.me ? "flex-end" : "flex-start", transform: `scale(${p})`, transformOrigin: c.me ? "right bottom" : "left bottom" }}>
      <span style={{ background: c.me ? "#2D6CDF" : "#fff", color: c.me ? "#fff" : "#17171C", fontSize: 38, fontWeight: 600, lineHeight: 1.2, padding: "12px 22px", borderRadius: 30, maxWidth: 300 }}>{c.text}</span></div></foreignObject>; })}</g>;
};

// ---- blob-lab ----
export type Kind = { name: string; color: string; counts: number[] };
const at2 = (c: number[], d: number) => mix(c[Math.min(c.length - 1, Math.floor(d))], c[Math.min(c.length - 1, Math.floor(d) + 1)], d % 1);
/** Round table seen from the side on which small beings walk about. counts: how many of each kind on day 0, 1, 2...; each day lasts `day` seconds. */
export const BlobWorld: React.FC<{ kinds: Kind[]; day?: number; x?: number; y?: number; r?: number; start?: number; food?: number }> = ({ kinds, day = 1, x = 540, y = 690, r = 430, start = 0, food = 34 }) => {
  const t = useT(), d = Math.max(0, (t - start) / day), flat = 0.46, all: { X: number; Y: number; k: Kind; i: number; s: number }[] = [];
  const spot = (i: number, n: number) => { const a = rnd(i * 7.3 + n * 3.1) * 6.283, q = Math.sqrt(rnd(i * 3.7 + n * 5.9)) * 0.86; return [Math.cos(a) * q, Math.sin(a) * q]; };
  kinds.forEach((k, j) => { const n = at2(k.counts, d); for (let i = 0; i < Math.ceil(n); i++) {
    const id = j * 1000 + i, h = Math.floor(d * 2 + rnd(id)), p = ramp((d * 2 + rnd(id)) % 1, 0.1, 0.9), a = spot(id, h), b = spot(id, h + 1);
    all.push({ X: x + mix(a[0], b[0], p) * r, Y: y + mix(a[1], b[1], p) * r * flat, k, i: id, s: Math.min(1, n - i) });
  } });
  all.sort((a, b) => a.Y - b.Y);
  return <g><path d={`M${x - r} ${y}a${r} ${r * flat} 0 0 0 ${2 * r} 0v44a${r} ${r * flat} 0 0 1 ${-2 * r} 0Z`} fill="#8C9296" /><ellipse cx={x} cy={y} rx={r} ry={r * flat} fill="#F1F2EE" />
    {Array.from({ length: food }, (_, i) => { const c = spot(i + 5000, 1); return (d + rnd(i)) % 1 < 0.75 ? <circle key={i} cx={x + c[0] * r} cy={y + c[1] * r * flat} r={7} fill="#5E9E42" /> : null; })}
    {all.map((b) => { const hop = Math.abs(Math.sin(t * 7 + b.i)) * 7, k = (0.85 + 0.3 * ((b.Y - y) / r + 0.5)) * b.s; return <g key={b.i} transform={`translate(${b.X} ${b.Y - hop}) scale(${k})`}><ellipse cy={hop} rx={24} ry={8} fill="#000" opacity={0.16} />
      <path d="M-23 0C-27 -34 -19 -66 0 -66S27 -34 23 0Q0 9 -23 0Z" fill={b.k.color} /><path d="M9 -62Q27 -34 23 0Q16 4 6 5Q18 -30 4 -65Z" fill="#000" opacity={0.14} /><circle cx={-8} cy={-43} r={5.5} fill="#fff" /><circle cx={9} cy={-43} r={5.5} fill="#fff" /><circle cx={-7} cy={-42} r={2.8} /><circle cx={10} cy={-42} r={2.8} /></g>; })}</g>;
};
/** Graph of the same counts, growing at the same speed. Each kind is one coloured band, stacked. */
export const LiveGraph: React.FC<{ kinds: Kind[]; day?: number; start?: number; x?: number; y?: number; w?: number; h?: number; ink?: string; days?: string }> = ({ kinds, day = 1, start = 0, x = 170, y = 430, w = 740, h = 230, ink = "#E9ECEA", days = "days" }) => {
  const d = Math.max(0, (useT() - start) / day), N = kinds[0].counts.length - 1, D = Math.min(N, d), top = Math.max(...kinds[0].counts.map((_, i) => kinds.reduce((s, k) => s + k.counts[i], 0))) * 1.08;
  const xs = Array.from({ length: 41 }, (_, i) => (D * i) / 40), pt = (q: number, v: number) => `${(x + (q / N) * w).toFixed(1)} ${(y - (v / top) * h).toFixed(1)}`;
  return <g>{kinds.map((k, j) => { const under = (q: number) => kinds.slice(0, j).reduce((s, o) => s + at2(o.counts, q), 0); return <path key={k.name} fill={k.color} d={`M${xs.map((q) => pt(q, under(q))).join("L")}L${[...xs].reverse().map((q) => pt(q, under(q) + at2(k.counts, q))).join("L")}Z`} />; })}
    <path d={`M${x} ${y - h - 20}V${y}H${x + w + 20}`} fill="none" stroke={ink} strokeWidth={5} /><text x={x + w} y={y + 46} textAnchor="end" fontSize={36} fontWeight={600} fill={ink}>{days}</text>
    {kinds.map((k, j) => <g key={k.name} transform={`translate(${x + j * 300} ${y + 40})`}><circle r={13} fill={k.color} cx={13} cy={-6} /><text x={38} y={6} fontSize={38} fontWeight={700} fill={ink}>{k.name} {Math.round(at2(k.counts, D))}</text></g>)}</g>;
};

// ---- whiteboard ----
export type Stroke = { d: string; at: number; to: number; color?: string; width?: number; fill?: string };
/** Marker drawing: each stroke is drawn between `at` and `to`; then its fill, if any, appears. The hand follows the pen. */
export const Sketch: React.FC<{ strokes: Stroke[]; hand?: boolean; ink?: string }> = ({ strokes, hand = true, ink = "#1B1B1F" }) => {
  const t = useT();
  let tip: number[] | null = null;
  const len = (d: string, p: number) => { const e = document.createElementNS("http://www.w3.org/2000/svg", "path"); e.setAttribute("d", d); const q = e.getPointAtLength(e.getTotalLength() * p); return [q.x, q.y]; };
  strokes.forEach((s, i) => { const n = strokes[i + 1]; if (t >= s.at && t < s.to) tip = len(s.d, (t - s.at) / (s.to - s.at)); else if (t >= s.to && n && t < n.at) { const p = ramp(t, s.to, n.at), a = len(s.d, 1), b = len(n.d, 0); tip = [mix(a[0], b[0], p), mix(a[1], b[1], p)]; } });
  const end = strokes[strokes.length - 1], off = ramp(t, end.to, end.to + 0.5);
  if (!tip && t >= end.to && off < 1) { const a = len(end.d, 1); tip = [a[0] + off * 700, a[1] + off * 900]; }
  return <g>{strokes.map((s, i) => { const p = Math.min(1, Math.max(0, (t - s.at) / (s.to - s.at))); return p <= 0 ? null : <g key={i}>{s.fill && <path d={s.d} fill={s.fill} opacity={ramp(t, s.to, s.to + 0.25)} />}
    <path d={s.d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} fill="none" stroke={s.color ?? ink} strokeWidth={s.width ?? 10} strokeLinecap="round" strokeLinejoin="round" /></g>; })}
    {hand && tip && <Hand x={(tip as number[])[0]} y={(tip as number[])[1]} />}</g>;
};
/** Our own drawn hand with a marker; the pen tip is at x, y. */
export const Hand: React.FC<{ x: number; y: number; skin?: string; sleeve?: string }> = ({ x, y, skin = "#B97A50", sleeve = "#2E4C6D" }) => (
  <g transform={`translate(${x} ${y})`} strokeLinejoin="round" strokeLinecap="round"><path d="M150 330Q260 270 330 300L1617 2000H948Z" fill={sleeve} /><path d="M120 215Q160 150 235 165Q330 195 365 330L262 420Q170 370 132 300Z" fill={skin} />
    <path d="M0 0L16 34L40 18Z" fill="#111" /><path d="M16 34L150 232L186 208L40 18Z" fill="#24262C" /><path d="M118 184L150 232L186 208L156 162Z" fill="#D8392F" />
    <path d="M84 150Q92 118 124 126L232 176Q250 196 226 212L128 184Q92 176 84 150Z" fill={skin} stroke="#8A5533" strokeWidth={5} /><path d="M104 214Q104 190 134 194L236 224Q252 244 226 256L132 246Q104 240 104 214ZM124 270Q122 250 148 252L236 270Q250 288 226 298L150 296Q126 292 124 270Z" fill={skin} stroke="#8A5533" strokeWidth={5} />
    <path d="M196 150Q150 96 112 100Q92 106 104 128L176 206" fill={skin} stroke="#8A5533" strokeWidth={5} /></g>);
/** Marker handwriting that is wiped in from left to right. */
export const Write: React.FC<{ text: string; x: number; y: number; at?: number; to?: number; size?: number; color?: string; hand?: boolean }> = ({ text, x, y, at = 0, to = 1, size = 84, color = "#1B1B1F", hand = true }) => {
  const t = useT(), p = Math.min(1, Math.max(0, (t - at) / (to - at))), w = text.length * size * 0.56, id = `wr${Math.round(x)}-${Math.round(y)}`;
  return p <= 0 ? null : <g><clipPath id={id}><rect x={x - w / 2 - 40} y={y - size} width={(w + 80) * p} height={size * 2} /></clipPath><text clipPath={`url(#${id})`} x={x} y={y} textAnchor="middle" dominantBaseline="central" fontSize={size} fontWeight={700} fill={color} fontFamily={MARKER} transform={`rotate(-1.5 ${x} ${y})`}>{text}</text>
    {hand && p < 1 && <Hand x={x - w / 2 + w * p} y={y + size * 0.3 * Math.sin(t * 24)} />}</g>;
};

// ---- gear-money ----
/** Toothed wheel with a word. speed: turns per second x teeth, so that wheels with the same speed fit into each other; use - for the neighbour. */
export const Gear: React.FC<{ x: number; y: number; teeth?: number; word?: string; speed?: number; color?: string; at?: number; phase?: number; bg?: string }> = ({ x, y, teeth = 24, word, speed = 4, color = "#F3EBD3", at = -1, phase = 0, bg = "#0C1730" }) => {
  const t = useT(), R = teeth * 8.6, s = bounce(t, at), pts: string[] = [];
  for (let i = 0; i < teeth; i++) [[-0.3, R - 13], [-0.17, R + 13], [0.17, R + 13], [0.3, R - 13]].forEach(([o, q]) => { const a = ((i + o) / teeth) * 6.2832; pts.push(`${(Math.cos(a) * q).toFixed(1)} ${(Math.sin(a) * q).toFixed(1)}`); });
  return <g transform={`translate(${x} ${y}) scale(${s})`}><g transform={`rotate(${((t * speed + phase) / teeth) * 360})`}><path d={`M${pts.join("L")}Z`} fill={bg} stroke={color} strokeWidth={5} strokeLinejoin="round" /><circle r={R - 32} fill="none" stroke={color} strokeWidth={2.5} strokeDasharray="4 12" /></g>
    {word && <text textAnchor="middle" dominantBaseline="central" fontSize={Math.min(R * 0.46, (R * 2.7) / Math.max(4, word.length))} fontWeight={800} fill={color}>{word}</text>}</g>;
};
/** Two axes and hand-drawn lines. points: 0 to 1 across and up. A dot runs at the front of the line. */
export const Chart: React.FC<{ lines: { points: [number, number][]; color?: string; at?: number; to?: number; name?: string }[]; x?: number; y?: number; w?: number; h?: number; ink?: string; across?: string; up?: string }> = ({ lines, x = 160, y = 900, w = 760, h = 520, ink = "#F3EBD3", across, up }) => {
  const t = useT();
  return <g><path d={`M${x} ${y - h - 40}V${y}H${x + w + 40}`} fill="none" stroke={ink} strokeWidth={6} strokeLinecap="round" />{across && <text x={x + w + 40} y={y + 50} textAnchor="end" fontSize={40} fontWeight={700} fill={ink}>{across}</text>}{up && <text x={x} y={y - h - 66} textAnchor="middle" fontSize={40} fontWeight={700} fill={ink}>{up}</text>}
    {lines.map((l, i) => { const p = ramp(t, l.at ?? 0, l.to ?? 2), end = p * l.points[l.points.length - 1][0], q: number[][] = [];
      for (let k = 0; k <= 80; k++) { const X = (end * k) / 80; let j = 0; while (j < l.points.length - 2 && X > l.points[j + 1][0]) j++; const [a, b] = [l.points[j], l.points[j + 1]]; q.push([x + X * w, y - mix(a[1], b[1], ramp(X, a[0], b[0])) * h]); }
      const e = q[80]; return p <= 0 ? null : <g key={i}><path d={"M" + q.map((c) => c.map((n) => n.toFixed(1)).join(" ")).join("L")} fill="none" stroke={l.color ?? "#6FC3F2"} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" /><circle cx={e[0]} cy={e[1]} r={20 + 4 * Math.sin(t * 6)} fill={l.color ?? "#6FC3F2"} />{l.name && <text x={e[0]} y={e[1] - 46} textAnchor="middle" fontSize={46} fontWeight={800} fill={l.color ?? "#6FC3F2"}>{l.name}</text>}</g>; })}</g>;
};

// ---- paper-docu ----
/** Page of an old newspaper. mark: words of the headline that a yellow pen goes over. Always your own headline, never a real paper's name. */
export const NewsPage: React.FC<{ head: string[]; mark?: string; x?: number; y?: number; w?: number; tilt?: number; at?: number; markAt?: number; name?: string; date?: string; pen?: string }> = ({ head, mark, x = 540, y = 620, w = 900, tilt = -4, at = 0, markAt = 0.7, name, date, pen = "#FFE92E" }) => {
  const t = useT(), s = bounce(t, at), p = ramp(t, markAt, markAt + 0.6), h = w * 1.05;
  return s <= 0 ? null : <g transform={`translate(${x} ${y - (1 - s) * 160}) rotate(${tilt + (1 - s) * 8}) scale(${1 + 0.012 * t})`}><rect x={-w / 2 + 12} y={-h / 2 + 18} width={w} height={h} fill="#000" opacity={0.22} /><rect x={-w / 2} y={-h / 2} width={w} height={h} fill="#EFE8D6" />
    <path d={`M${-w / 2 + 40} ${-h / 2 + 96}H${w / 2 - 40}M${-w / 2 + 40} ${-h / 2 + 106}H${w / 2 - 40}`} stroke="#2A2622" strokeWidth={3} /><text x={-w / 2 + 44} y={-h / 2 + 74} fontSize={40} fontWeight={800} fill="#2A2622">{name}</text><text x={w / 2 - 44} y={-h / 2 + 74} textAnchor="end" fontSize={34} fontWeight={600} fill="#2A2622">{date}</text>
    <foreignObject x={-w / 2 + 40} y={-h / 2 + 120} width={w - 80} height={h * 0.42}><div style={{ height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", fontSize: w * 0.098, fontWeight: 800, lineHeight: 1.28, color: "#1E1B18", letterSpacing: "-.01em" }}>{head.map((l, i) => <div key={i}>{mark && l.includes(mark) ? <>{l.slice(0, l.indexOf(mark))}<span style={{ background: `linear-gradient(90deg, ${pen} ${p * 100}%, transparent ${p * 100}%)`, padding: "0 8px" }}>{mark}</span>{l.slice(l.indexOf(mark) + mark.length)}</> : l}</div>)}</div></foreignObject>
    {[0, 1, 2].map((c) => Array.from({ length: 13 }, (_, i) => <rect key={`${c}-${i}`} x={-w / 2 + 40 + (c * (w - 80)) / 3} y={h * 0.03 + i * h * 0.034} width={((w - 140) / 3) * (i % 6 === 5 ? 0.55 : 0.93 + 0.07 * rnd(c * 20 + i))} height={h * 0.013} fill="#6E675B" opacity={0.62} />))}</g>;
};
/** Paper cut-out: white edge and shadow around your own drawing or a free-licence picture without background (./art/x.png). Moves in steps, like stop motion. */
export const Cutout: React.FC<React.PropsWithChildren<{ x: number; y: number; at?: number; from?: [number, number]; art?: string; w?: number; h?: number; tilt?: number }>> = ({ x, y, at = 0, from = [0, 500], art, w = 500, h = 600, tilt = 0, children }) => {
  const t = Math.floor(useT() * 12) / 12, s = ramp(t, at, at + 0.45), j = Math.floor(t * 4);
  return <g opacity={s > 0 ? 1 : 0} transform={`translate(${x + from[0] * (1 - s) + 3 * rnd(j)} ${y + from[1] * (1 - s) + 3 * rnd(j + 9)}) rotate(${tilt + 2 * rnd(j + 5) - 1})`} style={{ filter: "drop-shadow(7px 0 0 #fff) drop-shadow(-7px 0 0 #fff) drop-shadow(0 7px 0 #fff) drop-shadow(0 -7px 0 #fff) drop-shadow(8px 14px 8px rgba(0,0,0,.4))" }}>{art ? <image href={art} x={-w / 2} y={-h / 2} width={w} height={h} /> : children}</g>;
};

// ---- word-globe ----
/** Turning globe from GeoJSON outlines. turn: longitude and latitude in the middle at given moments. children(place) draws on it: place gives x, y and whether it is in front. */
export const Globe: React.FC<{ geo: any; turn: { at: number; lon: number; lat: number; r?: number }[]; x?: number; y?: number; land?: string; sea?: string; fill?: Record<string, string>; nameKey?: string; edge?: string; children?: (p: (lon: number, lat: number) => { x: number; y: number; front: boolean }) => React.ReactNode }> = ({ geo, turn, x = 540, y = 620, land = "#7FA65A", sea = "#2B78C2", fill = {}, nameKey = "name", edge, children }) => {
  const t = useT(), D = Math.PI / 180;
  let i = 0;
  while (i < turn.length - 1 && t >= turn[i + 1].at) i++;
  const a = turn[i], b = turn[Math.min(turn.length - 1, i + 1)], p = a === b ? 0 : ramp(t, a.at, b.at), R = mix(a.r ?? 430, b.r ?? 430, p), l0 = (mix(a.lon, b.lon, p) + 2 * t) * D, f0 = mix(a.lat, b.lat, p) * D;
  const v = (lon: number, lat: number) => { const l = lon * D - l0, f = lat * D; return [Math.cos(f) * Math.sin(l), Math.cos(f0) * Math.sin(f) - Math.sin(f0) * Math.cos(f) * Math.cos(l), Math.sin(f0) * Math.sin(f) + Math.cos(f0) * Math.cos(f) * Math.cos(l)]; };
  const ring = (r: number[][]) => { const q = r.map((c) => v(c[0], c[1])); if (!q.some((c) => c[2] > 0)) return ""; return "M" + q.map((c) => { const k = c[2] > 0 ? 1 : 1 / Math.max(1e-6, Math.hypot(c[0], c[1])); return `${(x + c[0] * k * R).toFixed(1)} ${(y - c[1] * k * R).toFixed(1)}`; }).join("L") + "Z"; };
  const shape = (g: any): string => !g ? "" : g.type === "Polygon" ? g.coordinates.map(ring).join("") : g.type === "MultiPolygon" ? g.coordinates.map((m: any) => m.map(ring).join("")).join("") : "";
  return <g>{Array.from({ length: 90 }, (_, k) => <circle key={k} cx={rnd(k) * 1080} cy={rnd(k + 300) * 1920} r={1 + 2 * rnd(k + 50)} fill="#fff" opacity={0.3 + 0.5 * rnd(k + 20)} />)}
    <defs><radialGradient id="ball" cx=".36" cy=".3" r=".8"><stop offset="0" stopColor="#fff" stopOpacity=".28" /><stop offset=".45" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity=".62" /></radialGradient></defs>
    <circle cx={x} cy={y} r={R + 14} fill="#8CC8FF" opacity={0.2} /><circle cx={x} cy={y} r={R} fill={sea} />{geo.features.map((f: any, k: number) => { const n = f.properties?.[nameKey]; return <path key={k} d={shape(f.geometry)} fill={fill[n] ?? land} stroke={edge ?? fill[n] ?? land} strokeWidth={2} fillRule="evenodd" />; })}
    <circle cx={x} cy={y} r={R} fill="url(#ball)" />{children?.((lon, lat) => { const c = v(lon, lat); return { x: x + c[0] * R, y: y - c[1] * R, front: c[2] > 0.05 }; })}</g>;
};
/** Glowing words that pile up, each in its own colour, a little askew. */
export const WordRush: React.FC<{ words: { text: string; x: number; y: number; at: number; until?: number; size?: number; color?: string }[] }> = ({ words }) => {
  const t = useT(), P = ["#FF6B8B", "#53E0FF", "#FFE14D", "#7BFF8A", "#D79BFF", "#FFA24D"];
  return <g>{words.map((w, i) => { const c = w.color ?? P[i % 6], s = bounce(t, w.at); return s <= 0 || t > (w.until ?? 1e9) ? null : <text key={i} transform={`translate(${w.x + 5 * Math.sin(t * 1.7 + i)} ${w.y + 5 * Math.cos(t * 2.1 + i)}) rotate(${(rnd(i) - 0.5) * 14}) scale(${s})`} textAnchor="middle" dominantBaseline="central" fontSize={w.size ?? 100} fontWeight={700} fill={c} stroke="#0A0F1E" strokeWidth={9} paintOrder="stroke" strokeLinejoin="round" style={{ filter: `drop-shadow(0 0 16px ${c})` }}>{w.text}</text>; })}</g>;
};

// ---- quiz-show ----
/** Question, up to four answers, a clock, then the right answer lights up. The captions stay free: everything ends above y 1000. */
export const Quiz: React.FC<{ n?: number; ask: string; answers: string[]; right: number; at?: number; think?: [number, number]; art?: React.ReactNode; y?: number }> = ({ n, ask, answers, right, at = 0.3, think = [1.6, 4], art, y = 300 }) => {
  const t = useT(), left = 1 - Math.min(1, Math.max(0, (t - think[0]) / (think[1] - think[0]))), done = t >= think[1], q = bounce(t, -1), row = answers.length > 2 ? 132 : 150;
  const plate = (w: number, h: number) => `M${-w / 2} 0L${-w / 2 + h * 0.42} ${-h / 2}H${w / 2 - h * 0.42}L${w / 2} 0L${w / 2 - h * 0.42} ${h / 2}H${-w / 2 + h * 0.42}Z`;
  const box = (text: string, w: number, h: number, size: number, color = "#fff", pad = 0) => <foreignObject x={-w / 2} y={-h / 2} width={w} height={h}><div style={{ height: "100%", display: "flex", alignItems: "center", justifyContent: pad ? "flex-start" : "center", paddingLeft: pad, textAlign: "center", fontSize: size, fontWeight: 800, lineHeight: 1.25, color }}>{text}</div></foreignObject>;
  return <g>{art && <g transform={`translate(540 ${y + 210}) scale(${Math.max(0.001, bounce(t, -1))})`}>{art}</g>}
    <g transform={`translate(540 ${y - 40}) scale(${q})`}><path d={plate(1000, 210)} fill="#1A1066" stroke="#F4C542" strokeWidth={8} strokeLinejoin="round" />{box(ask, 830, 200, ask.length > 34 ? 50 : 60)}{n && <g transform="translate(-430 -112)"><circle r={46} fill="#F4C542" /><text textAnchor="middle" dominantBaseline="central" fontSize={50} fontWeight={800} fill="#1A1066">{n}</text></g>}</g>
    <g transform={`translate(918 ${y + 205})`} opacity={ramp(t, think[0] - 0.3, think[0])}><circle r={66} fill="#0B0733" stroke="#ffffff33" strokeWidth={14} /><circle r={66} fill="none" stroke={left < 0.35 ? "#FF4D4D" : "#4DF08A"} strokeWidth={14} pathLength={1} strokeDasharray={`${left} 1`} transform="rotate(-90)" strokeLinecap="butt" /><text textAnchor="middle" dominantBaseline="central" fontSize={62} fontWeight={800} fill="#fff">{Math.ceil(left * (think[1] - think[0]))}</text></g>
    {answers.map((a, i) => { const s = bounce(t, at + 0.25 + i * 0.2), ok = done && i === right, pulse = ok ? 1 + 0.03 * Math.sin((t - think[1]) * 12) : 1, two = answers.length > 2, X = two ? (i % 2 ? 790 : 290) : 540, Y = y + 400 + (two ? Math.floor(i / 2) : i) * row, w = two ? 480 : 820;
      return s <= 0 ? null : <g key={i} transform={`translate(${X} ${Y}) scale(${s * pulse})`} opacity={done && !ok ? 0.42 : 1}><path d={plate(w, 108)} fill={ok ? "#18A957" : "#2A1C8F"} stroke={ok ? "#C6FFD9" : "#8E7BFF"} strokeWidth={6} strokeLinejoin="round" /><text x={-w / 2 + 58} dominantBaseline="central" fontSize={50} fontWeight={800} fill="#F4C542">{"ABCD"[i]}</text>{box(a, w, 108, a.length > 12 ? 40 : 50, "#fff", 112)}</g>; })}</g>;
};

// ---- dark-tech ----
/** Dark program window. lines: code or messages of your own, typed one after another. */
export const CodeWindow: React.FC<{ lines: { text: string; color?: string }[]; x?: number; y?: number; w?: number; at?: number; speed?: number; title?: string; size?: number }> = ({ lines, x = 540, y = 560, w = 900, at = 0.2, speed = 28, title = "", size = 46 }) => {
  const t = useT(), s = bounce(t, -0.3), h = 110 + lines.length * size * 1.55;
  let left = Math.max(0, (t - at) * speed);
  return <g transform={`translate(${x} ${y}) scale(${s})`}><rect x={-w / 2} y={-h / 2} width={w} height={h} rx={26} fill="#161B26" stroke="#2D3648" strokeWidth={4} /><path d={`M${-w / 2} ${-h / 2 + 66}H${w / 2}`} stroke="#2D3648" strokeWidth={3} />
    {["#FF5F57", "#FEBC2E", "#28C840"].map((c, i) => <circle key={c} cx={-w / 2 + 42 + i * 38} cy={-h / 2 + 34} r={11} fill={c} />)}<text y={-h / 2 + 46} textAnchor="middle" fontSize={32} fontWeight={600} fill="#7C89A6">{title}</text>
    {lines.map((l, i) => { const q = letters(l.text), n = Math.min(q.length, Math.max(0, Math.floor(left))), here = left > 0 && left < q.length + 1; left -= q.length + 2; return <text key={i} x={-w / 2 + 44} y={-h / 2 + 66 + size * (1.35 + i * 1.55)} fontSize={size} fontWeight={600} fill={l.color ?? "#D6DEEF"} style={{ whiteSpace: "pre" }}>{q.slice(0, n).join("")}{here && t % 0.5 < 0.3 ? "▌" : ""}</text>; })}</g>;
};
/** Rounded app tile with your own simple sign as children, drawn around 0,0 within about 60. cross: struck out from that moment. */
export const Tile: React.FC<React.PropsWithChildren<{ x: number; y: number; s?: number; color?: string; name?: string; at?: number; cross?: number }>> = ({ x, y, s = 1, color = "#3B82F6", name, at = 0, cross = 1e9, children }) => {
  const t = useT(), k = Math.max(0.001, bounce(t, at)) * s, off = ramp(t, cross, cross + 0.2);
  return <g transform={`translate(${x} ${y}) scale(${k})`}><g opacity={1 - 0.6 * off}><rect x={-88} y={-88} width={176} height={176} rx={42} fill={color} /><path d="M-88 -46a42 42 0 0 1 42 -42H46a42 42 0 0 1 42 42V-10Q0 26 -88 -10Z" fill="#fff" opacity={0.14} />{children}</g>
    {off > 0 && <path d="M-78 -78L78 78M78 -78L-78 78" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - off} stroke="#FF3B4E" strokeWidth={24} strokeLinecap="round" />}{name && <text y={140} textAnchor="middle" fontSize={40} fontWeight={700} fill="#D6DEEF">{name}</text>}</g>;
};
/** Rough arrow, drawn quickly by hand. */
export const Scribble: React.FC<{ from: [number, number]; to: [number, number]; bend?: number; at?: number; color?: string; width?: number }> = ({ from, to, bend = 90, at = 0, color = "#FF3B4E", width = 16 }) => {
  const p = ramp(useT(), at, at + 0.35), mx = (from[0] + to[0]) / 2, my = (from[1] + to[1]) / 2, dx = to[0] - from[0], dy = to[1] - from[1], L = Math.hypot(dx, dy) || 1, c = [mx - (dy / L) * bend, my + (dx / L) * bend], a = Math.atan2(to[1] - c[1], to[0] - c[0]);
  const wing = (o: number) => `${(to[0] - Math.cos(a + o) * 62).toFixed(1)} ${(to[1] - Math.sin(a + o) * 62).toFixed(1)}`;
  return p <= 0 ? null : <g fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round"><path d={`M${from.join(" ")}Q${c.join(" ")} ${to.join(" ")}`} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} />{p > 0.9 && <path d={`M${wing(0.5)}L${to.join(" ")}L${wing(-0.55)}`} />}</g>;
};

// ---- tape-mystery ----
/** Old video tape around any picture (children: SVG in 1080 x h, or <image href={photo} .../> with a free licence). clock: seconds shown at the start. */
export const Tape: React.FC<React.PropsWithChildren<{ y?: number; h?: number; clock?: number; word?: string }>> = ({ y = 190, h = 800, clock = 0, word = "REC", children }) => {
  const t = useT(), c = clock + t, two = (n: number) => String(Math.floor(n)).padStart(2, "0"), roll = ((t * 0.21) % 1.3) * h, jump = rnd(Math.floor(t * 9)) > 0.86 ? 9 : 0, z = 1 + 0.02 * t;
  const type = { fontSize: 46, fontWeight: 600, fill: "#F2F5EE", fontFamily: MARKER, letterSpacing: 4 };
  return <g><rect width={1080} height={1920} fill="#050506" /><clipPath id="tube"><path d={`M60 ${y + 44}Q60 ${y} 104 ${y - 4}Q540 ${y - 18} 976 ${y - 4}Q1020 ${y} 1020 ${y + 44}Q1030 ${y + h / 2} 1020 ${y + h - 44}Q1020 ${y + h} 976 ${y + h + 4}Q540 ${y + h + 18} 104 ${y + h + 4}Q60 ${y + h} 60 ${y + h - 44}Q50 ${y + h / 2} 60 ${y + 44}Z`} /></clipPath>
    <g clipPath="url(#tube)"><g transform={`translate(${540 + jump} ${y + h / 2}) scale(${z}) translate(-540 ${-h / 2})`} style={{ filter: "saturate(.62) contrast(1.12) sepia(.18)" }}>{children}</g>
      {Array.from({ length: Math.ceil(h / 9) }, (_, i) => <rect key={i} x={40} y={y + i * 9} width={1000} height={3} fill="#000" opacity={0.2} />)}<rect x={40} y={y + roll - 70} width={1000} height={70} fill="#fff" opacity={0.07} /><rect x={40} y={y + roll} width={1000} height={5} fill="#fff" opacity={0.3} />
      {Array.from({ length: 26 }, (_, i) => { const k = i + Math.floor(t * 12) * 31; return <rect key={i} x={60 + rnd(k) * 960} y={y + rnd(k + 7) * h} width={6 + 60 * rnd(k + 3)} height={3} fill="#fff" opacity={0.28 * rnd(k + 11)} />; })}</g>
    <text x={110} y={y + 78} {...type}>PLAY ▶</text><text x={970} y={y + 78} textAnchor="end" {...type}>{two(c / 3600)}:{two((c / 60) % 60)}:{two(c % 60)}:{two((c % 1) * 25)}</text><text x={110} y={y + h - 42} {...type}>SP</text>
    <g opacity={t % 1 < 0.6 ? 1 : 0.15}><circle cx={858} cy={y + h - 57} r={14} fill="#FF3030" /><text x={970} y={y + h - 42} textAnchor="end" {...type}>{word}</text></g></g>;
};
/** Typed line of a case file, letter by letter. */
export const Typed: React.FC<{ text: string; x?: number; y: number; at?: number; size?: number; color?: string; speed?: number }> = ({ text, x = 540, y, at = 0, size = 64, color = "#F2F5EE", speed = 16 }) => {
  const t = useT(), parts = letters(text), n = Math.max(0, Math.floor((t - at) * speed));
  return n <= 0 ? null : <text x={x} y={y} textAnchor="middle" fontSize={size} fontWeight={700} fill={color} stroke="#000" strokeWidth={8} paintOrder="stroke">{parts.slice(0, n).join("")}{n < parts.length ? "▌" : ""}</text>;
};

// ---- epic-days ----
/** Glowing dust that rises. */
export const Embers: React.FC<{ n?: number; color?: string }> = ({ n = 60, color = "#FFC65A" }) => {
  const t = useT();
  return <g>{Array.from({ length: n }, (_, i) => { const p = (rnd(i) + t * (0.05 + 0.11 * rnd(i + 40))) % 1; return <circle key={i} cx={rnd(i + 80) * 1080 + 40 * Math.sin(t + i)} cy={1920 * (1 - p)} r={2 + 5 * rnd(i + 20)} fill={color} opacity={0.75 * Math.sin(p * Math.PI)} />; })}</g>;
};
/** Metal-gold title, such as "Day 15", with a line that grows under it. */
export const GoldTitle: React.FC<{ text: string; sub?: string; x?: number; y?: number; size?: number; at?: number }> = ({ text, sub, x = 540, y = 560, size = 190, at = 0 }) => {
  const t = useT(), p = ramp(t, at, at + 0.5), k = mix(1.35, 1 + 0.02 * (t - at), p);
  return p <= 0 ? null : <g opacity={p} textAnchor="middle"><defs><linearGradient id="gold" x2="0" y2="1"><stop offset="0" stopColor="#FFF3B8" /><stop offset=".48" stopColor="#F0B429" /><stop offset=".52" stopColor="#A8650F" /><stop offset="1" stopColor="#FFD970" /></linearGradient></defs>
    <text transform={`translate(${x} ${y}) scale(${k})`} dominantBaseline="central" fontSize={size} fontWeight={800} fill="url(#gold)" stroke="#2B1204" strokeWidth={14} paintOrder="stroke" strokeLinejoin="round">{text}</text>
    <path d={`M${x - 330 * p} ${y + size * 0.72}H${x + 330 * p}`} stroke="#F0B429" strokeWidth={6} /><path d={`M${x} ${y + size * 0.72 - 15}l15 15l-15 15l-15 -15Z`} fill="#FFE9A0" />{sub && <text x={x} y={y + size * 0.72 + 84} fontSize={58} fontWeight={700} fill="#FFE9C4" opacity={ramp(t, at + 0.4, at + 0.8)}>{sub}</text>}</g>;
};
/** Upright cards that turn over one after another. draw: your own figure around 0,0 within 260 x 400, or a free-licence picture. fall: that card turns grey and drops. */
export const HeroCards: React.FC<{ cards: { name: string; draw: React.ReactNode; at: number; fall?: number; color?: string }[]; y?: number }> = ({ cards, y = 600 }) => {
  const t = useT(), n = cards.length, w = Math.min(300, 960 / n - 20);
  return <g>{cards.map((c, i) => { const p = ramp(t, c.at, c.at + 0.45), f = c.fall === undefined ? 0 : ramp(t, c.fall, c.fall + 0.6), X = 540 + (i - (n - 1) / 2) * (w + 24), id = `card${i}`;
    return p <= 0 ? null : <g key={i} transform={`translate(${X} ${y + 60 * f + 6 * Math.sin(t * 1.4 + i)}) rotate(${-9 * f}) scale(${Math.max(0.02, p) * (w / 300)} ${w / 300})`} style={{ filter: `grayscale(${f}) brightness(${1 - 0.45 * f})` }}>
      <clipPath id={id}><rect x={-150} y={-240} width={300} height={480} rx={18} /></clipPath><rect x={-150} y={-240} width={300} height={480} rx={18} fill={c.color ?? "#7A1F12"} /><g clipPath={`url(#${id})`}><circle cy={-50} r={190} fill="#FFC65A" opacity={0.35} /><circle cy={-50} r={120} fill="#FFE3A0" opacity={0.35} />{c.draw}</g>
      <rect x={-150} y={-240} width={300} height={480} rx={18} fill="none" stroke="#F0B429" strokeWidth={9} /><rect x={-150} y={180} width={300} height={78} fill="#1C0B04" stroke="#F0B429" strokeWidth={5} /><text y={220} textAnchor="middle" dominantBaseline="central" fontSize={Math.min(50, 420 / Math.max(5, c.name.length) + 8)} fontWeight={800} fill="#FFE9C4">{c.name}</text></g>; })}</g>;
};

// ---- depth-dive ----
export type Mark = { m: number; name: string; draw?: React.ReactNode; side?: 1 | -1 };
/** The camera sinks and the colour darkens. stops: how deep, in metres, at which second. Marks stand at their true depth. top: drawn above the surface.
 *  px: pixels per metre at the start; it stays the same for the whole shot, so distances are true. */
export const Dive: React.FC<{ stops: { at: number; m: number }[]; marks: Mark[]; px?: number; colors?: string[]; deepest?: number; unit?: string; top?: React.ReactNode; bubbles?: boolean }> = ({ stops, marks, px = 6, colors = ["#36B6D8", "#0F5E9C", "#07244F", "#020816"], deepest = 200, unit = "m", top, bubbles = true }) => {
  const t = useT();
  let i = 0;
  while (i < stops.length - 1 && t >= stops[i + 1].at) i++;
  const a = stops[i], b = stops[Math.min(stops.length - 1, i + 1)], m = a === b ? a.m : mix(a.m, b.m, ramp(t, a.at, b.at)), Y = (d: number) => 560 + (d - m) * px;
  const every = px >= 9 ? 5 : px >= 3 ? 10 : px >= 0.6 ? 50 : 500, ticks: number[] = [];
  for (let d = Math.max(0, Math.floor((m - 600 / px) / every) * every); d < m + 1400 / px; d += every) ticks.push(d);
  return <g><defs><linearGradient id="deep" gradientUnits="userSpaceOnUse" x1={0} x2={0} y1={Y(0)} y2={Y(deepest)}>{colors.map((c, k) => <stop key={k} offset={k / (colors.length - 1)} stopColor={c} />)}</linearGradient><linearGradient id="air" x2="0" y2="1"><stop stopColor="#8FD3F5" /><stop offset="1" stopColor="#E6F6FD" /></linearGradient></defs>
    <rect width={1080} height={1920} fill="url(#deep)" />{Y(0) > 0 && <g><rect width={1080} height={Y(0)} fill="url(#air)" /><g transform={`translate(0 ${Y(0)})`}>{top}</g><path d={`M0 ${Y(0)}${Array.from({ length: 28 }, (_, k) => `Q${k * 40 + 20} ${Y(0) + (k % 2 ? 10 : -10) * Math.sin(t * 2)} ${k * 40 + 40} ${Y(0)}`).join("")}V${Y(0) + 26}H0Z`} fill="#fff" opacity={0.45} /></g>}
    {bubbles && Array.from({ length: 22 }, (_, k) => { const q = (rnd(k) - t * 0.09 * (1 + rnd(k + 5)) - (m * px) / 2600 + 90) % 1, by = q * 1920; return by < Y(0) ? null : <circle key={k} cx={rnd(k + 60) * 1080} cy={by} r={3 + 9 * rnd(k + 30)} fill="none" stroke="#fff" strokeWidth={3} opacity={0.3} />; })}
    {ticks.map((d) => <g key={d} opacity={0.55}><path d={`M0 ${Y(d)}h46`} stroke="#fff" strokeWidth={4} /><text x={60} y={Y(d)} dominantBaseline="central" fontSize={30} fontWeight={600} fill="#fff">{d}</text></g>)}
    {marks.map((k, j) => { const y = Y(k.m), s = k.side ?? (j % 2 ? -1 : 1), on = bounce(t, 0) * ramp(1400 - y, 0, 260); return y < -260 || y > 1500 ? null : <g key={j} opacity={on}><path d={`M170 ${y}H910`} stroke="#fff" strokeWidth={4} strokeDasharray="4 16" strokeLinecap="round" /><g transform={`translate(${540 + s * 190} ${y})`}>{k.draw}</g>
      <g textAnchor="middle" transform={`translate(${540 - s * 215} ${y})`}><text y={-36} fontSize={56} fontWeight={800} fill="#fff" stroke="#03101F" strokeWidth={10} paintOrder="stroke" strokeLinejoin="round">{k.name}</text><text y={52} fontSize={76} fontWeight={800} fill="#FFD84A" stroke="#03101F" strokeWidth={12} paintOrder="stroke" strokeLinejoin="round">{k.m.toLocaleString("en-IN")} {unit}</text></g></g>; })}</g>;
};
