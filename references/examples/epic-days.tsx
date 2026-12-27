// Example for epic-days. Change the words, drawings and times to fit your own line.
import React from "react";
import { Art, ramp, useT } from "./styles";
import { Embers, GoldTitle, HeroCards } from "./popular";

// Commanders of the Kaurava army: Bhishma for ten days, Drona for five, Karna for two. Own silhouettes, no film or poster pictures.
const Warrior: React.FC<{ beard?: boolean; bow?: boolean; sun?: boolean }> = ({ beard, bow, sun }) => <g fill="#2B0D05">
  {sun && <g stroke="#FFD970" strokeWidth={9}>{Array.from({ length: 14 }, (_, i) => <path key={i} d="M0 -126V-160" transform={`translate(0 -50) rotate(${(i * 360) / 14})`} />)}</g>}
  <path d="M-130 190Q-126 52 -44 40L-26 14H26L44 40Q126 52 130 190Z" /><path d="M-100 82Q0 150 100 82L92 112Q0 178 -92 112Z" fill="#C9761B" /><ellipse cy={-36} rx={47} ry={58} /><path d="M-54 -58L-62 -116L-30 -92L0 -156L30 -92L62 -116L54 -58Q0 -80 -54 -58Z" fill="#C9761B" />
  {beard && <path d="M-44 -30Q-48 60 0 92Q48 60 44 -30Q0 6 -44 -30Z" fill="#E9DFC9" />}{bow && <g fill="none" stroke="#C9761B" strokeWidth={11}><path d="M104 -150Q176 0 104 150" /><path d="M104 -150V150" strokeWidth={4} /></g>}</g>;
export default () => {
  const t = useT(), o = 1 - ramp(t, 1.15, 1.4);
  return <Art from="#5A1B08" to="#1C0B04"><circle cx={540} cy={560} r={520} fill="#F08A24" opacity={0.18} /><Embers />
    <g opacity={o}><GoldTitle text="కురుక్షేత్రం" sub="18 రోజుల యుద్ధం" y={520} size={170} at={-0.4} /></g>
    <HeroCards y={580} cards={[{ name: "భీష్ముడు", at: 1.2, fall: 2.5, draw: <Warrior beard bow /> }, { name: "ద్రోణుడు", at: 1.35, fall: 3.1, draw: <Warrior beard /> }, { name: "కర్ణుడు", at: 1.5, draw: <Warrior sun bow /> }]} />
  </Art>;
};
