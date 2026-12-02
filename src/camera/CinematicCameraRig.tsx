/**
 * V5 CINEMATIC STAGE CAMERA RIG (Coordinated with 3D Gliding World Camera!)
 * Delivers genuine movie-grade camera motion on the 2D character + food stage:
 *  - Smooth dolly push-in / pull-out
 *  - Snappy elastic impact zoom-punches on key beat reveals
 *  - Subtle living handheld-cinematic tilt & sway
 *  - Optional rhythmic tremor (e.g. when fanning glowing charcoal fire!)
 *  - Strictly mathematically bounded so the 2D Stickman NEVER clips off-screen!
 */
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export type StageCameraMode =
  | "dolly_in"
  | "dolly_out"
  | "focus_food_pulse"
  | "energetic_grill"
  | "warm_sway";

export const CinematicCameraRig: React.FC<{
  durationFrames: number;
  mode?: StageCameraMode;
  punchFrames?: number[];
  children: React.ReactNode;
}> = ({ durationFrames, mode = "dolly_in", punchFrames = [], children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const p = Math.max(0, Math.min(1, frame / Math.max(1, durationFrames)));

  let zoom = 1.0;
  let panX = 0;
  let panY = 0;
  let tiltDeg = 0;

  if (mode === "dolly_in") {
    zoom = interpolate(p, [0, 1], [1.0, 1.055], { easing: Easing.inOut(Easing.sin) });
    panX = Math.sin(t * 0.7) * 9;
    panY = interpolate(p, [0, 1], [6, -10]);
    tiltDeg = Math.sin(t * 0.55) * 0.65;
  } else if (mode === "dolly_out") {
    zoom = interpolate(p, [0, 1], [1.06, 1.0], { easing: Easing.out(Easing.cubic) });
    panX = Math.sin(t * 0.5) * 7;
    panY = interpolate(p, [0, 1], [-8, 4]);
    tiltDeg = Math.sin(t * 0.45) * 0.5;
  } else if (mode === "focus_food_pulse") {
    zoom = 1.015 + Math.sin(p * Math.PI * 2) * 0.032;
    panX = Math.sin(t * 0.9) * 11;
    panY = Math.cos(t * 0.75) * 7;
    tiltDeg = Math.sin(t * 0.8) * 0.75;
  } else if (mode === "energetic_grill") {
    // Rhythmic heat-energy pulse synced with bamboo fanning!
    const gustShake = Math.sin(t * 14.4) * 2.2 * Math.max(0, Math.sin(t * 7.2));
    zoom = 1.01 + Math.sin(p * Math.PI) * 0.04;
    panX = Math.sin(t * 1.1) * 8 + gustShake;
    panY = Math.cos(t * 1.3) * 5 - Math.abs(gustShake) * 0.6;
    tiltDeg = Math.sin(t * 0.95) * 0.85 + gustShake * 0.12;
  } else {
    zoom = 1.01 + Math.sin(p * Math.PI) * 0.032;
    panX = Math.sin(t * 0.65) * 10;
    panY = Math.cos(t * 0.55) * 6;
    tiltDeg = Math.sin(t * 0.5) * 0.6;
  }

  // Snappy elastic impact zoom-punch on key beat transitions!
  let punchScale = 0;
  let punchTilt = 0;
  for (const pf of punchFrames) {
    const d = frame - pf;
    if (d >= 0 && d < 16) {
      const env = Math.sin((d / 16) * Math.PI) * Math.exp(-d * 0.14);
      punchScale += env * 0.068;
      punchTilt += Math.sin(d * 1.6) * env * 1.25;
    }
  }

  const finalScale = zoom + punchScale;
  const finalTilt = tiltDeg + punchTilt;

  return (
    <AbsoluteFill
      style={{
        transform: `translate(${panX}px, ${panY}px) scale(${finalScale}) rotate(${finalTilt}deg)`,
        // Centered right on Stickman + Food Stage so zooming NEVER clips the character on the left!
        transformOrigin: "44% 58%",
        zIndex: 12,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
