// Example for paper-docu. Change the words, drawings and times to fit your own line.
import React from "react";
import { Cutout, NewsPage, Paper } from "./popular";

export default () => <Paper color="#D9D2C3" grain="#8C8473" dark>
  <NewsPage name="THE MORNING PAGE" date="21 July 1969" head={["Two men walk", "on the Moon", "and look back"]} mark="on the Moon" markAt={0.6} y={590} w={900} />
  <Cutout x={800} y={720} at={1.3} from={[420, 200]} tilt={9}><g strokeLinejoin="round"><path d="M-40 190L-96 270V120L-52 60ZM40 190L96 270V120L52 60Z" fill="#E4483A" /><path d="M0 -250C62 -170 66 40 44 200H-44C-66 40 -62 -170 0 -250Z" fill="#F4F1EA" /><path d="M0 -250C28 -214 44 -160 52 -100H-52C-44 -160 -28 -214 0 -250Z" fill="#E4483A" /><circle cy={-30} r={30} fill="#3D5AFE" stroke="#1E1B18" strokeWidth={10} /><path d="M-30 204H30L0 330Z" fill="#FFB02E" /></g></Cutout>
</Paper>;
