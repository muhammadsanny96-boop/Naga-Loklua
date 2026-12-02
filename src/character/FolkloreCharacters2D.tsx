/**
 * NAGA LOKLUA V2.1 — STUDIO-POLISHED ILLUSTRATED BANUA FOLKLORE CHARACTER ENGINE
 * Upgraded after Phase 8 Visual QA:
 *  - Seamless continuous rounded Bezier sleeved arms (ZERO concave elbow/shoulder joint notches!)
 *  - Full seated cross-legged / folded sarung legs when sitting on the woven tikar mat (Scene 04)
 *  - Cozy sleeping child pose curled on woven pillow & blanket in stilt house corner (Scene 04)
 *  - Full illustrated human proportions, sculpted faces, Kalimantan attire, and gradual dragon metamorphosis!
 */
import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export type FolkloreRole = "husband" | "wife" | "child";

export type CharacterExpression =
  | "calm_focused"
  | "tired_hopeful"
  | "awestruck"
  | "anxious_fear"
  | "hungry_eating"
  | "agony_transform"
  | "weeping"
  | "sleeping"
  | "hopeful_sad";

export type CharacterPoseAction =
  | "scoop_tangguk"
  | "stand_watching"
  | "hold_tangguk_eggs"
  | "toss_fear_eggs"
  | "sit_eat_hearth"
  | "child_sleeping"
  | "transform_surge"
  | "child_torch_plead"
  | "child_watch_blood"
  | "child_dawn_wave";

export type CharacterLightingMood =
  | "sunset"
  | "twilight"
  | "hearth"
  | "curse"
  | "moonlit"
  | "blood"
  | "dawn";

export type FolkloreCharacterProps = {
  role: FolkloreRole;
  action: CharacterPoseAction;
  expression?: CharacterExpression;
  x: number;
  y: number;
  scale?: number;
  facing?: 1 | -1;
  opacity?: number;
  showHat?: boolean;
  rimColor?: string;
  transformAmount?: number;
  lightingMood?: CharacterLightingMood;
  bloodTint?: number;
  enterDelayFrames?: number;
  zIndex?: number;
};

const INK = "rgba(26, 15, 11, 0.68)";

function solveArm(
  sx: number,
  sy: number,
  l1: number,
  a1: number,
  l2: number,
  a2Rel: number,
) {
  const ex = sx + Math.sin(a1) * l1;
  const ey = sy + Math.cos(a1) * l1;
  const a2 = a1 + a2Rel;
  const hx = ex + Math.sin(a2) * l2;
  const hy = ey + Math.cos(a2) * l2;
  return { ex, ey, hx, hy, a1, a2 };
}

/** Smooth continuous seamless two-tone sleeved arm via exact de Casteljau Bezier subdivision (painterly thin ink!) */
const SeamlessSleevedArm: React.FC<{
  sx: number;
  sy: number;
  ex: number;
  ey: number;
  hx: number;
  hy: number;
  sleeveColor: string;
  forearmColor: string;
  width?: number;
  sleeveRatio?: number;
}> = ({ sx, sy, ex, ey, hx, hy, sleeveColor, forearmColor, width = 32, sleeveRatio = 0.56 }) => {
  const fullPath = `M ${sx} ${sy} Q ${ex} ${ey}, ${hx} ${hy}`;
  const isFullSleeve = sleeveRatio >= 0.96;
  const t = Math.max(0.2, Math.min(0.85, sleeveRatio));
  const q0x = sx + (ex - sx) * t;
  const q0y = sy + (ey - sy) * t;
  const q1x = ex + (hx - ex) * t;
  const q1y = ey + (hy - ey) * t;
  const bx = q0x + (q1x - q0x) * t;
  const by = q0y + (q1y - q0y) * t;
  const upperPath = isFullSleeve ? fullPath : `M ${sx} ${sy} Q ${q0x} ${q0y}, ${bx} ${by}`;

  return (
    <g>
      <path d={fullPath} fill="none" stroke={INK} strokeWidth={width + 4.2} strokeLinecap="round" strokeLinejoin="round" />
      <path d={fullPath} fill="none" stroke={forearmColor} strokeWidth={width - 1} strokeLinecap="round" strokeLinejoin="round" />
      {!isFullSleeve && (
        <>
          <path d={upperPath} fill="none" stroke={INK} strokeWidth={width + 5.6} strokeLinecap="round" />
          <path d={upperPath} fill="none" stroke={sleeveColor} strokeWidth={width + 1.5} strokeLinecap="round" />
        </>
      )}
      {/* Subtle painterly specular fold along upper sleeve */}
      <path d={upperPath} fill="none" stroke="rgba(255, 240, 210, 0.14)" strokeWidth={Math.max(4, width * 0.24)} strokeLinecap="round" />
    </g>
  );
};

const IllustratedHand: React.FC<{
  x: number;
  y: number;
  angleRad: number;
  skinColor: string;
}> = ({ x, y, angleRad, skinColor }) => {
  const deg = (angleRad * 180) / Math.PI;
  return (
    <g transform={`translate(${x}, ${y}) rotate(${deg})`}>
      <path
        d="M -11 -5 C -14 8, -11 21, -2 23 C 7 24, 13 17, 12 6 C 17 7, 19 2, 14 -3 C 10 -6, 5 -7, -11 -5 Z"
        fill={skinColor}
        stroke={INK}
        strokeWidth={2.2}
        strokeLinejoin="round"
      />
      <path d="M -4 13 L -3 20 M 3 13 L 4 20" stroke={INK} strokeWidth={1.5} strokeLinecap="round" opacity={0.42} />
    </g>
  );
};

export const FolkloreCharacter2D: React.FC<FolkloreCharacterProps> = ({
  role,
  action,
  expression,
  x,
  y,
  scale = 1.0,
  facing = 1,
  opacity = 1,
  showHat = true,
  rimColor = "rgba(255, 214, 136, 0.55)",
  transformAmount = 0,
  lightingMood = "sunset",
  bloodTint = 0,
  enterDelayFrames = 0,
  zIndex = 28,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // Scene-matched atmospheric cinema color grading (blends characters harmoniously into painted worlds!)
  const hearthFlicker = Math.sin(t * 11.5) * 0.03 + Math.cos(t * 17.2) * 0.02;
  let sceneFilter = "brightness(0.95) contrast(1.04) saturate(1.05) sepia(0.08)";
  if (lightingMood === "twilight") {
    sceneFilter = "brightness(0.80) contrast(1.07) saturate(0.90) sepia(0.06)";
  } else if (lightingMood === "hearth") {
    sceneFilter = `brightness(${(0.78 + hearthFlicker).toFixed(3)}) contrast(1.08) saturate(1.08) sepia(0.22)`;
  } else if (lightingMood === "curse") {
    sceneFilter = `brightness(${(0.92 + transformAmount * 0.16 + hearthFlicker).toFixed(3)}) contrast(1.12) saturate(1.22) sepia(0.18)`;
  } else if (lightingMood === "moonlit") {
    sceneFilter = "brightness(0.76) contrast(1.08) saturate(0.86)";
  } else if (lightingMood === "blood") {
    const b = Math.max(0, Math.min(1, bloodTint));
    sceneFilter = `brightness(${(0.75 - b * 0.03).toFixed(3)}) contrast(1.10) sepia(${(b * 0.34).toFixed(2)}) hue-rotate(${(-b * 20).toFixed(1)}deg) saturate(${(0.90 + b * 0.48).toFixed(2)})`;
  } else if (lightingMood === "dawn") {
    sceneFilter = "brightness(0.96) contrast(1.03) saturate(1.07) sepia(0.12)";
  }

  const enter = spring({
    frame: Math.max(0, frame - enterDelayFrames),
    fps,
    config: { damping: 16, stiffness: 120, mass: 0.9 },
  });
  const enterAlpha = interpolate(enter, [0, 0.5], [0, 1], { extrapolateRight: "clamp" });
  const breath = Math.sin(t * 2.1 + (role === "wife" ? 1.1 : role === "child" ? 2.2 : 0)) * 3.2;
  const blink = ((t * 0.28 + (role === "wife" ? 0.45 : 0.12)) % 1) > 0.955;

  // Special cozy curled sleeping child pose on pandan mat (Scene 04)
  if (action === "child_sleeping") {
    return (
      <div
        style={{
          position: "absolute",
          left: x,
          top: y,
          width: 340,
          height: 190,
          transform: `translate(-170px, -155px) scale(${scale}) scaleX(${facing})`,
          opacity: opacity * enterAlpha,
          filter: `${sceneFilter} drop-shadow(0 10px 18px rgba(4, 6, 10, 0.58))`,
          pointerEvents: "none",
          zIndex,
        }}
      >
        <svg width={340} height={190} viewBox="0 0 340 190" style={{ overflow: "visible" }}>
          <ellipse cx={170} cy={166} rx={148} ry={22} fill="rgba(12, 6, 4, 0.42)" />
          {/* Woven cushion pillow */}
          <ellipse cx={86} cy={138} rx={58} ry={26} fill="#9C6B3C" stroke={INK} strokeWidth={4.2} />
          {/* Draped warm sleeping blanket over child's curled body (emerald-green trim matching boy's sash!) */}
          <path
            d={`M 105 112 C 155 ${76 + breath * 0.8}, 255 ${82 + breath * 0.8}, 295 148 Q 200 172, 108 156 Z`}
            fill="#2B6B54"
            stroke={INK}
            strokeWidth={3.6}
            strokeLinejoin="round"
          />
          <path d="M 135 104 Q 205 112, 268 144" fill="none" stroke="#E5C068" strokeWidth={6} opacity={0.78} />
          {/* Cream-ivory sleeve peeking from blanket */}
          <ellipse cx={124} cy={128} rx={22} ry={14} fill="#DECAA2" stroke={INK} strokeWidth={2.4} />
          {/* Peaceful sleeping 8yo boy head with fluffy child bangs resting on pillow */}
          <g transform="translate(84, 108) rotate(-14)">
            <ellipse cx={0} cy={0} rx={44} ry={42} fill="#E4B188" stroke={INK} strokeWidth={3.2} />
            {/* Rosy child cheek */}
            <ellipse cx={16} cy={10} rx={11} ry={6} fill="rgba(232, 114, 88, 0.24)" />
            {/* Tousled fluffy child bangs matching his waking hairstyle */}
            <path d="M -45 -2 C -48 -52, 46 -52, 44 -8 Q 28 -28, 14 -14 Q 2 -30, -10 -12 Q -24 -28, -45 -2 Z" fill="#1D1514" stroke={INK} strokeWidth={3.0} />
            <path d="M -16 5 Q -6 13, 4 5 M 12 5 Q 22 13, 30 5" fill="none" stroke={INK} strokeWidth={3.0} strokeLinecap="round" />
            <path d="M 2 22 Q 10 26, 18 22" fill="none" stroke={INK} strokeWidth={2.6} strokeLinecap="round" />
          </g>
        </svg>
      </div>
    );
  }

  let expr: CharacterExpression = expression ?? "calm_focused";
  let torsoLean = 0;
  let headTilt = 0;
  let bodyBob = breath;
  let lSh = -0.22;
  let lEl = 0.28;
  let rSh = 0.24;
  let rEl = -0.25;
  let prop: "none" | "tangguk_empty" | "tangguk_eggs" | "boiled_egg_bowl" | "bamboo_torch" = "none";
  let propPhase = 0;
  let seated = false;

  if (action === "scoop_tangguk") {
    const scoop = Math.sin(t * 2.0);
    torsoLean = 0.14 - scoop * 0.07;
    headTilt = 0.12 - scoop * 0.05;
    bodyBob = breath - scoop * 6;
    lSh = 0.56 + scoop * 0.16;
    lEl = 0.42;
    rSh = 0.84 + scoop * 0.20;
    rEl = 0.34 + scoop * 0.14;
    prop = "tangguk_empty";
    propPhase = scoop;
    expr = expression ?? "tired_hopeful";
  } else if (action === "stand_watching") {
    const sway = Math.sin(t * 1.4);
    torsoLean = 0.03 + sway * 0.02;
    headTilt = sway * 0.035;
    lSh = -0.18;
    lEl = 0.48;
    rSh = 0.32 + sway * 0.06;
    rEl = 0.44;
    expr = expression ?? "calm_focused";
  } else if (action === "hold_tangguk_eggs") {
    const pulse = Math.sin(t * 2.6);
    torsoLean = -0.04 + pulse * 0.025;
    headTilt = 0.08 + pulse * 0.03;
    lSh = 0.62;
    lEl = 0.55;
    rSh = 0.94 + pulse * 0.08;
    rEl = 0.42;
    prop = "tangguk_eggs";
    propPhase = 0.5 + 0.5 * pulse;
    expr = expression ?? "awestruck";
  } else if (action === "toss_fear_eggs") {
    const recoil = Math.sin(t * 3.0);
    torsoLean = -0.10 + recoil * 0.03;
    headTilt = -0.05 + recoil * 0.03;
    lSh = -0.35;
    lEl = -0.65;
    rSh = 1.18 + recoil * 0.12;
    rEl = 0.25;
    prop = "tangguk_eggs";
    propPhase = 0.5 + 0.5 * recoil;
    expr = expression ?? "anxious_fear";
  } else if (action === "sit_eat_hearth") {
    const eat = 0.5 + 0.5 * Math.sin(t * 2.0 + (role === "wife" ? 1.5 : 0));
    seated = true;
    torsoLean = 0.06 - eat * 0.03;
    headTilt = 0.08 - eat * 0.06;
    lSh = 0.22;
    lEl = 0.65;
    rSh = 0.52 + eat * 0.28;
    rEl = 0.72 + eat * 0.48;
    prop = "boiled_egg_bowl";
    propPhase = eat;
    expr = expression ?? "hungry_eating";
  } else if (action === "transform_surge") {
    const shake = Math.sin(t * 22.0) * (0.4 + transformAmount * 0.6);
    torsoLean = -0.12 + shake * 0.035;
    headTilt = -0.18 + shake * 0.05;
    bodyBob = -Math.abs(shake) * 6;
    lSh = -1.95 + shake * 0.12;
    lEl = -0.45;
    rSh = 2.05 - shake * 0.12;
    rEl = 0.45;
    expr = "agony_transform";
  } else if (action === "child_torch_plead") {
    const sway = Math.sin(t * 2.4);
    torsoLean = 0.06 + sway * 0.025;
    headTilt = -0.08 + sway * 0.035;
    lSh = 0.65 + sway * 0.10;
    lEl = 0.42;
    rSh = 1.38 + sway * 0.08;
    rEl = 0.42;
    prop = "bamboo_torch";
    propPhase = 0.5 + 0.5 * sway;
    expr = "weeping";
  } else if (action === "child_watch_blood") {
    const sob = Math.sin(t * 4.2);
    torsoLean = 0.10 + Math.abs(sob) * 0.025;
    headTilt = 0.15 + sob * 0.03;
    lSh = 0.25;
    lEl = 1.45;
    rSh = 1.15;
    rEl = 0.42;
    prop = "bamboo_torch";
    expr = "weeping";
  } else if (action === "child_dawn_wave") {
    const wave = Math.sin(t * 3.8) * 0.24;
    torsoLean = 0.02 + wave * 0.02;
    headTilt = -0.04 + wave * 0.04;
    lSh = -0.16;
    lEl = 0.22;
    rSh = 2.15 + wave * 0.26;
    rEl = 0.34 + wave * 0.48;
    expr = expression ?? "hopeful_sad";
  }

  const gid = `fc2_${role}_${Math.round(x)}`;
  // Distinct skin & wardrobe triad: Father (Sun-tanned + Navy-Indigo), Mother (Warm Fair + Burgundy & Gold), Child (Youthful Warm + Cream-Ivory & Emerald Sash!)
  const skinHi = role === "wife" ? "#E6B48C" : role === "child" ? "#E5B38B" : "#C58960";
  const skinLo = role === "wife" ? "#BA7E57" : role === "child" ? "#BC825C" : "#915836";
  const tunicHi = role === "husband" ? "#284156" : role === "wife" ? "#AC3B2E" : "#E5D3AD";
  const tunicLo = role === "husband" ? "#152533" : role === "wife" ? "#6E1F18" : "#B69E73";
  const bottomCol = role === "husband" ? "#1A2229" : role === "wife" ? "#3B1E28" : "#3E342C";
  const sashCol = role === "husband" ? "#8A4A24" : role === "wife" ? "#D69A3C" : "#287654";
  const roleScale = role === "child" ? 0.78 : role === "wife" ? 0.93 : 1.03;

  const cx = 260;
  const hipY = (seated ? 672 : role === "child" ? 526 : 498) + bodyBob;
  const torsoH = role === "child" ? 164 : role === "wife" ? 186 : 198;
  const shX = cx + Math.sin(torsoLean) * torsoH;
  const shY = hipY - Math.cos(torsoLean) * torsoH;
  const neckLen = role === "child" ? 20 : 26;
  const neckX = shX + Math.sin(torsoLean) * neckLen;
  const neckY = shY - Math.cos(torsoLean) * neckLen;
  const headX = neckX + Math.sin(headTilt) * 18;
  const headY = neckY - (role === "child" ? 68 : 64);

  const shHalf = role === "husband" ? 58 : role === "wife" ? 45 : 44;
  const armL1 = role === "child" ? 82 : 98;
  const armL2 = role === "child" ? 74 : 90;
  const armW = role === "husband" ? 34 : role === "wife" ? 26 : 26;
  const leftArm = solveArm(shX - shHalf, shY + 24, armL1, lSh, armL2, lEl);
  const rightArm = solveArm(shX + shHalf, shY + 24, armL1, rSh, armL2, rEl);

  const eyeY = headY + (role === "child" ? 6 : 4);
  const eyeLx = headX - (role === "child" ? 24 : 22);
  const eyeRx = headX + (role === "child" ? 25 : 24);
  const isDragonEyes = transformAmount > 0.25 || expr === "agony_transform";

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: 520,
        height: 820,
        transform: `translate(-260px, -780px) scale(${scale * roleScale}) scaleX(${facing})`,
        transformOrigin: "260px 780px",
        opacity: opacity * enterAlpha,
        pointerEvents: "none",
        filter:
          transformAmount > 0.15
            ? `${sceneFilter} drop-shadow(0 0 ${24 + transformAmount * 30}px rgba(255, 138, 38, 0.85))`
            : lightingMood === "blood" && bloodTint > 0.15
              ? `${sceneFilter} drop-shadow(0 0 ${16 + bloodTint * 18}px rgba(210, 32, 26, ${(0.35 + bloodTint * 0.35).toFixed(2)}))`
              : `${sceneFilter} drop-shadow(0 16px 26px rgba(4, 8, 12, 0.58))`,
        zIndex,
      }}
    >
      <svg width={520} height={820} viewBox="0 0 520 820" style={{ overflow: "visible" }}>
        <defs>
          <radialGradient id={`${gid}_skin`} cx="34%" cy="28%" r="72%">
            <stop offset="0%" stopColor={skinHi} />
            <stop offset="58%" stopColor={skinLo} />
            <stop offset="100%" stopColor="#6E442C" />
          </radialGradient>
          <linearGradient id={`${gid}_tunic`} x1="0" y1="0" x2="1" y2="0.85">
            <stop offset="0%" stopColor={tunicHi} />
            <stop offset="62%" stopColor={tunicLo} />
            <stop offset="100%" stopColor={role === "child" ? "#8A7452" : "#12181E"} />
          </linearGradient>
          <linearGradient id={`${gid}_bottom`} x1="0" y1="0" x2="1" y2="0.9">
            <stop offset="0%" stopColor={bottomCol} />
            <stop offset="100%" stopColor="#0E1216" />
          </linearGradient>
          <linearGradient id={`${gid}_hat`} x1="0.15" y1="0" x2="0.85" y2="1">
            <stop offset="0%" stopColor="#E4B568" />
            <stop offset="52%" stopColor="#B88038" />
            <stop offset="100%" stopColor="#694218" />
          </linearGradient>
          <linearGradient id={`${gid}_hair`} x1="0.2" y1="0" x2="0.8" y2="1">
            <stop offset="0%" stopColor="#342622" />
            <stop offset="55%" stopColor="#1B1312" />
            <stop offset="100%" stopColor="#0D0909" />
          </linearGradient>
          <radialGradient id={`${gid}_torchGlow`} cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="rgba(255, 224, 118, 0.85)" />
            <stop offset="45%" stopColor="rgba(255, 126, 36, 0.35)" />
            <stop offset="100%" stopColor="rgba(255, 96, 20, 0)" />
          </radialGradient>
        </defs>

        {/* Soft diffused ground contact shadow */}
        <ellipse cx={260} cy={784} rx={seated ? 136 : 108} ry={20} fill="rgba(4, 8, 12, 0.52)" />

        {/* BACK ARM (Seamless painterly sleeve tailored per role!) */}
        <SeamlessSleevedArm
          sx={shX - shHalf}
          sy={shY + 24}
          ex={leftArm.ex}
          ey={leftArm.ey}
          hx={leftArm.hx}
          hy={leftArm.hy}
          sleeveColor={tunicLo}
          forearmColor={role === "wife" ? tunicLo : skinLo}
          width={armW}
          sleeveRatio={role === "wife" ? 1.0 : role === "child" ? 0.36 : 0.56}
        />
        <IllustratedHand x={leftArm.hx} y={leftArm.hy} angleRad={leftArm.a2} skinColor={skinLo} />

        {/* LOWER GARMENT / LEGS — Standing OR Cross-Legged Seated on Tikar Mat! */}
        {seated ? (
          <g>
            <path
              d={`M ${cx - 66} ${hipY - 8} C ${cx - 125} ${hipY + 38}, ${cx - 132} 774, ${cx - 48} 776 L ${cx + 58} 776 C ${cx + 132} 774, ${cx + 125} ${hipY + 38}, ${cx + 66} ${hipY - 8} Z`}
              fill={`url(#${gid}_bottom)`}
              stroke={INK}
              strokeWidth={2.4}
              strokeLinejoin="round"
            />
            <path d={`M ${cx - 88} ${hipY + 46} Q ${cx} ${hipY + 72}, ${cx + 90} ${hipY + 42}`} fill="none" stroke="rgba(0,0,0,0.28)" strokeWidth={8} strokeLinecap="round" />
            {role === "wife" && (
              <path d={`M ${cx - 105} 748 Q ${cx} 762, ${cx + 105} 748`} fill="none" stroke="#C88D3B" strokeWidth={6} opacity={0.8} />
            )}
            <ellipse cx={cx - 42} cy={774} rx={25} ry={10} fill={skinLo} stroke={INK} strokeWidth={2.0} />
            <ellipse cx={cx + 42} cy={774} rx={25} ry={10} fill={skinHi} stroke={INK} strokeWidth={2.0} />
          </g>
        ) : (
          <g>
            {role === "wife" ? (
              <>
                <path
                  d={`M ${cx - 64} ${hipY - 8} C ${cx - 74} ${hipY + 115}, ${cx - 78} ${hipY + 215}, ${cx - 74} 758 L ${cx + 76} 758 C ${cx + 80} ${hipY + 215}, ${cx + 74} ${hipY + 115}, ${cx + 64} ${hipY - 8} Z`}
                  fill={`url(#${gid}_bottom)`}
                  stroke={INK}
                  strokeWidth={2.4}
                  strokeLinejoin="round"
                />
                {/* Soft painterly sarung drapery folds */}
                <path d={`M ${cx - 28} ${hipY + 14} Q ${cx - 34} ${hipY + 135}, ${cx - 24} 754`} fill="none" stroke="rgba(255,216,170,0.10)" strokeWidth={10} strokeLinecap="round" />
                <path d={`M ${cx + 14} ${hipY + 12} Q ${cx + 24} ${hipY + 140}, ${cx + 16} 754`} fill="none" stroke="rgba(8,4,6,0.38)" strokeWidth={14} strokeLinecap="round" />
                <path d={`M ${cx - 74} 702 L ${cx + 76} 702`} stroke="#C88D3B" strokeWidth={7} opacity={0.78} />
                <path d={`M ${cx - 74} 722 L ${cx + 76} 722`} stroke="#8F3424" strokeWidth={5} opacity={0.85} />
                <path d={`M ${cx - 74} 738 L ${cx + 76} 738`} stroke="#E0B660" strokeWidth={3} opacity={0.75} />
                <ellipse cx={cx - 34} cy={772} rx={25} ry={10} fill={skinLo} stroke={INK} strokeWidth={2.0} />
                <ellipse cx={cx + 38} cy={772} rx={25} ry={10} fill={skinHi} stroke={INK} strokeWidth={2.0} />
              </>
            ) : role === "child" ? (
              <>
                {/* 8yo boy: youthful above-knee shorts & slender bare shins (distinct from Father's longer knee trousers!) */}
                <path d={`M ${cx - 42} 628 L ${cx - 38} 765 L ${cx - 16} 765 L ${cx - 12} 628 Z`} fill={skinLo} stroke={INK} strokeWidth={2.0} />
                <path d={`M ${cx + 14} 628 L ${cx + 18} 765 L ${cx + 40} 765 L ${cx + 44} 628 Z`} fill={skinHi} stroke={INK} strokeWidth={2.0} />
                <ellipse cx={cx - 24} cy={773} rx={24} ry={9} fill={skinLo} stroke={INK} strokeWidth={2.0} />
                <ellipse cx={cx + 34} cy={773} rx={24} ry={9} fill={skinHi} stroke={INK} strokeWidth={2.0} />
                <path
                  d={`M ${cx - 54} ${hipY - 8} L ${cx - 58} 638 L ${cx - 8} 638 L ${cx} ${hipY + 46} L ${cx + 8} 638 L ${cx + 58} 638 L ${cx + 54} ${hipY - 8} Z`}
                  fill={`url(#${gid}_bottom)`}
                  stroke={INK}
                  strokeWidth={2.2}
                  strokeLinejoin="round"
                />
                <rect x={cx - 60} y={626} width={54} height={12} rx={4} fill="#54453A" stroke={INK} strokeWidth={1.8} />
                <rect x={cx + 6} y={626} width={54} height={12} rx={4} fill="#54453A" stroke={INK} strokeWidth={1.8} />
              </>
            ) : (
              <>
                {/* Adult Fisherman Father: sturdy calves & longer dark fisherman trousers */}
                <path d={`M ${cx - 48} 674 L ${cx - 44} 765 L ${cx - 18} 765 L ${cx - 14} 674 Z`} fill={skinLo} stroke={INK} strokeWidth={2.0} />
                <path d={`M ${cx + 16} 674 L ${cx + 20} 765 L ${cx + 48} 765 L ${cx + 50} 674 Z`} fill={skinHi} stroke={INK} strokeWidth={2.0} />
                <ellipse cx={cx - 28} cy={773} rx={28} ry={10} fill={skinLo} stroke={INK} strokeWidth={2.0} />
                <ellipse cx={cx + 40} cy={773} rx={28} ry={10} fill={skinHi} stroke={INK} strokeWidth={2.0} />
                <path
                  d={`M ${cx - 68} ${hipY - 10} L ${cx - 70} 688 L ${cx - 10} 688 L ${cx} ${hipY + 62} L ${cx + 10} 688 L ${cx + 70} 688 L ${cx + 68} ${hipY - 10} Z`}
                  fill={`url(#${gid}_bottom)`}
                  stroke={INK}
                  strokeWidth={2.4}
                  strokeLinejoin="round"
                />
                <rect x={cx - 72} y={672} width={64} height={16} rx={4} fill="#2A3840" stroke={INK} strokeWidth={2.0} />
                <rect x={cx + 8} y={672} width={64} height={16} rx={4} fill="#2A3840" stroke={INK} strokeWidth={2.0} />
              </>
            )}
          </g>
        )}

        {/* TAILORED ROLE-DISTINCT UPPER TORSO GARMENT (Broad Father / Slender Kebaya Mother / Small Cream-Ivory Boy!) */}
        <g transform={`translate(${(cx + shX) * 0.5}, ${(hipY + shY) * 0.5}) rotate(${(torsoLean * 180) / Math.PI})`}>
          <path
            d={
              role === "wife"
                ? "M -52 -90 C -58 -106, 58 -106, 52 -90 L 48 28 Q 52 72, 68 118 C 68 130, -68 130, -68 118 Q -52 72, -48 28 Z"
                : role === "child"
                  ? "M -52 -78 C -56 -92, 56 -92, 52 -78 L 58 88 C 58 100, -58 100, -58 88 Z"
                  : "M -74 -96 C -80 -114, 80 -114, 74 -96 L 74 108 C 74 122, -74 122, -74 108 Z"
            }
            fill={`url(#${gid}_tunic)`}
            stroke={INK}
            strokeWidth={2.4}
            strokeLinejoin="round"
          />
          {/* Painterly soft chiaroscuro fold shadow + directional scene rim-light */}
          <path d={role === "child" ? "M 18 -72 Q 30 8, 24 82" : "M 22 -88 Q 38 6, 30 98"} fill="none" stroke="rgba(6, 10, 14, 0.24)" strokeWidth={role === "child" ? 14 : 18} strokeLinecap="round" />
          <path d={role === "wife" ? "M -49 -84 L -48 26 L -60 108" : role === "child" ? "M -49 -72 L -54 80" : "M -71 -88 L -71 98"} fill="none" stroke={rimColor} strokeWidth={3.6} strokeLinecap="round" opacity={0.44} />
          <path
            d={role === "child" ? "M -18 -86 L 0 -46 L 18 -86" : "M -22 -102 L 0 -54 L 22 -102"}
            fill="none"
            stroke={role === "wife" ? "#E8BA5A" : role === "child" ? "#2E7C58" : "#8FA6B2"}
            strokeWidth={4.2}
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <line x1={0} y1={role === "child" ? -46 : -54} x2={0} y2={role === "child" ? 48 : 62} stroke={INK} strokeWidth={2.0} opacity={0.38} />

          {role === "wife" && (
            <path
              d="M -46 -96 Q 4 -15, 58 72 L 38 94 Q -16 8, -60 -72 Z"
              fill="#D29236"
              stroke={INK}
              strokeWidth={2.0}
              opacity={0.92}
            />
          )}

          {/* Waist sash/belt scaled cleanly to each role's waist width */}
          {role === "wife" ? (
            <>
              <rect x={-56} y={56} width={112} height={24} rx={7} fill={sashCol} stroke={INK} strokeWidth={2.0} />
              <line x1={-50} y1={68} x2={50} y2={68} stroke="#FFF0B0" strokeWidth={2.4} strokeDasharray="12 8" opacity={0.82} />
            </>
          ) : role === "child" ? (
            <>
              <rect x={-58} y={50} width={116} height={24} rx={7} fill={sashCol} stroke={INK} strokeWidth={2.0} />
              <line x1={-52} y1={62} x2={52} y2={62} stroke="#F6D06B" strokeWidth={2.6} strokeDasharray="10 8" opacity={0.88} />
            </>
          ) : (
            <>
              <rect x={-76} y={62} width={152} height={28} rx={8} fill={sashCol} stroke={INK} strokeWidth={2.2} />
              <line x1={-70} y1={76} x2={70} y2={76} stroke="#E4B058" strokeWidth={2.6} strokeDasharray="14 10" opacity={0.72} />
            </>
          )}

          {transformAmount > 0.1 && (
            <g opacity={Math.min(1, transformAmount * 1.4)}>
              {[-52, -24, 4, 32].map((sy, i) => (
                <path
                  key={i}
                  d={`M -34 ${sy} Q -17 ${sy + 18}, 0 ${sy} Q 17 ${sy + 18}, 34 ${sy}`}
                  fill="none"
                  stroke="#FFE26A"
                  strokeWidth={4.5}
                  strokeLinecap="round"
                />
              ))}
            </g>
          )}
        </g>

        {/* ANATOMICAL SHADED NECK (Strong Father / Slender Mother & Child) */}
        <path
          d={
            role === "husband"
              ? `M ${shX - 23} ${shY - 12} L ${neckX - 20} ${neckY - 22} L ${neckX + 20} ${neckY - 22} L ${shX + 23} ${shY - 12} Z`
              : `M ${shX - 15} ${shY - 12} L ${neckX - 13} ${neckY - 22} L ${neckX + 13} ${neckY - 22} L ${shX + 15} ${shY - 12} Z`
          }
          fill={skinLo}
          stroke={INK}
          strokeWidth={2.0}
        />

        {/* ROLE-DISTINCT SCULPTED HEAD, HAIR, EXPRESSIVE FACE & HEADWEAR */}
        <g transform={`rotate(${(headTilt * 180) / Math.PI}, ${headX}, ${headY})`}>
          {role === "wife" && (
            <g>
              {/* Fuller traditional Banjar gelung bun with gold hairpin & twin white melati blossoms */}
              <circle cx={headX - 64} cy={headY + 4} r={36} fill={`url(#${gid}_hair)`} stroke={INK} strokeWidth={2.2} />
              <path d={`M ${headX - 58} ${headY - 24} Q ${headX - 42} ${headY}, ${headX - 56} ${headY + 28}`} fill="none" stroke="#E4A842" strokeWidth={4.8} strokeLinecap="round" />
              <circle cx={headX - 52} cy={headY - 15} r={7.5} fill="#FFFDF4" stroke={INK} strokeWidth={1.5} />
              <circle cx={headX - 48} cy={headY - 2} r={6.2} fill="#FFFDF4" stroke={INK} strokeWidth={1.4} />
            </g>
          )}

          <ellipse cx={headX - (role === "wife" ? 54 : role === "child" ? 62 : 60)} cy={headY + 8} rx={10.5} ry={16} fill={skinLo} stroke={INK} strokeWidth={2.0} />
          <ellipse cx={headX + (role === "wife" ? 54 : role === "child" ? 62 : 60)} cy={headY + 8} rx={10.5} ry={16} fill={skinHi} stroke={INK} strokeWidth={2.0} />
          {/* Delicate golden teardrop earrings (anting) for Ibu! */}
          {role === "wife" && (
            <>
              <circle cx={headX - 54} cy={headY + 24} r={5.2} fill="#F8CA56" stroke={INK} strokeWidth={1.4} />
              <circle cx={headX + 54} cy={headY + 24} r={5.2} fill="#F8CA56" stroke={INK} strokeWidth={1.4} />
            </>
          )}

          {/* Distinct Facial Contours: Square Jaw Father / Slender Oval Mother / Plump Rounded Child! */}
          <path
            d={
              role === "wife"
                ? `M ${headX - 53} ${headY - 18}
                   C ${headX - 55} ${headY - 78}, ${headX + 55} ${headY - 78}, ${headX + 53} ${headY - 18}
                   C ${headX + 52} ${headY + 34}, ${headX + 26} ${headY + 68}, ${headX} ${headY + 73}
                   C ${headX - 26} ${headY + 68}, ${headX - 52} ${headY + 34}, ${headX - 53} ${headY - 18} Z`
                : role === "child"
                  ? `M ${headX - 62} ${headY - 12}
                     C ${headX - 66} ${headY - 82}, ${headX + 66} ${headY - 82}, ${headX + 62} ${headY - 12}
                     C ${headX + 65} ${headY + 42}, ${headX + 42} ${headY + 70}, ${headX} ${headY + 72}
                     C ${headX - 42} ${headY + 70}, ${headX - 65} ${headY + 42}, ${headX - 62} ${headY - 12} Z`
                  : `M ${headX - 59} ${headY - 20}
                     C ${headX - 60} ${headY - 82}, ${headX + 60} ${headY - 82}, ${headX + 59} ${headY - 20}
                     L ${headX + 57} ${headY + 32}
                     C ${headX + 52} ${headY + 64}, ${headX + 28} ${headY + 77}, ${headX} ${headY + 78}
                     C ${headX - 28} ${headY + 77}, ${headX - 52} ${headY + 64}, ${headX - 57} ${headY + 32} Z`
            }
            fill={`url(#${gid}_skin)`}
            stroke={INK}
            strokeWidth={2.4}
            strokeLinejoin="round"
          />
          {role === "husband" && showHat && (
            <path d={`M ${headX - 59} ${headY - 26} Q ${headX} ${headY - 12}, ${headX + 59} ${headY - 26} L ${headX + 59} ${headY - 46} L ${headX - 59} ${headY - 46} Z`} fill="rgba(16, 10, 6, 0.28)" />
          )}
          {/* Rosy youthful cheek blush on Child & subtle warm glow on Mother */}
          <ellipse cx={headX - 30} cy={headY + 24} rx={role === "child" ? 17 : 13} ry={role === "child" ? 10 : 7.5} fill={role === "child" ? "rgba(232, 110, 86, 0.28)" : "rgba(220, 110, 80, 0.16)"} />
          <ellipse cx={headX + 30} cy={headY + 24} rx={role === "child" ? 17 : 13} ry={role === "child" ? 10 : 7.5} fill={role === "child" ? "rgba(232, 110, 86, 0.25)" : "rgba(220, 110, 80, 0.13)"} />
          <path
            d={
              role === "wife"
                ? `M ${headX - 50} ${headY - 16} C ${headX - 49} ${headY + 24}, ${headX - 28} ${headY + 58}, ${headX - 8} ${headY + 68}`
                : role === "child"
                  ? `M ${headX - 59} ${headY - 10} C ${headX - 60} ${headY + 34}, ${headX - 38} ${headY + 62}, ${headX - 10} ${headY + 67}`
                  : `M ${headX - 56} ${headY - 18} L ${headX - 54} ${headY + 28} C ${headX - 48} ${headY + 56}, ${headX - 28} ${headY + 69}, ${headX - 8} ${headY + 72}`
            }
            fill="none"
            stroke={rimColor}
            strokeWidth={3.2}
            strokeLinecap="round"
            opacity={0.45}
          />

          {transformAmount > 0.2 && (
            <g opacity={transformAmount}>
              <path d={`M ${headX - 44} ${headY + 18} Q ${headX - 30} ${headY + 30}, ${headX - 18} ${headY + 20}`} fill="none" stroke="#FFDA52" strokeWidth={3.6} strokeLinecap="round" />
              <path d={`M ${headX + 18} ${headY + 20} Q ${headX + 32} ${headY + 30}, ${headX + 44} ${headY + 18}`} fill="none" stroke="#FFDA52" strokeWidth={3.6} strokeLinecap="round" />
            </g>
          )}

          {/* 3 COMPLETELY DISTINCT HAIRSTYLES: Sweeping Mother Part / Neat Side-Parted Father / Fluffy Tousled Child Bangs! */}
          <path
            d={
              role === "wife"
                ? `M ${headX - 56} ${headY - 6} C ${headX - 60} ${headY - 82}, ${headX + 60} ${headY - 82}, ${headX + 56} ${headY - 6} Q ${headX + 20} ${headY - 46}, ${headX - 6} ${headY - 34} Q ${headX - 32} ${headY - 46}, ${headX - 56} ${headY - 6} Z`
                : role === "child"
                  ? `M ${headX - 65} ${headY - 4} C ${headX - 72} ${headY - 86}, ${headX + 70} ${headY - 88}, ${headX + 65} ${headY - 6} Q ${headX + 46} ${headY - 30}, ${headX + 30} ${headY - 12} Q ${headX + 16} ${headY - 34}, ${headX + 2} ${headY - 14} Q ${headX - 14} ${headY - 36}, ${headX - 28} ${headY - 12} Q ${headX - 46} ${headY - 30}, ${headX - 65} ${headY - 4} Z`
                  : `M ${headX - 61} ${headY - 10} C ${headX - 66} ${headY - 86}, ${headX + 64} ${headY - 86}, ${headX + 61} ${headY - 14} Q ${headX + 22} ${headY - 44}, ${headX - 18} ${headY - 46} L ${headX - 38} ${headY - 36} L ${headX - 52} ${headY - 14} Z`
            }
            fill={`url(#${gid}_hair)`}
            stroke={INK}
            strokeWidth={2.2}
            strokeLinejoin="round"
          />
          <path d={`M ${headX - 34} ${headY - 56} Q ${headX - 4} ${headY - 68}, ${headX + 24} ${headY - 58}`} fill="none" stroke={rimColor} strokeWidth={3.2} strokeLinecap="round" opacity={0.45} />

          {/* Distinct Nose (stronger Father / delicate Mother / tiny button Child) */}
          <path
            d={
              role === "child"
                ? `M ${headX - 2} ${headY + 18} Q ${headX + 3} ${headY + 23}, ${headX - 2} ${headY + 25}`
                : role === "wife"
                  ? `M ${headX + 1} ${headY + 8} Q ${headX + 4} ${headY + 20}, ${headX - 1} ${headY + 24}`
                  : `M ${headX + 1} ${headY + 5} Q ${headX + 8} ${headY + 22}, ${headX - 2} ${headY + 28}`
            }
            fill="none"
            stroke="rgba(96, 52, 32, 0.65)"
            strokeWidth={role === "husband" ? 2.8 : 2.1}
            strokeLinecap="round"
          />

          {/* Role-distinct eyes: Bigger Innocent Child Eyes / Winged-Lash Mother Eyes / Focused Adult Father Eyes! */}
          {blink ? (
            <>
              <path d={`M ${eyeLx - 13} ${eyeY + 2} Q ${eyeLx} ${eyeY + 9}, ${eyeLx + 13} ${eyeY + 2}`} fill="none" stroke={INK} strokeWidth={3.0} strokeLinecap="round" />
              <path d={`M ${eyeRx - 13} ${eyeY + 2} Q ${eyeRx} ${eyeY + 9}, ${eyeRx + 13} ${eyeY + 2}`} fill="none" stroke={INK} strokeWidth={3.0} strokeLinecap="round" />
            </>
          ) : (
            <>
              {[eyeLx, eyeRx].map((ex, i) => {
                const erx = role === "child" ? 14.5 : role === "wife" ? 12.6 : 12.2;
                const ery = role === "child" ? 12.2 : role === "wife" ? 9.8 : 8.6;
                const irisR = role === "child" ? 8.4 : 6.6;
                return (
                  <g key={i}>
                    <path d={`M ${ex - erx} ${eyeY - ery - 2} Q ${ex} ${eyeY - ery - 7}, ${ex + erx} ${eyeY - ery - 2}`} fill="none" stroke="rgba(78, 42, 24, 0.35)" strokeWidth={1.7} strokeLinecap="round" />
                    <ellipse cx={ex} cy={eyeY} rx={erx} ry={ery} fill={isDragonEyes ? "#FFE054" : "#F6F1EA"} stroke={INK} strokeWidth={1.8} />
                    {isDragonEyes ? (
                      <ellipse cx={ex} cy={eyeY} rx={3.2} ry={ery - 1} fill="#B81E16" />
                    ) : (
                      <>
                        <circle cx={ex + 1.4} cy={eyeY} r={irisR} fill="#362118" />
                        <circle cx={ex + 1.4} cy={eyeY} r={irisR * 0.52} fill="#0F0907" />
                        <circle cx={ex + 4.0} cy={eyeY - 3.0} r={role === "child" ? 3.2 : 2.3} fill="#FFFFFF" />
                        <circle cx={ex - 2.0} cy={eyeY + 3.0} r={role === "child" ? 1.6 : 1.1} fill="rgba(255,255,255,0.65)" />
                      </>
                    )}
                    {/* Winged feminine upper eyelash for Mother */}
                    <path
                      d={
                        role === "wife"
                          ? i === 0
                            ? `M ${ex - erx - 4} ${eyeY - 5} Q ${ex} ${eyeY - ery - 3}, ${ex + erx} ${eyeY - 1}`
                            : `M ${ex - erx} ${eyeY - 1} Q ${ex} ${eyeY - ery - 3}, ${ex + erx + 4} ${eyeY - 5}`
                          : `M ${ex - erx} ${eyeY - 2} Q ${ex} ${eyeY - ery - 2}, ${ex + erx} ${eyeY - 2}`
                      }
                      fill="none"
                      stroke={INK}
                      strokeWidth={role === "wife" ? 3.4 : 2.5}
                      strokeLinecap="round"
                    />
                  </g>
                );
              })}
            </>
          )}

          {expr === "weeping" && (
            <g>
              <path d={`M ${eyeLx - 6} ${eyeY + 12} Q ${eyeLx - 10} ${eyeY + 26 + ((t * 16) % 12)}, ${eyeLx - 5} ${eyeY + 36 + ((t * 16) % 12)}`} fill="none" stroke="#96EEFF" strokeWidth={3.4} strokeLinecap="round" opacity={0.85} />
              <path d={`M ${eyeRx + 6} ${eyeY + 12} Q ${eyeRx + 10} ${eyeY + 26 + ((t * 16 + 6) % 12)}, ${eyeRx + 5} ${eyeY + 36 + ((t * 16 + 6) % 12)}`} fill="none" stroke="#96EEFF" strokeWidth={3.4} strokeLinecap="round" opacity={0.85} />
            </g>
          )}

          {/* Role-distinct Eyebrows: Thick Strong Father / Slender Arched Mother / Soft Child */}
          {expr === "weeping" || expr === "anxious_fear" ? (
            <>
              <path d={`M ${eyeLx - 14} ${eyeY - 16} Q ${eyeLx} ${eyeY - 22}, ${eyeLx + 11} ${eyeY - 24}`} fill="none" stroke={INK} strokeWidth={role === "husband" ? 4.4 : role === "wife" ? 2.4 : 2.8} strokeLinecap="round" />
              <path d={`M ${eyeRx - 11} ${eyeY - 24} Q ${eyeRx} ${eyeY - 22}, ${eyeRx + 14} ${eyeY - 16}`} fill="none" stroke={INK} strokeWidth={role === "husband" ? 4.4 : role === "wife" ? 2.4 : 2.8} strokeLinecap="round" />
            </>
          ) : expr === "agony_transform" ? (
            <>
              <path d={`M ${eyeLx - 14} ${eyeY - 23} L ${eyeLx + 11} ${eyeY - 14}`} fill="none" stroke={INK} strokeWidth={role === "husband" ? 4.8 : 3.4} strokeLinecap="round" />
              <path d={`M ${eyeRx - 11} ${eyeY - 14} L ${eyeRx + 14} ${eyeY - 23}`} fill="none" stroke={INK} strokeWidth={role === "husband" ? 4.8 : 3.4} strokeLinecap="round" />
            </>
          ) : (
            <>
              <path d={`M ${eyeLx - 14} ${eyeY - 18} Q ${eyeLx} ${eyeY - 25}, ${eyeLx + 12} ${eyeY - 18}`} fill="none" stroke={INK} strokeWidth={role === "husband" ? 4.5 : role === "wife" ? 2.3 : 2.6} strokeLinecap="round" />
              <path d={`M ${eyeRx - 12} ${eyeY - 18} Q ${eyeRx} ${eyeY - 25}, ${eyeRx + 14} ${eyeY - 18}`} fill="none" stroke={INK} strokeWidth={role === "husband" ? 4.5 : role === "wife" ? 2.3 : 2.6} strokeLinecap="round" />
            </>
          )}

          {/* Neat traditional sculpted mustache for Father (Ayah) — instantly separates Father from Child! */}
          {role === "husband" && (
            <path
              d={`M ${headX - 24} ${headY + 38} Q ${headX - 10} ${headY + 30}, ${headX} ${headY + 35} Q ${headX + 10} ${headY + 30}, ${headX + 24} ${headY + 38} Q ${headX + 10} ${headY + 38}, ${headX} ${headY + 39} Q ${headX - 10} ${headY + 38}, ${headX - 24} ${headY + 38} Z`}
              fill="#1E1513"
              opacity={0.92}
            />
          )}

          {expr === "agony_transform" ? (
            <path d={`M ${headX - 17} ${headY + 51} Q ${headX} ${headY + 41}, ${headX + 17} ${headY + 51} Q ${headX} ${headY + 63}, ${headX - 17} ${headY + 51} Z`} fill="#6A1414" stroke={INK} strokeWidth={2.2} />
          ) : expr === "awestruck" ? (
            <ellipse cx={headX} cy={headY + 50} rx={10} ry={8.2} fill="#6E2824" stroke={INK} strokeWidth={2.2} />
          ) : expr === "weeping" || expr === "anxious_fear" ? (
            <path d={`M ${headX - 14} ${headY + 52} Q ${headX} ${headY + 43}, ${headX + 14} ${headY + 52}`} fill="none" stroke={INK} strokeWidth={2.8} strokeLinecap="round" />
          ) : expr === "hopeful_sad" || expr === "calm_focused" ? (
            role === "wife" ? (
              <path d={`M ${headX - 14} ${headY + 46} Q ${headX} ${headY + 54}, ${headX + 14} ${headY + 46} Q ${headX} ${headY + 49}, ${headX - 14} ${headY + 46} Z`} fill="#B44C46" stroke="#8C3632" strokeWidth={1.6} />
            ) : role === "child" ? (
              <path d={`M ${headX - 14} ${headY + 42} Q ${headX} ${headY + 51}, ${headX + 14} ${headY + 42}`} fill="none" stroke={INK} strokeWidth={3.2} strokeLinecap="round" />
            ) : (
              <path d={`M ${headX - 13} ${headY + 48} Q ${headX} ${headY + 54}, ${headX + 13} ${headY + 48}`} fill="none" stroke={INK} strokeWidth={2.8} strokeLinecap="round" />
            )
          ) : (
            role === "wife" ? (
              <path d={`M ${headX - 13} ${headY + 47} Q ${headX} ${headY + 52}, ${headX + 13} ${headY + 47}`} fill="none" stroke="#A6423E" strokeWidth={3.2} strokeLinecap="round" />
            ) : (
              <path d={`M ${headX - 12} ${headY + 49} Q ${headX} ${headY + 51}, ${headX + 12} ${headY + 49}`} fill="none" stroke={INK} strokeWidth={2.5} strokeLinecap="round" />
            )
          )}

          {/* Painterly shaded traditional Banua woven Tanggui Hat */}
          {role === "husband" && showHat && (
            <g transform={`translate(${headX}, ${headY - 52})`}>
              <path d="M -124 22 C -65 -14, -18 -54, 0 -58 C 18 -54, 65 -14, 124 22 Q 0 38, -124 22 Z" fill={`url(#${gid}_hat)`} stroke={INK} strokeWidth={2.6} strokeLinejoin="round" />
              <path d="M -82 2 Q 0 12, 82 2" fill="none" stroke="#6E4618" strokeWidth={2.4} opacity={0.75} />
              <path d="M -44 -22 Q 0 -14, 44 -22" fill="none" stroke="#6E4618" strokeWidth={2.2} opacity={0.7} />
              <path d="M 0 -56 L -58 24 M 0 -56 L 0 28 M 0 -56 L 58 24" stroke="#7A4E1E" strokeWidth={1.8} opacity={0.55} />
              <path d="M -112 18 Q -42 -26, -4 -52" fill="none" stroke={rimColor} strokeWidth={4.0} strokeLinecap="round" opacity={0.85} />
            </g>
          )}
        </g>

        {/* FRONT ARM (Seamless painterly sleeve + interactive folklore props!) */}
        <SeamlessSleevedArm
          sx={shX + shHalf}
          sy={shY + 24}
          ex={rightArm.ex}
          ey={rightArm.ey}
          hx={rightArm.hx}
          hy={rightArm.hy}
          sleeveColor={tunicHi}
          forearmColor={role === "wife" ? tunicHi : skinHi}
          width={armW}
          sleeveRatio={role === "wife" ? 1.0 : role === "child" ? 0.36 : 0.56}
        />

        {(prop === "tangguk_empty" || prop === "tangguk_eggs") && (
          <g transform={`translate(${rightArm.hx}, ${rightArm.hy}) rotate(${10 + propPhase * 12})`}>
            <line x1={-36} y1={-12} x2={106} y2={34} stroke="#5E3516" strokeWidth={12} strokeLinecap="round" />
            <line x1={-36} y1={-12} x2={106} y2={34} stroke={INK} strokeWidth={2.2} strokeLinecap="round" />
            <path d="M 80 22 C 92 114, 248 118, 266 32 Z" fill={`url(#${gid}_hat)`} stroke={INK} strokeWidth={2.6} strokeLinejoin="round" />
            <path d="M 118 32 L 132 96 M 156 34 L 164 100 M 196 34 L 198 98 M 234 32 L 228 88" stroke="#5A3614" strokeWidth={2.2} opacity={0.65} />
            <ellipse cx={173} cy={27} rx={93} ry={24} fill="#7A4C1E" stroke={INK} strokeWidth={2.4} />
            {prop === "tangguk_eggs" && (
              <g>
                <circle cx={173} cy={4} r={92} fill={`url(#${gid}_torchGlow)`} />
                <ellipse cx={146} cy={6} rx={30} ry={43} fill="#F8C852" stroke={INK} strokeWidth={2.2} transform="rotate(-14, 146, 6)" />
                <ellipse cx={200} cy={8} rx={30} ry={43} fill="#F2B83C" stroke={INK} strokeWidth={2.2} transform="rotate(14, 200, 8)" />
                <path d="M 136 -18 Q 152 0, 140 24 M 196 -16 Q 212 4, 198 26" fill="none" stroke="#FFFCE0" strokeWidth={2.8} strokeLinecap="round" opacity={0.9} />
                <ellipse cx={138} cy={-10} rx={9} ry={16} fill="#FFFDF4" opacity={0.82} />
                <ellipse cx={194} cy={-8} rx={9} ry={16} fill="#FFFDF4" opacity={0.82} />
              </g>
            )}
          </g>
        )}

        {prop === "boiled_egg_bowl" && (
          <g transform={`translate(${rightArm.hx + 12}, ${rightArm.hy - 18})`}>
            <circle cx={0} cy={0} r={48} fill={`url(#${gid}_torchGlow)`} opacity={0.68} />
            <ellipse cx={0} cy={0} rx={24} ry={34} fill="#FDE078" stroke={INK} strokeWidth={2.2} />
            <ellipse cx={-6} cy={-10} rx={7} ry={12} fill="#FFFFFF" opacity={0.85} />
          </g>
        )}

        {prop === "bamboo_torch" && (
          <g transform={`translate(${rightArm.hx}, ${rightArm.hy}) rotate(-10)`}>
            <circle cx={0} cy={-115} r={112 + Math.sin(t * 14) * 12} fill={`url(#${gid}_torchGlow)`} opacity={0.82} />
            <rect x={-7} y={-88} width={14} height={116} rx={5} fill="#6E421E" stroke={INK} strokeWidth={2.2} />
            <line x1={-7} y1={-40} x2={7} y2={-40} stroke={INK} strokeWidth={2.0} />
            <path d={`M 0 ${-160 - Math.sin(t * 16) * 8} C 28 -126, 26 -90, 0 -86 C -26 -90, -28 -126, 0 ${-160 - Math.sin(t * 16) * 8} Z`} fill="#FF6E1E" stroke="rgba(120,24,6,0.55)" strokeWidth={2.0} />
            <path d={`M 0 ${-138 - Math.cos(t * 18) * 6} C 14 -114, 12 -92, 0 -90 C -12 -92, -14 -114, 0 ${-138 - Math.cos(t * 18) * 6} Z`} fill="#FFF088" />
          </g>
        )}

        <IllustratedHand x={rightArm.hx} y={rightArm.hy} angleRad={rightArm.a2} skinColor={skinHi} />
      </svg>
    </div>
  );
};
