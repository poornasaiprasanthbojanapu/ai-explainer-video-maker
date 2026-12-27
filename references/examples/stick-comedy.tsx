// Example for stick-comedy. Change the words, drawings and times to fit your own line.
import React from "react";
import { ramp, useT } from "./styles";
import { Bubble, Paper, Say, Stick } from "./popular";

const Clock: React.FC = () => {
  const t = useT(), turn = 30 + 330 * ramp(t, 1.5, 2.3), ring = t < 1.2 ? 9 * Math.sin(t * 60) : 0;
  return <g transform={`translate(830 690) rotate(${ring})`} stroke="#17171C" strokeWidth={10} strokeLinecap="round"><path d="M-70 100l-24 34M70 100l24 34" /><path d="M-104 -84A44 44 0 0 1 -40 -124ZM104 -84A44 44 0 0 0 40 -124Z" fill="#E0312F" strokeLinejoin="round" />
    <circle r={118} fill="#fff" /><path d="M0 0V-84" transform={`rotate(${turn})`} /><path d="M0 0V-54" transform={`rotate(${210 + turn / 12})`} /><circle r={8} fill="#17171C" /></g>;
};
export default () => <Paper color="#FFFFFF">
  <path d="M60 902H1020" stroke="#17171C" strokeWidth={8} strokeLinecap="round" />
  <path d="M740 902V826H1000V902" fill="#D9A066" stroke="#17171C" strokeWidth={8} strokeLinejoin="round" />
  <Clock />
  <Stick x={270} y={897} s={1.35} mood={useT() < 1.6 ? "smug" : "shock"} talk={useT() < 1.3} acts={[{ at: 0, pose: "stand" }, { at: 0.3, pose: "point" }, { at: 1.6, pose: "fear" }, { at: 2.9, pose: "shrug" }]}
    hair={<path d="M-60 -22Q-70 -76 -34 -70Q-26 -104 2 -76Q34 -104 38 -66Q70 -66 60 -20Q30 -52 -4 -44Q-36 -46 -60 -22Z" fill="#17171C" strokeWidth={4} />} />
  <Bubble size={62} text="Just five more minutes" x={690} y={290} w={520} h={200} to={[380, 420]} at={-0.3} until={1.6} />
  <Say text="1 HOUR" x={720} y={240} at={2.2} size={130} color="#E0312F" tilt={-3} /><Say text="LATER" x={730} y={375} at={2.35} size={130} color="#E0312F" tilt={-3} />
</Paper>;
