// Helpers for a Remotion shot. A shot file default-exports a component: export default () => <Stage>...</Stage>
import React from "react";
import {
  AbsoluteFill, continueRender, delayRender, Easing, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";

// Our own fonts. Telugu and Kannada letters are always Anek; for English add fontFamily="Montserrat" (or "Poppins", "Anton", "Bebas Neue", "Anek Latin").
const FONTS: [string, string, string][] = [
  ["Anek Telugu", "AnekTelugu.ttf", "100 800"], ["Anek Kannada", "AnekKannada.ttf", "100 800"], ["Anek Latin", "AnekLatin.ttf", "100 800"],
  ["Montserrat", "Montserrat.ttf", "100 900"], ["Anton", "Anton.ttf", "100 900"], ["Bebas Neue", "BebasNeue.ttf", "100 900"],
  ["Poppins", "Poppins-SemiBold.ttf", "100 600"], ["Poppins", "Poppins-Bold.ttf", "700"], ["Poppins", "Poppins-ExtraBold.ttf", "800 900"],
];
export const INDIC = '"Anek Telugu", "Anek Kannada", sans-serif';
const wait = delayRender("fonts");
Promise.all(FONTS.map(([family, file, weight]) => new FontFace(family, `url(${staticFile(file)})`, { weight }).load().then((f) => (document.fonts as any).add(f))))
  .then(() => continueRender(wait));

export const C = {
  water: "#2FA8E0", heat: "#FF8A00", current: "#FFD23F", good: "#2ECC71", danger: "#E5383B",
  ink: "#0B1226", paper: "#F4F7FB", muted: "#8EA0BC",
};

/** 0 to 1 between two moments, in seconds, eased. */
export const useProgress = (from: number, to: number) => {
  const { fps } = useVideoConfig();
  return interpolate(useCurrentFrame() / fps, [from, to], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic),
  });
};

/** Springy 0 to 1, starting at a moment in seconds. */
export const usePop = (at = 0) => {
  const { fps } = useVideoConfig();
  return spring({ frame: useCurrentFrame() - at * fps, fps, config: { damping: 14, stiffness: 130 } });
};

/** Full-frame background with a slow drift, so that no frame is ever still. */
export const Stage: React.FC<React.PropsWithChildren<{ top?: string; bottom?: string }>> = ({
  top = "#1B3A73", bottom = C.ink, children,
}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{
      background: `radial-gradient(circle at ${50 + 12 * Math.sin(f / 50)}% ${30 + 6 * Math.cos(f / 60)}%, ${top}, ${bottom} 75%)`,
      fontFamily: INDIC, color: C.paper,
    }}>{children}</AbsoluteFill>
  );
};

/** A number that counts up. */
export const Count: React.FC<{ to: number; from?: number; start?: number; end?: number; unit?: string; size?: number; color?: string }> = ({
  to, from = 0, start = 0.1, end = 1.2, unit = "", size = 150, color = C.paper,
}) => (
  <div style={{ fontSize: size, fontWeight: 800, lineHeight: 1.25, color, fontVariantNumeric: "tabular-nums" }}>
    {Math.round(from + (to - from) * useProgress(start, end)).toLocaleString("en-IN")}
    <span style={{ fontSize: size * 0.4 }}> {unit}</span>
  </div>
);
