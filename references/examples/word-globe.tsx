// Example for word-globe. Change the words, drawings and times to fit your own line.
import React from "react";
import geo from "./art/countries.json";
import { Paper, Globe, WordRush } from "./popular";
import { ramp, useT } from "./styles";

// Roman ships fetched pepper from India's west coast and paid in gold.
export default () => {
  const t = useT();
  return <Paper color="#060A16">
    <Globe geo={geo} turn={[{ at: 0, lon: -30, lat: 24, r: 380 }, { at: 1.1, lon: 52, lat: 22, r: 450 }]}>{(at) => {
      const p = [[12.5, 41.9], [31, 30], [38, 20], [45, 12], [60, 13], [75.8, 11.2]].map((c) => at(c[0], c[1])), k = ramp(t, 1.2, 2.4);
      return <g><path d={"M" + p.map((c) => `${c.x} ${c.y}`).join("L")} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - k} fill="none" stroke="#FFE14D" strokeWidth={12} strokeLinejoin="round" strokeLinecap="round" opacity={k > 0 ? 1 : 0} />
        {[p[0], p[5]].map((c, i) => c.front && <circle key={i} cx={c.x} cy={c.y} r={17 + 5 * Math.sin(t * 7)} fill="#FF6B8B" stroke="#fff" strokeWidth={5} />)}</g>;
    }}</Globe>
    <WordRush words={[{ text: "2,000 years ago", x: 540, y: 250, at: 0, until: 1.2, size: 110 }, { text: "ships", x: 300, y: 260, at: 1.25 }, { text: "pepper", x: 770, y: 800, at: 1.7, size: 130 }, { text: "gold", x: 250, y: 500, at: 2.1, size: 140, color: "#FFE14D" }, { text: "silk?", x: 800, y: 330, at: 2.5 }, { text: "more pepper", x: 430, y: 920, at: 2.9, size: 120, color: "#7BFF8A" }]} />
  </Paper>;
};
