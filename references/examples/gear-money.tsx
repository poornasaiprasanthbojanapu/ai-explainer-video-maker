// Example for gear-money. Change the words, drawings and times to fit your own line.
import React from "react";
import { ramp, useT } from "./styles";
import { Chart, Gear, Paper } from "./popular";

// Two wheels fit when their centres are (teeth + teeth) x 8.6 apart and they turn with opposite speed.
export default () => {
  const t = useT(), off = ramp(t, 1.9, 2.4), v = 5;
  return <Paper color="#0C1730" grain="#F3EBD3" dark>
    <g opacity={1 - off} transform={`translate(0 ${-120 * off})`}>
      <Gear x={330} y={420} teeth={28} word="MONEY" speed={v} color="#F2B84B" /><Gear x={730} y={420} teeth={18} word="PRICE" speed={-v} phase={0.5} />
      <Gear x={730} y={752} teeth={20} word="WAGES" speed={v} phase={0.5} at={0.1} /><Gear x={394} y={828} teeth={20} word="SHOPS" speed={-v} at={0.35} />
    </g>
    <g opacity={ramp(t, 2.25, 2.5)}><Chart y={880} h={560} across="years" lines={[{ points: [[0, 0.08], [0.3, 0.16], [0.6, 0.42], [1, 0.95]], color: "#E5695B", at: 2.2, to: 3.6, name: "PRICE" }, { points: [[0, 0.08], [0.5, 0.2], [1, 0.42]], color: "#6FC3F2", at: 2.2, to: 3.6, name: "WAGES" }]} /></g>
  </Paper>;
};
