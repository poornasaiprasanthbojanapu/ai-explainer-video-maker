// Example for dark-tech. Change the words, drawings and times to fit your own line.
import React from "react";
import { CodeWindow, Paper, Say, Scribble, Tile } from "./popular";

const lock = <g><path d="M-30 -8V-30a30 30 0 0 1 60 0V-8" fill="none" stroke="#fff" strokeWidth={13} /><rect x={-44} y={-10} width={88} height={64} rx={12} fill="#fff" /></g>;
export default () => <Paper color="#0B0E16">
  <CodeWindow y={440} title="login" at={0.1} speed={26} lines={[{ text: "password: 123456", color: "#FBBF24" }, { text: "checking...", color: "#7C89A6" }, { text: "cracked in 0 s", color: "#FF4D5E" }]} />
  <Scribble from={[880, 720]} to={[650, 400]} bend={70} at={1.0} /><Say text="REALLY?" x={830} y={780} at={1.25} size={104} color="#FF4D5E" tilt={-6} />
  <Tile x={210} y={760} color="#3B82F6" name="mail" at={1.5} cross={2.2}>{lock}</Tile><Tile x={440} y={760} color="#34D399" name="bank" at={1.65} cross={2.5}>{lock}</Tile>
</Paper>;
