/**
 * NAGA LOKLUA V11 — CINEMATIC ARTICULATED ILLUSTRATED 2D KANDANGAN 'BAARAK NAGA' CROWD ENGINE
 * Full feature-film character animation matching `FolkloreCharacters2D.tsx`:
 *  - True 2-segment articulated walk cycle (hip -> bending knee -> lifting ankle & pitching foot + double-bounce!)
 *  - Natural 3/4 marching posture oriented along travel direction (no more stiff sideways crab-sliding!)
 *  - Analytical 2-bone arm IK on `pole_bearer` so BOTH hands physically wrap around & heave the vertical
 *    bamboo carry pole in 100% locked motion with the undulating 3D `LivingDragon3D` overhead!
 *  - Energetic Banjar Hadrah / Rebana drumming with sharp strike recoil, drumhead bounce, subtle golden
 *    beat-ripple aura, and joyful chanting expression!
 *  - Pendulum physics on hanging Tanglong lanterns & subtle breeze sway on wet rain umbrellas!
 *  - Live Dragon-Tracking Gaze & Pointing for all roadside spectators + excited tiptoe hops for children!
 */
import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";

export type CrowdGenderAge = "man" | "woman" | "child_boy" | "child_girl";

export type CrowdHeadwear =
  | "none"
  | "laung"
  | "peci"
  | "kerudung"
  | "gelung";

export type CrowdAction =
  | "pole_bearer"
  | "hadrah_drummer"
  | "tanglong_carrier"
  | "umbrella_spectator"
  | "cheering_villager"
  | "warm_watching"
  | "child_tanglong_watch";

export type CrowdDepthLayer = "far" | "mid" | "near";

export type BaarakCitizenProps = {
  id: string;
  archetype: CrowdGenderAge;
  action: CrowdAction;
  x: number;
  y: number;
  scale?: number;
  facing?: 1 | -1;
  depthLayer?: CrowdDepthLayer;
  headwear?: CrowdHeadwear;
  hasMustache?: boolean;
  tunicHi: string;
  tunicLo: string;
  bottomCol: string;
  accentCol?: string;
  headwearCol?: string;
  umbrellaCol?: string;
  umbrellaSpan?: number;
  sasiranganPattern?: boolean;
  /** Exact screen target (px) for the top tip of a dragon carry pole (`pole_bearer`) */
  poleTargetX?: number;
  poleTargetY?: number;
  /** Live screen position (px) of the passing 3D dragon head/chest so spectators turn heads & point naturally! */
  dragonTrackX?: number;
  dragonTrackY?: number;
  /** Walk / motion phase offset so every citizen moves organically */
  phase?: number;
  opacity?: number;
  zIndex?: number;
};

/** Exact UV sockets (u left->right, v bottom->top) of the 5 hanging mini-tanglong joints on `baarak_naga_replica.png` */
export const BAARAK_POLE_SOCKETS: ReadonlyArray<{ u: number; v: number }> = [
  { u: 0.2693, v: 0.2524 },
  { u: 0.4193, v: 0.3631 },
  { u: 0.5521, v: 0.3667 },
  { u: 0.685, v: 0.2393 },
  { u: 0.7914, v: 0.175 },
];

/**
 * Exact 3D -> 2D perspective projection matching `MasterThreeVfxLayer` (`fov=50`, `1080x1920`),
 * `CameraRigV3`, and `LivingDragon3D` (`planeW=5.4`, `aspect=1400/840`, serpentine wave)!
 */
export function projectBaarakDragonSocket(opts: {
  sceneId: 1 | 11;
  sceneProgress: number;
  timeSec: number;
  u: number;
  v: number;
}): { x: number; y: number } {
  const { sceneId, sceneProgress: p, timeSec, u, v } = opts;
  const W = 1080;
  const H = 1920;

  let cx = 0;
  let cy = 0;
  let cz = 8.4;
  let tx = 0;
  let ty = 0;
  let dragPos: [number, number, number];
  let dragRot: [number, number, number];
  let dragScale: number;
  let swimSpeed: number;
  let swimAmp: number;
  let roarIntensity: number;

  if (sceneId === 1) {
    cx = -0.25 + p * 0.72;
    cy = -0.42 - p * 0.14 + Math.sin(timeSec * 0.55) * 0.06;
    cz = 6.25 - p * 0.55;
    tx = 0.35 + p * 0.25;
    ty = -0.58;
    dragPos = [-1.25 + p * 1.10, -0.14 + Math.sin(timeSec * 2.0) * 0.08, -3.1];
    dragRot = [0.02, 0.08, 0.0];
    dragScale = 1.16;
    swimSpeed = 2.3;
    swimAmp = 0.44;
    roarIntensity = 0.22;
  } else {
    cx = Math.sin(timeSec * 0.34) * 0.15;
    cy = -0.22 + p * 0.50;
    cz = 8.35 + p * 0.70;
    tx = 0;
    ty = -0.16 + p * 0.58;
    dragPos = [-1.10 + p * 2.05, -0.18 + Math.sin(timeSec * 2.0) * 0.09, -4.0];
    dragRot = [0.02, 0.04, 0.0];
    dragScale = 0.98;
    swimSpeed = 2.4;
    swimAmp = 0.48;
    roarIntensity = 0.18;
  }

  const planeW = 5.4;
  const planeH = planeW / (1400 / 840);
  let lx = (u - 0.5) * planeW;
  let ly = (v - 0.5) * planeH;
  let lz = 0;

  const smoothstep = (e0: number, e1: number, xVal: number) => {
    const t = Math.max(0, Math.min(1, (xVal - e0) / (e1 - e0)));
    return t * t * (3 - 2 * t);
  };
  const spine = u;
  const groundAnchor = smoothstep(0.06, 0.34, v);
  const tailEnv = (1.32 + (0.22 - 1.32) * smoothstep(0.06, 0.86, spine)) * groundAnchor;
  const phase = spine * 8.6 - timeSec * swimSpeed;
  const waveY = Math.sin(phase) * 0.34 * swimAmp * tailEnv;
  const waveZ = Math.cos(phase * 0.92 + 0.5) * 0.52 * swimAmp * tailEnv;
  const waveX = Math.sin(phase * 2.0) * 0.05 * swimAmp * tailEnv;

  const chestMask = Math.exp(-Math.pow((spine - 0.65) / 0.16, 2)) * groundAnchor;
  const breathe = Math.sin(timeSec * 2.4) * 0.055 * chestMask;
  ly += (v - 0.5) * breathe * 2.0;

  const headMask = smoothstep(0.7, 0.96, spine) * groundAnchor;
  const roarPulse = Math.pow(0.5 + 0.5 * Math.sin(timeSec * 3.8 + 0.7), 2) * roarIntensity;
  lx += headMask * roarPulse * 0.14 + waveX;
  ly += headMask * (Math.sin(timeSec * 2.2) * 0.08 + roarPulse * 0.12) + waveY;
  lz += headMask * roarPulse * 0.24 + waveZ;

  const wp = new THREE.Vector3(lx * dragScale, ly * dragScale, lz * dragScale);
  wp.applyEuler(new THREE.Euler(dragRot[0], dragRot[1], dragRot[2], "XYZ"));
  wp.add(new THREE.Vector3(dragPos[0], dragPos[1], dragPos[2]));

  const cam = new THREE.PerspectiveCamera(50, W / H, 0.1, 80);
  cam.position.set(cx, cy, cz);
  cam.lookAt(tx, ty, -8);
  cam.updateMatrixWorld(true);
  cam.updateProjectionMatrix();

  wp.project(cam);
  return {
    x: (wp.x * 0.5 + 0.5) * W,
    y: (-wp.y * 0.5 + 0.5) * H,
  };
}

const INK = "rgba(24, 14, 10, 0.72)";

type ArmSolution = { ex: number; ey: number; hx: number; hy: number; a1: number; a2: number };

function solveArmFK(sx: number, sy: number, l1: number, a1: number, l2: number, a2Rel: number): ArmSolution {
  const ex = sx + Math.sin(a1) * l1;
  const ey = sy + Math.cos(a1) * l1;
  const a2 = a1 + a2Rel;
  const hx = ex + Math.sin(a2) * l2;
  const hy = ey + Math.cos(a2) * l2;
  return { ex, ey, hx, hy, a1, a2 };
}

/** Exact analytical 2-bone IK so hands physically wrap onto a moving bamboo pole or drum target! */
function solveArmIK(
  sx: number,
  sy: number,
  tx: number,
  ty: number,
  l1: number,
  l2: number,
  bendSign: 1 | -1 = 1,
): ArmSolution {
  const dx = tx - sx;
  const dy = ty - sy;
  const rawDist = Math.hypot(dx, dy);
  const maxReach = (l1 + l2) * 0.97;
  const minReach = Math.abs(l1 - l2) + 8;
  const d = Math.max(minReach, Math.min(maxReach, rawDist));

  const baseAngle = Math.atan2(dx, dy); // 0 = straight down, +PI/2 = right, PI = up (matching solveArmFK!)
  const cosA = Math.max(-1, Math.min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)));
  const a1 = baseAngle - bendSign * Math.acos(cosA);
  const ex = sx + Math.sin(a1) * l1;
  const ey = sy + Math.cos(a1) * l1;
  const hx = sx + (dx / Math.max(1e-4, rawDist)) * d;
  const hy = sy + (dy / Math.max(1e-4, rawDist)) * d;
  const a2 = Math.atan2(hx - ex, hy - ey);
  return { ex, ey, hx, hy, a1, a2 };
}

/** Kinematic 2-segment walking leg with natural forward knee bend & foot lift off wet ground! */
function solveWalkLeg(
  hipX: number,
  hipY: number,
  walkAngle: number,
  strideAmpX: number,
  liftAmpY: number,
  groundY: number,
) {
  // Smooth Contact -> Down -> Passing -> Up stride curve
  const swing = Math.sin(walkAngle);
  const liftRaw = Math.max(0, Math.cos(walkAngle)); // Peaks cleanly right as foot swings forward!
  const footLift = Math.pow(liftRaw, 1.35) * liftAmpY;
  const footX = hipX + swing * strideAmpX;
  const footY = groundY - footLift;

  // Knee bends naturally FORWARD (+X in local facing-right space!) when leg lifts or passes
  const midX = (hipX + footX) * 0.5;
  const midY = (hipY + footY) * 0.5;
  const kneeForward = 14 + liftRaw * 28 + Math.max(0, swing) * 10;
  const kneeX = midX + kneeForward;
  const kneeY = midY - liftRaw * 12;

  // Foot pitch: toes tilt slightly up on heel-strike, down on push-off!
  const footTiltDeg = swing > 0 ? -12 * Math.min(1, liftRaw * 1.4) : 16 * Math.min(1, -swing);
  return { hipX, hipY, kneeX, kneeY, footX, footY, footLift, footTiltDeg };
}

const ArticulatedTrouserLeg: React.FC<{
  leg: ReturnType<typeof solveWalkLeg>;
  color: string;
  shoeColor: string;
  width: number;
  highlight?: boolean;
}> = ({ leg, color, shoeColor, width, highlight = false }) => {
  const path = `M ${leg.hipX} ${leg.hipY} Q ${leg.kneeX} ${leg.kneeY}, ${leg.footX} ${leg.footY - 10}`;
  return (
    <g>
      <path d={path} fill="none" stroke={INK} strokeWidth={width + 5.2} strokeLinecap="round" strokeLinejoin="round" />
      <path d={path} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" />
      {highlight && (
        <path
          d={`M ${leg.hipX + 4} ${leg.hipY + 8} Q ${leg.kneeX + 4} ${leg.kneeY}, ${leg.footX + 3} ${leg.footY - 16}`}
          fill="none"
          stroke="rgba(255, 224, 168, 0.14)"
          strokeWidth={width * 0.24}
          strokeLinecap="round"
        />
      )}
      <g transform={`translate(${leg.footX + 8}, ${leg.footY}) rotate(${leg.footTiltDeg})`}>
        <ellipse cx={0} cy={0} rx={27} ry={10.5} fill={shoeColor} stroke={INK} strokeWidth={2.0} />
      </g>
    </g>
  );
};

const CrowdSleevedArm: React.FC<{
  sx: number;
  sy: number;
  ex: number;
  ey: number;
  hx: number;
  hy: number;
  sleeveColor: string;
  forearmColor: string;
  width: number;
  fullSleeve?: boolean;
}> = ({ sx, sy, ex, ey, hx, hy, sleeveColor, forearmColor, width, fullSleeve = false }) => {
  const fullPath = `M ${sx} ${sy} Q ${ex} ${ey}, ${hx} ${hy}`;
  const t = 0.52;
  const q0x = sx + (ex - sx) * t;
  const q0y = sy + (ey - sy) * t;
  const q1x = ex + (hx - ex) * t;
  const q1y = ey + (hy - ey) * t;
  const bx = q0x + (q1x - q0x) * t;
  const by = q0y + (q1y - q0y) * t;
  const upperPath = fullSleeve ? fullPath : `M ${sx} ${sy} Q ${q0x} ${q0y}, ${bx} ${by}`;

  return (
    <g>
      <path d={fullPath} fill="none" stroke={INK} strokeWidth={width + 4.2} strokeLinecap="round" strokeLinejoin="round" />
      <path d={fullPath} fill="none" stroke={forearmColor} strokeWidth={width - 1} strokeLinecap="round" strokeLinejoin="round" />
      {!fullSleeve && (
        <>
          <path d={upperPath} fill="none" stroke={INK} strokeWidth={width + 5.4} strokeLinecap="round" />
          <path d={upperPath} fill="none" stroke={sleeveColor} strokeWidth={width + 1.4} strokeLinecap="round" />
        </>
      )}
      <path d={upperPath} fill="none" stroke="rgba(255, 226, 174, 0.16)" strokeWidth={Math.max(3.5, width * 0.22)} strokeLinecap="round" />
    </g>
  );
};

const CrowdHand: React.FC<{ x: number; y: number; angleRad: number; skinColor: string }> = ({
  x,
  y,
  angleRad,
  skinColor,
}) => {
  const deg = (angleRad * 180) / Math.PI;
  return (
    <g transform={`translate(${x}, ${y}) rotate(${deg})`}>
      <path
        d="M -10 -4 C -13 8, -10 19, -2 21 C 7 22, 12 16, 11 5 C 16 6, 18 2, 13 -3 C 9 -6, 4 -6, -10 -4 Z"
        fill={skinColor}
        stroke={INK}
        strokeWidth={2.0}
        strokeLinejoin="round"
      />
    </g>
  );
};

/** Glowing traditional Banjar hexagonal Tanglong lantern prop with lively candle pulse */
const HandheldTanglongSVG: React.FC<{
  x: number;
  y: number;
  size: number;
  gid: string;
  primary?: string;
  accent?: string;
  swayDeg?: number;
  candlePulse?: number;
}> = ({ x, y, size, gid, primary = "#FFBE48", accent = "#D83A22", swayDeg = 0, candlePulse = 1.0 }) => {
  const s = size;
  return (
    <g transform={`translate(${x}, ${y}) rotate(${swayDeg})`}>
      <circle cx={0} cy={s * 1.1} r={s * (3.6 + candlePulse * 0.4)} fill={`url(#${gid}_lglow)`} opacity={0.82 * candlePulse} />
      <line x1={0} y1={0} x2={0} y2={s * 0.55} stroke="#2C1B12" strokeWidth={2.4} />
      <polygon
        points={`${-s * 0.36},${s * 0.45} ${s * 0.36},${s * 0.45} ${s * 0.22},${s * 0.26} ${-s * 0.22},${s * 0.26}`}
        fill="#281610"
      />
      <polygon
        points={`${-s * 0.44},${s * 0.48} ${s * 0.44},${s * 0.48} ${s * 0.66},${s * 1.12} ${s * 0.40},${s * 1.78} ${-s * 0.40},${s * 1.78} ${-s * 0.66},${s * 1.12}`}
        fill={primary}
        stroke="#461A10"
        strokeWidth={2.2}
      />
      <polygon
        points={`${-s * 0.24},${s * 0.70} ${s * 0.24},${s * 0.70} ${s * 0.38},${s * 1.12} ${s * 0.22},${s * 1.54} ${-s * 0.22},${s * 1.54} ${-s * 0.38},${s * 1.12}`}
        fill="#FFF6CE"
        opacity={0.92}
      />
      <path
        d={`M ${-s * 0.44} ${s * 0.48} L ${-s * 0.22} ${s * 1.12} L ${-s * 0.40} ${s * 1.78} M ${s * 0.44} ${s * 0.48} L ${s * 0.22} ${s * 1.12} L ${s * 0.40} ${s * 1.78}`}
        fill="none"
        stroke={accent}
        strokeWidth={2.0}
      />
      <line x1={0} y1={s * 1.78} x2={0} y2={s * 2.38} stroke={accent} strokeWidth={3.0} strokeLinecap="round" />
    </g>
  );
};

export const BaarakCitizen2D: React.FC<BaarakCitizenProps> = ({
  id,
  archetype,
  action,
  x,
  y,
  scale = 0.75,
  facing = 1,
  depthLayer = "mid",
  headwear = "none",
  hasMustache = false,
  tunicHi,
  tunicLo,
  bottomCol,
  accentCol = "#E6B44C",
  headwearCol = "#8E2620",
  umbrellaCol = "#1E4B5A",
  umbrellaSpan = 1.0,
  sasiranganPattern = false,
  poleTargetX,
  poleTargetY,
  dragonTrackX,
  dragonTrackY,
  phase = 0,
  opacity = 1,
  zIndex = 24,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const isChild = archetype === "child_boy" || archetype === "child_girl";
  const isWoman = archetype === "woman";
  const isGirl = archetype === "child_girl";
  const isMarching =
    action === "pole_bearer" || action === "hadrah_drummer" || action === "tanglong_carrier";

  // Warm Kandangan night rain & golden tanglong lantern atmospheric grading per depth layer
  const candlePulse = 0.94 + Math.sin(t * 9.8 + phase) * 0.06;
  const lanternFlicker = Math.sin(t * 9.2 + phase) * 0.02;
  const depthFilter =
    depthLayer === "far"
      ? `brightness(${(0.66 + lanternFlicker).toFixed(3)}) contrast(0.96) saturate(0.84) sepia(0.14)`
      : depthLayer === "mid"
        ? `brightness(${(0.84 + lanternFlicker).toFixed(3)}) contrast(1.06) saturate(1.06) sepia(0.16)`
        : `brightness(${(0.90 + lanternFlicker).toFixed(3)}) contrast(1.07) saturate(1.08) sepia(0.14)`;

  const roleScale = isChild ? 0.76 : isWoman ? 0.93 : 1.02;
  const effectiveScale = scale * roleScale;

  // --- 1. TRUE WALKING STRIDE & EXPRESSIVE BODY MOTION ---
  // Walk tempo ~106 BPM matching our Banjar hadrah/rebana beat!
  const walkAngle = t * 5.55 + phase;
  const doubleBounce = isMarching
    ? -Math.abs(Math.sin(walkAngle)) * 13.5 + 4 // Crisp Contact -> Passing -> Contact double-bounce!
    : Math.sin(t * 2.1 + phase) * 2.6;

  // Excited tiptoe hops for watching children!
  const childHopPhase = t * 4.1 + phase;
  const childHopWave = action === "child_tanglong_watch" ? Math.pow(Math.max(0, Math.sin(childHopPhase)), 2.2) : 0;
  const childHopY = -childHopWave * 19;

  // Dynamic Banjar Hadrah / Rebana strike impulse (DUNG-TAK-TAK rhythm!)
  const hadrahBeat =
    action === "hadrah_drummer"
      ? Math.pow(Math.max(0, Math.sin(t * 11.1 + phase)), 5) * 0.85 +
        Math.pow(Math.max(0, Math.sin(t * 5.55 + phase + 0.35)), 4) * 0.45
      : 0;
  const hadrahStrike = Math.min(1, hadrahBeat);

  // Live Dragon-Tracking vector in local facing-normalized space!
  let trackDxNorm = isMarching ? 0.65 : 0.25;
  let trackDyNorm = -0.55;
  if (!isMarching && dragonTrackX !== undefined && dragonTrackY !== undefined) {
    const rawDx = (dragonTrackX - x) * facing;
    const rawDy = dragonTrackY - (y - 320 * effectiveScale);
    trackDxNorm = Math.max(-1, Math.min(1, rawDx / 420));
    trackDyNorm = Math.max(-1, Math.min(0.4, rawDy / 520));
  }

  // Facial 3/4 orientation shift: marchers look proudly 3/4 forward-right; spectators dynamically pan heads toward passing dragon!
  const faceShiftX = isMarching ? 8.5 : trackDxNorm * 9.5;
  const eyeGazeX = isMarching ? 2.6 : trackDxNorm * 3.8;
  const eyeGazeY = isMarching ? -1.4 : trackDyNorm * 2.4;

  // Convert external screen-space `poleTargetX, poleTargetY` into local SVG coordinates!
  let poleTopLocalX = 335;
  let poleTopLocalY = 20;
  if (action === "pole_bearer" && poleTargetX !== undefined && poleTargetY !== undefined) {
    poleTopLocalX = 260 + (poleTargetX - x) / (effectiveScale * facing);
    poleTopLocalY = 780 + (poleTargetY - y) / effectiveScale;
  }

  // Subtle torso lean & vertical pole-heave responsiveness
  const poleHeave = action === "pole_bearer" ? Math.max(-18, Math.min(18, (80 - poleTopLocalY) * 0.08)) : 0;
  let torsoLean = isMarching
    ? 0.085 + Math.sin(walkAngle * 2) * 0.025 + hadrahStrike * 0.03
    : trackDxNorm * 0.045 + Math.sin(t * 1.5 + phase) * 0.018;
  let headTilt = isMarching
    ? -0.11 + Math.sin(walkAngle) * 0.035 + hadrahStrike * 0.05
    : trackDyNorm * 0.16 + trackDxNorm * 0.06 + Math.sin(t * 1.8 + phase) * 0.025;

  const cx = 260;
  const hipY = (isChild ? 528 : 500) + doubleBounce + childHopY - poleHeave * 0.35;
  const torsoH = isChild ? 162 : isWoman ? 186 : 196;
  const shX = cx + Math.sin(torsoLean) * torsoH;
  const shY = hipY - Math.cos(torsoLean) * torsoH;
  const neckLen = isChild ? 19 : 25;
  const neckX = shX + Math.sin(torsoLean) * neckLen;
  const neckY = shY - Math.cos(torsoLean) * neckLen;
  const headX = neckX + Math.sin(headTilt) * 16 + (isMarching ? 4 : 0);
  const headY = neckY - (isChild ? 66 : 62);

  // Narrow shoulders slightly in 3/4 marching view so body feels naturally turned toward travel direction!
  const shHalf = archetype === "man" ? (isMarching ? 48 : 56) : isWoman ? (isMarching ? 38 : 44) : 42;
  const armL1 = isChild ? 80 : 98;
  const armL2 = isChild ? 72 : 90;
  const armW = archetype === "man" ? 32 : 25;

  // --- 2. ARTICULATED ARM KINEMATICS (TRUE 2-HAND POLE IK / ENERGETIC REBANA / TRACKING POINT!) ---
  let leftArm: ArmSolution;
  let rightArm: ArmSolution;

  // Anchor points for `pole_bearer` bamboo shaft cleanly in front of the bearer (NEVER crossing face/chin!)
  const poleGripTopX = Math.max(shX + 82, Math.min(shX + 126, poleTopLocalX));
  const poleGripTopY = shY - 54 - poleHeave * 0.9;
  const poleGripBotX = poleGripTopX - (poleTopLocalX - poleGripTopX) * 0.16;
  const poleGripBotY = shY + 32 - poleHeave * 0.6;

  if (action === "pole_bearer") {
    // True 2-hand analytical IK with natural OUTWARD-DOWNWARD elbow bend (bendSign = +1)!
    leftArm = solveArmIK(shX - shHalf + 10, shY + 24, poleGripBotX, poleGripBotY, armL1, armL2, 1);
    rightArm = solveArmIK(shX + shHalf - 4, shY + 24, poleGripTopX, poleGripTopY, armL1, armL2, 1);
  } else if (action === "hadrah_drummer") {
    // Left arm firmly cradles wooden rebana drum; right elbow stays naturally low & forearm slaps crisply!
    const drumBounceY = hadrahStrike * 7;
    leftArm = solveArmFK(shX - shHalf + 10, shY + 24, armL1, 0.72, armL2, 1.04);
    const slapTargetX = leftArm.hx + 28 + (1 - hadrahStrike) * 46;
    const slapTargetY = leftArm.hy - 6 + drumBounceY + (1 - hadrahStrike) * 24;
    rightArm = solveArmIK(shX + shHalf - 6, shY + 24, slapTargetX, slapTargetY, armL1, armL2, 1);
  } else if (action === "tanglong_carrier") {
    // Natural counter-swinging left arm while right hand holds swaying bamboo tanglong pole!
    const armSwing = Math.sin(walkAngle) * 0.44;
    const poleBob = Math.sin(walkAngle * 2) * 0.05;
    leftArm = solveArmFK(shX - shHalf, shY + 24, armL1, -0.18 - armSwing, armL2, 0.42 + Math.max(0, -armSwing) * 0.35);
    rightArm = solveArmFK(shX + shHalf, shY + 24, armL1, 1.38 + poleBob, armL2, 0.48 - poleBob);
  } else if (action === "umbrella_spectator") {
    const breeze = Math.sin(t * 1.7 + phase) * 0.032;
    leftArm = solveArmFK(shX - shHalf, shY + 24, armL1, -0.14 + breeze * 0.5, armL2, 0.28);
    rightArm = solveArmFK(shX + shHalf, shY + 24, armL1, 0.64 + breeze, armL2, 1.56 - breeze * 0.6);
  } else if (action === "cheering_villager") {
    const wave = Math.sin(t * 4.6 + phase);
    leftArm = solveArmFK(shX - shHalf, shY + 24, armL1, -0.16 + wave * 0.04, armL2, 0.32);
    rightArm = solveArmFK(shX + shHalf, shY + 24, armL1, 1.34 + wave * 0.16, armL2, 1.34 + Math.sin(t * 4.6 + phase - 0.5) * 0.44);
  } else if (action === "warm_watching") {
    const breathe = Math.sin(t * 1.8 + phase) * 0.035;
    leftArm = solveArmFK(shX - shHalf, shY + 24, armL1, -0.14, armL2, 0.30);
    rightArm = solveArmFK(shX + shHalf, shY + 24, armL1, 0.32 + breathe, armL2, -1.68 + breathe * 0.6);
  } else {
    // `child_tanglong_watch`: Left hand carries glowing mini-tanglong, right arm excitedly POINTS tracking the passing dragon!
    const excite = Math.sin(t * 4.1 + phase);
    leftArm = solveArmFK(shX - shHalf, shY + 24, armL1, -0.58 + excite * 0.08, armL2, -0.42 - childHopWave * 0.15);
    const pointAngle = 1.98 + trackDxNorm * 0.26 - trackDyNorm * 0.20 + childHopWave * 0.14;
    rightArm = solveArmFK(shX + shHalf, shY + 24, armL1, pointAngle, armL2, 0.18 + excite * 0.08);
  }

  // --- 3. ARTICULATED 2-SEGMENT WALK LEGS ---
  const backLeg = solveWalkLeg(cx - 16, hipY + 12, walkAngle + Math.PI, isMarching ? 46 : 0, isMarching ? 34 : 0, 772 + childHopY);
  const frontLeg = solveWalkLeg(cx + 16, hipY + 12, walkAngle, isMarching ? 46 : 0, isMarching ? 34 : 0, 772 + childHopY);

  const skinHi = isWoman || isChild ? "#E6B48C" : "#C98E64";
  const skinLo = isWoman || isChild ? "#BA7E58" : "#935A38";
  const rimColor = "rgba(255, 206, 118, 0.78)";

  const eyeY = headY + (isChild ? 5 : 3);
  const eyeLx = headX + faceShiftX - (isChild ? 23 : 21);
  const eyeRx = headX + faceShiftX + (isChild ? 24 : 23);
  const blink = ((t * 0.25 + phase * 0.17) % 1) > 0.962;

  // Expressive chanting/amazed mouth motion for drummers & excited children!
  const chantingOpen = action === "hadrah_drummer" ? Math.max(0, Math.sin(t * 4.8 + phase)) : 0;
  const childAmazed = action === "child_tanglong_watch" ? 0.5 + 0.5 * childHopWave : 0;

  const gid = `bk_${id}`;
  const fullSleeve = isWoman || headwear === "kerudung" || action === "hadrah_drummer" || action === "pole_bearer";
  const shadowScale = isMarching ? 0.92 + Math.abs(Math.sin(walkAngle)) * 0.16 : 1 - childHopWave * 0.16;

  // Pendulum swing angle for hanging lanterns (driven by walking acceleration + breeze!)
  const lanternPendulumDeg = isMarching
    ? -Math.cos(walkAngle) * 14 + Math.sin(t * 2.6 + phase) * 4
    : Math.sin(t * 3.2 + phase) * 8 + childHopWave * 10;

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: 520,
        height: 820,
        transform: `translate(-260px, -780px) scale(${effectiveScale}) scaleX(${facing})`,
        transformOrigin: "260px 780px",
        opacity,
        pointerEvents: "none",
        filter: `${depthFilter} drop-shadow(0 12px 20px rgba(4, 6, 12, 0.56))`,
        zIndex,
      }}
    >
      <svg width={520} height={820} viewBox="0 0 520 820" style={{ overflow: "visible" }}>
        <defs>
          <radialGradient id={`${gid}_skin`} cx="35%" cy="28%" r="72%">
            <stop offset="0%" stopColor={skinHi} />
            <stop offset="60%" stopColor={skinLo} />
            <stop offset="100%" stopColor="#6B4028" />
          </radialGradient>
          <linearGradient id={`${gid}_tunic`} x1="0" y1="0" x2="1" y2="0.88">
            <stop offset="0%" stopColor={tunicHi} />
            <stop offset="65%" stopColor={tunicLo} />
            <stop offset="100%" stopColor="#12161E" />
          </linearGradient>
          <linearGradient id={`${gid}_bot`} x1="0" y1="0" x2="1" y2="0.9">
            <stop offset="0%" stopColor={bottomCol} />
            <stop offset="100%" stopColor="#0D1118" />
          </linearGradient>
          <linearGradient id={`${gid}_hair`} x1="0.2" y1="0" x2="0.8" y2="1">
            <stop offset="0%" stopColor="#322420" />
            <stop offset="58%" stopColor="#191210" />
            <stop offset="100%" stopColor="#0C0808" />
          </linearGradient>
          <radialGradient id={`${gid}_lglow`} cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="rgba(255, 224, 120, 0.88)" />
            <stop offset="48%" stopColor="rgba(255, 140, 42, 0.34)" />
            <stop offset="100%" stopColor="rgba(255, 100, 20, 0)" />
          </radialGradient>
        </defs>

        {/* Dynamic ground contact shadow breathing with stride / child hop */}
        <ellipse cx={260} cy={782} rx={94 * shadowScale} ry={17 * shadowScale} fill="rgba(4, 6, 12, 0.56)" />

        {/* BACK ARM */}
        <CrowdSleevedArm
          sx={shX - shHalf + (isMarching ? 8 : 0)}
          sy={shY + 24}
          ex={leftArm.ex}
          ey={leftArm.ey}
          hx={leftArm.hx}
          hy={leftArm.hy}
          sleeveColor={tunicLo}
          forearmColor={fullSleeve ? tunicLo : skinLo}
          width={armW}
          fullSleeve={fullSleeve}
        />
        <CrowdHand x={leftArm.hx} y={leftArm.hy} angleRad={leftArm.a2} skinColor={skinLo} />

        {/* Child handheld glowing mini-Tanglong with pendulum physics! */}
        {action === "child_tanglong_watch" && (
          <g>
            <line
              x1={leftArm.hx - 8}
              y1={leftArm.hy + 6}
              x2={leftArm.hx - 48}
              y2={leftArm.hy - 56}
              stroke="#5A3416"
              strokeWidth={7}
              strokeLinecap="round"
            />
            <HandheldTanglongSVG
              x={leftArm.hx - 48}
              y={leftArm.hy - 54}
              size={28}
              gid={gid}
              swayDeg={lanternPendulumDeg}
              candlePulse={candlePulse}
            />
          </g>
        )}

        {/* LOWER GARMENT & TRUE ARTICULATED LEGS WITH KNEE BEND + FOOT LIFT! */}
        <g>
          {isWoman || isGirl || action === "hadrah_drummer" ? (
            <>
              {/* Peeking articulated stepping shoes beneath billowing sarung hem! */}
              <g transform={`translate(${backLeg.footX}, ${backLeg.footY}) rotate(${backLeg.footTiltDeg})`}>
                <ellipse cx={0} cy={0} rx={24} ry={9.5} fill="#1E1614" stroke={INK} strokeWidth={2.0} />
              </g>
              <g transform={`translate(${frontLeg.footX}, ${frontLeg.footY}) rotate(${frontLeg.footTiltDeg})`}>
                <ellipse cx={0} cy={0} rx={25} ry={9.5} fill="#2C221E" stroke={INK} strokeWidth={2.0} />
              </g>
              {/* Dynamic billowing Sarung / Long Skirt responding to real knee stride */}
              {(() => {
                const swayBack = isMarching ? Math.sin(walkAngle + Math.PI) * 24 : 0;
                const swayFront = isMarching ? Math.sin(walkAngle) * 28 : 0;
                const hemY = 752 + childHopY + doubleBounce * 0.35;
                const wTop = isChild ? 50 : 60;
                const wBot = isChild ? 58 : 70;
                return (
                  <>
                    <path
                      d={`M ${cx - wTop} ${hipY - 8}
                         C ${cx - wBot + swayBack * 0.5} ${hipY + 110}, ${cx - wBot + swayBack} ${hemY - 12}, ${cx - wBot + swayBack} ${hemY}
                         Q ${cx + (swayBack + swayFront) * 0.3} ${hemY + 12}, ${cx + wBot + swayFront} ${hemY}
                         C ${cx + wBot + swayFront} ${hemY - 12}, ${cx + wBot + swayFront * 0.5} ${hipY + 110}, ${cx + wTop} ${hipY - 8} Z`}
                      fill={`url(#${gid}_bot)`}
                      stroke={INK}
                      strokeWidth={2.4}
                      strokeLinejoin="round"
                    />
                    <path d={`M ${cx - wBot + 4 + swayBack * 0.8} ${hemY - 50} Q ${cx} ${hemY - 40}, ${cx + wBot - 4 + swayFront * 0.8} ${hemY - 50}`} fill="none" stroke={accentCol} strokeWidth={6} opacity={0.80} />
                    <path d={`M ${cx - wBot + 4 + swayBack * 0.88} ${hemY - 30} Q ${cx} ${hemY - 22}, ${cx + wBot - 4 + swayFront * 0.88} ${hemY - 30}`} fill="none" stroke="rgba(255,244,210,0.45)" strokeWidth={3} />
                    {action === "hadrah_drummer" && (
                      <path d={`M ${cx - 20} ${hipY + 16} Q ${cx - 24 + swayBack * 0.5} ${hipY + 130}, ${cx - 26 + swayBack * 0.7} ${hemY - 6} M ${cx + 20} ${hipY + 16} Q ${cx + 24 + swayFront * 0.5} ${hipY + 130}, ${cx + 26 + swayFront * 0.7} ${hemY - 6}`} fill="none" stroke="rgba(255,255,255,0.13)" strokeWidth={7} />
                    )}
                  </>
                );
              })()}
            </>
          ) : archetype === "child_boy" ? (
            <>
              {/* Youthful Boy Shorts + Bouncing Bare Shins */}
              <path d={`M ${cx - 38} ${624 + childHopY} L ${cx - 36} ${764 + childHopY} L ${cx - 14} ${764 + childHopY} L ${cx - 12} ${624 + childHopY} Z`} fill={skinLo} stroke={INK} strokeWidth={2.0} />
              <path d={`M ${cx + 14} ${624 + childHopY} L ${cx + 18} ${764 + childHopY} L ${cx + 40} ${764 + childHopY} L ${cx + 42} ${624 + childHopY} Z`} fill={skinHi} stroke={INK} strokeWidth={2.0} />
              <ellipse cx={cx - 22} cy={772 + childHopY} rx={23} ry={9} fill="#2A221D" stroke={INK} strokeWidth={2.0} />
              <ellipse cx={cx + 32} cy={772 + childHopY} rx={23} ry={9} fill="#362C26" stroke={INK} strokeWidth={2.0} />
              <path
                d={`M ${cx - 52} ${hipY - 8} L ${cx - 56} ${636 + childHopY} L ${cx - 8} ${636 + childHopY} L ${cx} ${hipY + 46} L ${cx + 8} ${636 + childHopY} L ${cx + 56} ${636 + childHopY} L ${cx + 52} ${hipY - 8} Z`}
                fill={`url(#${gid}_bot)`}
                stroke={INK}
                strokeWidth={2.2}
                strokeLinejoin="round"
              />
            </>
          ) : isMarching ? (
            <>
              {/* TRUE 2-SEGMENT ARTICULATED MARCHING TROUSER LEGS (Knee Bend + Foot Lift + Pitching Shoes!) */}
              <ArticulatedTrouserLeg leg={backLeg} color="#12171E" shoeColor="#181311" width={46} />
              <ArticulatedTrouserLeg leg={frontLeg} color={bottomCol} shoeColor="#2B2320" width={48} highlight />
            </>
          ) : (
            <>
              {/* Standing Adult Men Trousers */}
              <path
                d={`M ${cx - 64} ${hipY - 8} L ${cx - 64} 758 L ${cx - 12} 758 L ${cx} ${hipY + 62} L ${cx + 12} 758 L ${cx + 64} 758 L ${cx + 64} ${hipY - 8} Z`}
                fill={`url(#${gid}_bot)`}
                stroke={INK}
                strokeWidth={2.4}
                strokeLinejoin="round"
              />
              <ellipse cx={cx - 34} cy={772} rx={28} ry={10} fill="#1E1816" stroke={INK} strokeWidth={2.0} />
              <ellipse cx={cx + 38} cy={772} rx={28} ry={10} fill="#2B2320" stroke={INK} strokeWidth={2.0} />
            </>
          )}
        </g>

        {/* UPPER TORSO GARMENT */}
        <g transform={`translate(${(cx + shX) * 0.5}, ${(hipY + shY) * 0.5}) rotate(${(torsoLean * 180) / Math.PI})`}>
          <path
            d={
              isWoman
                ? "M -50 -88 C -56 -104, 56 -104, 50 -88 L 47 26 Q 52 72, 66 116 C 66 128, -66 128, -66 116 Q -52 72, -47 26 Z"
                : isChild
                  ? "M -50 -76 C -54 -90, 54 -90, 50 -76 L 56 86 C 56 98, -56 98, -56 86 Z"
                  : isMarching
                    ? "M -62 -94 C -68 -112, 68 -112, 62 -94 L 62 106 C 62 120, -62 120, -62 106 Z"
                    : "M -70 -94 C -76 -112, 76 -112, 70 -94 L 70 106 C 70 120, -70 120, -70 106 Z"
            }
            fill={`url(#${gid}_tunic)`}
            stroke={INK}
            strokeWidth={2.4}
            strokeLinejoin="round"
          />
          {sasiranganPattern && (
            <g opacity={0.78}>
              <path d="M -52 -56 Q -14 -38, 14 -52 T 56 -36" fill="none" stroke={accentCol} strokeWidth={5.5} strokeLinecap="round" />
              <path d="M -54 -12 Q -10 8, 18 -8 T 56 12" fill="none" stroke={accentCol} strokeWidth={5.0} strokeLinecap="round" />
              <path d="M -54 32 Q -10 52, 18 34 T 56 54" fill="none" stroke={accentCol} strokeWidth={4.5} strokeLinecap="round" />
              <path d="M -46 -96 Q 10 -10, 56 72 L 36 94 Q -14 14, -56 -74 Z" fill={accentCol} stroke={INK} strokeWidth={1.8} opacity={0.88} />
            </g>
          )}
          <path
            d={isChild ? "M -18 -82 L 0 -46 L 18 -82" : `M ${isMarching ? -14 : -20} -98 L ${isMarching ? 6 : 0} -52 L ${isMarching ? 26 : 20} -98`}
            fill="none"
            stroke={accentCol}
            strokeWidth={4.0}
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <line x1={isMarching ? 6 : 0} y1={isChild ? -46 : -52} x2={isMarching ? 6 : 0} y2={isChild ? 44 : 54} stroke={accentCol} strokeWidth={2.4} opacity={0.62} />
          <rect
            x={isWoman ? -54 : isChild ? -56 : isMarching ? -64 : -72}
            y={isChild ? 48 : 60}
            width={isWoman ? 108 : isChild ? 112 : isMarching ? 128 : 144}
            height={22}
            rx={6}
            fill={accentCol}
            stroke={INK}
            strokeWidth={1.9}
          />
          <path
            d={isWoman ? "M -46 -82 L -46 24 L -58 106" : isChild ? "M -46 -70 L -50 78" : isMarching ? "M -58 -86 L -58 96" : "M -66 -86 L -66 96"}
            fill="none"
            stroke={rimColor}
            strokeWidth={3.8}
            strokeLinecap="round"
            opacity={0.48}
          />
        </g>

        {/* NECK */}
        <path
          d={
            archetype === "man"
              ? `M ${shX - 21} ${shY - 12} L ${neckX - 18} ${neckY - 20} L ${neckX + 18} ${neckY - 20} L ${shX + 21} ${shY - 12} Z`
              : `M ${shX - 14} ${shY - 12} L ${neckX - 12} ${neckY - 20} L ${neckX + 12} ${neckY - 20} L ${shX + 14} ${shY - 12} Z`
          }
          fill={skinLo}
          stroke={INK}
          strokeWidth={2.0}
        />

        {/* SCULPTED HEAD WITH LIVE 3/4 ORIENTATION & DRAGON-TRACKING GAZE! */}
        <g transform={`rotate(${(headTilt * 180) / Math.PI}, ${headX}, ${headY})`}>
          {headwear === "kerudung" && (
            <path
              d={`M ${headX - 66} ${headY - 12}
                 C ${headX - 72} ${headY - 88}, ${headX + 72} ${headY - 88}, ${headX + 66} ${headY - 12}
                 C ${headX + 72} ${headY + 56}, ${headX + 54} ${headY + 114}, ${headX + 26} ${headY + 126}
                 Q ${headX} ${headY + 136}, ${headX - 38} ${headY + 124}
                 C ${headX - 64} ${headY + 106}, ${headX - 72} ${headY + 50}, ${headX - 66} ${headY - 12} Z`}
              fill={headwearCol}
              stroke={INK}
              strokeWidth={2.4}
              strokeLinejoin="round"
            />
          )}
          {headwear === "gelung" && (
            <g>
              <circle cx={headX - 62} cy={headY + 4} r={34} fill={`url(#${gid}_hair)`} stroke={INK} strokeWidth={2.2} />
              <path d={`M ${headX - 56} ${headY - 22} Q ${headX - 42} ${headY}, ${headX - 54} ${headY + 26}`} fill="none" stroke="#E8B248" strokeWidth={4.2} strokeLinecap="round" />
              <circle cx={headX - 50} cy={headY - 12} r={6.8} fill="#FFFDF4" stroke={INK} strokeWidth={1.3} />
            </g>
          )}

          {headwear !== "kerudung" && (
            <>
              <ellipse cx={headX - (isWoman ? 52 : isChild ? 60 : 58)} cy={headY + 8} rx={10} ry={15} fill={skinLo} stroke={INK} strokeWidth={2.0} />
              <ellipse cx={headX + (isWoman ? 52 : isChild ? 60 : 58)} cy={headY + 8} rx={10} ry={15} fill={skinHi} stroke={INK} strokeWidth={2.0} />
              {isWoman && (
                <>
                  <circle cx={headX - 52} cy={headY + 23} r={4.8} fill="#F8CA56" stroke={INK} strokeWidth={1.3} />
                  <circle cx={headX + 52} cy={headY + 23} r={4.8} fill="#F8CA56" stroke={INK} strokeWidth={1.3} />
                </>
              )}
            </>
          )}

          <path
            d={
              isWoman
                ? `M ${headX - 51} ${headY - 16}
                   C ${headX - 53} ${headY - 74}, ${headX + 53} ${headY - 74}, ${headX + 51} ${headY - 16}
                   C ${headX + 50} ${headY + 34}, ${headX + 25} ${headY + 66}, ${headX} ${headY + 71}
                   C ${headX - 25} ${headY + 66}, ${headX - 50} ${headY + 34}, ${headX - 51} ${headY - 16} Z`
                : isChild
                  ? `M ${headX - 60} ${headY - 12}
                     C ${headX - 64} ${headY - 80}, ${headX + 64} ${headY - 80}, ${headX + 60} ${headY - 12}
                     C ${headX + 62} ${headY + 40}, ${headX + 40} ${headY + 68}, ${headX} ${headY + 70}
                     C ${headX - 40} ${headY + 68}, ${headX - 62} ${headY + 40}, ${headX - 60} ${headY - 12} Z`
                  : `M ${headX - 57} ${headY - 18}
                     C ${headX - 58} ${headY - 78}, ${headX + 58} ${headY - 78}, ${headX + 57} ${headY - 18}
                     L ${headX + 55} ${headY + 30}
                     C ${headX + 50} ${headY + 62}, ${headX + 27} ${headY + 74}, ${headX} ${headY + 75}
                     C ${headX - 27} ${headY + 74}, ${headX - 50} ${headY + 62}, ${headX - 55} ${headY + 30} Z`
            }
            fill={`url(#${gid}_skin)`}
            stroke={INK}
            strokeWidth={2.3}
            strokeLinejoin="round"
          />

          <ellipse cx={headX + faceShiftX - 28} cy={headY + 22} rx={isChild ? 16 : 12} ry={isChild ? 9 : 7} fill={isChild ? "rgba(235, 114, 88, 0.28)" : "rgba(224, 114, 84, 0.16)"} />
          <ellipse cx={headX + faceShiftX + 26} cy={headY + 22} rx={isChild ? 15 : 11} ry={isChild ? 9 : 7} fill={isChild ? "rgba(235, 114, 88, 0.25)" : "rgba(224, 114, 84, 0.14)"} />

          {headwear !== "kerudung" ? (
            <path
              d={
                isWoman
                  ? `M ${headX - 54} ${headY - 6} C ${headX - 58} ${headY - 80}, ${headX + 58} ${headY - 80}, ${headX + 54} ${headY - 6} Q ${headX + 18} ${headY - 44}, ${headX - 6} ${headY - 32} Q ${headX - 30} ${headY - 44}, ${headX - 54} ${headY - 6} Z`
                  : isChild
                    ? `M ${headX - 63} ${headY - 4} C ${headX - 70} ${headY - 84}, ${headX + 68} ${headY - 86}, ${headX + 63} ${headY - 6} Q ${headX + 44} ${headY - 28}, ${headX + 28} ${headY - 12} Q ${headX + 14} ${headY - 32}, ${headX + 2} ${headY - 14} Q ${headX - 14} ${headY - 34}, ${headX - 28} ${headY - 12} Q ${headX - 44} ${headY - 28}, ${headX - 63} ${headY - 4} Z`
                    : `M ${headX - 59} ${headY - 10} C ${headX - 64} ${headY - 84}, ${headX + 62} ${headY - 84}, ${headX + 59} ${headY - 14} Q ${headX + 20} ${headY - 42}, ${headX - 18} ${headY - 44} L ${headX - 38} ${headY - 34} L ${headX - 50} ${headY - 14} Z`
              }
              fill={`url(#${gid}_hair)`}
              stroke={INK}
              strokeWidth={2.2}
              strokeLinejoin="round"
            />
          ) : (
            <path
              d={`M ${headX - 54} ${headY - 18} C ${headX - 56} ${headY - 78}, ${headX + 56} ${headY - 78}, ${headX + 54} ${headY - 18} Q ${headX} ${headY - 52}, ${headX - 54} ${headY - 18} Z`}
              fill={headwearCol}
              stroke={INK}
              strokeWidth={2.2}
            />
          )}

          {headwear === "peci" && (
            <path
              d={`M ${headX - 57} ${headY - 34} L ${headX - 53} ${headY - 88} Q ${headX} ${headY - 96}, ${headX + 53} ${headY - 88} L ${headX + 57} ${headY - 34} Q ${headX} ${headY - 26}, ${headX - 57} ${headY - 34} Z`}
              fill="#19181D"
              stroke={INK}
              strokeWidth={2.2}
              strokeLinejoin="round"
            />
          )}
          {headwear === "laung" && (
            <g>
              <path
                d={`M ${headX - 60} ${headY - 26} L ${headX - 56} ${headY - 70} L ${headX - 12} ${headY - 98} L ${headX + 24} ${headY - 108} L ${headX + 58} ${headY - 64} L ${headX + 60} ${headY - 26} Q ${headX} ${headY - 18}, ${headX - 60} ${headY - 26} Z`}
                fill={headwearCol}
                stroke={INK}
                strokeWidth={2.3}
                strokeLinejoin="round"
              />
              <path d={`M ${headX - 56} ${headY - 36} Q ${headX} ${headY - 28}, ${headX + 56} ${headY - 36}`} fill="none" stroke="#F2C258" strokeWidth={4.5} />
              <path d={`M ${headX - 10} ${headY - 94} L ${headX + 22} ${headY - 102} L ${headX + 46} ${headY - 62}`} fill="none" stroke="#F2C258" strokeWidth={3.2} strokeLinecap="round" />
            </g>
          )}

          {/* 3/4 Oriented Nose */}
          <path
            d={
              isChild
                ? `M ${headX + faceShiftX - 1} ${headY + 16} Q ${headX + faceShiftX + 4} ${headY + 21}, ${headX + faceShiftX - 1} ${headY + 23}`
                : isWoman
                  ? `M ${headX + faceShiftX + 1} ${headY + 7} Q ${headX + faceShiftX + 5} ${headY + 18}, ${headX + faceShiftX} ${headY + 22}`
                  : `M ${headX + faceShiftX + 1} ${headY + 5} Q ${headX + faceShiftX + 9} ${headY + 20}, ${headX + faceShiftX} ${headY + 26}`
            }
            fill="none"
            stroke="rgba(96, 52, 32, 0.65)"
            strokeWidth={archetype === "man" ? 2.6 : 2.0}
            strokeLinecap="round"
          />

          {/* Live Dragon-Tracking Sparkling Eyes! */}
          {blink ? (
            <>
              <path d={`M ${eyeLx - 12} ${eyeY + 2} Q ${eyeLx} ${eyeY + 8}, ${eyeLx + 12} ${eyeY + 2}`} fill="none" stroke={INK} strokeWidth={2.8} strokeLinecap="round" />
              <path d={`M ${eyeRx - 12} ${eyeY + 2} Q ${eyeRx} ${eyeY + 8}, ${eyeRx + 12} ${eyeY + 2}`} fill="none" stroke={INK} strokeWidth={2.8} strokeLinecap="round" />
            </>
          ) : (
            [eyeLx, eyeRx].map((ex, idx) => {
              const erx = isChild ? 14 : isWoman ? 12 : 11.5;
              const ery = isChild ? 11.8 : isWoman ? 9.4 : 8.4;
              const irisR = isChild ? 8.0 : 6.4;
              return (
                <g key={idx}>
                  <ellipse cx={ex} cy={eyeY} rx={erx} ry={ery} fill="#F7F2EA" stroke={INK} strokeWidth={1.7} />
                  <circle cx={ex + eyeGazeX} cy={eyeY + eyeGazeY} r={irisR} fill="#362016" />
                  <circle cx={ex + eyeGazeX} cy={eyeY + eyeGazeY} r={irisR * 0.52} fill="#100907" />
                  <circle cx={ex + eyeGazeX + 2.4} cy={eyeY + eyeGazeY - 2.6} r={isChild ? 3.2 : 2.4} fill="#FFF6D6" />
                  <path
                    d={
                      isWoman
                        ? idx === 0
                          ? `M ${ex - erx - 3.5} ${eyeY - 4} Q ${ex} ${eyeY - ery - 2.5}, ${ex + erx} ${eyeY - 1}`
                          : `M ${ex - erx} ${eyeY - 1} Q ${ex} ${eyeY - ery - 2.5}, ${ex + erx + 3.5} ${eyeY - 4}`
                        : `M ${ex - erx} ${eyeY - 2} Q ${ex} ${eyeY - ery - 2}, ${ex + erx} ${eyeY - 2}`
                    }
                    fill="none"
                    stroke={INK}
                    strokeWidth={isWoman ? 3.2 : 2.4}
                    strokeLinecap="round"
                  />
                </g>
              );
            })
          )}

          {/* Expressive Brows lifting warmly on excitement / drumming */}
          {(() => {
            const browLift = childHopWave * 4.0 + hadrahStrike * 2.5;
            return (
              <>
                <path d={`M ${eyeLx - 13} ${eyeY - 17 - browLift} Q ${eyeLx} ${eyeY - 24 - browLift}, ${eyeLx + 11} ${eyeY - 17 - browLift}`} fill="none" stroke={INK} strokeWidth={archetype === "man" ? 4.2 : 2.3} strokeLinecap="round" />
                <path d={`M ${eyeRx - 11} ${eyeY - 17 - browLift} Q ${eyeRx} ${eyeY - 24 - browLift}, ${eyeRx + 13} ${eyeY - 17 - browLift}`} fill="none" stroke={INK} strokeWidth={archetype === "man" ? 4.2 : 2.3} strokeLinecap="round" />
              </>
            );
          })()}

          {hasMustache && archetype === "man" && (
            <path
              d={`M ${headX + faceShiftX - 22} ${headY + 36} Q ${headX + faceShiftX - 9} ${headY + 29}, ${headX + faceShiftX} ${headY + 34} Q ${headX + faceShiftX + 9} ${headY + 29}, ${headX + faceShiftX + 22} ${headY + 36} Q ${headX + faceShiftX + 9} ${headY + 36}, ${headX + faceShiftX} ${headY + 37} Q ${headX + faceShiftX - 9} ${headY + 36}, ${headX + faceShiftX - 22} ${headY + 36} Z`}
              fill="#1E1513"
              opacity={0.92}
            />
          )}

          {/* Expressive Animated Mouth (joyful chanting drummer / amazed laughing child / warm smiling villagers!) */}
          {action === "hadrah_drummer" && chantingOpen > 0.35 ? (
            <path
              d={`M ${headX + faceShiftX - 13} ${headY + 45} Q ${headX + faceShiftX} ${headY + 43}, ${headX + faceShiftX + 13} ${headY + 45} Q ${headX + faceShiftX} ${headY + 53 + chantingOpen * 8}, ${headX + faceShiftX - 13} ${headY + 45} Z`}
              fill="#7A2A26"
              stroke={INK}
              strokeWidth={2.0}
            />
          ) : isChild ? (
            childAmazed > 0.65 ? (
              <path
                d={`M ${headX + faceShiftX - 14} ${headY + 39} Q ${headX + faceShiftX} ${headY + 40}, ${headX + faceShiftX + 14} ${headY + 39} Q ${headX + faceShiftX} ${headY + 55}, ${headX + faceShiftX - 14} ${headY + 39} Z`}
                fill="#8A2F2C"
                stroke={INK}
                strokeWidth={2.2}
              />
            ) : (
              <path d={`M ${headX + faceShiftX - 14} ${headY + 40} Q ${headX + faceShiftX} ${headY + 52}, ${headX + faceShiftX + 14} ${headY + 40}`} fill="none" stroke={INK} strokeWidth={3.0} strokeLinecap="round" />
            )
          ) : isWoman ? (
            <path d={`M ${headX + faceShiftX - 13} ${headY + 44} Q ${headX + faceShiftX} ${headY + 52}, ${headX + faceShiftX + 13} ${headY + 44} Q ${headX + faceShiftX} ${headY + 47}, ${headX + faceShiftX - 13} ${headY + 44} Z`} fill="#B44C46" stroke="#8C3632" strokeWidth={1.5} />
          ) : (
            <path d={`M ${headX + faceShiftX - 13} ${headY + 46} Q ${headX + faceShiftX} ${headY + 53}, ${headX + faceShiftX + 13} ${headY + 46}`} fill="none" stroke={INK} strokeWidth={2.8} strokeLinecap="round" />
          )}
        </g>

        {/* BAMBOO CARRY POLE — Passes physically through BOTH IK-locked hands up to the exact 3D dragon socket! */}
        {action === "pole_bearer" && (
          <g>
            {(() => {
              const gx = rightArm.hx;
              const gy = rightArm.hy;
              const dx = poleTopLocalX - gx;
              const dy = poleTopLocalY - gy;
              const len = Math.max(1, Math.hypot(dx, dy));
              const ux = dx / len;
              const uy = dy / len;
              const botX = gx - ux * 185;
              const botY = gy - uy * 185;
              return (
                <>
                  <line x1={botX} y1={botY} x2={poleTopLocalX} y2={poleTopLocalY} stroke={INK} strokeWidth={15.5} strokeLinecap="round" />
                  <line x1={botX} y1={botY} x2={poleTopLocalX} y2={poleTopLocalY} stroke="#7A4C22" strokeWidth={11} strokeLinecap="round" />
                  <line x1={botX + 2} y1={botY} x2={poleTopLocalX + 2} y2={poleTopLocalY} stroke="#DFAA5E" strokeWidth={3.4} strokeLinecap="round" opacity={0.75} />
                  {[0.22, 0.48, 0.74].map((frac, idx) => (
                    <circle key={idx} cx={gx + dx * frac} cy={gy + dy * frac} r={5.4} fill="#4B2C12" />
                  ))}
                </>
              );
            })()}
          </g>
        )}

        {/* HANDCRAFTED WOODEN REBANA DRUM WITH REAL STRIKE RECOIL & GOLDEN BEAT SHIMMER! */}
        {action === "hadrah_drummer" && (
          <g transform={`translate(${leftArm.hx + 18}, ${leftArm.hy - 6 + hadrahStrike * 5}) rotate(${-18 + hadrahStrike * 10}) scale(${1 + hadrahStrike * 0.04})`}>
            {hadrahStrike > 0.25 && (
              <ellipse
                cx={8}
                cy={-2}
                rx={48 + (1 - hadrahStrike) * 28}
                ry={44 + (1 - hadrahStrike) * 24}
                fill="none"
                stroke="#FFE082"
                strokeWidth={3.5}
                opacity={hadrahStrike * 0.65}
              />
            )}
            <ellipse cx={0} cy={0} rx={50} ry={46} fill="#6B3A1B" stroke={INK} strokeWidth={3.0} />
            <ellipse cx={6} cy={-2} rx={42} ry={39} fill="#EEDCB8" stroke="#4D2812" strokeWidth={2.4} />
            <ellipse cx={6} cy={-2} rx={30} ry={28} fill="none" stroke="rgba(140, 88, 42, 0.32)" strokeWidth={2.0} />
            <circle cx={-38} cy={-24} r={5.5} fill="#F4C858" stroke={INK} strokeWidth={1.5} />
            <circle cx={-44} cy={8} r={5.5} fill="#F4C858" stroke={INK} strokeWidth={1.5} />
            <circle cx={-26} cy={36} r={5.5} fill="#F4C858" stroke={INK} strokeWidth={1.5} />
          </g>
        )}

        {/* FRONT ARM */}
        <CrowdSleevedArm
          sx={shX + shHalf - (isMarching ? 4 : 0)}
          sy={shY + 24}
          ex={rightArm.ex}
          ey={rightArm.ey}
          hx={rightArm.hx}
          hy={rightArm.hy}
          sleeveColor={tunicHi}
          forearmColor={fullSleeve ? tunicHi : skinHi}
          width={armW}
          fullSleeve={fullSleeve}
        />

        {/* PARADE TANGLONG CARRIER POLE + PENDULUM-SWINGING GLOWING LANTERN */}
        {action === "tanglong_carrier" && (
          <g>
            <line
              x1={rightArm.hx - 8}
              y1={rightArm.hy + 55}
              x2={rightArm.hx + 22}
              y2={rightArm.hy - 210}
              stroke="#5A3618"
              strokeWidth={10}
              strokeLinecap="round"
            />
            <line
              x1={rightArm.hx + 20}
              y1={rightArm.hy - 208}
              x2={rightArm.hx + 94}
              y2={rightArm.hy - 192}
              stroke="#5A3618"
              strokeWidth={7}
              strokeLinecap="round"
            />
            <HandheldTanglongSVG
              x={rightArm.hx + 92}
              y={rightArm.hy - 190}
              size={40}
              gid={gid}
              swayDeg={lanternPendulumDeg}
              candlePulse={candlePulse}
            />
          </g>
        )}

        {/* RAIN UMBRELLA WITH SUBTLE NIGHT BREEZE SWAY */}
        {action === "umbrella_spectator" && (
          <g transform={`translate(${rightArm.hx}, ${rightArm.hy}) rotate(${Math.sin(t * 1.7 + phase) * 2.4})`}>
            {(() => {
              const canopyShiftX = umbrellaSpan > 1.35 ? 36 : -68;
              const canopyTopY = -228;
              return (
                <>
                  <line x1={0} y1={14} x2={canopyShiftX} y2={canopyTopY} stroke="#2B1C14" strokeWidth={8} strokeLinecap="round" />
                  <path d="M 0 14 Q 14 26, 20 12" fill="none" stroke="#6E4422" strokeWidth={7} strokeLinecap="round" />
                  <g transform={`translate(${canopyShiftX}, ${canopyTopY}) scale(${umbrellaSpan}, 0.92)`}>
                    <path
                      d="M -160 36 C -144 -44, -64 -82, 0 -82 C 64 -82, 144 -44, 160 36 Q 108 18, 54 34 Q 0 16, -54 34 Q -108 18, -160 36 Z"
                      fill={umbrellaCol}
                      stroke={INK}
                      strokeWidth={2.8}
                      strokeLinejoin="round"
                    />
                    <path d="M 0 -82 Q -54 -20, -54 32 M 0 -82 Q 54 -20, 54 32 M 0 -82 L 0 22" fill="none" stroke="rgba(10, 14, 22, 0.38)" strokeWidth={2.4} />
                    <path d="M -126 -16 C -72 -68, 72 -68, 126 -16" fill="none" stroke="rgba(255, 226, 154, 0.52)" strokeWidth={4.8} strokeLinecap="round" />
                  </g>
                </>
              );
            })()}
          </g>
        )}

        <CrowdHand x={rightArm.hx} y={rightArm.hy} angleRad={rightArm.a2} skinColor={skinHi} />
      </svg>
    </div>
  );
};
