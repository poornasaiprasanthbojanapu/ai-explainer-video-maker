// Example for blob-lab. Change the words, drawings and times to fit your own line.
import React from "react";
import { BlobWorld, Kind, LiveGraph, Paper } from "./popular";

// The same numbers drive the beings and the graph. Give the rule behind them in the script; here: fast ones find more food and double, slow ones shrink.
const kinds: Kind[] = [{ name: "slow", color: "#4E9BB5", counts: [16, 15, 13, 10, 7, 4, 2] }, { name: "fast", color: "#D9365B", counts: [2, 4, 8, 14, 20, 25, 28] }];
export default () => <Paper color="#2E3639"><LiveGraph kinds={kinds} day={0.6} y={450} h={230} /><BlobWorld kinds={kinds} day={0.6} y={740} r={450} /></Paper>;
