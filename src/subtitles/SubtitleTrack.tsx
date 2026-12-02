/**
 * ULTRA-CLEAN CINEMA SUBTITLES — NAGA LOKLUA V2
 * Clean bold lower-third typography directly over a subtle bottom atmospheric gradient
 * with crisp dark ink stroke + drop shadow + thin glowing accent rule (ZERO clunky grey pill boxes!).
 * Syncs millisecond-accurately to Edge-TTS WordBoundary timings in `src/subtitles/words.ts`.
 */
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { BODY_FONT } from "../typography/fonts";
import { SUBTITLE_CHUNKS } from "./words";

export const SubtitleTrack: React.FC<{ accentHex?: string }> = ({
  accentHex = "#F4C25C",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowSec = frame / fps;

  const activeChunk = SUBTITLE_CHUNKS.find(
    (c) => nowSec >= c.start - 0.05 && nowSec <= c.end + 0.11,
  );
  if (!activeChunk) return null;

  const alphaIn = interpolate(nowSec, [activeChunk.start - 0.05, activeChunk.start + 0.04], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const alphaOut = interpolate(nowSec, [activeChunk.end, activeChunk.end + 0.10], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = alphaIn * alphaOut;

  return (
    <div
      style={{
        position: "absolute",
        bottom: 188,
        left: 64,
        right: 64,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        opacity,
        pointerEvents: "none",
        zIndex: 52,
      }}
    >
      <div
        style={{
          maxWidth: 940,
          textAlign: "center",
          lineHeight: 1.24,
        }}
      >
        {activeChunk.words.map((wd, idx) => {
          const isCurrent = nowSec >= wd.s - 0.04 && nowSec <= wd.e + 0.07;
          const isSpoken = nowSec >= wd.s - 0.04;
          return (
            <span
              key={idx}
              style={{
                fontFamily: BODY_FONT,
                fontSize: 44,
                fontWeight: 900,
                letterSpacing: 0.8,
                textTransform: "uppercase",
                color: isCurrent ? accentHex : isSpoken ? "#FFFDF7" : "rgba(255, 250, 240, 0.86)",
                WebkitTextStroke: "2.2px rgba(8, 10, 14, 0.92)",
                paintOrder: "stroke fill",
                textShadow: "0 4px 16px rgba(0, 0, 0, 0.92), 0 1px 4px rgba(0, 0, 0, 0.98)",
                marginRight: idx < activeChunk.words.length - 1 ? 13 : 0,
                display: "inline-block",
                transform: isCurrent ? "scale(1.045)" : "scale(1)",
              }}
            >
              {wd.w}
            </span>
          );
        })}
      </div>
      {/* Minimalist cinema accent bar */}
      <div
        style={{
          width: 118,
          height: 4,
          borderRadius: 99,
          marginTop: 14,
          background: accentHex,
          boxShadow: `0 0 14px ${accentHex}`,
          opacity: 0.92,
        }}
      />
    </div>
  );
};
