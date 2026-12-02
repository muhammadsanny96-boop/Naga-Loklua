// Remotion Audio Integration — loads public/audio/mix.mp3 for Studio/Preview playback
// (Final production MP4 muxes lossless 48kHz mix.wav directly via FFmpeg for maximum fidelity)
import React from "react";
import { Audio, staticFile } from "remotion";

export const AudioManager: React.FC<{ muted?: boolean }> = ({ muted = false }) => {
  if (muted) return null;
  return <Audio src={staticFile("audio/mix.mp3")} volume={1.0} />;
};
