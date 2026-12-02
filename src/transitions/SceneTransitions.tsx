// Upgraded Dynamic Cinema Transitions — Whip-Pan Blur, Zoom-Burst, Steam Curtain, Ember Flash, Golden Flare
import React from "react";
import { AbsoluteFill, Easing, interpolate } from "remotion";

export type TransitionKind =
  | "whip_pan"
  | "zoom_burst"
  | "ember_flash"
  | "steam_veil"
  | "golden_bloom"
  | "warm_dissolve";

export const SceneTransitionOverlay: React.FC<{
  kind: TransitionKind;
  progress: number; // 0..1 centered around cut (peak at 0.5)
}> = ({ kind, progress }) => {
  if (progress <= 0 || progress >= 1) return null;
  const bell = Math.sin(progress * Math.PI);
  const smoothBell = Easing.inOut(Easing.sin)(bell);

  if (kind === "whip_pan") {
    const xShift = interpolate(progress, [0, 1], [1200, -1200], { easing: Easing.inOut(Easing.cubic) });
    return (
      <AbsoluteFill style={{ pointerEvents: "none", zIndex: 48, overflow: "hidden" }}>
        <div
          style={{
            position: "absolute",
            inset: -120,
            transform: `translateX(${xShift}px) skewX(-12deg)`,
            opacity: smoothBell * 0.94,
            background:
              "linear-gradient(90deg, rgba(255,234,178,0) 0%, rgba(255,212,118,0.85) 35%, rgba(28,22,14,0.92) 52%, rgba(255,212,118,0.75) 68%, rgba(255,234,178,0) 100%)",
            filter: "blur(26px)",
          }}
        />
      </AbsoluteFill>
    );
  }

  if (kind === "zoom_burst") {
    const sc = interpolate(progress, [0, 0.5, 1], [0.4, 1.5, 2.4]);
    return (
      <AbsoluteFill style={{ pointerEvents: "none", zIndex: 48, overflow: "hidden" }}>
        <div
          style={{
            position: "absolute",
            inset: -200,
            transform: `scale(${sc})`,
            opacity: smoothBell * 0.88,
            background:
              "radial-gradient(circle at 50% 50%, rgba(255, 248, 226, 0.98) 0%, rgba(242, 186, 78, 0.75) 45%, rgba(62, 118, 66, 0) 78%)",
            filter: "blur(30px)",
          }}
        />
      </AbsoluteFill>
    );
  }

  if (kind === "steam_veil") {
    const yShift = interpolate(progress, [0, 1], [1000, -1000]);
    return (
      <AbsoluteFill style={{ pointerEvents: "none", zIndex: 48, overflow: "hidden" }}>
        <div
          style={{
            position: "absolute",
            left: -200,
            right: -200,
            top: -320,
            bottom: -320,
            transform: `translateY(${yShift}px)`,
            opacity: smoothBell * 0.98,
            background:
              "radial-gradient(ellipse 95% 60% at 50% 50%, rgba(255, 251, 240, 0.99) 0%, rgba(248, 232, 198, 0.86) 52%, rgba(248, 232, 198, 0) 85%)",
            filter: "blur(44px)",
          }}
        />
      </AbsoluteFill>
    );
  }

  if (kind === "ember_flash") {
    return (
      <AbsoluteFill
        style={{
          pointerEvents: "none",
          zIndex: 48,
          opacity: smoothBell * 0.92,
          background:
            "radial-gradient(circle at 50% 60%, rgba(255, 218, 118, 0.98) 0%, rgba(242, 102, 24, 0.82) 48%, rgba(64, 24, 10, 0.15) 88%)",
          mixBlendMode: "screen",
        }}
      />
    );
  }

  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        zIndex: 48,
        opacity: smoothBell * 0.84,
        background:
          "radial-gradient(circle at 50% 45%, rgba(255, 246, 218, 0.96) 0%, rgba(242, 196, 98, 0.68) 54%, rgba(242, 196, 98, 0) 92%)",
      }}
    />
  );
};
