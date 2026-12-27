// Example for stick-maths. Change the words, drawings and times to fit your own line.
import React from "react";
import { Art, bounce, ramp, useT } from "./styles";
import { Say, Stick } from "./popular";

// 1 + 3 + 5 = 9: each odd number completes a bigger square.
const rows = [{ n: 1, at: -1, c: "#FFB02E" }, { n: 2, at: 0.9, c: "#3EC1FF" }, { n: 3, at: 1.9, c: "#FF5470" }];
const G = 104;
export default () => {
  const t = useT(), X = (t: number) => 190 + 150 * ramp(t, 0.5, 1.0) + 130 * ramp(t, 1.5, 2.0);
  return <Art black>
    {rows.map((r) => Array.from({ length: r.n * 2 - 1 }, (_, i) => {
      const cx = i < r.n ? r.n - 1 : i - r.n, cy = i < r.n ? i : r.n - 1, p = bounce(t, r.at + i * 0.05);
      return <circle key={`${r.n}${i}`} cx={600 + cx * G + (1 - p) * -240} cy={760 - cy * G} r={40 * Math.min(1, p)} fill={r.c} />;
    }))}
    <Say text="1" x={270} y={250} at={-1} size={130} color="#FFB02E" /><Say text="+ 3" x={440} y={250} at={0.9} size={130} color="#3EC1FF" /><Say text="+ 5" x={650} y={250} at={1.9} size={130} color="#FF5470" />
    <Say text="= 3²" x={870} y={250} at={2.7} size={130} color="#fff" />
    <path d="M60 902H1020" stroke="#fff" strokeOpacity={0.25} strokeWidth={5} />
    <Stick x={X} y={897} s={0.95} color="#FFB02E" face="#000" mood="none" thick={17} acts={[{ at: 0, pose: "push" }, { at: 0.5, pose: "walk" }, { at: 1.0, pose: "push" }, { at: 1.5, pose: "walk" }, { at: 2.0, pose: "push" }, { at: 2.7, pose: "cheer" }]} />
  </Art>;
};
