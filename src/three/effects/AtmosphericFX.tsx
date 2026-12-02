/**
 * Modular Three.js Atmospheric VFX Library
 * Frame-deterministic (driven cleanly by Remotion timeSec, NEVER useFrame clock drift!):
 *  - Adaptive Gradient SkyDome
 *  - Volumetric Light Shafts
 *  - Backlit Rising Steam Plumes
 *  - Fire Embers & Grill Smoke
 *  - Sunlit Floating Dust / Spice Motes
 *  - Subtle Heat-Haze Shimmer Planes
 */
import React, { useMemo } from "react";
import * as THREE from "three";

// Featherweight cached VFX sprites (2 tiny canvases -> builds in <3ms, zero GPU bloat!)
let vfxSpritesCache: { steam: THREE.CanvasTexture; ember: THREE.CanvasTexture } | null = null;
function getVfxSprites() {
  if (vfxSpritesCache) return vfxSpritesCache;

  // Soft layered translucent steam/smoke cloud sprite
  const sc = document.createElement("canvas");
  sc.width = 192;
  sc.height = 192;
  const sctx = sc.getContext("2d")!;
  let a = 909;
  const rnd = () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  for (let i = 0; i < 16; i++) {
    const cx = 96 + (rnd() - 0.5) * 52;
    const cy = 96 + (rnd() - 0.5) * 52;
    const rad = 32 + rnd() * 42;
    const g = sctx.createRadialGradient(cx, cy, 3, cx, cy, rad);
    g.addColorStop(0, "rgba(255, 252, 244, 0.18)");
    g.addColorStop(0.55, "rgba(255, 248, 232, 0.06)");
    g.addColorStop(1, "rgba(255, 248, 232, 0)");
    sctx.fillStyle = g;
    sctx.beginPath();
    sctx.arc(cx, cy, rad, 0, Math.PI * 2);
    sctx.fill();
  }
  const steam = new THREE.CanvasTexture(sc);
  steam.colorSpace = THREE.SRGBColorSpace;

  // Glowing golden spark / bokeh / fire ember sprite
  const ec = document.createElement("canvas");
  ec.width = 96;
  ec.height = 96;
  const ectx = ec.getContext("2d")!;
  const eg = ectx.createRadialGradient(48, 48, 2, 48, 48, 45);
  eg.addColorStop(0, "rgba(255, 252, 226, 1)");
  eg.addColorStop(0.32, "rgba(255, 196, 86, 0.85)");
  eg.addColorStop(0.7, "rgba(255, 112, 34, 0.24)");
  eg.addColorStop(1, "rgba(255, 90, 20, 0)");
  ectx.fillStyle = eg;
  ectx.fillRect(0, 0, 96, 96);
  const ember = new THREE.CanvasTexture(ec);
  ember.colorSpace = THREE.SRGBColorSpace;

  vfxSpritesCache = { steam, ember };
  return vfxSpritesCache;
}

export const GradientSkyDome: React.FC<{ topColor: string; horizonColor: string }> = ({
  topColor,
  horizonColor,
}) => {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        depthWrite: false,
        fog: false,
        uniforms: {
          uTop: { value: new THREE.Color(topColor) },
          uHorizon: { value: new THREE.Color(horizonColor) },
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
          uniform vec3 uHorizon;
          varying vec3 vPos;
          void main() {
            float h = clamp(vPos.y * 1.15 + 0.15, 0.0, 1.0);
            vec3 col = mix(uHorizon, uTop, pow(h, 0.72));
            gl_FragColor = vec4(col, 1.0);
          }
        `,
      }),
    [topColor, horizonColor],
  );

  return (
    <mesh material={mat}>
      <sphereGeometry args={[92, 24, 16]} />
    </mesh>
  );
};

export const VolumetricLightShafts: React.FC<{
  timeSec: number;
  color?: string;
  opacity?: number;
  position?: [number, number, number];
  count?: number;
}> = ({ timeSec, color = "#FFE2A0", opacity = 0.22, position = [2.2, 4.0, -2.5], count = 4 }) => {
  const beams = useMemo(
    () =>
      Array.from({ length: count }, (_, i) => ({
        x: (i - (count - 1) / 2) * 1.9,
        z: -i * 0.45,
        rotZ: -0.34 + i * 0.045,
        w: 2.2 + (i % 2) * 0.7,
        h: 13.5,
        phase: i * 1.35,
      })),
    [count],
  );

  // Pre-allocated soft Gaussian feathered sunbeam materials (zero per-frame shader cloning!)
  const beamMaterials = useMemo(
    () =>
      beams.map(
        () =>
          new THREE.ShaderMaterial({
            transparent: true,
            depthWrite: false,
            blending: THREE.AdditiveBlending,
            side: THREE.DoubleSide,
            fog: false,
            uniforms: {
              uColor: { value: new THREE.Color(color) },
              uOpacity: { value: opacity },
            },
            vertexShader: `
              varying vec2 vUv;
              void main() {
                vUv = uv;
                gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
              }
            `,
            fragmentShader: `
              uniform vec3 uColor;
              uniform float uOpacity;
              varying vec2 vUv;
              void main() {
                float dx = (vUv.x - 0.5) * 2.0;
                float horiz = exp(-dx * dx * 4.5) * smoothstep(1.0, 0.25, abs(dx));
                float vert = smoothstep(0.0, 0.35, vUv.y) * smoothstep(1.0, 0.15, vUv.y);
                float a = horiz * vert * uOpacity;
                gl_FragColor = vec4(uColor, a);
              }
            `,
          }),
      ),
    [beams, color, opacity],
  );

  return (
    <group position={position}>
      {beams.map((b, i) => {
        const pulse = opacity * (0.78 + 0.22 * Math.sin(timeSec * 0.75 + b.phase));
        const m = beamMaterials[i];
        m.uniforms.uOpacity.value = pulse;
        return (
          <mesh key={i} position={[b.x, 0, b.z]} rotation={[0, 0.2, b.rotZ]} material={m}>
            <planeGeometry args={[b.w, b.h]} />
          </mesh>
        );
      })}
    </group>
  );
};

export const RisingSteamPlumes: React.FC<{
  timeSec: number;
  origin?: [number, number, number];
  count?: number;
  spread?: number;
  height?: number;
  color?: string;
  opacity?: number;
  scaleBase?: number;
}> = ({
  timeSec,
  origin = [0, 0.4, 0],
  count = 16,
  spread = 0.85,
  height = 3.2,
  color = "#FFF8EA",
  opacity = 0.42,
  scaleBase = 1.25,
}) => {
  const tex = useMemo(() => getVfxSprites().steam, []);
  const puffs = useMemo(
    () =>
      Array.from({ length: count }, (_, i) => ({
        offset: i / count,
        ang: i * 2.39996,
        rad: ((i * 37) % 100) / 100,
        speed: 0.22 + ((i * 19) % 10) * 0.016,
        swayFreq: 0.7 + (i % 4) * 0.25,
      })),
    [count],
  );

  return (
    <group position={origin}>
      {puffs.map((p, i) => {
        const life = (timeSec * p.speed + p.offset) % 1;
        const y = life * height;
        const r = p.rad * spread * (0.4 + life * 1.15);
        const x = Math.cos(p.ang + timeSec * 0.35) * r + Math.sin(timeSec * p.swayFreq + i) * 0.22 * life;
        const z = Math.sin(p.ang + timeSec * 0.35) * r * 0.7;
        const sc = scaleBase * (0.48 + life * 1.45);
        const alpha = Math.sin(life * Math.PI) * opacity;
        return (
          <sprite key={i} position={[x, y, z]} scale={[sc, sc * 1.25, 1]}>
            <spriteMaterial
              map={tex}
              color={color}
              transparent
              opacity={alpha}
              depthWrite={false}
            />
          </sprite>
        );
      })}
    </group>
  );
};

export const FireEmbersFX: React.FC<{
  timeSec: number;
  origin?: [number, number, number];
  count?: number;
  spread?: number;
  height?: number;
}> = ({ timeSec, origin = [0, 0, 0], count = 42, spread = 2.4, height = 4.6 }) => {
  const tex = useMemo(() => getVfxSprites().ember, []);
  const items = useMemo(
    () =>
      Array.from({ length: count }, (_, i) => ({
        phase: (i * 0.6180339) % 1,
        x0: (((i * 73) % 100) / 100 - 0.5) * spread,
        z0: (((i * 41) % 100) / 100 - 0.5) * spread,
        speed: 0.30 + ((i * 29) % 10) * 0.045,
        size: 0.08 + ((i * 17) % 10) * 0.015,
        drift: (((i * 53) % 100) / 100 - 0.5) * 1.1,
      })),
    [count, spread],
  );

  return (
    <group position={origin}>
      {items.map((e, i) => {
        const life = (timeSec * e.speed + e.phase) % 1;
        const y = life * height;
        const x = e.x0 + Math.sin(timeSec * 2.4 + i) * 0.35 * life + e.drift * life;
        const z = e.z0 + Math.cos(timeSec * 1.9 + i) * 0.25 * life;
        const flicker = 0.65 + 0.35 * Math.sin(timeSec * 14 + i * 3.1);
        const op = Math.sin(life * Math.PI) * flicker;
        const col = life < 0.35 ? "#FFE07A" : "#FF6E24";
        return (
          <sprite key={i} position={[x, y, z]} scale={[e.size, e.size, 1]}>
            <spriteMaterial
              map={tex}
              color={col}
              transparent
              opacity={op}
              blending={THREE.AdditiveBlending}
              depthWrite={false}
            />
          </sprite>
        );
      })}
    </group>
  );
};

export const FloatingDustMotes: React.FC<{
  timeSec: number;
  count?: number;
  color?: string;
  radius?: number;
  opacity?: number;
}> = ({ timeSec, count = 34, color = "#FFE8AC", radius = 5.5, opacity = 0.62 }) => {
  const tex = useMemo(() => getVfxSprites().ember, []);
  const motes = useMemo(
    () =>
      Array.from({ length: count }, (_, i) => ({
        x: (((i * 83) % 100) / 100 - 0.5) * radius * 1.8,
        y: (((i * 47) % 100) / 100 - 0.3) * radius * 1.4,
        z: (((i * 29) % 100) / 100 - 0.5) * radius,
        s: 0.055 + (i % 5) * 0.018,
        sp: 0.4 + (i % 7) * 0.12,
      })),
    [count, radius],
  );

  return (
    <group>
      {motes.map((m, i) => {
        const x = m.x + Math.sin(timeSec * m.sp + i) * 0.45;
        const y = m.y + Math.cos(timeSec * m.sp * 0.8 + i * 1.7) * 0.38;
        const op = opacity * (0.45 + 0.55 * Math.sin(timeSec * 1.8 + i * 2.1));
        return (
          <sprite key={i} position={[x, y, m.z]} scale={[m.s, m.s, 1]}>
            <spriteMaterial
              map={tex}
              color={color}
              transparent
              opacity={op}
              blending={THREE.AdditiveBlending}
              depthWrite={false}
            />
          </sprite>
        );
      })}
    </group>
  );
};

export const HeatDistortionShimmer: React.FC<{
  timeSec: number;
  position?: [number, number, number];
}> = ({ timeSec, position = [0, 1.0, 0] }) => {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
        side: THREE.DoubleSide,
        uniforms: {
          uTime: { value: 0 },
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
          varying vec2 vUv;
          void main() {
            float wave = sin(vUv.y * 22.0 - uTime * 5.2 + sin(vUv.x * 12.0 + uTime * 2.1)) * 0.5 + 0.5;
            float edge = sin(vUv.x * 3.14159) * sin(vUv.y * 3.14159);
            float alpha = wave * edge * 0.14;
            gl_FragColor = vec4(1.0, 0.72, 0.32, alpha);
          }
        `,
      }),
    [],
  );
  mat.uniforms.uTime.value = timeSec;

  return (
    <mesh position={position} material={mat}>
      <planeGeometry args={[3.4, 2.4]} />
    </mesh>
  );
};
