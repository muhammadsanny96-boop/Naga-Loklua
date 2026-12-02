/**
 * NAGA LOKLUA V3 — PERSISTENT THREE.JS PAINTERLY 2.5D/3D WORLDS + LIVING GLSL DRAGONS + VOLUMETRIC VFX
 */
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import {
  FireEmbersFX,
  FloatingDustMotes,
  HeatDistortionShimmer,
  RisingSteamPlumes,
  VolumetricLightShafts,
} from "./effects/AtmosphericFX";
import { PainterlyWorldsV3 } from "./PainterlyWorldsV3";
import { SCENE_PALETTES } from "../timeline/palettes";

const GL_CONFIG = {
  alpha: false,
  antialias: true,
  stencil: false,
  powerPreference: "high-performance" as const,
};
const CAM_CONFIG = {
  position: [0, 0, 8.4] as [number, number, number],
  fov: 50,
  near: 0.1,
  far: 80,
};
const STAGE_STYLE = { background: "#05111A" };

export const MasterThreeVfxLayer: React.FC<{
  sceneId: number;
  sceneProgress: number;
  redBloodBlend?: number;
  fxDetail?: number;
}> = ({ sceneId, sceneProgress, redBloodBlend = 0, fxDetail = 1.0 }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;

  const pal = SCENE_PALETTES[sceneId] ?? SCENE_PALETTES[1];
  const showFireEmbers = sceneId === 4 || sceneId === 5 || sceneId === 8;

  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 2 }}>
      <ThreeCanvas
        width={width}
        height={height}
        gl={GL_CONFIG}
        camera={CAM_CONFIG}
        style={STAGE_STYLE}
      >
        <PainterlyWorldsV3
          sceneId={sceneId}
          sceneProgress={sceneProgress}
          timeSec={t}
          redBloodBlend={redBloodBlend}
        />

        {/* Volumetric Sunbeams / Moonbeams / Dawn Shafts */}
        <VolumetricLightShafts
          timeSec={t}
          color={pal.keyLight}
          opacity={sceneId === 2 || sceneId === 10 ? 0.24 : sceneId === 4 ? 0.16 : 0.18}
          position={[1.4, 4.2, -2.6]}
          count={5}
        />

        {/* Atmospheric Bioluminescent Spores / Golden Dust Motes / Rain Sparks */}
        <FloatingDustMotes
          timeSec={t}
          count={Math.max(20, Math.round(44 * fxDetail))}
          color={pal.accentHex}
          radius={5.8}
          opacity={0.78}
        />

        {/* Hearth Steam / River Mist Plumes */}
        <RisingSteamPlumes
          timeSec={t}
          origin={sceneId === 4 ? [1.7, -1.5, -2.5] : [0.0, -2.2, -3.0]}
          count={Math.max(10, Math.round(18 * fxDetail))}
          spread={sceneId === 4 ? 0.75 : 2.8}
          height={sceneId === 4 ? 3.2 : 3.6}
          color={sceneId === 9 && redBloodBlend > 0.25 ? "#FF8C88" : "#DDF6FF"}
          opacity={sceneId === 4 ? 0.36 : 0.24}
          scaleBase={sceneId === 4 ? 1.0 : 1.7}
        />

        {showFireEmbers && (
          <>
            <FireEmbersFX
              timeSec={t}
              origin={sceneId === 4 ? [1.7, -2.0, -2.4] : [0.0, -2.2, -2.6]}
              count={Math.max(24, Math.round(58 * fxDetail))}
              spread={sceneId === 4 ? 2.0 : 4.8}
              height={sceneId === 4 ? 4.8 : 6.6}
            />
            {sceneId === 5 && <HeatDistortionShimmer timeSec={t} position={[0, 0.2, -1.8]} />}
          </>
        )}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
