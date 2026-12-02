import React from "react";
import { Composition } from "remotion";
import { NagaLokluaMaster } from "./compositions/NagaLokluaMaster";
import { TOTAL_DURATION_SEC, TOTAL_FRAMES } from "./subtitles/words";
import { PREVIEW_RENDER_CONFIG } from "../config/render.preview.config";
import { FINAL_RENDER_CONFIG } from "../config/render.final.config";

const PREVIEW_FRAMES = Math.ceil(TOTAL_DURATION_SEC * PREVIEW_RENDER_CONFIG.fps);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id={FINAL_RENDER_CONFIG.compositionId}
      component={NagaLokluaMaster}
      durationInFrames={TOTAL_FRAMES}
      fps={FINAL_RENDER_CONFIG.fps}
      width={FINAL_RENDER_CONFIG.width}
      height={FINAL_RENDER_CONFIG.height}
      defaultProps={{
        fxDetail: FINAL_RENDER_CONFIG.fxDetail,
        muted: false,
      }}
    />

    <Composition
      id={PREVIEW_RENDER_CONFIG.compositionId}
      component={NagaLokluaMaster}
      durationInFrames={PREVIEW_FRAMES}
      fps={PREVIEW_RENDER_CONFIG.fps}
      width={PREVIEW_RENDER_CONFIG.width}
      height={PREVIEW_RENDER_CONFIG.height}
      defaultProps={{
        fxDetail: PREVIEW_RENDER_CONFIG.fxDetail,
        muted: false,
      }}
    />
  </>
);
