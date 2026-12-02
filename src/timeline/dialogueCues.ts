import rawCues from "./dialogueCues.json";
import type { SpeechBubbleMood, SpeechTailDir } from "../typography/StorySpeechBubble";

export type DialogueSpeaker = "warga" | "abah" | "uma" | "anak" | "anak_sad" | "anak_whisper" | "sleep";
export type DialogueSoundMode = "pop_and_type" | "pop_only";

export type DialogueCue = {
  id: string;
  sceneId: number;
  speaker: DialogueSpeaker;
  text: string;
  x: number;
  y: number;
  startRatio: number;
  endRatio: number;
  tail: SpeechTailDir;
  mood: SpeechBubbleMood;
  fontSize?: number;
  maxWidth: number;
  shake?: boolean;
  charsPerSec: number;
  popDelaySec: number;
  soundMode: DialogueSoundMode;
  volume: number;
};

export const DIALOGUE_CUES: DialogueCue[] = rawCues as DialogueCue[];

export const DIALOGUE_CUE_MAP: Record<string, DialogueCue> = Object.fromEntries(
  DIALOGUE_CUES.map((c) => [c.id, c])
);

/**
 * Computes the exact reveal timestamp (in seconds relative to bubble startFrame)
 * for every character in `text`. Shared identically with Python `build_naga_sfx_v2.py`
 * so visual typewriter reveal and storybook typing audio blips are sample-accurate.
 */
export function computeCharRevealTimes(
  text: string,
  charsPerSec: number,
  popDelaySec: number
): number[] {
  const times: number[] = [];
  let cursor = popDelaySec;
  const baseDt = 1.0 / Math.max(4, charsPerSec);
  for (let i = 0; i < text.length; i++) {
    times.push(cursor);
    const ch = text[i];
    const prev = i > 0 ? text[i - 1] : "";
    if (ch === " ") {
      cursor += baseDt * 0.55;
    } else if (ch === ",") {
      cursor += baseDt * 2.0;
    } else if (ch === "." || ch === "!" || ch === "?") {
      cursor += prev === ch ? baseDt * 1.15 : baseDt * 1.6;
    } else {
      cursor += baseDt;
    }
  }
  return times;
}
