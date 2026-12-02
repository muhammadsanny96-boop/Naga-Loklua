/**
 * NAGA LOKLUA V2 — CINEMATIC FOREGROUND ENVIRONMENTAL DEPTH PROPS
 * Provides natural foreground framing (depth layers) WITHOUT any PowerPoint cards or comic clutter:
 *   - ForegroundRiverReeds: Dark atmospheric tropical ferns/reeds framing bottom corners for cinematic parallax
 *   - ForegroundWoodenJetty: Weathered Kalimantan ulin wood riverside jetty (Batang / Dermaga Amandit)
 *   - IndoorTikarFloor: Woven pandan floor mat & warm firelight reflection for Scene 04 stilt house interior
 *   - SubtleBloodProphecyWhisper: Minimalist, atmospheric translucent typography whisper for Scene 07 oath
 */
import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { BODY_FONT, DISPLAY_FONT } from "../typography/fonts";

export const ForegroundRiverReeds: React.FC<{
  darkSilhouette?: boolean;
  crimsonTint?: number;
}> = ({ darkSilhouette = true, crimsonTint = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const sway = Math.sin(t * 1.4) * 8;
  const fillCol =
    crimsonTint > 0.2
      ? "#240E10"
      : darkSilhouette
        ? "#0A171C"
        : "#1C3B28";

  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", zIndex: 34 }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ overflow: "visible" }}>
        {/* Left foreground tropical river grass & palm fronds silhouette */}
        <g transform={`translate(-10, 1920) rotate(${sway * 0.25})`}>
          <path d="M 0 0 Q 25 -210, 120 -340 Q 75 -165, 50 0 Z" fill={fillCol} opacity={0.82} />
          <path d="M 35 0 Q 95 -180, 210 -275 Q 130 -130, 85 0 Z" fill={fillCol} opacity={0.72} />
          <path d="M -20 0 Q 10 -150, 70 -240 Q 35 -110, 20 0 Z" fill={fillCol} opacity={0.90} />
        </g>
        {/* Right foreground tropical river grass & reeds silhouette */}
        <g transform={`translate(1090, 1920) rotate(${-sway * 0.25})`}>
          <path d="M 0 0 Q -25 -220, -135 -355 Q -80 -170, -52 0 Z" fill={fillCol} opacity={0.82} />
          <path d="M -38 0 Q -105 -175, -225 -265 Q -135 -125, -90 0 Z" fill={fillCol} opacity={0.70} />
          <path d="M 20 0 Q -12 -145, -75 -230 Q -35 -105, -22 0 Z" fill={fillCol} opacity={0.90} />
        </g>
      </svg>
    </div>
  );
};

export const ForegroundWoodenJetty: React.FC<{
  top?: number;
  mood?: "day" | "twilight" | "night" | "crimson";
}> = ({ top = 1525, mood = "night" }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const plankBg =
    mood === "day"
      ? "linear-gradient(180deg, #7C5232 0%, #583820 38%, #2E1B0E 100%)"
      : mood === "twilight"
        ? "linear-gradient(180deg, #563728 0%, #38221A 42%, #1A100C 100%)"
        : mood === "crimson"
          ? "linear-gradient(180deg, #4C1E1C 0%, #2C1010 42%, #140808 100%)"
          : "linear-gradient(180deg, #3D2B22 0%, #241914 42%, #110C0A 100%)";

  const rippleStroke =
    mood === "crimson"
      ? "rgba(255, 88, 80, 0.72)"
      : mood === "day"
        ? "rgba(255, 244, 206, 0.72)"
        : "rgba(130, 232, 250, 0.56)";

  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", zIndex: 24 }}>
      <svg
        width={1080}
        height={240}
        viewBox="0 0 1080 240"
        style={{ position: "absolute", left: 0, top: top - 56, overflow: "visible" }}
      >
        <path
          d={`M 20 56 Q 290 ${78 + Math.sin(t * 2.8) * 7}, 540 62 T 1060 54`}
          fill="none"
          stroke={rippleStroke}
          strokeWidth={4.5}
          strokeLinecap="round"
        />
      </svg>
      <div
        style={{
          position: "absolute",
          left: -20,
          right: -20,
          top,
          bottom: 0,
          background: plankBg,
          borderTop: "5px solid #120B08",
          boxShadow: "0 -14px 34px rgba(0, 0, 0, 0.52)",
        }}
      >
        <div style={{ position: "absolute", top: 68, left: 0, right: 0, height: 2.5, background: "rgba(10,6,4,0.38)" }} />
        <div style={{ position: "absolute", top: 152, left: 0, right: 0, height: 2.5, background: "rgba(10,6,4,0.38)" }} />
      </div>
    </div>
  );
};

export const IndoorTikarFloor: React.FC<{ top?: number }> = ({ top = 1495 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const flicker = 0.75 + 0.25 * Math.sin((frame / fps) * 11.0);

  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", zIndex: 23 }}>
      {/* Warm firelight floor glow */}
      <div
        style={{
          position: "absolute",
          left: -20,
          right: -20,
          top,
          bottom: 0,
          background: "linear-gradient(180deg, #52301A 0%, #361E10 42%, #180C06 100%)",
          borderTop: "5px solid #180D08",
          boxShadow: `0 -18px 46px rgba(255, 118, 32, ${0.32 * flicker})`,
        }}
      >
        {/* Woven Banjar pandan tikar floor mat */}
        <div
          style={{
            position: "absolute",
            left: 85,
            right: 260,
            top: 24,
            height: 175,
            borderRadius: 12,
            background:
              "repeating-linear-gradient(45deg, #8F6438 0px, #8F6438 14px, #7A522C 14px, #7A522C 28px)",
            border: "4px solid #3B2212",
            opacity: 0.78,
          }}
        />
      </div>
    </div>
  );
};

/** Minimalist atmospheric prophecy whisper (NO clunky opaque boxes!) for Scene 07 */
export const SubtleBloodProphecyWhisper: React.FC<{
  startFrame: number;
  durationFrames: number;
}> = ({ startFrame, durationFrames }) => {
  const frame = useCurrentFrame();
  const rel = frame - startFrame;
  if (rel < 0 || rel > durationFrames) return null;

  const alphaIn = interpolate(rel, [0, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const alphaOut = interpolate(rel, [durationFrames - 22, durationFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <div
      style={{
        position: "absolute",
        top: 410,
        left: 60,
        right: 60,
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        opacity: alphaIn * alphaOut,
        pointerEvents: "none",
        zIndex: 36,
      }}
    >
      {/* Left minimal ethereal text: DARAH BIRU */}
      <div style={{ textAlign: "left" }}>
        <div
          style={{
            fontFamily: DISPLAY_FONT,
            fontSize: 40,
            fontWeight: 900,
            color: "#6EEFFF",
            letterSpacing: 2.0,
            textShadow: "0 0 26px rgba(60, 224, 255, 0.85), 0 4px 14px rgba(0,0,0,0.92)",
          }}
        >
          DARAH BIRU
        </div>
        <div
          style={{
            fontFamily: BODY_FONT,
            fontSize: 21,
            fontWeight: 700,
            color: "#D8F9FF",
            letterSpacing: 1.5,
            textTransform: "uppercase",
            textShadow: "0 2px 10px rgba(0,0,0,0.95)",
          }}
        >
          Naga Asli Kalah
        </div>
      </div>

      {/* Right minimal ethereal text: DARAH MERAH */}
      <div style={{ textAlign: "right" }}>
        <div
          style={{
            fontFamily: DISPLAY_FONT,
            fontSize: 40,
            fontWeight: 900,
            color: "#FF6E66",
            letterSpacing: 2.0,
            textShadow: "0 0 26px rgba(255, 68, 60, 0.85), 0 4px 14px rgba(0,0,0,0.92)",
          }}
        >
          DARAH MERAH
        </div>
        <div
          style={{
            fontFamily: BODY_FONT,
            fontSize: 21,
            fontWeight: 700,
            color: "#FFE2DE",
            letterSpacing: 1.5,
            textTransform: "uppercase",
            textShadow: "0 2px 10px rgba(0,0,0,0.95)",
          }}
        >
          Pasangan Naga Kalah
        </div>
      </div>
    </div>
  );
};
