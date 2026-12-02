/**
 * MASTER COMPOSITION (V2 CINEMATIC REDESIGN) — NAGA LOKLUA: THE LEGEND OF SUNGAI AMANDIT
 * Orchestrates all 10 distinct 3D environments + 12k-tri sculpted GLB Dragons & Kalimantan props,
 * mature illustrated 2.5D characters, refined film transitions, subtle vignette, minimal typography,
 * and millisecond-locked subtitles synced to our brand-new baritone Indonesian narration.
 */
import React from "react";
import { AbsoluteFill, interpolate, Sequence, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_FACE_CSS } from "../typography/fonts";
import { BLOOD_CUE_SEC, SCENE_BOUNDS } from "../subtitles/words";
import { SCENE_PALETTES } from "../timeline/palettes";
import { AudioManager } from "../audio/AudioManager";
import { SubtitleTrack } from "../subtitles/SubtitleTrack";
import { MasterThreeVfxLayer } from "../three/MasterThreeVfxLayer";
import { SceneTransitionOverlay, type TransitionKind } from "../transitions/SceneTransitions";
import { CinemaVignetteOverlay } from "../typography/CinematicTitles";
import {
  Scene01PrologHook,
  Scene02RiverLife,
  Scene03MysteriousEggs,
  Scene04StiltHouseNight,
  Scene05Transformation,
  Scene06SovereignDragon,
  Scene07BloodOath,
  Scene08StormBattle,
  Scene09CrimsonDestiny,
  Scene10DawnLegacy,
  Scene11BaarakEpilogue,
} from "../scenes/FolkloreScenesV2";

export type MasterCompositionProps = {
  fxDetail?: number;
  muted?: boolean;
};

const CUT_TRANSITIONS: TransitionKind[] = [
  "steam_veil",    // 01 -> 02 (Kandangan rainy Baarak Naga hook -> flashback Sungai Amandit!)
  "steam_veil",    // 02 -> 03 (River fishing -> twilight whirlpool eggs)
  "warm_dissolve", // 03 -> 04 (River twilight -> warm stilt house interior)
  "ember_flash",   // 04 -> 05 (Hearth meal -> explosive dragon transformation!)
  "steam_veil",    // 05 -> 06 (River plunge -> moonlit Liang Naga sovereign reveal)
  "warm_dissolve", // 06 -> 07 (Sovereign -> intimate riverbank blood oath)
  "zoom_burst",    // 07 -> 08 (Oath -> explosive storm vortex dragon clash!)
  "steam_veil",    // 08 -> 09 (Storm abyss plunge -> sudden dead silence & Darah Merah)
  "golden_bloom",  // 09 -> 10 (Tragic crimson night -> radiant golden sunrise departure)
  "warm_dissolve", // 10 -> 11 (Golden sunrise legacy -> living Kandangan Baarak Naga night!)
];

export const NagaLokluaMaster: React.FC<MasterCompositionProps> = ({
  fxDetail = 1.0,
  muted = false,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const ranges = SCENE_BOUNDS.map((sc, idx) => {
    const from = Math.round(sc.startSec * fps);
    const to = idx === SCENE_BOUNDS.length - 1 ? durationInFrames : Math.round(sc.endSec * fps);
    return {
      id: sc.id,
      from,
      duration: Math.max(1, to - from),
      startSec: sc.startSec,
      endSec: sc.endSec,
    };
  });

  const activeScene = ranges.find((r) => frame >= r.from && frame < r.from + r.duration) ?? ranges[0];
  const activePalette = SCENE_PALETTES[activeScene.id] ?? SCENE_PALETTES[1];

  const transHalf = Math.round(fps * 0.36);
  let activeTransition: { kind: TransitionKind; progress: number } | null = null;
  for (let i = 1; i < ranges.length; i++) {
    const cutFrame = ranges[i].from;
    const dist = frame - (cutFrame - transHalf);
    const span = transHalf * 2;
    if (dist >= 0 && dist <= span) {
      activeTransition = {
        kind: CUT_TRANSITIONS[i - 1],
        progress: dist / span,
      };
      break;
    }
  }

  // Smooth Crimson Darah Merah diffusion in Scene 09 synced right to VO cue
  const nowSec = frame / fps;
  const redBloodBlend =
    activeScene.id === 9
      ? interpolate(nowSec, [BLOOD_CUE_SEC - 0.8, BLOOD_CUE_SEC + 2.8], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#061A24" }}>
      <style>{FONT_FACE_CSS}</style>
      <AudioManager muted={muted} />

      <MasterThreeVfxLayer
        sceneId={activeScene.id}
        sceneProgress={(frame - activeScene.from) / Math.max(1, activeScene.duration)}
        redBloodBlend={redBloodBlend}
        fxDetail={fxDetail}
      />

      <Sequence from={ranges[0].from} durationInFrames={ranges[0].duration} name="01_Prolog_Hook">
        <Scene01PrologHook durationFrames={ranges[0].duration} />
      </Sequence>
      <Sequence from={ranges[1].from} durationInFrames={ranges[1].duration} name="02_Tepian_Amandit">
        <Scene02RiverLife durationFrames={ranges[1].duration} />
      </Sequence>
      <Sequence from={ranges[2].from} durationInFrames={ranges[2].duration} name="03_Dua_Telur_Misterius">
        <Scene03MysteriousEggs durationFrames={ranges[2].duration} />
      </Sequence>
      <Sequence from={ranges[3].from} durationInFrames={ranges[3].duration} name="04_Rumah_Panggung_Malam">
        <Scene04StiltHouseNight durationFrames={ranges[3].duration} />
      </Sequence>
      <Sequence from={ranges[4].from} durationInFrames={ranges[4].duration} name="05_Transformasi_Naga">
        <Scene05Transformation durationFrames={ranges[4].duration} />
      </Sequence>
      <Sequence from={ranges[5].from} durationInFrames={ranges[5].duration} name="06_Penguasa_Sungai">
        <Scene06SovereignDragon durationFrames={ranges[5].duration} />
      </Sequence>
      <Sequence from={ranges[6].from} durationInFrames={ranges[6].duration} name="07_Sumpah_Dua_Darah">
        <Scene07BloodOath durationFrames={ranges[6].duration} />
      </Sequence>
      <Sequence from={ranges[7].from} durationInFrames={ranges[7].duration} name="08_Pertarungan_Badai">
        <Scene08StormBattle durationFrames={ranges[7].duration} />
      </Sequence>
      <Sequence from={ranges[8].from} durationInFrames={ranges[8].duration} name="09_Takdir_Darah_Merah">
        <Scene09CrimsonDestiny durationFrames={ranges[8].duration} redBloodBlend={redBloodBlend} />
      </Sequence>
      <Sequence from={ranges[9].from} durationInFrames={ranges[9].duration} name="10_Kepergian_Warisan">
        <Scene10DawnLegacy durationFrames={ranges[9].duration} />
      </Sequence>
      <Sequence from={ranges[10].from} durationInFrames={ranges[10].duration} name="11_Tradisi_Baarak_Naga">
        <Scene11BaarakEpilogue durationFrames={ranges[10].duration} />
      </Sequence>

      <CinemaVignetteOverlay opacity={activePalette.vignetteOpacity} />

      {activeTransition && (
        <SceneTransitionOverlay kind={activeTransition.kind} progress={activeTransition.progress} />
      )}

      <SubtitleTrack accentHex={activePalette.accentHex} />
    </AbsoluteFill>
  );
};
