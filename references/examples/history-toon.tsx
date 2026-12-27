// Example for history-toon. Change the words, drawings and times to fit your own line.
import React from "react";
import geo from "./art/countries.json";
import { bounce, ramp, useT } from "./styles";
import { Alive, Bubble, countryShape, Paper, Say } from "./popular";

// 1867: the United States bought Alaska from Russia for 7.2 million dollars.
const usa = countryShape(geo, "United States of America", 350, "NAME"), russia = countryShape(geo, "Russia", 400, "NAME");
export default () => {
  const t = useT(), deal = t > 2.2;
  return <Paper color="#FFFFFF">
    <path d="M50 900H1030" stroke="#17171C" strokeWidth={8} strokeLinecap="round" />
    <Say text="1867" x={540} y={250} at={-1} size={170} color="#17171C" />
    <Alive x={265} y={690} r={115} reach={170} mood={deal ? "happy" : "sad"} talk={t < 1}><path d={russia} fill="#4C9F50" strokeWidth={8} /></Alive>
    <Alive x={810 + 300 * (1 - ramp(t, 0.5, 1.1))} y={690} r={110} reach={160} mood="happy" walk={t > 0.5 && t < 1.1} talk={t > 1.1 && t < 2}><path d={usa} fill="#3F7BD9" strokeWidth={8} /></Alive>
    <Bubble text="Alaska for sale!" x={330} y={420} w={470} h={120} to={[270, 550]} at={-0.3} until={1.2} size={52} />
    <Bubble text="$7.2 million?" x={760} y={420} w={420} h={120} to={[800, 560]} at={1.2} until={2.2} size={56} />
    {deal && <g transform={`translate(540 440) rotate(-7) scale(${bounce(t, 2.2)})`}><rect x={-250} y={-85} width={500} height={170} rx={18} fill="none" stroke="#D7322B" strokeWidth={16} /><text y={12} textAnchor="middle" dominantBaseline="central" fontSize={130} fontWeight={800} fill="#D7322B">SOLD</text></g>}
  </Paper>;
};
