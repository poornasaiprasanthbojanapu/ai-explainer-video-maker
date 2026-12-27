// Example for tape-mystery. Change the words, drawings and times to fit your own line.
import React from "react";
import { ramp, useT } from "./styles";
import { Paper, rnd, Tape, Typed } from "./popular";

// 15 August 1977: a radio telescope in Ohio heard a strong signal for 72 seconds. It was never heard again.
export default () => {
  const t = useT(), hit = ramp(t, 1.2, 1.5) * (0.6 + 0.4 * Math.sin(t * 30));
  return <Paper color="#050506"><Tape clock={8160} h={780}>
    <defs><linearGradient id="night" x2="0" y2="1"><stop stopColor="#0B1636" /><stop offset="1" stopColor="#5D4A6E" /></linearGradient></defs><rect width={1080} height={820} fill="url(#night)" />
    {Array.from({ length: 110 }, (_, i) => <circle key={i} cx={rnd(i) * 1080} cy={rnd(i + 200) * 600} r={1 + 3 * rnd(i + 90)} fill="#fff" opacity={0.4 + 0.6 * Math.abs(Math.sin(t * 2 + i))} />)}
    <path d="M440 600L380 760H570L500 600Z" fill="#39414D" />
    <path d="M0 690Q300 610 620 680T1080 640V820H0Z" fill="#0A0C12" /><g transform={`translate(470 560) rotate(${-24 + 5 * ramp(t, 0, 1.2)})`}><path d="M-210 -30A210 120 0 0 0 210 -30Z" fill="#C9D0D8" /><ellipse cy={-30} rx={210} ry={40} fill="#8D97A4" /><path d="M-130 -30L0 -190L130 -30M0 -190V-20" fill="none" stroke="#E6EBF0" strokeWidth={9} /><circle cy={-194} r={14} fill="#FF4A3D" /></g>
    <g opacity={hit}><path d="M900 150L415 395" stroke="#9BFFC4" strokeWidth={10} strokeDasharray="26 22" strokeDashoffset={-t * 300} /><circle cx={900} cy={150} r={26} fill="#E9FFF1" /></g>
  </Tape><Typed text="1977 · 72 seconds" x={430} y={370} at={1.4} size={74} color="#FFD23F" /></Paper>;
};
