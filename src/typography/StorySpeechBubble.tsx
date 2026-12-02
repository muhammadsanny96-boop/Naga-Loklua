/**
 * NAGA LOKLUA V14 — CINEMATIC STORYBOOK SPEECH BUBBLES WITH SYNCED TYPEWRITER REVEAL
 * Warm parchment comic/illustrated-book dialogue bubbles with thin painterly sepia ink borders,
 * curved pointing tails directed at the speaking character, gentle spring pop-in, subtle float,
 * zero-jitter letter-by-letter typewriter reveal synced 1:1 with Python storybook typing SFX,
 * and scene-adaptive atmospheric tinting (warm parchment, moonlit ivory, fiery urgent, soft whisper).
 */
import React, { useMemo } from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { BODY_FONT } from "./fonts";
import DIALOGUE_CUES from "../timeline/dialogueCues.json";

export type SpeechBubbleMood = "warm" | "cool" | "urgent" | "whisper";
export type SpeechTailDir = "bottom-left" | "bottom-center" | "bottom-right";

export type DialogueCueEntry = {
  id: string;
  sceneId: number;
  speaker: string;
  text: string;
  x: number;
  y: number;
  startRatio: number;
  endRatio: number;
  tail: SpeechTailDir;
  mood: SpeechBubbleMood;
  maxWidth: number;
  fontSize?: number;
  shake?: boolean;
  charsPerSec: number;
  popDelaySec: number;
  soundMode: "pop_and_type" | "pop_only";
  volume: number;
};

const CUE_MAP = new Map<string, DialogueCueEntry>(
  (DIALOGUE_CUES as DialogueCueEntry[]).map((c) => [c.id, c])
);

export type StorySpeechBubbleProps = {
  text: string;
  x: number;
  y: number;
  startFrame: number;
  endFrame: number;
  tail?: SpeechTailDir;
  mood?: SpeechBubbleMood;
  maxWidth?: number;
  fontSize?: number;
  shake?: boolean;
  zIndex?: number;
  /** Typewriter speed in characters per second (shared identically with Python SFX engine). */
  charsPerSec?: number;
  /** Delay after bubble pop before the first character types (in seconds). */
  popDelaySec?: number;
};

/**
 * Deterministic character reveal timeline (seconds relative to bubble startFrame).
 * Mirrors `compute_char_times()` in `audio_pipeline/build_naga_sfx_v2.py` identically
 * so visual typing and wooden/marimba dialogue SFX lock to the exact millisecond.
 */
export function computeCharTimes(text: string, charsPerSec: number, popDelaySec: number): number[] {
  const times: number[] = [];
  let t = popDelaySec;
  const baseDt = 1 / Math.max(1, charsPerSec);
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    times.push(t);
    if (ch === " ") {
      t += baseDt * 0.55;
    } else if (ch === ",") {
      t += baseDt * 2.0;
    } else if (ch === "." || ch === "!" || ch === "?") {
      const prevSame = i > 0 && text[i - 1] === ch;
      t += baseDt * (prevSame ? 1.15 : 1.75);
    } else {
      t += baseDt;
    }
  }
  return times;
}

const MOOD_STYLES: Record<
  SpeechBubbleMood,
  {
    bg: string;
    border: string;
    color: string;
    shadow: string;
    italic?: boolean;
  }
> = {
  warm: {
    bg: "linear-gradient(180deg, rgba(255, 250, 236, 0.95) 0%, rgba(246, 233, 206, 0.94) 100%)",
    border: "#3B2214",
    color: "#24130A",
    shadow: "0 10px 26px rgba(10, 6, 4, 0.48), 0 0 18px rgba(255, 206, 118, 0.24)",
  },
  cool: {
    bg: "linear-gradient(180deg, rgba(242, 248, 254, 0.93) 0%, rgba(218, 232, 244, 0.92) 100%)",
    border: "#1A2B3C",
    color: "#12202E",
    shadow: "0 10px 26px rgba(4, 10, 18, 0.54), 0 0 18px rgba(120, 210, 255, 0.22)",
  },
  urgent: {
    bg: "linear-gradient(180deg, rgba(255, 244, 224, 0.97) 0%, rgba(252, 222, 184, 0.96) 100%)",
    border: "#6E1D12",
    color: "#3B0E08",
    shadow: "0 10px 28px rgba(32, 6, 4, 0.58), 0 0 22px rgba(255, 132, 42, 0.42)",
  },
  whisper: {
    bg: "linear-gradient(180deg, rgba(246, 240, 230, 0.86) 0%, rgba(226, 216, 204, 0.84) 100%)",
    border: "rgba(52, 34, 24, 0.62)",
    color: "#2C1D16",
    shadow: "0 8px 20px rgba(6, 4, 4, 0.42)",
    italic: true,
  },
};

export const StorySpeechBubble: React.FC<StorySpeechBubbleProps> = ({
  text,
  x,
  y,
  startFrame,
  endFrame,
  tail = "bottom-center",
  mood = "warm",
  maxWidth = 370,
  fontSize = 25,
  shake = false,
  zIndex = 36,
  charsPerSec = 26,
  popDelaySec = 0.09,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const charTimes = useMemo(
    () => computeCharTimes(text, charsPerSec, popDelaySec),
    [text, charsPerSec, popDelaySec]
  );

  if (frame < startFrame || frame > endFrame) return null;

  const rel = frame - startFrame;
  const relSec = rel / fps;
  const dur = Math.max(12, endFrame - startFrame);
  const t = frame / fps;

  // Count characters revealed at this exact frame
  let visibleCount = 0;
  for (let i = 0; i < charTimes.length; i++) {
    if (relSec >= charTimes[i]) {
      visibleCount = i + 1;
    } else {
      break;
    }
  }
  const visibleText = text.slice(0, visibleCount);
  const hiddenText = text.slice(visibleCount);
  const isTyping = visibleCount > 0 && visibleCount < text.length;

  // Snappy organic storybook pop-in from tail origin
  const pop = spring({
    frame: rel,
    fps,
    config: { damping: 14, stiffness: 175, mass: 0.72 },
  });
  const fadeOut = interpolate(rel, [Math.max(6, dur - 14), dur], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.cubic),
  });

  // Tiny subtle rhythmic speech pulse while typing (stops cleanly once complete)
  const talkPulse = isTyping && mood !== "whisper" ? 1 + Math.abs(Math.sin(relSec * 22)) * 0.012 : 1;
  const scaleVal = (0.35 + pop * 0.65) * (0.94 + fadeOut * 0.06) * talkPulse;
  const alpha = Math.min(1, pop * 1.45) * fadeOut;

  // Gentle organic life float (or anxious curse tremble when `shake=true`)
  const floatY = Math.sin(t * 2.8 + x * 0.01) * 4.0;
  const shakeX = shake ? Math.sin(t * 36) * 3.2 : 0;
  const shakeY = shake ? Math.cos(t * 42) * 2.4 : 0;

  const st = MOOD_STYLES[mood];
  const tailFill =
    mood === "cool"
      ? "rgba(220, 234, 245, 0.93)"
      : mood === "urgent"
        ? "rgba(252, 224, 188, 0.96)"
        : mood === "whisper"
          ? "rgba(228, 218, 206, 0.85)"
          : "rgba(247, 235, 210, 0.94)";

  const tailLeftStyle =
    tail === "bottom-left"
      ? { left: 32 }
      : tail === "bottom-right"
        ? { right: 32 }
        : { left: "50%", marginLeft: -13 };

  const originX = tail === "bottom-left" ? "18%" : tail === "bottom-right" ? "82%" : "50%";

  return (
    <div
      style={{
        position: "absolute",
        left: x + shakeX,
        top: y + floatY + shakeY,
        transform: `translate(-50%, -100%) scale(${scaleVal.toFixed(4)})`,
        transformOrigin: `${originX} 100%`,
        opacity: alpha,
        pointerEvents: "none",
        zIndex,
      }}
    >
      <div
        style={{
          position: "relative",
          maxWidth,
          padding: mood === "whisper" && text.length <= 8 ? "10px 20px" : "13px 22px",
          borderRadius: 24,
          background: st.bg,
          border: `2.5px solid ${st.border}`,
          boxShadow: st.shadow,
          textAlign: "center",
        }}
      >
        {/* Subtle inner parchment rim highlight */}
        <div
          style={{
            position: "absolute",
            inset: 2,
            borderRadius: 21,
            border: "1px solid rgba(255, 255, 255, 0.45)",
            pointerEvents: "none",
          }}
        />
        {/* Zero-jitter typewriter text: hidden trailing characters preserve final box layout & wrapping */}
        <span
          style={{
            fontFamily: BODY_FONT,
            fontSize,
            fontWeight: mood === "urgent" ? 800 : 700,
            fontStyle: st.italic ? "italic" : "normal",
            lineHeight: 1.28,
            letterSpacing: 0.25,
            color: st.color,
            display: "inline-block",
          }}
        >
          {visibleText}
          {hiddenText.length > 0 && (
            <span style={{ opacity: 0, userSelect: "none" }}>{hiddenText}</span>
          )}
        </span>

        {/* Curved painterly pointing speech tail */}
        <svg
          width={26}
          height={20}
          viewBox="0 0 26 20"
          style={{
            position: "absolute",
            bottom: -18,
            ...tailLeftStyle,
            overflow: "visible",
          }}
        >
          <path
            d={
              tail === "bottom-left"
                ? "M 4 0 Q 2 11, -4 18 Q 10 14, 21 0 Z"
                : tail === "bottom-right"
                  ? "M 5 0 Q 16 14, 30 18 Q 24 11, 22 0 Z"
                  : "M 4 0 Q 9 11, 13 18 Q 17 11, 22 0 Z"
            }
            fill={tailFill}
            stroke={st.border}
            strokeWidth={2.5}
            strokeLinejoin="round"
          />
          {/* Mask top seam line cleanly into bubble bottom */}
          <line x1={3} y1={0} x2={23} y2={0} stroke={tailFill} strokeWidth={4} />
        </svg>
      </div>
    </div>
  );
};

/**
 * Renders a speech bubble strictly from the unified `dialogueCues.json` manifest so visual
 * typewriter timing stays sample-accurate with `audio_pipeline/build_naga_sfx_v2.py`.
 */
export const CueSpeechBubble: React.FC<{
  id: string;
  durationFrames: number;
  zIndex?: number;
}> = ({ id, durationFrames, zIndex }) => {
  const cue = CUE_MAP.get(id);
  if (!cue) return null;
  return (
    <StorySpeechBubble
      text={cue.text}
      x={cue.x}
      y={cue.y}
      startFrame={Math.round(durationFrames * cue.startRatio)}
      endFrame={Math.round(durationFrames * cue.endRatio)}
      tail={cue.tail}
      mood={cue.mood}
      maxWidth={cue.maxWidth}
      fontSize={cue.fontSize}
      shake={cue.shake}
      charsPerSec={cue.charsPerSec}
      popDelaySec={cue.popDelaySec}
      zIndex={zIndex}
    />
  );
};
