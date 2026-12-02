/**
 * NAGA LOKLUA V3 — LIVING MYTHICAL BORNEO DRAGON ENGINE (THREE.JS + CUSTOM GLSL)
 * Animates our museum-grade painterly RGBA mythical Borneo dragons (Naga Asli Darah Biru
 * & Pasangan Naga Darah Merah) on a high-density 80x40 3D mesh with:
 *  - Continuous traveling 3D serpentine S-wave undulation (X, Y, AND Z depth!)
 *  - Dynamic ribcage breathing & roaring head-lunge kinematics
 *  - Silk-like high-frequency dorsal fin & whisker flutter
 *  - Real-time deformed-surface specular lighting, glowing bioluminescent eyes/scales,
 *    underwater emerald submerge veil, water breach line, and storm lightning rim-flashes!
 */
import React, { useEffect, useMemo, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import * as THREE from "three";

export type LivingDragonVariant = "naga_asli" | "pasangan_male" | "pasangan_female" | "baarak_replica";

const DRAGON_TEXTURES: Record<LivingDragonVariant, string> = {
  naga_asli: "assets/v3/dragon_naga_asli.png",
  pasangan_male: "assets/v3/dragon_pasangan_male.png",
  pasangan_female: "assets/v3/dragon_pasangan_female.png",
  baarak_replica: "assets/v3/baarak_naga_replica.png",
};

const DRAGON_ASPECT: Record<LivingDragonVariant, number> = {
  naga_asli: 1317 / 765,
  pasangan_male: 1307 / 700,
  pasangan_female: 1307 / 700,
  baarak_replica: 1400 / 840,
};

const textureCache: Partial<Record<LivingDragonVariant, THREE.Texture>> = {};

function useDragonTexture(variant: LivingDragonVariant): THREE.Texture | null {
  const [tex, setTex] = useState<THREE.Texture | null>(() => textureCache[variant] ?? null);

  useEffect(() => {
    if (textureCache[variant]) {
      setTex(textureCache[variant]!);
      return;
    }
    const handle = delayRender(`Load V3 dragon texture: ${variant}`);
    let alive = true;
    const loader = new THREE.TextureLoader();
    loader.load(
      staticFile(DRAGON_TEXTURES[variant]),
      (loaded) => {
        loaded.colorSpace = THREE.SRGBColorSpace;
        loaded.minFilter = THREE.LinearMipmapLinearFilter;
        loaded.magFilter = THREE.LinearFilter;
        loaded.anisotropy = 4;
        loaded.needsUpdate = true;
        textureCache[variant] = loaded;
        if (alive) setTex(loaded);
        continueRender(handle);
      },
      undefined,
      (err) => {
        console.error(`Failed loading dragon texture ${variant}:`, err);
        continueRender(handle);
      },
    );
    return () => {
      alive = false;
    };
  }, [variant]);

  return tex;
}

const VERTEX_SHADER = /* glsl */ `
  uniform float uTime;
  uniform float uSwimSpeed;
  uniform float uSwimAmp;
  uniform float uRoarIntensity;
  uniform float uFlipX;
  uniform float uParadeMode;
  varying vec2 vUv;
  varying float vWaveSlope;
  varying float vSpine;
  varying float vWorldY;

  void main() {
    vUv = uv;
    // Normalized spine coordinate: 0.0 = tail tip, 1.0 = roaring head/snout
    float spine = uFlipX > 0.5 ? (1.0 - uv.x) : uv.x;
    vSpine = spine;

    vec3 pos = position;
    // In Baarak Naga parade mode, keep the bearers' feet anchored smoothly while the bamboo-held dragon weaves aloft!
    float groundAnchor = uParadeMode > 0.5 ? smoothstep(0.06, 0.34, uv.y) : 1.0;

    // 1. Traveling 3D Serpentine S-Slither (tail whips fluidly wide, torso coils, head steers purposefully!)
    float tailEnv = mix(1.32, 0.22, smoothstep(0.06, 0.86, spine)) * groundAnchor;
    float phase = spine * 8.6 - uTime * uSwimSpeed;
    float waveY = sin(phase) * 0.34 * uSwimAmp * tailEnv;
    float waveZ = cos(phase * 0.92 + 0.5) * 0.52 * uSwimAmp * tailEnv;
    float waveX = sin(phase * 2.0) * 0.05 * uSwimAmp * tailEnv;

    // 2. Organic Ribcage Breathing Pulse around mid-upper chest (spine ~ 0.65)
    float chestMask = exp(-pow((spine - 0.65) / 0.16, 2.0)) * groundAnchor;
    float breathe = sin(uTime * 2.4) * 0.055 * chestMask;
    pos.y += (uv.y - 0.5) * breathe * 2.0;

    // 3. Fierce Roaring Head Surge & Jaw Recoil (spine > 0.72)
    float headMask = smoothstep(0.70, 0.96, spine) * groundAnchor;
    float roarPulse = pow(0.5 + 0.5 * sin(uTime * 3.8 + 0.7), 2.0) * uRoarIntensity;
    float headDir = uFlipX > 0.5 ? -1.0 : 1.0;
    pos.x += headMask * roarPulse * 0.14 * headDir;
    pos.y += headMask * (sin(uTime * 2.2) * 0.08 + roarPulse * 0.12);
    pos.z += headMask * roarPulse * 0.24;

    // 4. High-Frequency Bioluminescent Dorsal Fin & Whisker Silk Flutter
    float outerFinMask = (smoothstep(0.52, 0.96, uv.y) * 0.65 + (1.0 - smoothstep(0.0, 0.32, spine)) * 0.55) * groundAnchor;
    float finFlutter = sin(uv.x * 24.0 - uTime * (uSwimSpeed * 2.4) + uv.y * 9.0) * 0.055 * outerFinMask;

    pos.x += waveX;
    pos.y += waveY + finFlutter;
    pos.z += waveZ + finFlutter * 1.4;

    vWaveSlope = cos(phase) * tailEnv;
    vec4 wp = modelMatrix * vec4(pos, 1.0);
    vWorldY = wp.y;
    gl_Position = projectionMatrix * viewMatrix * wp;
  }
`;

const FRAGMENT_SHADER = /* glsl */ `
  uniform sampler2D uMap;
  uniform float uTime;
  uniform float uOpacity;
  uniform float uFlipX;
  uniform float uSubmerge;
  uniform float uLightning;
  uniform float uGlowBoost;
  uniform float uWaterClipY;
  uniform vec3 uRimColor;
  uniform vec3 uGlowColor;
  uniform vec3 uWaterTint;

  varying vec2 vUv;
  varying float vWaveSlope;
  varying float vSpine;
  varying float vWorldY;

  void main() {
    vec2 sampleUv = vec2(uFlipX > 0.5 ? (1.0 - vUv.x) : vUv.x, vUv.y);
    vec4 tex = texture2D(uMap, sampleUv);
    if (tex.a < 0.03) discard;

    vec3 col = tex.rgb;
    float lum = dot(col, vec3(0.299, 0.587, 0.114));

    // Dynamic 3D specular sheen traveling across the undulating scaled body!
    float specWave = smoothstep(0.15, 0.95, 0.5 + 0.5 * vWaveSlope) * 0.22;
    col += uRimColor * specWave * (0.35 + lum * 0.9);

    // Living bioluminescent pulse on glowing eyes, dorsal fins & fiery scales!
    float bioPulse = 0.78 + 0.28 * sin(uTime * 3.6 - vSpine * 5.0);
    float brightMask = smoothstep(0.46, 0.90, lum);
    col += uGlowColor * brightMask * 0.26 * uGlowBoost * bioPulse;

    // Subtle atmospheric edge rim glow for seamless integration into painted worlds
    float edgeHighlight = smoothstep(0.82, 0.22, tex.a) * 0.42;
    col += uRimColor * edgeHighlight;

    // Scene 08 Blinding Storm Lightning Specular Flash across wet dragon scales!
    if (uLightning > 0.01) {
      col = mix(col, col * 1.55 + vec3(0.68, 0.92, 1.0) * 0.42, clamp(uLightning, 0.0, 1.0));
    }

    // Scene 01 Underwater Emerald Shadow Submerge Veil
    if (uSubmerge > 0.01) {
      float caustic = 0.5 + 0.5 * sin(vUv.x * 28.0 + uTime * 3.2 + sin(vUv.y * 16.0 - uTime * 2.0));
      vec3 deepCol = mix(uWaterTint * 0.42, uGlowColor * 0.75, brightMask * 0.75 + caustic * 0.18);
      col = mix(col, deepCol, uSubmerge * 0.78);
    }

    // Soft foaming water-surface immersion line when dragon emerges from or plunges into Sungai Amandit!
    float alpha = tex.a * uOpacity;
    if (uWaterClipY > -50.0) {
      float above = smoothstep(uWaterClipY - 0.35, uWaterClipY + 0.35, vWorldY);
      float foamBand = exp(-pow((vWorldY - uWaterClipY) / 0.22, 2.0)) * 0.65;
      col = mix(uWaterTint * 0.55, col, mix(0.28, 1.0, above));
      col += vec3(0.75, 0.94, 1.0) * foamBand;
      alpha *= mix(0.22, 1.0, above);
    }

    gl_FragColor = vec4(col, alpha);
  }
`;

export const LivingDragon3D: React.FC<{
  variant: LivingDragonVariant;
  timeSec: number;
  position: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
  flipX?: boolean;
  swimSpeed?: number;
  swimAmp?: number;
  roarIntensity?: number;
  opacity?: number;
  submerge?: number;
  lightningFlash?: number;
  glowBoost?: number;
  waterClipY?: number;
  rimColor?: string;
}> = ({
  variant,
  timeSec,
  position,
  rotation = [0, 0, 0],
  scale = 1,
  flipX = false,
  swimSpeed = 2.8,
  swimAmp = 0.85,
  roarIntensity = 0.5,
  opacity = 1,
  submerge = 0,
  lightningFlash = 0,
  glowBoost = 1.0,
  waterClipY = -99,
  rimColor,
}) => {
  const tex = useDragonTexture(variant);
  const aspect = DRAGON_ASPECT[variant];
  const planeW = 5.4;
  const planeH = planeW / aspect;

  const isBlue = variant === "naga_asli";
  const defaultRim = isBlue ? "#6CF6FF" : "#FFC268";
  const defaultGlow = isBlue ? "#30F2FF" : "#FF9632";

  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        side: THREE.DoubleSide,
        uniforms: {
          uMap: { value: null },
          uTime: { value: 0 },
          uSwimSpeed: { value: 2.8 },
          uSwimAmp: { value: 0.85 },
          uRoarIntensity: { value: 0.5 },
          uFlipX: { value: 0 },
          uParadeMode: { value: 0 },
          uOpacity: { value: 1 },
          uSubmerge: { value: 0 },
          uLightning: { value: 0 },
          uGlowBoost: { value: 1 },
          uWaterClipY: { value: -99 },
          uRimColor: { value: new THREE.Color(defaultRim) },
          uGlowColor: { value: new THREE.Color(defaultGlow) },
          uWaterTint: { value: new THREE.Color("#0B3848") },
        },
        vertexShader: VERTEX_SHADER,
        fragmentShader: FRAGMENT_SHADER,
      }),
    [],
  );

  if (!tex || opacity <= 0.01) return null;

  mat.uniforms.uMap.value = tex;
  mat.uniforms.uTime.value = timeSec;
  mat.uniforms.uSwimSpeed.value = swimSpeed;
  mat.uniforms.uSwimAmp.value = swimAmp;
  mat.uniforms.uRoarIntensity.value = roarIntensity;
  mat.uniforms.uFlipX.value = flipX ? 1.0 : 0.0;
  mat.uniforms.uParadeMode.value = variant === "baarak_replica" ? 1.0 : 0.0;
  mat.uniforms.uOpacity.value = opacity;
  mat.uniforms.uSubmerge.value = submerge;
  mat.uniforms.uLightning.value = lightningFlash;
  mat.uniforms.uGlowBoost.value = glowBoost;
  mat.uniforms.uWaterClipY.value = waterClipY;
  mat.uniforms.uRimColor.value.set(rimColor || defaultRim);
  mat.uniforms.uGlowColor.value.set(defaultGlow);

  return (
    <mesh position={position} rotation={rotation} scale={scale} material={mat} renderOrder={8}>
      <planeGeometry args={[planeW, planeH, 80, 40]} />
    </mesh>
  );
};

/** Organic fBM Turbulent Water Spray Mist & Frothy Silver-White Breach Plume (ZERO pinwheel/flower rings!) */
export const DragonSplashWake3D: React.FC<{
  timeSec: number;
  position: [number, number, number];
  color?: string;
  intensity?: number;
  scale?: number;
}> = ({ timeSec, position, color = "#D4F0FA", intensity = 1.0, scale = 1.0 }) => {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
        uniforms: {
          uTime: { value: 0 },
          uColor: { value: new THREE.Color(color) },
          uIntensity: { value: intensity },
        },
        vertexShader: /* glsl */ `
          varying vec2 vUv;
          void main() {
            vUv = uv;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }
        `,
        fragmentShader: /* glsl */ `
          uniform float uTime;
          uniform vec3 uColor;
          uniform float uIntensity;
          varying vec2 vUv;

          float hash(vec2 p) {
            return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
          }
          float noise(vec2 p) {
            vec2 i = floor(p);
            vec2 f = fract(p);
            f = f * f * (3.0 - 2.0 * f);
            return mix(
              mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
              mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x),
              f.y
            );
          }
          float fbm(vec2 p) {
            float v = 0.0;
            v += 0.56 * noise(p);
            p = p * 2.08 + vec2(1.9, 7.4);
            v += 0.30 * noise(p);
            p = p * 2.08 + vec2(1.9, 7.4);
            v += 0.14 * noise(p);
            return v;
          }

          void main() {
            // Asymmetric turbulent mist & water spray billowing upward & outward from breach line
            vec2 c = vUv - vec2(0.5, 0.36);
            float envHoriz = exp(-pow(c.x / 0.30, 2.0));
            float envVert = exp(-pow(c.y / 0.24, 2.0));
            float softBase = envHoriz * envVert;

            // Domain-warped organic frothy water foam & rising fine spray clouds
            vec2 p = vec2(vUv.x * 5.2, vUv.y * 4.2 - uTime * 0.85);
            float w1 = fbm(p);
            float w2 = fbm(p * 1.9 + vec2(w1 * 1.8, -uTime * 0.65));
            float fineSpray = smoothstep(0.46, 0.88, fbm(vec2(vUv.x * 16.0 + w1, vUv.y * 12.0 - uTime * 1.6)));

            // Natural horizontal whitecap turbulence resting right on the water surface (vUv.y ~ 0.28..0.44)
            float waterBand = exp(-pow((vUv.y - 0.30) / 0.10, 2.0)) * envHoriz;
            float foamLace = smoothstep(0.42, 0.78, w2) * waterBand * 0.55;
            float mistPlume = smoothstep(0.32, 0.80, w1 * 0.55 + w2 * 0.45) * softBase * 0.42;
            float droplets = fineSpray * softBase * 0.32;

            float a = clamp((foamLace + mistPlume + droplets) * uIntensity, 0.0, 0.68);
            gl_FragColor = vec4(uColor, a);
          }
        `,
      }),
    [],
  );

  if (intensity <= 0.04) return null;
  mat.uniforms.uTime.value = timeSec;
  mat.uniforms.uColor.value.set(color);
  mat.uniforms.uIntensity.value = intensity;

  return (
    <mesh position={[position[0], position[1] + 0.40, position[2]]} scale={scale} material={mat} renderOrder={9}>
      <planeGeometry args={[5.8, 3.2, 1, 1]} />
    </mesh>
  );
};
