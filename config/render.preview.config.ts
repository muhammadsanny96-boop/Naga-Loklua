export type RenderModeConfig = {
  mode: "preview" | "final";
  compositionId: string;
  width: number;
  height: number;
  scale: number;
  fps: number;
  crf: number;
  jpegQuality: number;
  audioBitrate: string;
  chunkFrames: number;
  defaultConcurrency: number;
  fxDetail: number;
  enableMsaa: boolean;
  outputName: string;
};

export const PREVIEW_RENDER_CONFIG: RenderModeConfig = {
  mode: "preview",
  compositionId: "NagaLokluaPreview",
  width: 1080,
  height: 1920,
  scale: 0.5,
  fps: 24,
  crf: 24,
  jpegQuality: 85,
  audioBitrate: "160k",
  chunkFrames: 360,
  defaultConcurrency: 2,
  fxDetail: 0.65,
  enableMsaa: false,
  outputName: "Naga_Loklua_PREVIEW_540x960.mp4",
};
