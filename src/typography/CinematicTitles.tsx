/**
 * ELEGANT CINEMATIC TYPOGRAPHY — NAGA LOKLUA V2
 * Clean, refined, unobtrusive film typography inspired by premium animated documentaries:
 *  - Subtle top-left chapter title header (fades in smoothly and exits cleanly so art breathes)
 *  - Dramatic full-frame opening & closing title card for Prolog (Scene 01) and Epilog (Scene 10)
 *  - ZERO comic stickers, ZERO floating boxes, ZERO PowerPoint clutter!
 */
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { BODY_FONT, DISPLAY_FONT } from "./fonts";

export const ChapterHeader: React.FC<{
  label: string;
  title: string;
  sub: string;
  accentColor: string;
  startFrame?: number;
  durationFrames?: number;
}> = ({ label, title, sub, accentColor, startFrame = 8, durationFrames = 135 }) => {
  const frame = useCurrentFrame();
  const rel = frame - startFrame;
  if (rel < 0 || rel > durationFrames) return null;

  const fadeIn = interpolate(rel, [0, 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const fadeOut = interpolate(rel, [durationFrames - 22, durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.cubic),
  });
  const slideX = interpolate(rel, [0, 22], [-28, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });

  return (
    <div
      style={{
        position: "absolute",
        top: 96,
        left: 62,
        right: 62,
        opacity: fadeIn * fadeOut,
        transform: `translateX(${slideX}px)`,
        pointerEvents: "none",
        zIndex: 42,
      }}
    >
      {/* Top eyebrow with tiny luminous dot */}
      <div style={{ display: "flex", alignItems: "center", gap: 11, marginBottom: 6 }}>
        <div
          style={{
            width: 10,
            height: 10,
            borderRadius: "50%",
            backgroundColor: accentColor,
            boxShadow: `0 0 12px ${accentColor}`,
          }}
        />
        <span
          style={{
            fontFamily: BODY_FONT,
            fontSize: 20,
            fontWeight: 700,
            letterSpacing: 3.4,
            color: accentColor,
            textTransform: "uppercase",
            textShadow: "0 2px 10px rgba(0, 0, 0, 0.85)",
          }}
        >
          {label}
        </span>
      </div>

      {/* Crisp cinematic serif title */}
      <div
        style={{
          fontFamily: DISPLAY_FONT,
          fontSize: 64,
          fontWeight: 900,
          lineHeight: 1.04,
          letterSpacing: 2.0,
          color: "#F8F5EE",
          textShadow: "0 4px 20px rgba(0, 0, 0, 0.88), 0 1px 4px rgba(0, 0, 0, 0.95)",
        }}
      >
        {title}
      </div>

      {/* Subtle thin metadata sub-line */}
      <div
        style={{
          fontFamily: BODY_FONT,
          fontSize: 21,
          fontWeight: 500,
          letterSpacing: 2.2,
          color: "rgba(240, 236, 226, 0.84)",
          textTransform: "uppercase",
          marginTop: 7,
          textShadow: "0 2px 12px rgba(0, 0, 0, 0.90)",
        }}
      >
        {sub}
      </div>
    </div>
  );
};

export const CinemaTitleReveal: React.FC<{
  eyebrow: string;
  mainTitle: string;
  subtitle: string;
  creditNote?: string;
  accentColor: string;
  startFrame: number;
  durationFrames: number;
  verticalPos?: string;
}> = ({ eyebrow, mainTitle, subtitle, creditNote, accentColor, startFrame, durationFrames, verticalPos = "26%" }) => {
  const frame = useCurrentFrame();
  const rel = frame - startFrame;
  if (rel < 0 || rel > durationFrames) return null;

  const alphaIn = interpolate(rel, [0, 24], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const alphaOut = interpolate(rel, [durationFrames - 26, durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.cubic),
  });
  const tracking = interpolate(rel, [0, durationFrames], [4.5, 9.5], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const lineW = interpolate(rel, [6, 36], [0, 220], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "flex-start",
        alignItems: "center",
        paddingTop: verticalPos,
        opacity: alphaIn * alphaOut,
        pointerEvents: "none",
        zIndex: 44,
      }}
    >
      <div style={{ textAlign: "center", padding: "0 60px" }}>
        <div
          style={{
            fontFamily: BODY_FONT,
            fontSize: 22,
            fontWeight: 700,
            letterSpacing: 5.5,
            color: accentColor,
            textTransform: "uppercase",
            textShadow: "0 2px 16px rgba(0, 0, 0, 0.95)",
            marginBottom: 14,
          }}
        >
          {eyebrow}
        </div>
        <div
          style={{
            fontFamily: DISPLAY_FONT,
            fontSize: 92,
            fontWeight: 900,
            letterSpacing: tracking,
            lineHeight: 1.02,
            color: "#FCF8EE",
            textShadow: "0 6px 32px rgba(0, 0, 0, 0.92), 0 0 42px rgba(255, 224, 130, 0.25)",
          }}
        >
          {mainTitle}
        </div>
        <div
          style={{
            width: lineW,
            height: 3,
            margin: "20px auto 16px",
            background: `linear-gradient(90deg, transparent, ${accentColor}, transparent)`,
          }}
        />
        <div
          style={{
            fontFamily: BODY_FONT,
            fontSize: 25,
            fontWeight: 600,
            letterSpacing: 3.2,
            color: "rgba(248, 243, 232, 0.92)",
            textTransform: "uppercase",
            textShadow: "0 3px 16px rgba(0, 0, 0, 0.95)",
          }}
        >
          {subtitle}
        </div>
        {creditNote && (
          <div
            style={{
              fontFamily: BODY_FONT,
              fontSize: 19,
              fontWeight: 500,
              letterSpacing: 0.7,
              lineHeight: 1.42,
              maxWidth: 820,
              margin: "16px auto 0",
              color: "rgba(238, 228, 206, 0.78)",
              textShadow: "0 2px 12px rgba(0, 0, 0, 0.94)",
            }}
          >
            {creditNote}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/** Subtle film vignette + optional subtle top/bottom cinema atmospheric gradient (never flattens colors) */
export const CinemaVignetteOverlay: React.FC<{ opacity?: number }> = ({ opacity = 0.36 }) => {
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 38 }}>
      <div
        style={{
          width,
          height,
          background: `radial-gradient(ellipse 76% 68% at 50% 48%, rgba(0,0,0,0) 46%, rgba(4, 8, 12, ${opacity}) 100%)`,
        }}
      />
      {/* Gentle bottom gradient purely for crisp subtitle legibility */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: 390,
          background: "linear-gradient(180deg, rgba(4,8,12,0) 0%, rgba(4,8,12,0.58) 58%, rgba(4,8,12,0.82) 100%)",
        }}
      />
      {/* Gentle top gradient purely for crisp chapter title legibility */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 0,
          height: 290,
          background: "linear-gradient(180deg, rgba(4,8,12,0.68) 0%, rgba(4,8,12,0.22) 55%, rgba(4,8,12,0) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};
