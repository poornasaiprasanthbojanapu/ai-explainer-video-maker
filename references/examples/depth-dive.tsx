// Example for depth-dive. Change the words, drawings and times to fit your own line.
import React from "react";
import { Dive, Paper } from "./popular";

// Usual limit for hobby divers 40 m; deepest breath-hold dive on a sled 214 m (2007); deepest confirmed dives with tanks about 318 m (2005).
const diver = (color: string, tank?: boolean) => <g transform="rotate(68)" stroke="#03101F" strokeWidth={6} strokeLinejoin="round" strokeLinecap="round"><path d="M-14 70L-34 150L-52 196M14 70L30 150L44 200" fill="none" stroke={color} strokeWidth={26} /><path d="M-52 196l-34 44M44 200l-6 54" stroke="#FFD84A" strokeWidth={22} /><rect x={-34} y={-46} width={68} height={130} rx={30} fill={color} />{tank && <rect x={-70} y={-40} width={36} height={104} rx={16} fill="#FF7A5C" />}<path d="M22 -20L66 -88" stroke={color} strokeWidth={22} /><circle cy={-84} r={38} fill="#E2A982" /><path d="M-6 -108H42V-70H-6Z" fill="#9BE7FF" /></g>;
const boat = <g transform="translate(560 0)" stroke="#14141A" strokeWidth={7} strokeLinejoin="round"><path d="M-190 -64H190L140 26H-140Z" fill="#D7322B" /><path d="M-60 -64V-150H70V-64Z" fill="#fff" /><path d="M-36 -128H8V-92H-36ZM24 -128H52V-92H24Z" fill="#7CC7EA" /></g>;
export default () => <Paper><Dive px={7} top={boat} deepest={380} stops={[{ at: 0, m: 6 }, { at: 0.5, m: 10 }, { at: 1.2, m: 40 }, { at: 1.6, m: 44 }, { at: 2.4, m: 212 }, { at: 2.8, m: 216 }, { at: 3.5, m: 316 }, { at: 4.5, m: 320 }]}
  marks={[{ m: 40, name: "hobby diver", draw: diver("#2F9E5B", true) }, { m: 214, name: "one breath", draw: diver("#E5383B") }, { m: 318, name: "with tanks", draw: diver("#5B4BD6", true) }]} /></Paper>;
