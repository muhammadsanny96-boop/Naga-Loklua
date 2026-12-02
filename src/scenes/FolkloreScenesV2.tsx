/**
 * NAGA LOKLUA V7 — ALL 11 CINEMATIC FOLKLORE SCENE COMPOSITIONS
 * Combines our expressive, fully-acted illustrated 2D characters (`FolkloreCharacter2D` with
 * refined scene-matched atmospheric lighting & color grading!) with our 11 painterly Kalimantan
 * worlds, living 3D dragons, realistic water & Darah Merah shaders, and Kandangan Baarak Naga Bookend!
 */
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { CinematicCameraRig } from "../camera/CinematicCameraRig";
import { FolkloreCharacter2D } from "../character/FolkloreCharacters2D";
import {
  BAARAK_POLE_SOCKETS,
  BaarakCitizen2D,
  projectBaarakDragonSocket,
} from "../character/BaarakCrowd2D";
import { SCENE_BOUNDS } from "../subtitles/words";
import {
  ForegroundRiverReeds,
  ForegroundWoodenJetty,
  SubtleBloodProphecyWhisper,
} from "../props/FolkloreStageProps";
import { ChapterHeader, CinemaTitleReveal } from "../typography/CinematicTitles";
import { CueSpeechBubble } from "../typography/StorySpeechBubble";
import { SCENE_PALETTES } from "../timeline/palettes";

type SceneProps = {
  durationFrames: number;
  redBloodBlend?: number;
};

/** SCENE 01 — PEMBUKA BOOKEND: MALAM BAARAK NAGA DI KANDANGAN (Dynamic Close-Up Parade with Real Illustrated Citizens!) */
export const Scene01PrologHook: React.FC<SceneProps> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pal = SCENE_PALETTES[1];
  const headerEnd = Math.round(durationFrames * 0.54);
  const titleStart = Math.round(durationFrames * 0.60);

  const sceneProgress = frame / Math.max(1, durationFrames);
  const globalTimeSec = (Math.round(SCENE_BOUNDS[0].startSec * fps) + frame) / fps;
  const sockets = BAARAK_POLE_SOCKETS.map((s) =>
    projectBaarakDragonSocket({
      sceneId: 1,
      sceneProgress,
      timeSec: globalTimeSec,
      u: s.u,
      v: s.v,
    }),
  );
  const dragonHead = projectBaarakDragonSocket({
    sceneId: 1,
    sceneProgress,
    timeSec: globalTimeSec,
    u: 0.82,
    v: 0.62,
  });

  // Opening close-up dragon bearers locked to sockets 1..4 underneath the glowing Baarak Naga held HIGH aloft!
  const bearers = [
    { idx: 1, y: 1622, scale: 0.60, hw: "peci" as const, must: false, ph: 0.4, z: 22 },
    { idx: 2, y: 1634, scale: 0.63, hw: "laung" as const, must: true, ph: 1.7, z: 23 },
    { idx: 3, y: 1642, scale: 0.65, hw: "laung" as const, must: true, ph: 3.1, z: 24 },
    { idx: 4, y: 1650, scale: 0.66, hw: "peci" as const, must: false, ph: 4.5, z: 25 },
  ];

  return (
    <AbsoluteFill>
      {/* Mid-ground Tanglong Carrier & Close-Up Marching Dragon Bearers + Rebana Drummer */}
      <BaarakCitizen2D
        id="s01_tanglong_back"
        archetype="woman"
        action="tanglong_carrier"
        x={sockets[2].x - 102}
        y={1566}
        scale={0.55}
        facing={1}
        depthLayer="far"
        headwear="kerudung"
        headwearCol="#D69C3E"
        tunicHi="#236E6B"
        tunicLo="#124242"
        bottomCol="#241C2A"
        accentCol="#F2C864"
        phase={2.2}
        zIndex={18}
      />

      {bearers.map((b) => {
        const sock = sockets[b.idx];
        return (
          <BaarakCitizen2D
            key={b.idx}
            id={`s01_bearer_${b.idx}`}
            archetype="man"
            action="pole_bearer"
            x={sock.x - 62}
            y={b.y}
            scale={b.scale}
            facing={1}
            depthLayer="mid"
            headwear={b.hw}
            headwearCol="#982420"
            hasMustache={b.must}
            tunicHi="#AE2C24"
            tunicLo="#6C1614"
            bottomCol="#1A2028"
            accentCol="#EAB448"
            sasiranganPattern
            poleTargetX={sock.x}
            poleTargetY={sock.y + 4}
            phase={b.ph}
            zIndex={b.z}
          />
        );
      })}

      {/* Lead Hadrah / Rebana Drummer marching joyfully ahead of the glowing dragon snout */}
      <BaarakCitizen2D
        id="s01_rebana_lead"
        archetype="man"
        action="hadrah_drummer"
        x={sockets[4].x + 110}
        y={1652}
        scale={0.65}
        facing={1}
        depthLayer="mid"
        headwear="peci"
        hasMustache
        tunicHi="#E8DFC8"
        tunicLo="#B5AA92"
        bottomCol="#1F5944"
        accentCol="#E4B24A"
        phase={0.9}
        zIndex={26}
      />

      {/* Foreground Framing Spectators (Left & Right edges — dynamically tracking the passing glowing dragon!) */}
      <BaarakCitizen2D
        id="s01_spec_left"
        archetype="man"
        action="umbrella_spectator"
        x={76}
        y={1756}
        scale={0.68}
        facing={1}
        depthLayer="near"
        headwear="peci"
        hasMustache
        tunicHi="#2D4A62"
        tunicLo="#192C3E"
        bottomCol="#1A1E24"
        accentCol="#D89E44"
        umbrellaCol="#1F4A5C"
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={0.2}
        zIndex={30}
      />
      <BaarakCitizen2D
        id="s01_spec_right_mom"
        archetype="woman"
        action="cheering_villager"
        x={1004}
        y={1758}
        scale={0.68}
        facing={-1}
        depthLayer="near"
        headwear="kerudung"
        headwearCol="#D89C3C"
        tunicHi="#9E312A"
        tunicLo="#631C18"
        bottomCol="#2B1822"
        accentCol="#F0C25C"
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={2.6}
        zIndex={30}
      />

      <CueSpeechBubble id="s01_warga" durationFrames={durationFrames} />

      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        startFrame={8}
        durationFrames={Math.max(40, headerEnd - 12)}
      />
      <CinemaTitleReveal
        eyebrow="LEGENDA & TRADISI SUNGAI AMANDIT"
        mainTitle="NAGA LOKLUA"
        subtitle="Kandangan · Hulu Sungai Selatan"
        accentColor={pal.accentHex}
        startFrame={titleStart}
        durationFrames={Math.max(40, durationFrames - titleStart - 6)}
        verticalPos="10%"
      />
    </AbsoluteFill>
  );
};

/** SCENE 02 — FLASHBACK TEPIAN AMANDIT: Emerald Underwater Dragon -> Golden Afternoon Fisherman Couple */
export const Scene02RiverLife: React.FC<SceneProps> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const pal = SCENE_PALETTES[2];
  const p = frame / Math.max(1, durationFrames);
  const coupleAlpha = interpolate(p, [0.28, 0.42], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill>
      <CinematicCameraRig durationFrames={durationFrames} mode="warm_sway">
        {coupleAlpha > 0.01 && (
          <AbsoluteFill style={{ opacity: coupleAlpha, pointerEvents: "none" }}>
            <ForegroundWoodenJetty top={1535} mood="day" />
            <FolkloreCharacter2D
              role="wife"
              action="stand_watching"
              expression="tired_hopeful"
              lightingMood="sunset"
              x={265}
              y={1565}
              scale={1.08}
              facing={1}
              rimColor={pal.characterRimHex}
              enterDelayFrames={2}
              zIndex={27}
            />
            <FolkloreCharacter2D
              role="husband"
              action="scoop_tangguk"
              expression="calm_focused"
              lightingMood="sunset"
              x={520}
              y={1580}
              scale={1.12}
              facing={1}
              showHat
              rimColor={pal.characterRimHex}
              enterDelayFrames={4}
              zIndex={29}
            />
            <CueSpeechBubble id="s02_abah" durationFrames={durationFrames} />
          </AbsoluteFill>
        )}
        <ForegroundRiverReeds darkSilhouette={p < 0.34} />
      </CinematicCameraRig>
      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        durationFrames={Math.min(115, durationFrames - 16)}
      />
    </AbsoluteFill>
  );
};

/** SCENE 03 — DUA TELUR MISTERIUS: Shot A (Couple finding & fearing glowing eggs) -> Shot B (Macro Eggs Plate) */
export const Scene03MysteriousEggs: React.FC<SceneProps> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const pal = SCENE_PALETTES[3];
  const p = frame / Math.max(1, durationFrames);
  const fearPhase = p > 0.24;
  const coupleAlpha = interpolate(p, [0.40, 0.46], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill>
      <CinematicCameraRig durationFrames={durationFrames} mode="focus_food_pulse" punchFrames={[4, Math.round(durationFrames * 0.45)]}>
        {coupleAlpha > 0.01 && (
          <AbsoluteFill style={{ opacity: coupleAlpha, pointerEvents: "none" }}>
            <ForegroundWoodenJetty top={1535} mood="twilight" />
            <FolkloreCharacter2D
              role="wife"
              action="stand_watching"
              expression={fearPhase ? "anxious_fear" : "awestruck"}
              lightingMood="twilight"
              x={235}
              y={1565}
              scale={1.08}
              facing={1}
              rimColor={pal.characterRimHex}
              enterDelayFrames={4}
              zIndex={27}
            />
            <FolkloreCharacter2D
              role="husband"
              action={fearPhase ? "toss_fear_eggs" : "hold_tangguk_eggs"}
              expression={fearPhase ? "anxious_fear" : "awestruck"}
              lightingMood="twilight"
              x={470}
              y={1585}
              scale={1.14}
              facing={1}
              showHat
              rimColor={pal.characterRimHex}
              enterDelayFrames={6}
              zIndex={29}
            />
            <CueSpeechBubble id="s03_uma" durationFrames={durationFrames} />
            <CueSpeechBubble id="s03_abah" durationFrames={durationFrames} />
          </AbsoluteFill>
        )}
        <ForegroundRiverReeds darkSilhouette />
      </CinematicCameraRig>
      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        durationFrames={Math.min(130, durationFrames - 18)}
      />
    </AbsoluteFill>
  );
};

/** SCENE 04 — MALAM DI RUMAH PANGGUNG: 100% Indoor Timber Room, Sleeping Child & Seated Couple Eating by Hearth */
export const Scene04StiltHouseNight: React.FC<SceneProps> = ({ durationFrames }) => {
  const pal = SCENE_PALETTES[4];
  return (
    <AbsoluteFill>
      <CinematicCameraRig durationFrames={durationFrames} mode="dolly_in">
        <FolkloreCharacter2D
          role="child"
          action="child_sleeping"
          expression="sleeping"
          lightingMood="hearth"
          x={205}
          y={1548}
          scale={0.92}
          facing={1}
          opacity={0.90}
          rimColor="rgba(110, 178, 212, 0.35)"
          enterDelayFrames={2}
          zIndex={24}
        />
        <FolkloreCharacter2D
          role="wife"
          action="sit_eat_hearth"
          expression="hungry_eating"
          lightingMood="hearth"
          x={320}
          y={1622}
          scale={1.06}
          facing={1}
          rimColor={pal.characterRimHex}
          enterDelayFrames={4}
          zIndex={27}
        />
        <FolkloreCharacter2D
          role="husband"
          action="sit_eat_hearth"
          expression="hungry_eating"
          lightingMood="hearth"
          x={655}
          y={1626}
          scale={1.10}
          facing={-1}
          showHat={false}
          rimColor={pal.characterRimHex}
          enterDelayFrames={6}
          zIndex={29}
        />
        <CueSpeechBubble id="s04_sleep" durationFrames={durationFrames} />
        <CueSpeechBubble id="s04_abah" durationFrames={durationFrames} />
      </CinematicCameraRig>
      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        durationFrames={Math.min(118, durationFrames - 16)}
      />
    </AbsoluteFill>
  );
};

/** SCENE 05 — KUTUKAN & TRANSFORMASI: Gradual Glowing Scale Metamorphosis -> Twin 3D Dragons Burst Out! */
export const Scene05Transformation: React.FC<SceneProps> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const pal = SCENE_PALETTES[5];
  const p = frame / Math.max(1, durationFrames);

  const transformAmount = interpolate(p, [0.0, 0.38], [0.15, 1.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const humanOpacity = interpolate(p, [0.36, 0.54], [1.0, 0.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const burstFlash = interpolate(p, [0.32, 0.44, 0.60], [0, 0.85, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill>
      <CinematicCameraRig durationFrames={durationFrames} mode="energetic_grill" punchFrames={[4, Math.round(durationFrames * 0.42)]}>
        {humanOpacity > 0.02 && (
          <>
            <FolkloreCharacter2D
              role="wife"
              action="transform_surge"
              expression="agony_transform"
              lightingMood="curse"
              x={315}
              y={1590}
              scale={1.12 + transformAmount * 0.16}
              facing={1}
              opacity={humanOpacity}
              rimColor={pal.characterRimHex}
              transformAmount={transformAmount}
              zIndex={27}
            />
            <FolkloreCharacter2D
              role="husband"
              action="transform_surge"
              expression="agony_transform"
              lightingMood="curse"
              x={625}
              y={1610}
              scale={1.16 + transformAmount * 0.18}
              facing={-1}
              showHat={false}
              opacity={humanOpacity}
              rimColor={pal.characterRimHex}
              transformAmount={transformAmount}
              zIndex={29}
            />
            <CueSpeechBubble id="s05_uma" durationFrames={durationFrames} />
            <CueSpeechBubble id="s05_abah" durationFrames={durationFrames} />
          </>
        )}
        <ForegroundRiverReeds darkSilhouette />
      </CinematicCameraRig>

      {burstFlash > 0.01 && (
        <AbsoluteFill
          style={{
            pointerEvents: "none",
            opacity: burstFlash,
            background: "radial-gradient(circle at 50% 52%, rgba(255, 240, 178, 0.96) 0%, rgba(255, 118, 36, 0.65) 55%, rgba(64, 18, 8, 0) 92%)",
            mixBlendMode: "screen",
            zIndex: 37,
          }}
        />
      )}

      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        durationFrames={Math.min(120, durationFrames - 18)}
      />
    </AbsoluteFill>
  );
};

/** SCENE 06 — SANG PENGUASA SUNGAI: Towering Pure-3D Moonlit Reveal of Naga Asli in Liang Naga Gorge! */
export const Scene06SovereignDragon: React.FC<SceneProps> = ({ durationFrames }) => {
  const pal = SCENE_PALETTES[6];
  return (
    <AbsoluteFill>
      <CinematicCameraRig durationFrames={durationFrames} mode="dolly_in" punchFrames={[4]}>
        <ForegroundRiverReeds darkSilhouette />
      </CinematicCameraRig>
      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        durationFrames={Math.min(125, durationFrames - 18)}
      />
    </AbsoluteFill>
  );
};

/** SCENE 07 — SUMPAH DARAH BIRU & DARAH MERAH: Intimate Moonlit Riverbank — Weeping Child + Parent Dragons */
export const Scene07BloodOath: React.FC<SceneProps> = ({ durationFrames }) => {
  const pal = SCENE_PALETTES[7];
  const prophecyStart = Math.round(durationFrames * 0.36);

  return (
    <AbsoluteFill>
      <CinematicCameraRig durationFrames={durationFrames} mode="dolly_in" punchFrames={[prophecyStart]}>
        <ForegroundWoodenJetty top={1535} mood="night" />
        <FolkloreCharacter2D
          role="child"
          action="child_torch_plead"
          expression="weeping"
          lightingMood="moonlit"
          x={290}
          y={1565}
          scale={1.22}
          facing={1}
          rimColor={pal.characterRimHex}
          enterDelayFrames={4}
          zIndex={29}
        />
        <CueSpeechBubble id="s07_anak" durationFrames={durationFrames} />
        <ForegroundRiverReeds darkSilhouette />
      </CinematicCameraRig>

      <SubtleBloodProphecyWhisper
        startFrame={prophecyStart}
        durationFrames={durationFrames - prophecyStart - 16}
      />

      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        durationFrames={Math.min(120, prophecyStart - 6)}
      />
    </AbsoluteFill>
  );
};

/** SCENE 08 — PERTARUNGAN LUBUK AMANDIT: Pure 3D Multi-Angle Storm Battle + Rain + Lightning! */
export const Scene08StormBattle: React.FC<SceneProps> = ({ durationFrames }) => {
  const pal = SCENE_PALETTES[8];
  const cut2 = Math.round(durationFrames * 0.36);
  const cut3 = Math.round(durationFrames * 0.72);
  return (
    <AbsoluteFill>
      <CinematicCameraRig durationFrames={durationFrames} mode="energetic_grill" punchFrames={[4, cut2, cut3]}>
        <ForegroundRiverReeds darkSilhouette />
      </CinematicCameraRig>
      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        durationFrames={Math.min(105, durationFrames - 16)}
      />
    </AbsoluteFill>
  );
};

/** SCENE 09 — TAKDIR DARAH MERAH: Chilling Silence -> Visceral Crimson River Reflecting on Weeping Child */
export const Scene09CrimsonDestiny: React.FC<SceneProps> = ({ durationFrames, redBloodBlend = 0 }) => {
  const pal = SCENE_PALETTES[9];
  return (
    <AbsoluteFill>
      <CinematicCameraRig durationFrames={durationFrames} mode="dolly_in">
        <ForegroundWoodenJetty top={1535} mood={redBloodBlend > 0.25 ? "crimson" : "night"} />
        <FolkloreCharacter2D
          role="child"
          action="child_watch_blood"
          expression="weeping"
          lightingMood="blood"
          bloodTint={redBloodBlend}
          x={275}
          y={1565}
          scale={1.24}
          facing={1}
          rimColor={redBloodBlend > 0.2 ? "rgba(255, 62, 54, 0.88)" : "rgba(140, 198, 224, 0.48)"}
          enterDelayFrames={6}
          zIndex={29}
        />
        <CueSpeechBubble id="s09_anak" durationFrames={durationFrames} />
        <ForegroundRiverReeds darkSilhouette crimsonTint={redBloodBlend} />
      </CinematicCameraRig>

      {redBloodBlend > 0.05 && (
        <AbsoluteFill
          style={{
            pointerEvents: "none",
            opacity: redBloodBlend * 0.30,
            background: "radial-gradient(ellipse 80% 50% at 50% 65%, rgba(220, 28, 24, 0.52) 0%, rgba(120, 10, 10, 0) 75%)",
            zIndex: 35,
          }}
        />
      )}

      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        startFrame={32}
        durationFrames={Math.min(130, durationFrames - 44)}
      />
    </AbsoluteFill>
  );
};

/** SCENE 10 — KEPERGIAN DI FAJAR: Golden Sunrise Departure + Child Waving Farewell */
export const Scene10DawnLegacy: React.FC<SceneProps> = ({ durationFrames }) => {
  const pal = SCENE_PALETTES[10];

  return (
    <AbsoluteFill>
      <CinematicCameraRig durationFrames={durationFrames} mode="dolly_out">
        <ForegroundWoodenJetty top={1535} mood="day" />
        <FolkloreCharacter2D
          role="child"
          action="child_dawn_wave"
          expression="hopeful_sad"
          lightingMood="dawn"
          x={290}
          y={1565}
          scale={1.18}
          facing={1}
          rimColor={pal.characterRimHex}
          enterDelayFrames={4}
          zIndex={29}
        />
        <CueSpeechBubble id="s10_anak" durationFrames={durationFrames} />
        <ForegroundRiverReeds darkSilhouette={false} />
      </CinematicCameraRig>

      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        startFrame={8}
        durationFrames={Math.max(40, durationFrames - 18)}
      />
    </AbsoluteFill>
  );
};

/** SCENE 11 — PENUTUP BOOKEND: TRADISI BAARAK NAGA & HUJAN DI KANDANGAN HARI INI (Wide Reveal + 19 Real Illustrated Citizens + Family Echo!) */
export const Scene11BaarakEpilogue: React.FC<SceneProps> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pal = SCENE_PALETTES[11];

  const sceneProgress = frame / Math.max(1, durationFrames);
  const globalTimeSec = (Math.round(SCENE_BOUNDS[10].startSec * fps) + frame) / fps;
  const sockets = BAARAK_POLE_SOCKETS.map((s) =>
    projectBaarakDragonSocket({
      sceneId: 11,
      sceneProgress,
      timeSec: globalTimeSec,
      u: s.u,
      v: s.v,
    }),
  );
  const dragonHead = projectBaarakDragonSocket({
    sceneId: 11,
    sceneProgress,
    timeSec: globalTimeSec,
    u: 0.78,
    v: 0.62,
  });

  const headerEnd = Math.round(durationFrames * 0.44);
  const titleStart = Math.round(durationFrames * 0.62);
  const fadeOutStart = Math.max(0, durationFrames - Math.round(fps * 1.75));
  const closingFade = interpolate(frame, [fadeOutStart, durationFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.cubic),
  });

  // 5 Festive Dragon Pole Bearers marching across the Kandangan avenue hoisting the dragon HIGH overhead!
  const paradeBearers = [
    { idx: 0, y: 1544, scale: 0.49, hw: "peci" as const, must: false, ph: 0.2, z: 20 },
    { idx: 1, y: 1554, scale: 0.51, hw: "laung" as const, must: true, ph: 1.5, z: 21 },
    { idx: 2, y: 1548, scale: 0.50, hw: "peci" as const, must: false, ph: 2.8, z: 21 },
    { idx: 3, y: 1562, scale: 0.52, hw: "laung" as const, must: true, ph: 4.0, z: 22 },
    { idx: 4, y: 1570, scale: 0.53, hw: "laung" as const, must: true, ph: 5.3, z: 23 },
  ];

  return (
    <AbsoluteFill>
      {/* DEPTH LAYER 1: Far Roadside Villagers standing along the Kandangan Bubungan Tinggi wooden verandas */}
      <BaarakCitizen2D
        id="s11_far_l1"
        archetype="woman"
        action="umbrella_spectator"
        x={148}
        y={1432}
        scale={0.40}
        facing={1}
        depthLayer="far"
        headwear="kerudung"
        headwearCol="#2B7A62"
        tunicHi="#357A66"
        tunicLo="#1B463A"
        bottomCol="#221D28"
        accentCol="#DFB154"
        umbrellaCol="#7C2E2B"
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={0.5}
        zIndex={15}
      />
      <BaarakCitizen2D
        id="s11_far_l2"
        archetype="man"
        action="cheering_villager"
        x={66}
        y={1492}
        scale={0.44}
        facing={1}
        depthLayer="far"
        headwear="peci"
        tunicHi="#D8C8A6"
        tunicLo="#9C8D6F"
        bottomCol="#1D2630"
        accentCol="#C88E38"
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={1.8}
        zIndex={16}
      />
      <BaarakCitizen2D
        id="s11_far_r1"
        archetype="man"
        action="umbrella_spectator"
        x={934}
        y={1432}
        scale={0.40}
        facing={-1}
        depthLayer="far"
        headwear="peci"
        hasMustache
        tunicHi="#385472"
        tunicLo="#1F3246"
        bottomCol="#1A2028"
        accentCol="#DFA84C"
        umbrellaCol="#1E4B5E"
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={2.9}
        zIndex={15}
      />
      <BaarakCitizen2D
        id="s11_far_r2"
        archetype="woman"
        action="cheering_villager"
        x={1014}
        y={1492}
        scale={0.44}
        facing={-1}
        depthLayer="far"
        headwear="kerudung"
        headwearCol="#C98F34"
        tunicHi="#2D5A78"
        tunicLo="#183548"
        bottomCol="#241B29"
        accentCol="#F0C460"
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={3.6}
        zIndex={16}
      />

      {/* DEPTH LAYER 2: Main Marching Baarak Naga Procession Column (2 Tanglong + 5 Pole Bearers + 2 Rebana Drummers!) */}
      <BaarakCitizen2D
        id="s11_tanglong_tail"
        archetype="man"
        action="tanglong_carrier"
        x={sockets[0].x - 84}
        y={1534}
        scale={0.48}
        facing={1}
        depthLayer="mid"
        headwear="peci"
        tunicHi="#2A6E5A"
        tunicLo="#174437"
        bottomCol="#1C222A"
        accentCol="#EAB850"
        phase={0.7}
        zIndex={19}
      />
      <BaarakCitizen2D
        id="s11_tanglong_mid"
        archetype="woman"
        action="tanglong_carrier"
        x={sockets[2].x + 22}
        y={1502}
        scale={0.45}
        facing={1}
        depthLayer="far"
        headwear="kerudung"
        headwearCol="#B83B2E"
        tunicHi="#DFBA6A"
        tunicLo="#9F7E3A"
        bottomCol="#361E26"
        accentCol="#FFF0B0"
        phase={2.1}
        zIndex={19}
      />

      {paradeBearers.map((b) => {
        const sock = sockets[b.idx];
        return (
          <BaarakCitizen2D
            key={b.idx}
            id={`s11_bearer_${b.idx}`}
            archetype="man"
            action="pole_bearer"
            x={sock.x - 48}
            y={b.y}
            scale={b.scale}
            facing={1}
            depthLayer="mid"
            headwear={b.hw}
            headwearCol="#982420"
            hasMustache={b.must}
            tunicHi="#AE2C24"
            tunicLo="#6C1614"
            bottomCol="#1A2028"
            accentCol="#EAB448"
            sasiranganPattern
            poleTargetX={sock.x}
            poleTargetY={sock.y + 4}
            phase={b.ph}
            zIndex={b.z}
          />
        );
      })}

      <BaarakCitizen2D
        id="s11_rebana_1"
        archetype="man"
        action="hadrah_drummer"
        x={sockets[4].x + 82}
        y={1554}
        scale={0.52}
        facing={1}
        depthLayer="mid"
        headwear="peci"
        hasMustache
        tunicHi="#EAE1CC"
        tunicLo="#B6AC94"
        bottomCol="#205C46"
        accentCol="#E6B44A"
        phase={0.8}
        zIndex={24}
      />
      <BaarakCitizen2D
        id="s11_rebana_2"
        archetype="man"
        action="hadrah_drummer"
        x={sockets[4].x + 152}
        y={1574}
        scale={0.54}
        facing={1}
        depthLayer="mid"
        headwear="peci"
        tunicHi="#286472"
        tunicLo="#163E48"
        bottomCol="#4D2620"
        accentCol="#F0C258"
        phase={2.4}
        zIndex={25}
      />

      {/* DEPTH LAYER 3 (LEFT FOREGROUND): KELUARGA KANDANGAN (Ayah Berpayung Lebar + Ibu Berkerudung + Anak Pegang Tanglong — Live Dragon Tracking!) */}
      <BaarakCitizen2D
        id="s11_fam_ayah"
        archetype="man"
        action="umbrella_spectator"
        x={82}
        y={1742}
        scale={0.67}
        facing={1}
        depthLayer="near"
        headwear="none"
        hasMustache
        tunicHi="#2B4962"
        tunicLo="#182C3E"
        bottomCol="#192028"
        accentCol="#D8A048"
        umbrellaCol="#1D4E5E"
        umbrellaSpan={1.52}
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={0.3}
        zIndex={29}
      />
      <BaarakCitizen2D
        id="s11_fam_ibu"
        archetype="woman"
        action="warm_watching"
        x={166}
        y={1744}
        scale={0.66}
        facing={1}
        depthLayer="near"
        headwear="kerudung"
        headwearCol="#D69A3C"
        tunicHi="#AA362A"
        tunicLo="#6C1E18"
        bottomCol="#361C26"
        accentCol="#F0C460"
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={1.4}
        zIndex={30}
      />
      <BaarakCitizen2D
        id="s11_fam_anak"
        archetype="child_boy"
        action="child_tanglong_watch"
        x={236}
        y={1750}
        scale={0.67}
        facing={1}
        depthLayer="near"
        headwear="none"
        tunicHi="#E5D3AD"
        tunicLo="#B69E73"
        bottomCol="#3B312A"
        accentCol="#287654"
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={2.0}
        zIndex={31}
      />

      {/* DEPTH LAYER 3 (RIGHT FOREGROUND): Warga Penonton Meriah Menyambut Baarak Naga */}
      <BaarakCitizen2D
        id="s11_right_ibu"
        archetype="woman"
        action="umbrella_spectator"
        x={994}
        y={1744}
        scale={0.67}
        facing={-1}
        depthLayer="near"
        headwear="kerudung"
        headwearCol="#E2D2B4"
        tunicHi="#266866"
        tunicLo="#143D3E"
        bottomCol="#241C2B"
        accentCol="#E8B852"
        umbrellaCol="#822926"
        umbrellaSpan={1.42}
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={1.1}
        zIndex={29}
      />
      <BaarakCitizen2D
        id="s11_right_bapak"
        archetype="man"
        action="cheering_villager"
        x={912}
        y={1740}
        scale={0.65}
        facing={-1}
        depthLayer="near"
        headwear="peci"
        hasMustache
        tunicHi="#C68E3B"
        tunicLo="#865B1E"
        bottomCol="#1E242C"
        accentCol="#F6DC8C"
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={2.5}
        zIndex={30}
      />
      <BaarakCitizen2D
        id="s11_right_girl"
        archetype="child_girl"
        action="child_tanglong_watch"
        x={844}
        y={1750}
        scale={0.64}
        facing={-1}
        depthLayer="near"
        headwear="kerudung"
        headwearCol="#D65242"
        tunicHi="#E4A848"
        tunicLo="#A87424"
        bottomCol="#4E1F28"
        accentCol="#FFF0B4"
        dragonTrackX={dragonHead.x}
        dragonTrackY={dragonHead.y}
        phase={3.2}
        zIndex={31}
      />

      {/* Warm Banjar Family Dialogue Echo in Scene 11 (Child excitedly pointing -> Mother gently answering!) */}
      <CueSpeechBubble id="s11_anak" durationFrames={durationFrames} zIndex={38} />
      <CueSpeechBubble id="s11_uma" durationFrames={durationFrames} zIndex={38} />

      <ChapterHeader
        label={pal.chapterLabel}
        title={pal.chapterTitle}
        sub={pal.chapterSub}
        accentColor={pal.accentHex}
        startFrame={10}
        durationFrames={Math.max(50, headerEnd - 14)}
      />

      <CinemaTitleReveal
        eyebrow="LEGENDA & TRADISI HULU SUNGAI SELATAN"
        mainTitle="NAGA LOKLUA"
        subtitle="Sungai Amandit · Baarak Naga · Kandangan"
        creditNote="Terinspirasi dari cerita rakyat Sungai Amandit (Akhmad Solihin · tuturan Kai Lihin) & tradisi Baarak Naga Kandangan"
        accentColor={pal.accentHex}
        startFrame={titleStart}
        durationFrames={Math.max(50, durationFrames - titleStart - 8)}
        verticalPos="7.5%"
      />

      <AbsoluteFill
        style={{
          pointerEvents: "none",
          opacity: closingFade,
          background: "linear-gradient(180deg, #060D1A 0%, #03060B 100%)",
          zIndex: 60,
        }}
      />
    </AbsoluteFill>
  );
};
