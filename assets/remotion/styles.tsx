// Building blocks for map-story, color-toon, xray-build and black-scale. Use inside <Art>, in 1080x1920 units; times are seconds.
// Pictures and map outlines go in the project's shots/art/ folder: import geo from "./art/india.json"; import bone from "./art/bone.png";
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { Stage } from "./kit";

export const useT = () => useCurrentFrame() / useVideoConfig().fps;
/** 0 to 1 between two moments, eased. A plain function, so it can be used in loops. */
export const ramp = (t: number, a: number, b: number) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
/** 0 to 1 with a bounce, starting at a. */
export const bounce = (t: number, a: number) => (t <= a ? 0 : 1 - Math.exp(-7 * (t - a)) * Math.cos(13 * (t - a)));
export const mix = (a: number, b: number, p: number) => a + (b - a) * p;

/** Full-frame drawing area. from/to: two-colour gradient (color-toon). black: pure black (black-scale). */
export const Art: React.FC<React.PropsWithChildren<{ from?: string; to?: string; black?: boolean }>> = ({ from = "#3A0A6B", to = "#FF8A1E", black, children }) => {
  const t = useT();
  const svg = <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute" }} fontFamily="Telugu, Kannada, sans-serif">{children}</svg>;
  // Stage waits for the fonts and sets them; its own gradient is covered.
  return <Stage><AbsoluteFill style={{ background: black ? "#000" : `linear-gradient(${180 + 8 * Math.sin(t / 2)}deg, ${from}, ${to})` }}>{svg}</AbsoluteFill></Stage>;
};

/** Tilted name or number plate. */
export const Plate: React.FC<{ text: string; x: number; y: number; at?: number; size?: number; tilt?: number; color?: string; ink?: string }> = ({ text, x, y, at = 0, size = 76, tilt = -5, color = "#FFE81A", ink = "#14101F" }) => {
  const s = bounce(useT(), at);
  return <foreignObject x={x - 540} y={y - size * 1.2} width={1080} height={size * 2.4} style={{ overflow: "visible" }}>
    <div style={{ height: "100%", display: "flex", alignItems: "center", justifyContent: "center", transform: `rotate(${tilt}deg) scale(${s})` }}>
      <span style={{ background: color, color: ink, fontSize: size, fontWeight: 800, lineHeight: 1.35, padding: "4px 30px 8px", whiteSpace: "nowrap" }}>{text}</span></div></foreignObject>;
};

/** Round window that opens at `at` and shows its children (drawn around 0,0) with a stem to the place it enlarges. */
export const ZoomWindow: React.FC<React.PropsWithChildren<{ x: number; y: number; r?: number; at?: number; of?: [number, number]; ring?: string; fill?: string }>> = ({ x, y, r = 270, at = 0, of, ring = "#FFC21A", fill = "#12083A", children }) => {
  const s = Math.max(0.001, bounce(useT(), at)), id = `w${Math.round(x)}-${Math.round(y)}-${Math.round(at * 100)}`;
  return <g>
    {of && <path d={`M${of[0]} ${of[1]}L${mix(of[0], x, Math.min(1, s))} ${mix(of[1], y, Math.min(1, s))}`} stroke={ring} strokeWidth={16} strokeLinecap="round" opacity={s > 0.01 ? 1 : 0} />}
    <g transform={`translate(${x} ${y}) scale(${s})`}><clipPath id={id}><circle r={r} /></clipPath>
      <circle r={r} fill={fill} /><g clipPath={`url(#${id})`}>{children}</g><circle r={r} fill="none" stroke={ring} strokeWidth={18} /></g></g>;
};

/** A line that draws itself between two moments. */
export const Draw: React.FC<{ d: string; from?: number; to?: number; color?: string; width?: number; glow?: boolean }> = ({ d, from = 0, to = 1.5, color = "#fff", width = 8, glow }) => {
  const p = ramp(useT(), from, to);
  if (p <= 0) return null;
  const line = (w: number, o: number) => <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} fill="none" stroke={color} strokeWidth={w} opacity={o} strokeLinejoin="round" strokeLinecap="round" />;
  return <g>{glow && line(width * 3.2, 0.25)}{line(width, 1)}</g>;
};

export type Thing = { name: string; size: number; label: string; color?: string; draw?: (px: number) => React.ReactNode };
/** Things side by side at TRUE scale, standing on one line, smallest first. size: all in one unit. draw(px) paints one px high,
 *  centred at 0,0; without it a ball is drawn. Each thing gets `step` seconds. */
export const ScaleLadder: React.FC<{ things: Thing[]; step?: number; base?: number; height?: number }> = ({ things, step = 1.6, base = 900, height = 600 }) => {
  const t = useT(), at: number[] = [];
  things.forEach((g, i) => at.push(i ? at[i - 1] + things[i - 1].size / 2 + g.size * 0.12 + g.size / 2 : 0));
  const i = Math.min(things.length - 1, Math.floor(t / step)), n = Math.min(things.length - 1, i + 1), p = i === n ? 0 : ramp(t, (i + 0.55) * step, (i + 1) * step);
  const S = Math.exp(mix(Math.log(things[i].size), Math.log(things[n].size), p)), k = height / S, cam = mix(at[i], at[n], i === n ? 0 : (S - things[i].size) / (things[n].size - things[i].size || 1));
  return <g>{things.map((g, j) => {
    const px = g.size * k, x = 540 + (at[j] - cam) * k;
    if (px < 1 || px > 9000 || x + px / 2 < -50 || x - px / 2 > 1130) return null;
    const show = Math.max(0, 1 - Math.abs(Math.log(px / height)) * 1.6);
    return <g key={g.name}><g transform={`translate(${x} ${base - px / 2})`}>{g.draw ? g.draw(px) : <circle r={px / 2} fill={g.color ?? "#6FB7E8"} />}</g>
      <g opacity={show} textAnchor="middle" fontWeight={800}><text x={540} y={170} fontSize={84} fill="#fff" stroke="#000" strokeWidth={12} paintOrder="stroke">{g.name}</text>
        <text x={540} y={250} fontSize={58} fill="#35F06A" stroke="#000" strokeWidth={10} paintOrder="stroke">{g.label}</text></g></g>;
  })}</g>;
};

/** Picture layers that drop into place one after another. art: an image from ./art/ or any SVG. grey: when the whole thing loses its colour, and until. */
export const Build: React.FC<{ layers: { art: string | React.ReactNode; at: number }[]; x?: number; y?: number; w?: number; h?: number; grey?: [number, number] }> = ({ layers, x = 90, y = 260, w = 900, h = 700, grey }) => {
  const t = useT(), g = grey ? ramp(t, grey[0], grey[0] + 0.4) * (1 - ramp(t, grey[1], grey[1] + 0.4)) : 0;
  return <g style={{ filter: `grayscale(${g}) brightness(${1 - 0.25 * g})` }}>{layers.map((l, i) => {
    const s = bounce(t, l.at), o = l.at <= 0 ? 1 : ramp(t, l.at, l.at + 0.15);
    return <g key={i} opacity={o} transform={`translate(${x} ${y - (l.at <= 0 ? 0 : (1 - s) * 90)})`}>{typeof l.art === "string" ? <image href={l.art} width={w} height={h} preserveAspectRatio="xMidYMax meet" /> : l.art}</g>;
  })}</g>;
};
/** Three arrows pressing down: weight. */
export const Weight: React.FC<{ x?: number; y?: number; gap?: number; at?: number }> = ({ x = 540, y = 220, gap = 210, at = 0 }) => {
  const t = useT();
  return <g opacity={ramp(t, at, at + 0.2)}>{[-1, 0, 1].map((i) => <path key={i} transform={`translate(${x + i * gap} ${y + 16 * Math.sin(t * 7)})`} d="M-44 -30H44L0 34Z" fill="#fff" stroke="#2A0E0A" strokeWidth={10} strokeLinejoin="round" />)}</g>;
};
/** level: 0 to 1, or a function of time. */
export const Thermometer: React.FC<{ x: number; y: number; h?: number; level: number | ((t: number) => number); color?: string }> = ({ x, y, h = 330, level, color = "#FF6A1F" }) => {
  const t = useT(), v = Math.min(1, Math.max(0, typeof level === "function" ? level(t) : level));
  return <g transform={`translate(${x} ${y})`}><rect x={-34} width={68} height={h} rx={34} fill="#fff" stroke="#2A0E0A" strokeWidth={10} /><circle cy={h} r={62} fill="#fff" stroke="#2A0E0A" strokeWidth={10} />
    <rect x={-24} y={h - 50} width={48} height={50} fill="#fff" /><circle cy={h} r={42} fill={color} /><rect x={-15} y={30 + (h - 60) * (1 - v)} width={30} height={(h - 60) * v + 40} rx={15} fill={color} /></g>;
};

export type View = { at: number; lon: number; lat: number; zoom: number };
type Project = (lon: number, lat: number) => [number, number];
const merc = (lat: number) => (Math.log(Math.tan(Math.PI / 4 + (Math.max(-84, Math.min(84, lat)) * Math.PI) / 360)) * 180) / Math.PI;
/** Map from GeoJSON outlines, flying between views. zoom: how many times wider than the screen the whole world is.
 *  fill: colour by place name (properties[nameKey]), or a function of (name, t). children(project) draws pins and routes. */
export const GeoMap: React.FC<{ geo: any; views: View[]; fill?: Record<string, string> | ((name: string, t: number) => string | undefined); land?: string; sea?: string; edge?: string; nameKey?: string; children?: (p: Project) => React.ReactNode }> = ({ geo, views, fill = {}, land = "#B9A878", sea = "#0F4457", edge = "#10202A", nameKey = "name", children }) => {
  const t = useT(), last = views.length - 1;
  let i = 0;
  while (i < last && t >= views[i + 1].at) i++;
  const a = views[i], b = views[Math.min(last, i + 1)], p = a === b ? 0 : ramp(t, a.at, b.at);
  const k = (1080 / 360) * Math.exp(mix(Math.log(a.zoom), Math.log(b.zoom), p)) * (1 + 0.012 * Math.sin(t / 2));
  const cx = mix(a.lon, b.lon, p), cy = mix(merc(a.lat), merc(b.lat), p);
  const pr: Project = (lon, lat) => [540 + (lon - cx) * k, 600 - (merc(lat) - cy) * k];
  const ring = (r: number[][]) => "M" + r.map((c) => pr(c[0], c[1]).map((n) => n.toFixed(1)).join(" ")).join("L") + "Z";
  const shape = (g: any): string => !g ? "" : g.type === "Polygon" ? g.coordinates.map(ring).join("") : g.type === "MultiPolygon" ? g.coordinates.map((q: any) => q.map(ring).join("")).join("") : "";
  const color = (n: string) => (typeof fill === "function" ? fill(n, t) : fill[n]);
  const fs = geo.features.map((f: any) => ({ d: shape(f.geometry), c: color(f.properties?.[nameKey] ?? "") }));
  return <g><rect width={1080} height={1920} fill={sea} />
    {fs.filter((f: any) => !f.c).map((f: any, j: number) => <path key={j} d={f.d} fill={land} stroke={edge} strokeOpacity={0.35} strokeWidth={2} fillRule="evenodd" />)}
    {fs.filter((f: any) => f.c).map((f: any, j: number) => <path key={"c" + j} d={f.d} fill={f.c} stroke={edge} strokeWidth={6} strokeLinejoin="round" fillRule="evenodd" />)}
    {children?.(pr)}</g>;
};

/** Small bean-shaped person. hat and coat make the role; talk makes it bob. */
export const Bean: React.FC<{ x: number; y: number; s?: number; coat?: string; skin?: string; hat?: string; sash?: string; angry?: boolean; talk?: boolean; at?: number }> = ({ x, y, s = 1, coat = "#23408E", skin = "#F2D3B0", hat, sash, angry, talk, at = 0 }) => {
  const t = useT(), k = s * Math.max(0.001, bounce(t, at)), up = talk ? Math.abs(Math.sin(t * 9)) * 10 : 0;
  return <g transform={`translate(${x} ${y - up * s}) scale(${k})`} stroke="#1C1410" strokeWidth={6} strokeLinejoin="round" strokeLinecap="round">
    <path d="M-75 0Q-86 -120 -52 -150H52Q86 -120 75 0Q0 22 -75 0Z" fill={coat} />{sash && <path d="M-60 -140L56 -14" stroke={sash} strokeWidth={24} />}
    <circle cy={-200} r={74} fill={skin} />{hat && <path d="M-100 -232Q0 -272 100 -232Q64 -322 0 -322Q-64 -322 -100 -232Z" fill={hat} />}
    <circle cx={-26} cy={-196} r={7} fill="#1C1410" /><circle cx={26} cy={-196} r={7} fill="#1C1410" />
    {angry && <path d="M-44 -222L-14 -210M44 -222L14 -210" />}<path d={angry ? "M-16 -160Q0 -172 16 -160" : "M-16 -166Q0 -154 16 -166"} fill="none" /></g>;
};
