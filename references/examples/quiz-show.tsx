// Example for quiz-show. Change the words, drawings and times to fit your own line.
import React from "react";
import { Art } from "./styles";
import { Quiz } from "./popular";

export default () => <Art from="#3A1290" to="#12063C">
  <Quiz n={7} ask="మూడు గుండెలు ఉన్న జీవి ఏది?" answers={["గుర్రం", "ఆక్టోపస్", "పులి", "తాబేలు"]} right={1} at={0.2} think={[1.2, 3]} y={300}
    art={<g><path d="M-70 40Q-100 -90 0 -92Q100 -90 70 40Q110 70 96 96M-70 40Q-110 70 -96 96M-36 46Q-52 84 -34 102M36 46Q52 84 34 102M0 48V104" fill="none" stroke="#FF6F91" strokeWidth={24} strokeLinecap="round" /><path d="M-76 44Q-104 -92 0 -96Q104 -92 76 44Z" fill="#FF6F91" /><circle cx={-28} cy={-14} r={19} fill="#fff" /><circle cx={28} cy={-14} r={19} fill="#fff" /><circle cx={-24} cy={-11} r={9} /><circle cx={32} cy={-11} r={9} /></g>} />
</Art>;
