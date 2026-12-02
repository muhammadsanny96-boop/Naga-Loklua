/**
 * NAGA LOKLUA V2 — 10-SCENE CINEMATIC 3D WORLDS, ORGANIC MERATUS TERRAIN,
 * ARCHITECTURAL STILT-HOUSE INTERIOR, STORM RAIN & LIGHTNING, AND GLB DRAGONS!
 *
 * ZERO repeated backdrops — every narrative act inhabits a genuinely distinct 3D set & camera angle:
 *  01. Prolog: Low river-skim beneath Jembatan Gantung & misty Lubuk Sungai Amandit (Naga Asli silhouette)
 *  02. River Life: Wide Golden-Afternoon Meratus Valley + 3D Jukung canoe + tranquil riverbanks
 *  03. Discovery: Twilight swirling taluk whirlpool + close-up orbit around 3D Glowing Dragon Eggs in Tangguk
 *  04. Stilt House Interior: 100% INDOOR timber Banjar house room + rafters + moonlit window + 3D Tungku Belanga!
 *  05. Metamorphosis: Exterior stilt house exploding outward with flying timber + twin 3D Couple Dragons plunging!
 *  06. The Sovereign: Towering dark rocky gorge & Liang Naga arch under silver moon + towering 3D Naga Asli!
 *  07. Blood Oath: Intimate moonlit riverbank mist + parent dragons bowing near bank + blue/red glowing water!
 *  08. Storm Battle: 3 dynamic cuts (High Vortex Orbit -> Low Head-to-Head Clash -> Abyss Plunge) + rain & lightning!
 *  09. Darah Merah: Dead-calm high-angle obsidian river blooming with visceral Crimson Blood diffusion!
 *  10. Dawn Legacy: Majestic sunrise crane pull-out over Meratus mountains as couple dragons glide into golden mist!
 */
import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { getPaintedToonTextures } from "./toonPaintedTextures";
import {
  JukungAmanditGLB,
  NagaDragonGLB,
  TelurNagaTanggukGLB,
  TungkuBelangaGLB,
} from "./NagaGlbModels";
import { SCENE_PALETTES } from "../timeline/palettes";

/** True Sculpted Organic Mountain Ridge Mesh (Pegunungan Meratus — NO cartoon cones!) */
const MeratusMountainRange3D: React.FC<{
  colorNear: string;
  colorFar: string;
  position?: [number, number, number];
}> = ({ colorNear, colorFar, position = [0, -1.2, -26] }) => {
  const { geomNear, geomFar } = useMemo(() => {
    const buildRidge = (width: number, heightScale: number, seed: number) => {
      const g = new THREE.PlaneGeometry(width, 16, 64, 18);
      const pos = g.attributes.position as THREE.BufferAttribute;
      for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i);
        const y = pos.getY(i); // -8..+8
        const vNorm = (y + 8) / 16; // 0 bottom .. 1 top edge
        // Multi-octave organic rainforest ridge silhouette
        const ridge =
          Math.sin(x * 0.14 + seed) * 3.4 +
          Math.cos(x * 0.29 + seed * 1.7) * 1.9 +
          Math.sin(x * 0.58 + seed * 2.3) * 0.85 +
          Math.cos(x * 1.15 - seed) * 0.35;
        // Valley dip near x=0 so Sungai Amandit winds dramatically between Meratus peaks!
        const valleyDip = 1.0 - 0.52 * Math.exp(-(x * x) / 36.0);
        const finalY = -2.0 + vNorm * (5.2 + Math.max(0, ridge + 4.2) * heightScale * valleyDip);
        const zDepth = Math.sin(x * 0.22 + seed) * 2.2 - vNorm * 3.0;
        pos.setXYZ(i, x, finalY, zDepth);
      }
      g.computeVertexNormals();
      return g;
    };
    return {
      geomNear: buildRidge(56, 0.92, 0.8),
      geomFar: buildRidge(72, 1.32, 2.7),
    };
  }, []);

  return (
    <group position={position}>
      <mesh geometry={geomFar} position={[0, 1.5, -9]}>
        <meshStandardMaterial color={colorFar} roughness={0.95} metalness={0.02} />
      </mesh>
      <mesh geometry={geomNear} position={[0, 0, 0]}>
        <meshStandardMaterial color={colorNear} roughness={0.92} metalness={0.03} />
      </mesh>
    </group>
  );
};

/** Soft Gaussian Celestial Sun / Full Moon Glow (NO harsh hard-edged circle rings!) */
const CelestialGlowDisc: React.FC<{
  position: [number, number, number];
  color: string;
  scale?: number;
}> = ({ position, color, scale = 1.0 }) => {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        fog: false,
        uniforms: { uCol: { value: new THREE.Color(color) } },
        vertexShader: `
          varying vec2 vUv;
          void main() {
            vUv = uv;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }
        `,
        fragmentShader: `
          uniform vec3 uCol;
          varying vec2 vUv;
          void main() {
            float d = length(vUv - vec2(0.5)) * 2.0;
            float core = smoothstep(0.36, 0.24, d);
            float halo = exp(-d * d * 4.5) * 0.58;
            vec3 c = mix(uCol, vec3(1.0, 0.99, 0.96), core);
            float a = clamp(core + halo, 0.0, 1.0) * smoothstep(1.0, 0.72, d);
            gl_FragColor = vec4(c, a);
          }
        `,
      }),
    [],
  );
  mat.uniforms.uCol.value.set(color);

  return (
    <mesh position={position} scale={[11 * scale, 11 * scale, 1]} material={mat}>
      <planeGeometry args={[1, 1]} />
    </mesh>
  );
};
const CinematicSkyDome: React.FC<{
  topColor: string;
  midColor: string;
  horizonColor: string;
  celestialPos: [number, number, number];
  celestialColor: string;
  celestialScale?: number;
  lightningFlash?: number;
}> = ({
  topColor,
  midColor,
  horizonColor,
  celestialPos,
  celestialColor,
  celestialScale = 1.0,
  lightningFlash = 0,
}) => {
  const skyMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        depthWrite: false,
        fog: false,
        uniforms: {
          uTop: { value: new THREE.Color(topColor) },
          uMid: { value: new THREE.Color(midColor) },
          uHorizon: { value: new THREE.Color(horizonColor) },
          uFlash: { value: 0 },
        },
        vertexShader: `
          varying vec3 vPos;
          void main() {
            vPos = normalize(position);
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }
        `,
        fragmentShader: `
          uniform vec3 uTop;
          uniform vec3 uMid;
          uniform vec3 uHorizon;
          uniform float uFlash;
          varying vec3 vPos;
          void main() {
            float h = clamp(vPos.y * 0.88 + 0.28, 0.0, 1.0);
            vec3 c1 = mix(uHorizon, uMid, smoothstep(0.0, 0.48, h));
            vec3 col = mix(c1, uTop, smoothstep(0.42, 0.96, h));
            col += vec3(0.55, 0.72, 0.95) * uFlash;
            gl_FragColor = vec4(col, 1.0);
          }
        `,
      }),
    [],
  );

  skyMat.uniforms.uTop.value.set(topColor);
  skyMat.uniforms.uMid.value.set(midColor);
  skyMat.uniforms.uHorizon.value.set(horizonColor);
  skyMat.uniforms.uFlash.value = lightningFlash;

  return (
    <group>
      <mesh material={skyMat}>
        <sphereGeometry args={[62, 24, 16]} />
      </mesh>
      <CelestialGlowDisc position={celestialPos} color={celestialColor} scale={celestialScale} />
    </group>
  );
};

/** 3D Rain Streaks + Jagged Storm Lightning Bolts (Scene 08 Storm Climax!) */
const StormWeather3D: React.FC<{ timeSec: number; intensity: number; flash: number }> = ({
  timeSec,
  intensity,
  flash,
}) => {
  const drops = useMemo(
    () =>
      Array.from({ length: 72 }, (_, i) => ({
        x: (((i * 79) % 100) / 100 - 0.5) * 14,
        y0: (((i * 43) % 100) / 100) * 14,
        z: -1.5 - ((i * 31) % 100) * 0.08,
        speed: 9.5 + (i % 5) * 2.2,
      })),
    [],
  );

  if (intensity <= 0.05) return null;

  return (
    <group>
      {drops.map((d, i) => {
        const y = 8.0 - ((timeSec * d.speed + d.y0) % 13.0);
        return (
          <mesh key={i} position={[d.x, y, d.z]} rotation={[0, 0, -0.18]}>
            <planeGeometry args={[0.025, 0.95]} />
            <meshBasicMaterial color="#CBEFFF" transparent opacity={0.38 * intensity} depthWrite={false} />
          </mesh>
        );
      })}
      {/* Jagged 3D Lightning Bolt during peak flash frames */}
      {flash > 0.25 && (
        <group position={[Math.sin(Math.floor(timeSec * 2) * 13) * 2.6, 5.5, -14]}>
          <mesh position={[0, 2.2, 0]} rotation={[0, 0, -0.22]}>
            <planeGeometry args={[0.24, 5.2]} />
            <meshBasicMaterial color="#E6F8FF" transparent opacity={flash} fog={false} />
          </mesh>
          <mesh position={[0.45, -1.2, 0]} rotation={[0, 0, 0.28]}>
            <planeGeometry args={[0.18, 4.6]} />
            <meshBasicMaterial color="#BDF0FF" transparent opacity={flash} fog={false} />
          </mesh>
        </group>
      )}
    </group>
  );
};

/** Traditional Banjar Wooden Suspension Bridge over Lubuk Loklua (Jembatan Gantung) */
const JembatanGantung3D: React.FC<{ timeSec: number; position?: [number, number, number] }> = ({
  timeSec,
  position = [0, 2.3, -9.2],
}) => {
  const sway = Math.sin(timeSec * 1.4) * 0.025;
  return (
    <group position={position} rotation={[0, 0, sway]}>
      <mesh position={[-4.8, 0.5, 0]} castShadow>
        <boxGeometry args={[0.48, 4.8, 0.48]} />
        <meshStandardMaterial color="#3B2416" roughness={0.85} />
      </mesh>
      <mesh position={[4.8, 0.5, 0]} castShadow>
        <boxGeometry args={[0.48, 4.8, 0.48]} />
        <meshStandardMaterial color="#3B2416" roughness={0.85} />
      </mesh>
      <mesh position={[0, -0.55, 0]}>
        <boxGeometry args={[9.8, 0.20, 1.4]} />
        <meshStandardMaterial color="#583822" roughness={0.82} />
      </mesh>
      {/* Hanging ropes & warm glowing riverbank lanterns */}
      {[-3.2, -1.6, 0, 1.6, 3.2].map((px, i) => {
        const sag = Math.cos((px / 4.2) * (Math.PI * 0.5)) * 0.9;
        return (
          <group key={i} position={[px, 1.4 - sag, 0.55]}>
            <mesh position={[0, -0.45, 0]}>
              <cylinderGeometry args={[0.025, 0.025, 1.5, 6]} />
              <meshStandardMaterial color="#241812" />
            </mesh>
            {i % 2 === 0 && (
              <mesh position={[0, -0.95, 0]}>
                <sphereGeometry args={[0.20, 10, 10]} />
                <meshStandardMaterial color="#FFE288" emissive="#FF9E2C" emissiveIntensity={1.6} />
              </mesh>
            )}
          </group>
        );
      })}
    </group>
  );
};

/** Traditional Banjar Riverside Stilt House (Exterior — intact or exploding in Scene 05!) */
const RumahPanggungExterior3D: React.FC<{
  position: [number, number, number];
  rotationY?: number;
  scale?: number;
  shatterProgress?: number; // 0 = intact, 0..1 = bursting timber planks in Scene 05!
}> = ({ position, rotationY = 0, scale = 1, shatterProgress = 0 }) => {
  const tex = useMemo(() => getPaintedToonTextures(), []);
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale}>
      {[[-1.2, 0.65, -0.95], [1.2, 0.65, -0.95], [-1.2, 0.65, 0.95], [1.2, 0.65, 0.95]].map(([x, y, z], i) => (
        <mesh key={i} position={[x, y, z]} castShadow>
          <boxGeometry args={[0.22, 1.35, 0.22]} />
          <meshStandardMaterial color="#422616" roughness={0.86} />
        </mesh>
      ))}
      <mesh position={[0, 1.25, 0.15]}>
        <boxGeometry args={[3.0, 0.20, 2.75]} />
        <meshStandardMaterial color="#58341E" roughness={0.84} />
      </mesh>
      <mesh position={[0, 2.15, 0]}>
        <boxGeometry args={[2.8, 1.75, 2.3]} />
        <meshStandardMaterial map={tex.woodPlanks} color="#C89E72" roughness={0.82} />
      </mesh>
      {/* Glowing windows */}
      {[-0.85, 0.85].map((wx, i) => (
        <mesh key={i} position={[wx, 2.18, 1.17]}>
          <boxGeometry args={[0.58, 0.68, 0.08]} />
          <meshStandardMaterial
            color={shatterProgress > 0.1 ? "#FFA042" : "#FFE8A8"}
            emissive={shatterProgress > 0.1 ? "#FF5418" : "#FFAA38"}
            emissiveIntensity={shatterProgress > 0.1 ? 2.4 : 1.1}
          />
        </mesh>
      ))}
      <mesh position={[0, 4.05, 0]} rotation={[0, Math.PI / 4, 0]}>
        <coneGeometry args={[2.6, 2.25, 4]} />
        <meshStandardMaterial map={tex.roofShingles} color="#A64628" roughness={0.82} />
      </mesh>

      {/* Exploding timber beams flying outward during Scene 05 Dragon Metamorphosis! */}
      {shatterProgress > 0.05 && (
        <group position={[0, 2.1, 1.3]}>
          {[
            [-0.9, 0.6, 0.6, 0.5, 0.4, -0.7],
            [0.8, 0.4, 0.8, -0.4, 0.6, 0.5],
            [-0.4, -0.3, 1.1, 0.8, -0.3, 0.4],
            [0.9, -0.4, 0.7, -0.6, -0.5, -0.8],
            [0.1, 0.9, 0.9, 0.3, 0.9, 0.2],
          ].map(([dx, dy, dz, rx, ry, rz], idx) => (
            <mesh
              key={idx}
              position={[dx * shatterProgress * 2.4, dy * shatterProgress * 2.0, dz * shatterProgress * 2.8]}
              rotation={[rx * shatterProgress * 3, ry * shatterProgress * 3, rz * shatterProgress * 3]}
            >
              <boxGeometry args={[1.35, 0.20, 0.14]} />
              <meshStandardMaterial color="#6A3E20" roughness={0.85} />
            </mesh>
          ))}
        </group>
      )}
    </group>
  );
};

/** 100% INDOOR 3D BANJAR STILT HOUSE INTERIOR (Scene 04 — Warm Firelight Chiaroscuro Room!) */
const StiltHouseInterior3D: React.FC<{ timeSec: number }> = ({ timeSec }) => {
  const tex = useMemo(() => getPaintedToonTextures(), []);
  const fireIntensity = 3.2 + Math.sin(timeSec * 12.5) * 0.55;

  return (
    <group>
      {/* Back aged timber wall */}
      <mesh position={[0, 2.2, -5.8]}>
        <boxGeometry args={[14, 10, 0.35]} />
        <meshStandardMaterial map={tex.woodPlanks} color="#6E4428" roughness={0.88} />
      </mesh>
      {/* Left & Right angled timber walls creating genuine 3D room depth */}
      <mesh position={[-5.2, 2.2, -1.5]} rotation={[0, Math.PI / 2, 0]}>
        <boxGeometry args={[10, 10, 0.35]} />
        <meshStandardMaterial map={tex.woodPlanks} color="#58341E" roughness={0.90} />
      </mesh>
      <mesh position={[5.2, 2.2, -1.5]} rotation={[0, -Math.PI / 2, 0]}>
        <boxGeometry args={[10, 10, 0.35]} />
        <meshStandardMaterial map={tex.woodPlanks} color="#58341E" roughness={0.90} />
      </mesh>
      {/* Wooden floor planks */}
      <mesh position={[0, -1.2, -1.2]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[14, 12]} />
        <meshStandardMaterial map={tex.woodPlanks} color="#54321C" roughness={0.85} />
      </mesh>
      {/* Heavy dark Ulin ironwood vertical support pillars & overhead ceiling rafters */}
      {[-3.4, 3.4].map((px, i) => (
        <mesh key={i} position={[px, 2.2, -5.3]}>
          <boxGeometry args={[0.42, 9.5, 0.42]} />
          <meshStandardMaterial color="#361E10" roughness={0.90} />
        </mesh>
      ))}
      <mesh position={[0, 5.2, -4.6]}>
        <boxGeometry args={[11, 0.42, 0.42]} />
        <meshStandardMaterial color="#361E10" roughness={0.90} />
      </mesh>
      {/* Shuttered window on back-left wall showing cool moonlit river night outside! */}
      <mesh position={[-1.4, 3.0, -5.58]}>
        <boxGeometry args={[2.1, 2.1, 0.12]} />
        <meshStandardMaterial color="#184B66" emissive="#227094" emissiveIntensity={0.65} />
      </mesh>
      <mesh position={[-1.4, 3.0, -5.48]}>
        <boxGeometry args={[0.12, 2.15, 0.16]} />
        <meshStandardMaterial color="#2C180E" />
      </mesh>
      <mesh position={[-1.4, 3.0, -5.48]}>
        <boxGeometry args={[2.15, 0.12, 0.16]} />
        <meshStandardMaterial color="#2C180E" />
      </mesh>

      {/* Our 3D Sculpted GLB Hearth Tungku & Boiling Belanga Pot with the Two Dragon Eggs! */}
      <TungkuBelangaGLB timeSec={timeSec} position={[1.15, -1.18, -2.8]} rotation={[0, -0.35, 0]} scale={1.15} />
      <pointLight position={[1.15, 0.4, -2.2]} intensity={fireIntensity} distance={14} color="#FF8832" />
    </group>
  );
};

/** Towering Rocky Gorge & Liang Naga Cavern beneath Sungai Amandit (Scene 06 Sovereign Reveal!) */
const LiangNagaGorge3D: React.FC = () => (
  <group>
    {/* Deep-rooted mossy gorge cliffs extending far below water level (ZERO floating edge!) */}
    <mesh position={[-6.8, 0.8, -10.5]} rotation={[0.05, 0.28, -0.06]} scale={[2.6, 8.2, 3.2]}>
      <dodecahedronGeometry args={[1.6, 1]} />
      <meshStandardMaterial color="#14262C" roughness={0.94} />
    </mesh>
    <mesh position={[6.9, 1.0, -10.8]} rotation={[-0.05, -0.32, 0.06]} scale={[2.7, 8.5, 3.4]}>
      <dodecahedronGeometry args={[1.6, 1]} />
      <meshStandardMaterial color="#112026" roughness={0.94} />
    </mesh>
    {/* Bioluminescent cyan underwater glow shining from the deep Liang Naga */}
    <pointLight position={[0, 0.8, -8.5]} intensity={4.4} distance={18} color="#36E4FF" />
  </group>
);

/** LIVE 10-SCENE CINEMATIC 3D CAMERA CHOREOGRAPHY (with 3 Dynamic Cuts in Scene 08 Battle!) */
export const CameraRig3D: React.FC<{
  sceneId: number;
  sceneProgress: number;
  timeSec: number;
}> = ({ sceneId, sceneProgress, timeSec }) => {
  const { camera } = useThree();
  const p = Math.max(0, Math.min(1, sceneProgress));
  const sp = p * p * (3 - 2 * p);

  let cx = 0, cy = 1.8, cz = 7.6;
  let lx = 0, ly = 1.0, lz = -6.5;
  let roll = 0;

  if (sceneId === 1) {
    // Low misty river skim moving forward toward Jembatan Gantung & underwater Dragon silhouette
    cx = -1.2 + sp * 2.1;
    cy = 1.45 - sp * 0.25 + Math.sin(timeSec * 0.8) * 0.06;
    cz = 8.4 - sp * 3.0;
    lx = 0.1;
    ly = 0.75;
    lz = -7.5;
    roll = Math.sin(timeSec * 0.5) * 0.018;
  } else if (sceneId === 2) {
    // Wide golden-afternoon establishing crane descending over Meratus valley & Jukung river canoe
    cx = -1.5 + sp * 2.8;
    cy = 3.6 - sp * 1.45;
    cz = 9.4 - sp * 2.6;
    lx = 0.0;
    ly = 1.15;
    lz = -9.5;
    roll = Math.cos(sp * Math.PI) * 0.016;
  } else if (sceneId === 3) {
    // Dramatic close-up orbit descending toward the Two Giant Glowing Dragon Eggs in Tangguk!
    const ang = -0.45 + sp * 0.90;
    const rad = 6.2 - Math.sin(sp * Math.PI) * 1.4;
    cx = Math.sin(ang) * rad;
    cy = 1.85 + Math.sin(sp * Math.PI) * 0.35;
    cz = Math.cos(ang) * rad;
    lx = 0.2;
    ly = 1.15;
    lz = -3.4;
    roll = Math.sin(timeSec * 0.9) * 0.02;
  } else if (sceneId === 4) {
    // Intimate indoor slow dolly push-in inside the flickering hearth-lit Banjar stilt house!
    cx = -0.5 + sp * 1.1;
    cy = 1.15;
    cz = 4.6 - sp * 1.4;
    lx = 0.4;
    ly = 0.55;
    lz = -3.5;
    roll = Math.sin(timeSec * 0.6) * 0.012;
  } else if (sceneId === 5) {
    // Explosive low-angle transformation tremor pulling back as twin 3D dragons burst from the house!
    const tremor = Math.sin(timeSec * 20.0) * 0.065;
    cx = -0.9 + sp * 1.8 + tremor;
    cy = 1.35 + sp * 0.65;
    cz = 6.6 + sp * 1.8;
    lx = 0;
    ly = 1.6;
    lz = -5.4;
    roll = tremor * 0.45;
  } else if (sceneId === 6) {
    // Heroic dramatic LOW-ANGLE upward tilt looking up at the towering Sovereign Naga Asli!
    cx = Math.sin(sp * Math.PI * 0.9) * 1.6;
    cy = 0.85 + sp * 0.45;
    cz = 7.4 - sp * 1.5;
    lx = 0;
    ly = 2.15;
    lz = -6.2;
    roll = -0.025 + sp * 0.05;
  } else if (sceneId === 7) {
    // Intimate medium river-edge framing between weeping child and bowing parent dragons
    cx = -0.7 + sp * 1.4;
    cy = 1.55;
    cz = 7.2 - sp * 0.9;
    lx = 0.1;
    ly = 1.15;
    lz = -5.5;
    roll = Math.sin(timeSec * 0.5) * 0.012;
  } else if (sceneId === 8) {
    // MULTI-ANGLE STORM BATTLE CINEMATOGRAPHY (3 dynamic cuts inside Scene 08!)
    const shake = Math.sin(timeSec * 18.0) * 0.075;
    if (p < 0.36) {
      // Cut 1: High-angle sweeping storm vortex orbit
      const ang = -0.7 + (p / 0.36) * 1.4;
      cx = Math.sin(ang) * 8.2 + shake;
      cy = 4.2;
      cz = Math.cos(ang) * 8.2 - 1.5;
      lx = 0;
      ly = 0.7;
      lz = -5.0;
    } else if (p < 0.72) {
      // Cut 2: Tight intense low-angle side clash right between the snapping jaws!
      const u = (p - 0.36) / 0.36;
      cx = -1.6 + u * 3.2 + shake;
      cy = 1.15;
      cz = 4.4 - u * 0.6;
      lx = 0;
      ly = 1.35;
      lz = -4.6;
      roll = 0.06 + shake * 0.5;
    } else {
      // Cut 3: Dramatic dive tracking the dragons crashing beneath the foaming whirlpool
      const u = (p - 0.72) / 0.28;
      cx = shake;
      cy = 2.8 - u * 1.4;
      cz = 6.2 - u * 1.8;
      lx = 0;
      ly = 0.2 - u * 0.8;
      lz = -4.8;
    }
  } else if (sceneId === 9) {
    // Slow, hypnotic, heartbreaking high-angle push-in over dead-calm river turning crimson red!
    cx = 0;
    cy = 3.2 - sp * 0.9;
    cz = 7.2 - sp * 2.4;
    lx = 0;
    ly = -0.25;
    lz = -4.6;
    roll = 0;
  } else {
    // Scene 10: Majestic golden-sunrise crane pull-out & upward tilt over Meratus horizon!
    cx = 0.4 - sp * 0.4;
    cy = 1.55 + sp * 1.65;
    cz = 6.2 + sp * 3.4;
    lx = 0;
    ly = 1.45 + sp * 0.75;
    lz = -9.5;
    roll = 0;
  }

  camera.position.set(cx, cy, cz);
  camera.lookAt(lx, ly, lz);
  camera.rotation.z += roll;
  camera.updateMatrixWorld();
  return null;
};

export const NagaLokluaWorlds3D: React.FC<{
  sceneId: number;
  sceneProgress: number;
  timeSec: number;
  redBloodBlend: number;
}> = ({ sceneId, sceneProgress, timeSec, redBloodBlend }) => {
  const tex = useMemo(() => getPaintedToonTextures(), []);
  const pal = SCENE_PALETTES[sceneId] ?? SCENE_PALETTES[1];

  // Periodic realistic storm lightning flash in Scene 08
  const stormFlash =
    sceneId === 8
      ? Math.max(
          0,
          Math.pow(Math.max(0, Math.sin(timeSec * 3.1 + 0.5)), 18) * 0.95 +
            Math.pow(Math.max(0, Math.sin(timeSec * 5.7 + 2.2)), 24) * 0.75,
        )
      : 0;

  // Custom GLSL Sungai Amandit River Shader (supports twilight mist, sunset reflections, storm vortex, dual blue/red shimmer in S07, and visceral Darah Merah bloom in S09!)
  const riverMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        uniforms: {
          uTime: { value: 0 },
          uShallow: { value: new THREE.Color("#1E96AA") },
          uDeep: { value: new THREE.Color("#06202E") },
          uFoam: { value: new THREE.Color("#BCEFFF") },
          uBloodMix: { value: 0 },
          uVortex: { value: 0 },
          uDualOmen: { value: 0 },
        },
        vertexShader: `
          varying vec2 vUv;
          void main() {
            vUv = uv;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }
        `,
        fragmentShader: `
          uniform float uTime;
          uniform vec3 uShallow;
          uniform vec3 uDeep;
          uniform vec3 uFoam;
          uniform float uBloodMix;
          uniform float uVortex;
          uniform float uDualOmen;
          varying vec2 vUv;
          void main() {
            vec2 p = vUv - vec2(0.5, 0.52);
            float r = length(p);
            float ang = atan(p.y, p.x);
            float swirl = sin(r * 36.0 - uTime * 4.5 + ang * 3.0) * uVortex;
            float wave1 = sin(vUv.y * 46.0 - uTime * 3.0 + sin(vUv.x * 16.0) + swirl * 2.8);
            float wave2 = cos(vUv.y * 28.0 - uTime * 2.0 - vUv.x * 12.0);
            float shimmer = smoothstep(0.55, 0.92, wave1) * 0.55 + smoothstep(0.70, 0.95, wave2) * 0.35;

            float center = smoothstep(0.0, 0.28, vUv.x) * smoothstep(1.0, 0.72, vUv.x);
            vec3 base = mix(uShallow, uDeep, center * 0.80);

            // Scene 07 Symbolic Reflections: glowing cyan Darah Biru on left vs crimson Darah Merah on right!
            if (uDualOmen > 0.01) {
              float leftGlow = smoothstep(0.54, 0.18, vUv.x) * (0.5 + 0.5 * wave1);
              float rightGlow = smoothstep(0.46, 0.82, vUv.x) * (0.5 + 0.5 * wave2);
              base = mix(base, vec3(0.14, 0.82, 0.98), leftGlow * 0.52 * uDualOmen);
              base = mix(base, vec3(0.88, 0.14, 0.14), rightGlow * 0.52 * uDualOmen);
            }

            // Scene 09 Visceral Crimson Darah Merah diffusion blooming from the center of Lubuk Amandit!
            float bloodRadius = smoothstep(0.68, 0.04, r * (1.38 - uBloodMix * 0.72)) * uBloodMix;
            vec3 crimsonCore = vec3(0.52, 0.03, 0.05);
            vec3 crimsonRibbon = vec3(0.92, 0.12, 0.11);
            vec3 bloodCol = mix(crimsonCore, crimsonRibbon, 0.5 + 0.5 * sin(r * 22.0 - uTime * 2.0 + wave1));
            base = mix(base, bloodCol, clamp(bloodRadius * 1.30, 0.0, 0.96));

            vec3 foamCol = mix(uFoam, vec3(1.0, 0.52, 0.48), uBloodMix * 0.85);
            vec3 col = mix(base, foamCol, clamp(shimmer * (0.55 + uVortex * 0.4), 0.0, 0.80));
            // Smooth transparent mist fade at far end of river so there is NEVER a hard rectangular horizon cutoff!
            float distFade = smoothstep(0.0, 0.34, 1.0 - vUv.y);
            gl_FragColor = vec4(col, distFade);
          }
        `,
      }),
    [],
  );

  riverMat.uniforms.uTime.value = timeSec;
  riverMat.uniforms.uBloodMix.value = redBloodBlend;
  riverMat.uniforms.uVortex.value = sceneId === 3 ? 0.55 : sceneId === 6 ? 0.65 : sceneId === 8 ? 1.15 : 0.15;
  riverMat.uniforms.uDualOmen.value = sceneId === 7 ? 1.0 : 0.0;

  if (sceneId === 1) {
    riverMat.uniforms.uShallow.value.set("#198EA2");
    riverMat.uniforms.uDeep.value.set("#051D2B");
    riverMat.uniforms.uFoam.value.set("#8CF4FF");
  } else if (sceneId === 2) {
    riverMat.uniforms.uShallow.value.set("#36AAB8");
    riverMat.uniforms.uDeep.value.set("#145C72");
    riverMat.uniforms.uFoam.value.set("#FFECC2");
  } else if (sceneId === 3) {
    riverMat.uniforms.uShallow.value.set("#387898");
    riverMat.uniforms.uDeep.value.set("#121D42");
    riverMat.uniforms.uFoam.value.set("#FFD67A");
  } else if (sceneId === 5) {
    riverMat.uniforms.uShallow.value.set("#9E4422");
    riverMat.uniforms.uDeep.value.set("#221212");
    riverMat.uniforms.uFoam.value.set("#FFC870");
  } else if (sceneId === 6 || sceneId === 7) {
    riverMat.uniforms.uShallow.value.set("#1A88AC");
    riverMat.uniforms.uDeep.value.set("#061A2E");
    riverMat.uniforms.uFoam.value.set("#98F4FF");
  } else if (sceneId === 8) {
    riverMat.uniforms.uShallow.value.set("#205A7A");
    riverMat.uniforms.uDeep.value.set("#08111F");
    riverMat.uniforms.uFoam.value.set("#D4F4FF");
  } else if (sceneId === 9) {
    riverMat.uniforms.uShallow.value.set("#1C2E3C");
    riverMat.uniforms.uDeep.value.set("#080D14");
    riverMat.uniforms.uFoam.value.set("#A6C4D4");
  } else {
    riverMat.uniforms.uShallow.value.set("#36B0C4");
    riverMat.uniforms.uDeep.value.set("#146A8A");
    riverMat.uniforms.uFoam.value.set("#FFF4C8");
  }

  const isIndoor = sceneId === 4;

  return (
    <group>
      {/* Atmospheric Depth Fog matching every scene's horizon color! */}
      <fog attach="fog" args={[pal.fogColor, isIndoor ? 10 : 14, isIndoor ? 28 : 48]} />

      <CinematicSkyDome
        topColor={pal.skyTop}
        midColor={pal.skyMid}
        horizonColor={pal.skyHorizon}
        celestialPos={sceneId === 2 || sceneId === 10 ? [0, 9.2, -32] : sceneId === 6 ? [0, 12.2, -32] : [6, 13, -32]}
        celestialColor={pal.keyLight}
        celestialScale={sceneId === 6 ? 1.45 : 1.0}
        lightningFlash={stormFlash}
      />

      {/* Cinematic 3-Point PBR Lighting Rig */}
      <hemisphereLight args={[pal.keyLight, pal.fogColor, 1.05]} />
      <directionalLight position={[8, 13, 9]} intensity={pal.keyIntensity + stormFlash * 2.5} color={pal.keyLight} />
      <directionalLight position={[-8, 6, -6]} intensity={pal.rimIntensity} color={pal.rimLight} />

      {/* SCENE 04: 100% INDOOR BANJAR STILT HOUSE ARCHITECTURE */}
      {isIndoor ? (
        <StiltHouseInterior3D timeSec={timeSec} />
      ) : (
        /* OUTDOOR SUNGAI AMANDIT & PEGUNUNGAN MERATUS WORLDS */
        <group>
          {/* Riverbanks & Long Seamless Flowing Sungai Amandit GLSL River */}
          <mesh position={[0, -0.56, -34]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[120, 160]} />
            <meshStandardMaterial
              map={tex.courtyardGrass}
              color={sceneId === 2 || sceneId === 10 ? "#5C9652" : "#1C3B36"}
              roughness={0.92}
            />
          </mesh>
          <mesh position={[0, -0.44, -36]} rotation={[-Math.PI / 2, 0, 0]} material={riverMat}>
            <planeGeometry args={[12.4, 130]} />
          </mesh>

          {/* True Organic Sculpted Pegunungan Meratus Mountain Ridges (NO cones!) */}
          <MeratusMountainRange3D
            colorNear={sceneId === 2 || sceneId === 10 ? "#2A6B4A" : sceneId === 9 ? "#1E1418" : "#123438"}
            colorFar={sceneId === 2 || sceneId === 10 ? "#4D8B74" : sceneId === 9 ? "#2E181C" : "#18424D"}
          />

          {/* SCENE 01: PROLOG — Jembatan Gantung + Colossal 3D Naga Asli GLB gliding beneath the misty river! */}
          {sceneId === 1 && (
            <group>
              <JembatanGantung3D timeSec={timeSec} position={[0, 2.35, -8.8]} />
              <NagaDragonGLB
                variant="sovereign_blue"
                timeSec={timeSec}
                position={[1.4 - sceneProgress * 2.8, 0.25 + Math.sin(timeSec * 1.4) * 0.22, -5.0]}
                rotation={[0.06, 0.22, 0]}
                scale={0.70}
                swimSpeed={2.2}
                swimAmp={0.34}
                emissiveBoost={1.35}
              />
              <pointLight position={[0, 1.0, -4.5]} intensity={2.4} color="#34E2FF" />
            </group>
          )}

          {/* SCENE 02: TEPIAN AMANDIT — Golden Afternoon Valley + Authentic 3D Jukung Canoe + Distant Stilt Houses */}
          {sceneId === 2 && (
            <group>
              <JukungAmanditGLB timeSec={timeSec} position={[-2.6, -0.25, -5.8]} rotation={[0, 0.45, 0]} scale={0.95} />
              <RumahPanggungExterior3D position={[-6.2, -0.5, -13.5]} rotationY={0.48} scale={1.15} />
              <RumahPanggungExterior3D position={[6.4, -0.5, -15.0]} rotationY={-0.42} scale={1.08} />
            </group>
          )}

          {/* SCENE 03: DUA TELUR MISTERIUS — Hero Macro Orbit appears cleanly during second half (ZERO duplication!) */}
          {sceneId === 3 && sceneProgress >= 0.44 && (
            <group>
              <TelurNagaTanggukGLB
                timeSec={timeSec}
                position={[0.15, 1.15, -2.9]}
                rotation={[0.26, 0.35, 0.06]}
                scale={0.94}
              />
              <pointLight position={[0.15, 1.6, -2.2]} intensity={3.4} distance={12} color="#FFBE44" />
              <mesh position={[0.15, -0.38, -3.2]} rotation={[-Math.PI / 2, 0, timeSec * 0.9]}>
                <ringGeometry args={[1.35, 1.72, 40]} />
                <meshBasicMaterial color="#FFD668" transparent opacity={0.62} />
              </mesh>
            </group>
          )}

          {/* SCENE 05: METAMORPHOSIS — Stilt House Shattering Outward + Twin 3D Couple Dragons Plunging! */}
          {sceneId === 5 && (
            <group>
              <RumahPanggungExterior3D
                position={[-3.2, -0.5, -8.5]}
                rotationY={0.42}
                scale={1.32}
                shatterProgress={Math.min(1, sceneProgress * 1.4)}
              />
              <pointLight position={[-1.5, 1.8, -6.5]} intensity={4.5} color="#FF7824" />
              {sceneProgress > 0.22 && (
                <>
                  <NagaDragonGLB
                    variant="couple_red"
                    timeSec={timeSec}
                    position={[-0.4 + sceneProgress * 1.6, 1.65 - sceneProgress * 0.45, -4.4]}
                    rotation={[0.14, -0.32, 0.12]}
                    scale={0.62}
                    swimSpeed={3.6}
                    swimAmp={0.42}
                    emissiveBoost={1.65}
                  />
                  <NagaDragonGLB
                    variant="couple_red"
                    timeSec={timeSec + 1.1}
                    position={[0.7 + sceneProgress * 1.2, 0.85 - sceneProgress * 0.35, -5.4]}
                    rotation={[-0.08, -0.38, -0.08]}
                    scale={0.56}
                    swimSpeed={3.4}
                    swimAmp={0.40}
                    emissiveBoost={1.55}
                  />
                </>
              )}
            </group>
          )}

          {/* SCENE 06: SANG PENGUASA SUNGAI — Towering Rocky Gorge + Colossal 3D Naga Asli framed fully inside viewport! */}
          {sceneId === 6 && (
            <group>
              <LiangNagaGorge3D />
              <NagaDragonGLB
                variant="sovereign_blue"
                timeSec={timeSec}
                position={[-0.65, 1.65 + Math.sin(timeSec * 1.8) * 0.22, -5.8]}
                rotation={[0.12, 0.28 - sceneProgress * 0.35, -0.06]}
                scale={0.66}
                swimSpeed={2.6}
                swimAmp={0.35}
                emissiveBoost={1.6}
              />
            </group>
          )}

          {/* SCENE 07: SUMPAH DARAH BIRU & MERAH — Parent Dragons bowing near riverbank + Sovereign watching */}
          {sceneId === 7 && (
            <group>
              <JembatanGantung3D timeSec={timeSec} position={[0, 2.5, -11.2]} />
              {/* Naga Asli looming across the river on far-left */}
              <NagaDragonGLB
                variant="sovereign_blue"
                timeSec={timeSec}
                position={[-2.2, 2.0, -7.8]}
                rotation={[0.10, 0.45, -0.08]}
                scale={0.62}
                swimSpeed={2.2}
                swimAmp={0.30}
                emissiveBoost={1.45}
              />
              {/* Parent Dragon Couple bowing warmly near the riverbank on the right */}
              <NagaDragonGLB
                variant="couple_red"
                timeSec={timeSec + 0.6}
                position={[1.35, 1.35 + Math.sin(timeSec * 1.6) * 0.14, -4.4]}
                rotation={[0.14, Math.PI - 0.35, 0.08]}
                scale={0.58}
                swimSpeed={2.0}
                swimAmp={0.28}
                emissiveBoost={1.4}
              />
              <pointLight position={[-2.0, 1.8, -6.5]} intensity={2.8} color="#34E2FF" />
              <pointLight position={[1.4, 1.4, -3.8]} intensity={2.6} color="#FF6A38" />
            </group>
          )}

          {/* SCENE 08: PERTARUNGAN LUBUK AMANDIT — Epic 3D Storm Vortex Clash + Rain + Lightning! */}
          {sceneId === 8 && (
            <group>
              <LiangNagaGorge3D />
              <StormWeather3D timeSec={timeSec} intensity={1.0} flash={stormFlash} />
              <group
                rotation={[0, timeSec * 1.55, 0]}
                position={[0, sceneProgress > 0.72 ? 1.2 - ((sceneProgress - 0.72) / 0.28) * 2.6 : 1.25, -4.6]}
              >
                <NagaDragonGLB
                  variant="sovereign_blue"
                  timeSec={timeSec}
                  position={[-1.05, 0.38, 0.2]}
                  rotation={[0.24, 0.45, 0.18]}
                  scale={0.68}
                  swimSpeed={4.6}
                  swimAmp={0.50}
                  emissiveBoost={1.85}
                />
                <NagaDragonGLB
                  variant="couple_red"
                  timeSec={timeSec + 0.5}
                  position={[1.05, -0.15, -0.2]}
                  rotation={[-0.20, Math.PI - 0.45, -0.16]}
                  scale={0.62}
                  swimSpeed={4.6}
                  swimAmp={0.50}
                  emissiveBoost={1.8}
                />
              </group>
              <pointLight position={[0, 1.6, -4.2]} intensity={3.5 + stormFlash * 4.0} color="#A6EAFF" />
            </group>
          )}

          {/* SCENE 09: TAKDIR DARAH MERAH — Dead-calm dark river blooming crimson red */}
          {sceneId === 9 && (
            <group>
              <JembatanGantung3D timeSec={timeSec} position={[0, 2.5, -10.5]} />
              {redBloodBlend > 0.05 && (
                <group position={[0, -0.38, -4.6]} rotation={[-Math.PI / 2, 0, 0]}>
                  {[0, 1, 2, 3].map((i) => {
                    const cyc = (timeSec * 0.38 + i * 0.25) % 1;
                    const rIn = 0.35 + cyc * 4.2 * redBloodBlend;
                    return (
                      <mesh key={i}>
                        <ringGeometry args={[rIn, rIn + 0.24, 48]} />
                        <meshBasicMaterial
                          color="#F02422"
                          transparent
                          opacity={(1 - cyc) * 0.85 * redBloodBlend}
                        />
                      </mesh>
                    );
                  })}
                </group>
              )}
              <pointLight position={[0, 0.8, -4.6]} intensity={3.6 * redBloodBlend} color="#FF2824" />
            </group>
          )}

          {/* SCENE 10: KEPERGIAN & WARISAN LOKLUA — Radiant Sunrise Valley + Couple Dragons Departing Downstream */}
          {sceneId === 10 && (
            <group>
              <JembatanGantung3D timeSec={timeSec} position={[0, 2.4, -14.5]} />
              <NagaDragonGLB
                variant="couple_red"
                timeSec={timeSec}
                position={[0.55 + sceneProgress * 1.1, 0.72, -7.2 - sceneProgress * 8.0]}
                rotation={[0.04, 1.85, 0]}
                scale={0.52 * (1 - sceneProgress * 0.38)}
                swimSpeed={2.1}
                swimAmp={0.30}
                emissiveBoost={1.25}
              />
              <NagaDragonGLB
                variant="couple_red"
                timeSec={timeSec + 0.9}
                position={[-0.65 + sceneProgress * 1.0, 0.50, -8.6 - sceneProgress * 8.0]}
                rotation={[0.04, 1.85, 0]}
                scale={0.46 * (1 - sceneProgress * 0.38)}
                swimSpeed={2.1}
                swimAmp={0.30}
                emissiveBoost={1.25}
              />
            </group>
          )}
        </group>
      )}
    </group>
  );
};
