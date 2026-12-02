import type { RenderModeConfig } from "./render.preview.config";

export const FINAL_RENDER_CONFIG: RenderModeConfig = {
  mode: "final",
  compositionId: "NagaLokluaFinal",
  width: 1080,
  height: 1920,
  scale: 1.0,
  fps: 30,
  crf: 16,
  jpegQuality: 95,
  audioBitrate: "256k",
  chunkFrames: 360,
  defaultConcurrency: 2,
  fxDetail: 1.0,
  enableMsaa: true,
  outputName: "Naga_Loklua_FINAL_1080x1920.mp4",
};
