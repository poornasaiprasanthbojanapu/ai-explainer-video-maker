// Example for whiteboard. Change the words, drawings and times to fit your own line.
import React from "react";
import { Paper, Sketch, Write } from "./popular";

const ray = (a: number) => `M${300 + 125 * Math.cos(a)} ${470 + 125 * Math.sin(a)}L${300 + 175 * Math.cos(a)} ${470 + 175 * Math.sin(a)}`;
export default () => <Paper color="#F7F7F4">
  <Sketch strokes={[
    { d: "M390 470A90 90 0 1 1 210 470A90 90 0 1 1 390 470Z", at: -0.35, to: 0.3, fill: "#FFD84A" },
    { d: [0, 0.8, 1.6, 2.4, 3.2, 4, 4.8, 5.6].map(ray).join(""), at: 0.35, to: 0.7, color: "#E08A00" },
    { d: "M430 520L640 640L588 640M640 640L614 594", at: 0.9, to: 1.2, color: "#D8392F", width: 12 },
    { d: "M640 900Q640 780 700 700Q640 640 690 600Q700 540 770 560Q830 510 880 570Q950 580 930 650Q960 700 890 716Q880 800 900 900Z", at: 1.25, to: 1.9, fill: "#A7DDB5" },
    { d: "M770 900V720M770 800L720 750M770 780L830 730", at: 1.95, to: 2.2, color: "#7A4A25", width: 16 },
    { d: "M120 902H1000", at: 2.25, to: 2.45 },
  ]} />
  <Write text="Leaves cook with light" x={540} y={196} at={2.55} to={3.4} size={84} color="#2F7FD6" />
</Paper>;
