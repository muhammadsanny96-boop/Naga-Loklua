/**
 * NAGA LOKLUA V3 — PAINTERLY 2.5D/3D HYBRID CINEMA WORLDS + LIVE GLSL WATER + LIVING DRAGONS
 * Combines our 11 high-detail painterly Kalimantan Selatan matte worlds & AI macro dragon-egg
 * hero plate with:
 *  - Dynamic 10-scene 3D camera choreography (push-ins, tilts, orbit, 3-cut battle trauma shake)
 *  - Real-time GLSL animated Sungai Amandit river ripple, dual Blue/Red omen reflections,
 *    storm rapids & organic fBM crimson Darah Merah blood diffusion (Scene 09!)
 *  - Fluid 80x40 vertex-deformed mythical Borneo dragons (LivingDragon3D) with water splash wakes!
 *  - Drifting volumetric mist clouds, god-rays, flying splintered house timber (Scene 05B),
 *    torrential 3D rain & branching forked volumetric lightning bolts (Scene 08)!
 */
import React, { useEffect, useMemo, useState } from "react";
import { useThree } from "@react-three/fiber";
import { continueRender, delayRender, staticFile } from "remotion";
import * as THREE from "three";
import { SCENE_PALETTES } from "../timeline/palettes";
import { DragonSplashWake3D, LivingDragon3D } from "./LivingDragon3D";

const ENV_ASSETS: Record<string, string> = {
  s01: "assets/v3/env_01_prolog.jpg",
  s02: "assets/v3/env_02_afternoon.jpg",
  s03a: "assets/v3/env_03_twilight.jpg",
  s03b: "assets/v3/bg_03b_macro_eggs.jpg",
  s04: "assets/v3/env_04_indoor.jpg",
  s05a: "assets/v3/env_05a_curse.jpg",
  s05b: "assets/v3/env_05b_shatter.jpg",
  s06: "assets/v3/env_06_gorge.jpg",
  s07: "assets/v3/env_07_oath.jpg",
  s08: "assets/v3/env_08_storm.jpg",
  s09: "assets/v3/env_09_blood.jpg",
  s10: "assets/v3/env_10_dawn.jpg",
  s11: "assets/v3/env_11_baarak_kandangan.jpg",
};

const envTexCache: Record<string, THREE.Texture> = {};

function useEnvTexture(key: string): THREE.Texture | null {
  const [tex, setTex] = useState<THREE.Texture | null>(() => envTexCache[key] ?? null);

  useEffect(() => {
    if (envTexCache[key]) {
      setTex(envTexCache[key]);
      return;
    }
    const path = ENV_ASSETS[key];
    if (!path) return;
    const handle = delayRender(`Load V3 environment: ${key}`);
    let alive = true;
    new THREE.TextureLoader().load(
      staticFile(path),
      (loaded) => {
        loaded.colorSpace = THREE.SRGBColorSpace;
        loaded.minFilter = THREE.LinearMipmapLinearFilter;
        loaded.magFilter = THREE.LinearFilter;
        loaded.needsUpdate = true;
        envTexCache[key] = loaded;
        if (alive) setTex(loaded);
        continueRender(handle);
      },
      undefined,
      (err) => {
        console.error(`Failed loading env ${key}:`, err);
        continueRender(handle);
      },
    );
    return () => {
      alive = false;
    };
  }, [key]);

  return tex;
}

/** Choreographed 10-Scene 3D Camera Rig (push-in, tilt reveal, 3-cut storm battle shake) */
const CameraRigV3: React.FC<{
  sceneId: number;
  sceneProgress: number;
  timeSec: number;
}> = ({ sceneId, sceneProgress, timeSec }) => {
  const { camera } = useThree();
  const p = sceneProgress;

  let cx = 0;
  let cy = 0;
  let cz = 8.4;
  let tx = 0;
  let ty = 0;

  if (sceneId === 1) {
    // Opening Bookend: Intimate dramatic CLOSE-UP tracking the glowing Baarak Naga head gliding through fine night drizzle!
    cx = -0.25 + p * 0.72;
    cy = -0.42 - p * 0.14 + Math.sin(timeSec * 0.55) * 0.06;
    cz = 6.25 - p * 0.55;
    tx = 0.35 + p * 0.25;
    ty = -0.58;
  } else if (sceneId === 2) {
    // Flashback Sungai Amandit: glide from emerald underwater depths into warm golden afternoon valley!
    cx = -0.16 + p * 0.34;
    cy = 0.16 - p * 0.12 + Math.sin(timeSec * 0.6) * 0.05;
    cz = 8.55 - p * 0.65;
  } else if (sceneId === 3) {
    if (p < 0.44) {
      cx = 0.12 - p * 0.25;
      cy = 0.05;
      cz = 8.3 - p * 0.85;
    } else {
      // Dramatic macro close-up slow push-in on the luminous dragon eggs in tangguk!
      const bp = (p - 0.44) / 0.56;
      cx = Math.sin(bp * Math.PI) * 0.16;
      cy = -0.05 + bp * 0.12;
      cz = 8.2 - bp * 0.95;
    }
  } else if (sceneId === 4) {
    // Intimate indoor stilt-house push-in toward the hearth & couple
    cx = 0.10 - p * 0.20;
    cy = 0.10 - p * 0.14;
    cz = 8.45 - p * 0.72;
  } else if (sceneId === 5) {
    // Fiery trembling curse shake -> dramatic pullback/pan as twin dragons explode into night river!
    const shakeAmp = p < 0.46 ? 0.14 : 0.10;
    const shakeX = Math.sin(timeSec * 24.0) * shakeAmp;
    const shakeY = Math.cos(timeSec * 29.0) * shakeAmp * 0.75;
    cx = shakeX + (p > 0.44 ? -0.15 + (p - 0.44) * 0.45 : 0);
    cy = shakeY;
    cz = p < 0.44 ? 8.3 - p * 1.2 : 8.5 - (p - 0.44) * 0.7;
  } else if (sceneId === 6) {
    // Low-angle upward tilt reveal of colossal Naga Asli emerging in Liang Naga gorge!
    cx = Math.sin(p * Math.PI) * 0.30;
    cy = -0.35 + p * 0.52;
    cz = 8.55 - p * 1.15;
    ty = 0.18;
  } else if (sceneId === 7) {
    // Reverent emotional moonlit push-in
    cx = -0.15 + p * 0.30;
    cy = 0.05;
    cz = 8.45 - p * 0.65;
  } else if (sceneId === 8) {
    // EPIC 3-ANGLE STORM BATTLE CHOREOGRAPHY WITH IMPACT TRAUMA SHAKE!
    const impact = Math.sin(timeSec * 22.0) * 0.16;
    const impactY = Math.cos(timeSec * 27.0) * 0.13;
    if (p < 0.36) {
      cx = -0.35 + p * 0.9 + impact;
      cy = 0.15 + impactY;
      cz = 8.4 - p * 1.0;
    } else if (p < 0.70) {
      // Tight visceral mid-air clash close-up!
      cx = Math.sin(timeSec * 2.4) * 0.24 + impact * 1.25;
      cy = 0.08 + impactY * 1.25;
      cz = 7.35 - (p - 0.36) * 0.6;
    } else {
      // Plunging vortex tracking shot downward into Lubuk Amandit!
      const dp = (p - 0.70) / 0.30;
      cx = impact * 1.1;
      cy = 0.25 - dp * 0.65 + impactY;
      cz = 7.9 + dp * 0.5;
      ty = -0.35 * dp;
    }
  } else if (sceneId === 9) {
    // Chilling dead-still slow push-in toward the crimson Darah Merah river surface
    cx = 0;
    cy = 0.10 - p * 0.22;
    cz = 8.45 - p * 0.85;
    ty = -0.25;
  } else if (sceneId === 10) {
    // Bittersweet serene pullback at golden sunrise departure
    cx = -0.16 + p * 0.28;
    cy = -0.04 + p * 0.18;
    cz = 7.90 + p * 0.65;
    ty = 0.10;
  } else {
    // Scene 11 Closing Bookend: Sweeping WIDE pullback revealing entire Kandangan Tanglong avenue + full parade + spectral Naga Loklua!
    cx = Math.sin(timeSec * 0.34) * 0.15;
    cy = -0.22 + p * 0.50;
    cz = 8.35 + p * 0.70;
    ty = -0.16 + p * 0.58;
  }

  camera.position.set(cx, cy, cz);
  camera.lookAt(tx, ty, -8);
  camera.updateProjectionMatrix();
  return null;
};

/** Full-Viewport Animated Painterly World Plate with Subtle Lightning & Atmospheric Lighting Response */
const PainterlyBackdropPlane: React.FC<{
  envKey: string;
  timeSec: number;
  lightningFlash?: number;
  bloodTint?: number;
  fireFlicker?: number;
  opacity?: number;
  zDepth?: number;
}> = ({ envKey, timeSec, lightningFlash = 0, bloodTint = 0, fireFlicker = 0, opacity = 1, zDepth = -10 }) => {
  const tex = useEnvTexture(envKey);

  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        uniforms: {
          uMap: { value: null },
          uTime: { value: 0 },
          uLightning: { value: 0 },
          uBloodTint: { value: 0 },
          uFireFlicker: { value: 0 },
          uOpacity: { value: 1 },
        },
        vertexShader: /* glsl */ `
          varying vec2 vUv;
          void main() {
            vUv = uv;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }
        `,
        fragmentShader: /* glsl */ `
          uniform sampler2D uMap;
          uniform float uTime;
          uniform float uLightning;
          uniform float uBloodTint;
          uniform float uFireFlicker;
          uniform float uOpacity;
          varying vec2 vUv;

          void main() {
            // Subtle perspective-scaled liquid shimmer ONLY in the lower river zone (vUv.y < 0.43) when outdoor!
            vec2 uv = vUv;
            float waterMask = smoothstep(0.44, 0.35, uv.y) * step(0.001, 1.0 - uFireFlicker);
            float nearScale = 0.30 + 0.70 * clamp((0.43 - uv.y) / 0.43, 0.0, 1.0);
            uv.x += sin(uv.y * 55.0 / max(0.25, nearScale) - uTime * 2.1 + uv.x * 9.0) * 0.0022 * nearScale * waterMask;
            uv.y += cos(uv.x * 22.0 + uTime * 1.6) * 0.0010 * nearScale * waterMask;

            vec3 col = texture2D(uMap, clamp(uv, 0.002, 0.998)).rgb;

            // Warm dancing oil-lamp / hearth fire flicker in indoor scenes (Scene 04 & 05A)
            if (uFireFlicker > 0.01) {
              float flick = 1.0 + (sin(uTime * 11.0) * 0.045 + cos(uTime * 17.5) * 0.03) * uFireFlicker;
              float warmZone = exp(-length(vUv - vec2(0.76, 0.32)) * 2.2);
              col *= mix(1.0, flick, 0.4 + warmZone * 0.9);
              col += vec3(0.24, 0.08, 0.01) * warmZone * (flick - 0.96) * 2.5 * uFireFlicker;
            }

            // Blinding storm lightning flash illuminating sky clouds & gorge!
            if (uLightning > 0.01) {
              float skyW = smoothstep(0.25, 0.85, vUv.y);
              col = mix(col, col * 1.45 + vec3(0.62, 0.88, 1.0) * (0.28 + skyW * 0.35), clamp(uLightning, 0.0, 1.0));
            }

            // Subtle ominous crimson horizon reflection in Scene 09 as Darah Merah rises!
            if (uBloodTint > 0.01) {
              float lower = smoothstep(0.55, 0.12, vUv.y);
              col = mix(col, col * vec3(1.15, 0.72, 0.70) + vec3(0.26, 0.02, 0.02), lower * uBloodTint * 0.45);
            }

            gl_FragColor = vec4(col, uOpacity);
          }
        `,
      }),
    [],
  );

  if (!tex || opacity <= 0.01) return null;
  mat.uniforms.uMap.value = tex;
  mat.uniforms.uTime.value = timeSec;
  mat.uniforms.uLightning.value = lightningFlash;
  mat.uniforms.uBloodTint.value = bloodTint;
  mat.uniforms.uFireFlicker.value = fireFlicker;
  mat.uniforms.uOpacity.value = opacity;

  // Oversized 11.4 x 20.27 plane at z = -10 fills 100% of 9:16 vertical viewport with generous pan/shake margin!
  return (
    <mesh position={[0, 0, zDepth]} material={mat} renderOrder={0}>
      <planeGeometry args={[11.8, 21.0, 1, 1]} />
    </mesh>
  );
};

/**
 * REAL-TIME 3D PERSPECTIVE MICRO-RIPPLE SUNGAI AMANDIT WATER + ORGANIC INK-IN-WATER DARAH MERAH
 *  - ZERO horizontal zebra stripes! True perspective-foreshortened multi-octave water heightfield
 *    with analytical normal-mapped broken specular moon/sun glints.
 *  - Scene 08 Storm: Silver-white & storm-slate foaming rapids (ZERO red stripes!).
 *  - Scene 09 Darah Merah: True organic curled ink-in-water maroon-crimson blood clouds rising
 *    from Lubuk Amandit and drifting downstream with the river current (ZERO bullseye target rings!).
 */
const LiveRiverSurfaceOverlay: React.FC<{
  timeSec: number;
  vortex: number;
  dualOmen: number;
  bloodMix: number;
  shimmerColor: string;
  sunX?: number;
  lightningFlash?: number;
  opacity?: number;
}> = ({ timeSec, vortex, dualOmen, bloodMix, shimmerColor, sunX = 0.54, lightningFlash = 0, opacity = 1 }) => {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        uniforms: {
          uTime: { value: 0 },
          uVortex: { value: 0 },
          uDualOmen: { value: 0 },
          uBloodMix: { value: 0 },
          uShimmer: { value: new THREE.Color("#BCEEFF") },
          uSunX: { value: 0.54 },
          uLightning: { value: 0 },
          uOpacity: { value: 1 },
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
          uniform float uVortex;
          uniform float uDualOmen;
          uniform float uBloodMix;
          uniform vec3 uShimmer;
          uniform float uSunX;
          uniform float uLightning;
          uniform float uOpacity;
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
          float fbm2(vec2 p) {
            float v = 0.0;
            v += 0.62 * noise(p);
            p = p * 2.08 + vec2(1.7, 9.2);
            v += 0.38 * noise(p);
            return v;
          }
          float fbm3(vec2 p) {
            float v = 0.0;
            float a = 0.54;
            mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
            for (int i = 0; i < 3; i++) {
              v += a * noise(p);
              p = rot * p * 2.05 + vec2(1.7, 9.2);
              a *= 0.48;
            }
            return v;
          }

          // Ultra-fast 3D perspective micro-ripple heightfield (6x fewer GPU taps, identical visual richness!)
          float waterHeight(vec2 wp, float t, float storm) {
            float h = fbm2(vec2(wp.x * 1.25 - t * 0.22, wp.y * 2.8 + t * 0.44)) * 0.65
                    + noise(vec2(wp.x * 3.1 + t * 0.18, wp.y * 6.4 - t * 0.58)) * 0.35;
            if (storm > 0.05) {
              h += noise(wp * 4.2 + vec2(t * 0.7, -t * 1.0)) * 0.32 * storm;
            }
            return h;
          }

          void main() {
            float topFade = smoothstep(1.0, 0.78, vUv.y);
            float botFade = smoothstep(0.0, 0.13, vUv.y);
            float mask = topFade * botFade;

            float zPersp = 1.0 / (max(0.04, 1.0 - vUv.y) + 0.11);
            vec2 wp = vec2((vUv.x - 0.5) * zPersp * 0.95, zPersp * 0.46);

            // Fast 2-tap vertical slope normal (horizontal river glints are driven by wave slope along Y!)
            float eps = 0.045;
            float hC = waterHeight(wp, uTime, uVortex);
            float hY = waterHeight(wp + vec2(0.0, eps), uTime, uVortex);
            vec3 norm = normalize(vec3((hC - 0.5) * 1.6, (hC - hY) * 9.5, 1.0));

            float beamWidth = 0.06 + (1.0 - vUv.y) * 0.28;
            float lightCone = exp(-pow((vUv.x - uSunX) / beamWidth, 2.0));
            vec3 lightDir = normalize(vec3((uSunX - vUv.x) * 0.65, 0.38, 0.88));
            float spec = pow(max(0.0, dot(norm, lightDir)), 18.0);
            float sparkle = pow(max(0.0, dot(norm, normalize(vec3(0.0, 0.45, 0.90)))), 36.0);

            vec3 col = uShimmer;
            float baseGlint = (spec * (0.24 + lightCone * 0.72) + sparkle * (0.20 + lightCone * 0.85)) * (0.65 + uLightning * 0.9);
            float alpha = baseGlint * 0.42 * mask;

            if (uVortex > 0.4) {
              float foamMask = smoothstep(0.60, 0.86, hC) * smoothstep(0.25, 0.92, 1.0 - vUv.y);
              vec3 foamCol = mix(vec3(0.76, 0.90, 0.98), vec3(0.96, 0.99, 1.0), uLightning * 0.7);
              col = mix(col, foamCol, clamp(foamMask * 1.2, 0.0, 1.0));
              alpha = max(alpha, foamMask * 0.38 * uVortex * mask);
            }

            if (uDualOmen > 0.01) {
              float softWave = 0.55 + 0.45 * hC;
              float lAura = smoothstep(0.55, 0.12, vUv.x) * softWave;
              float rAura = smoothstep(0.45, 0.88, vUv.x) * softWave;
              vec3 omenCol = vec3(0.10, 0.72, 0.88) * lAura + vec3(0.76, 0.14, 0.14) * rAura;
              col = mix(col, omenCol, 0.82 * uDualOmen);
              alpha = max(alpha, (lAura + rAura) * 0.28 * uDualOmen * mask);
            }

            // Scene 09 FAST ORGANIC INK-IN-WATER DARAH MERAH DIFFUSION (ZERO bullseye target rings!)
            if (uBloodMix > 0.01) {
              vec2 bp = vec2((vUv.x - 0.52) * 1.15, (vUv.y - 0.48) * 1.45);
              vec2 drift = vec2(-uTime * 0.055, uTime * 0.035);

              float qx = fbm2(bp * 2.6 + drift);
              float qy = fbm2(bp * 2.6 + drift + vec2(4.7, 2.3));
              vec2 rw = vec2(qx, qy);
              float inkDensity = fbm3(bp * 2.8 + 1.8 * rw + drift * 0.8);
              float veinVal = fbm2(bp * 4.4 + 2.0 * rw + vec2(7.9, 3.6) + drift * 1.2);

              float d1 = length((vUv - vec2(0.54, 0.46)) * vec2(1.0, 1.35));
              float d2 = length((vUv - vec2(0.38, 0.56)) * vec2(1.1, 1.45));
              float d3 = length((vUv - vec2(0.68, 0.36)) * vec2(0.9, 1.30));
              float minD = min(d1, min(d2 + 0.08, d3 + 0.10));

              float edgeDist = minD - (inkDensity * 0.44 + qx * 0.16);
              float reach = -0.18 + uBloodMix * 0.92;
              float plume = smoothstep(reach + 0.22, reach - 0.18, edgeDist) * smoothstep(0.0, 0.18, uBloodMix);

              vec3 deepMaroon = vec3(0.18, 0.010, 0.018);
              vec3 arterialRed = vec3(0.56, 0.032, 0.042);
              vec3 brightVein = vec3(0.78, 0.075, 0.070);
              float veinMask = smoothstep(0.44, 0.78, veinVal);
              vec3 bloodCol = mix(deepMaroon, arterialRed, clamp(inkDensity * 1.25, 0.0, 1.0));
              bloodCol = mix(bloodCol, brightVein, veinMask * 0.62);
              bloodCol += vec3(0.95, 0.36, 0.34) * spec * 0.28;

              col = mix(col, bloodCol, clamp(plume * 1.25, 0.0, 1.0));
              alpha = max(alpha, plume * (0.74 + inkDensity * 0.20) * mask);
            }

            gl_FragColor = vec4(col, clamp(alpha * uOpacity, 0.0, 0.94));
          }
        `,
      }),
    [],
  );

  if (opacity <= 0.01) return null;
  mat.uniforms.uTime.value = timeSec;
  mat.uniforms.uVortex.value = vortex;
  mat.uniforms.uDualOmen.value = dualOmen;
  mat.uniforms.uBloodMix.value = bloodMix;
  mat.uniforms.uShimmer.value.set(shimmerColor);
  mat.uniforms.uSunX.value = sunX;
  mat.uniforms.uLightning.value = lightningFlash;
  mat.uniforms.uOpacity.value = opacity;

  return (
    <mesh position={[0, -3.75, -7.2]} material={mat} renderOrder={2}>
      <planeGeometry args={[10.5, 7.6, 1, 1]} />
    </mesh>
  );
};

/** Drifting 3D Volumetric Meratus River Mist Sheets (in front of & behind dragons for deep cinema parallax!) */
const VolumetricMistSheets3D: React.FC<{
  timeSec: number;
  color: string;
  opacity?: number;
  z?: number;
  y?: number;
}> = ({ timeSec, color, opacity = 0.26, z = -4.2, y = -1.6 }) => {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        uniforms: {
          uTime: { value: 0 },
          uColor: { value: new THREE.Color(color) },
          uOpacity: { value: opacity },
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
          uniform float uOpacity;
          varying vec2 vUv;
          void main() {
            float m1 = sin(vUv.x * 7.5 - uTime * 0.42 + sin(vUv.y * 5.0)) * 0.5 + 0.5;
            float m2 = cos(vUv.x * 13.0 + uTime * 0.28 + vUv.y * 6.0) * 0.5 + 0.5;
            float env = sin(vUv.y * 3.14159) * sin(vUv.x * 3.14159);
            float a = smoothstep(0.28, 0.88, m1 * 0.6 + m2 * 0.4) * pow(env, 1.35) * uOpacity;
            gl_FragColor = vec4(uColor, a);
          }
        `,
      }),
    [],
  );

  mat.uniforms.uTime.value = timeSec;
  mat.uniforms.uColor.value.set(color);
  mat.uniforms.uOpacity.value = opacity;

  return (
    <mesh position={[0, y, z]} material={mat} renderOrder={11}>
      <planeGeometry args={[10.5, 4.2, 1, 1]} />
    </mesh>
  );
};

/** Organic Shattered Wood Splinters + Fiery Ember Sparks bursting from Scene 05B Stilt House! (ZERO blocky bars across dragons!) */
const FlyingTimberDebris3D: React.FC<{ timeSec: number; progress: number }> = ({ timeSec, progress }) => {
  const splinterGeo = useMemo(() => {
    const shape = new THREE.Shape();
    shape.moveTo(-0.32, -0.02);
    shape.lineTo(-0.10, 0.055);
    shape.lineTo(0.28, 0.015);
    shape.lineTo(0.36, -0.018);
    shape.lineTo(0.06, -0.05);
    shape.lineTo(-0.24, -0.042);
    shape.closePath();
    return new THREE.ShapeGeometry(shape);
  }, []);

  const shards = useMemo(
    () =>
      Array.from({ length: 16 }, (_, i) => ({
        x0: -2.6 + (i % 4) * 0.32,
        y0: -0.9 + ((i * 7) % 5) * 0.42,
        vx: 1.6 + (i % 5) * 0.65,
        vy: 1.5 + ((i * 3) % 4) * 0.80,
        rz: (i % 2 === 0 ? 1 : -1) * (3.2 + (i % 4) * 1.1),
        sc: 0.42 + (i % 4) * 0.16,
        isEmber: i % 3 === 0,
      })),
    [],
  );

  const emberMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
        uniforms: { uOpacity: { value: 1 } },
        vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
        fragmentShader: `
          uniform float uOpacity;
          varying vec2 vUv;
          void main() {
            float d = length(vUv - 0.5) * 2.0;
            float core = exp(-d * d * 5.5);
            vec3 col = mix(vec3(1.0, 0.36, 0.06), vec3(1.0, 0.92, 0.56), core);
            gl_FragColor = vec4(col, core * uOpacity);
          }
        `,
      }),
    [],
  );

  const fade = Math.max(0, 1 - progress * 0.85);
  emberMat.uniforms.uOpacity.value = fade * 0.92;

  return (
    <group>
      {/* Fiery doorway burst haze behind emerging twin dragons */}
      <mesh position={[-2.1, -0.25, -5.6]} material={emberMat} renderOrder={4}>
        <planeGeometry args={[3.4 + progress * 1.8, 3.4 + progress * 1.6]} />
      </mesh>
      {shards.map((p, i) => {
        const t = progress * 1.35;
        const x = p.x0 + p.vx * t;
        const y = p.y0 + p.vy * t - 2.3 * t * t;
        const z = -5.15 - (i % 3) * 0.35; // Cleanly behind foreground dragon so ZERO clutter over dragon faces!
        if (p.isEmber) {
          return (
            <mesh key={i} position={[x, y, z + 0.6]} material={emberMat} renderOrder={9}>
              <planeGeometry args={[0.38 * p.sc, 0.38 * p.sc]} />
            </mesh>
          );
        }
        return (
          <mesh
            key={i}
            geometry={splinterGeo}
            position={[x, y, z]}
            rotation={[t * 1.8, t * 1.3, p.rz * t + Math.sin(timeSec + i) * 0.2]}
            scale={[p.sc * 1.15, p.sc * 0.85, 1]}
            renderOrder={6}
          >
            <meshBasicMaterial color={i % 2 === 0 ? "#4C2312" : "#2D140B"} transparent opacity={fade * 0.78} side={THREE.DoubleSide} />
          </mesh>
        );
      })}
    </group>
  );
};

/** Cinema-Grade Fine Diagonal Storm Rain + True GLSL Jagged Forked Electric Lightning (Scene 08 Climax!) */
const StormTempestVFX3D: React.FC<{ timeSec: number; flash: number }> = ({ timeSec, flash }) => {
  const drops = useMemo(
    () =>
      Array.from({ length: 112 }, (_, i) => ({
        x: (((i * 79 + 13) % 100) / 100 - 0.5) * 11.4,
        y0: (((i * 43 + 7) % 100) / 100) * 16.0,
        z: -1.4 - ((i * 31) % 100) * 0.048,
        speed: 14.2 + (i % 5) * 2.8,
        len: 0.56 + (i % 4) * 0.11,
        w: 0.0085 + (i % 3) * 0.0018,
      })),
    [],
  );

  const lightningMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
        uniforms: {
          uFlash: { value: 0 },
          uSeed: { value: 1.0 },
        },
        vertexShader: /* glsl */ `
          varying vec2 vUv;
          void main() {
            vUv = uv;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }
        `,
        fragmentShader: /* glsl */ `
          uniform float uFlash;
          uniform float uSeed;
          varying vec2 vUv;

          float hash11(float p) {
            p = fract(p * 0.1031);
            p *= p + 33.33;
            p *= p + p;
            return fract(p);
          }

          float jagged1D(float y, float seed) {
            float s = 0.0;
            float amp = 0.12;
            float freq = 3.2;
            for (int i = 0; i < 5; i++) {
              float idx = floor(y * freq + seed * 17.3);
              float f = fract(y * freq + seed * 17.3);
              float a = hash11(idx + float(i) * 31.7) * 2.0 - 1.0;
              float b = hash11(idx + 1.0 + float(i) * 31.7) * 2.0 - 1.0;
              s += mix(a, b, f) * amp;
              freq *= 2.18;
              amp *= 0.50;
            }
            return s;
          }

          void main() {
            if (uFlash < 0.06) discard;
            float y = vUv.y;
            float x = vUv.x;

            // Main jagged lightning bolt meandering organically from storm cloud top (y=1) down toward gorge (y=0.14)
            float mainX = 0.50 + (0.5 - y) * 0.10 * sin(uSeed * 3.1) + jagged1D(y, uSeed);
            float mainMask = smoothstep(0.10, 0.24, y) * smoothstep(1.0, 0.92, y);
            float dMain = abs(x - mainX);

            // Organic Fork Branch 1 splitting off left from upper-mid trunk (y < 0.74)
            float splitY1 = 0.74;
            float startX1 = 0.50 + (0.5 - splitY1) * 0.10 * sin(uSeed * 3.1) + jagged1D(splitY1, uSeed);
            float b1X = startX1 - (splitY1 - y) * 0.44 + jagged1D(y * 1.35, uSeed + 4.7) * 0.65;
            float b1Mask = smoothstep(splitY1 + 0.01, splitY1 - 0.03, y) * smoothstep(0.32, 0.48, y);
            float dB1 = abs(x - b1X);

            // Organic Fork Branch 2 splitting off right from mid trunk (y < 0.62)
            float splitY2 = 0.62;
            float startX2 = 0.50 + (0.5 - splitY2) * 0.10 * sin(uSeed * 3.1) + jagged1D(splitY2, uSeed);
            float b2X = startX2 + (splitY2 - y) * 0.40 + jagged1D(y * 1.45, uSeed + 9.2) * 0.60;
            float b2Mask = smoothstep(splitY2 + 0.01, splitY2 - 0.03, y) * smoothstep(0.24, 0.40, y);
            float dB2 = abs(x - b2X);

            // Razor-sharp white-hot core + electric cyan atmospheric corona glow!
            float coreMain = (0.0026 / (dMain + 0.0026)) * mainMask;
            float glowMain = exp(-dMain * 14.0) * mainMask;

            float coreB1 = (0.0014 / (dB1 + 0.0016)) * b1Mask * 0.75;
            float glowB1 = exp(-dB1 * 18.0) * b1Mask * 0.65;

            float coreB2 = (0.0014 / (dB2 + 0.0016)) * b2Mask * 0.72;
            float glowB2 = exp(-dB2 * 18.0) * b2Mask * 0.60;

            // Thunderhead cloud bloom where bolt emerges at top
            float cloudBloom = exp(-length(vec2((x - mainX) * 1.5, (y - 0.92) * 2.2)) * 2.8) * 0.62;

            float totalCore = clamp(coreMain + coreB1 + coreB2, 0.0, 1.4);
            float totalGlow = clamp(glowMain + glowB1 + glowB2 + cloudBloom, 0.0, 1.2);

            // Soft outer plane boundary feather so ZERO box edges ever appear!
            float edgeFade = smoothstep(0.0, 0.14, x) * smoothstep(1.0, 0.86, x) * smoothstep(0.0, 0.12, y);

            vec3 col = vec3(0.28, 0.76, 1.0) * totalGlow * 0.95 + vec3(0.92, 0.98, 1.0) * pow(totalCore, 1.35) * 1.35;
            float alpha = clamp((totalCore * 0.95 + totalGlow * 0.55) * uFlash * edgeFade, 0.0, 1.0);
            gl_FragColor = vec4(col, alpha);
          }
        `,
      }),
    [],
  );

  const strikeBucket = Math.floor(timeSec * 2.2);
  const boltX = Math.sin(strikeBucket * 11.3) * 1.65;
  lightningMat.uniforms.uFlash.value = flash;
  lightningMat.uniforms.uSeed.value = (strikeBucket % 19) * 1.37 + 2.4;

  return (
    <group>
      {/* True GLSL Jagged Forked Electric Lightning cracking BEHIND the clashing dragons! */}
      {flash > 0.08 && (
        <mesh position={[boltX, 2.35, -6.1]} material={lightningMat} renderOrder={5}>
          <planeGeometry args={[6.8, 9.2]} />
        </mesh>
      )}
      {/* Fine Cinema-Grade Motion-Streaked Storm Rain */}
      {drops.map((d, i) => {
        const y = 8.0 - ((timeSec * d.speed + d.y0) % 16.0);
        return (
          <mesh key={i} position={[d.x, y, d.z]} rotation={[0, 0, -0.22]} renderOrder={14}>
            <planeGeometry args={[d.w, d.len]} />
            <meshBasicMaterial
              color={i % 3 === 0 ? "#E6F8FF" : "#A8DDF5"}
              transparent
              opacity={(i % 2 === 0 ? 0.24 : 0.16) + flash * 0.22}
              depthWrite={false}
            />
          </mesh>
        );
      })}
    </group>
  );
};

/** Delicate Makoto-Shinkai Fine Tropical Night Drizzle (Scenes 01 & 11 Bookend — whisper-thin & warm lantern-lit!) */
const GentleNightRain3D: React.FC<{ timeSec: number; intensity?: number }> = ({ timeSec, intensity = 1.0 }) => {
  const drops = useMemo(
    () =>
      Array.from({ length: 76 }, (_, i) => ({
        x: (((i * 83 + 17) % 100) / 100 - 0.5) * 10.8,
        y0: (((i * 37 + 11) % 100) / 100) * 16.0,
        z: -1.4 - ((i * 29) % 100) * 0.048,
        speed: 6.8 + (i % 5) * 1.3,
        len: 0.34 + (i % 4) * 0.06,
        warm: i % 3 === 0,
      })),
    [],
  );

  return (
    <group>
      {drops.map((d, i) => {
        const y = 8.0 - ((timeSec * d.speed + d.y0) % 16.0);
        const isWarmZone = d.warm && y < 2.2;
        return (
          <mesh key={i} position={[d.x, y, d.z]} rotation={[0, 0, -0.07]} renderOrder={14}>
            <planeGeometry args={[0.0085, d.len]} />
            <meshBasicMaterial
              color={isWarmZone ? "#FFE6B4" : "#CCE6F8"}
              transparent
              opacity={(isWarmZone ? 0.22 : 0.15) * intensity}
              depthWrite={false}
            />
          </mesh>
        );
      })}
    </group>
  );
};

export const PainterlyWorldsV3: React.FC<{
  sceneId: number;
  sceneProgress: number;
  timeSec: number;
  redBloodBlend: number;
}> = ({ sceneId, sceneProgress, timeSec, redBloodBlend }) => {
  const pal = SCENE_PALETTES[sceneId] ?? SCENE_PALETTES[1];

  // Dramatic rhythmic lightning strikes during Scene 08 storm battle
  const stormFlash =
    sceneId === 8
      ? Math.min(
          1,
          Math.pow(Math.max(0, Math.sin(timeSec * 3.1 + 0.4)), 16) * 0.98 +
            Math.pow(Math.max(0, Math.sin(timeSec * 5.9 + 2.1)), 22) * 0.80,
        )
      : 0;

  // Choose active painted backdrop plate for each scene & sub-cut!
  let envKey = "s11";
  let isIndoor = false;
  const isStreetScene = sceneId === 1 || sceneId === 11;
  if (sceneId === 1) envKey = "s11";
  else if (sceneId === 2) envKey = sceneProgress < 0.36 ? "s01" : "s02";
  else if (sceneId === 3) envKey = sceneProgress < 0.44 ? "s03a" : "s03b";
  else if (sceneId === 4) {
    envKey = "s04";
    isIndoor = true;
  } else if (sceneId === 5) {
    envKey = sceneProgress < 0.44 ? "s05a" : "s05b";
    isIndoor = sceneProgress < 0.44;
  } else if (sceneId === 6) envKey = "s06";
  else if (sceneId === 7) envKey = "s07";
  else if (sceneId === 8) envKey = "s08";
  else if (sceneId === 9) envKey = "s09";
  else if (sceneId === 10) envKey = "s10";
  else envKey = "s11";

  // Smooth crossfades for Scene 02 (emerald underwater flashback -> afternoon couple), Scene 03A->03B, Scene 05A->05B
  const s2DayBlend = sceneId === 2 ? Math.max(0, Math.min(1, (sceneProgress - 0.28) / 0.14)) : 0;
  const s3MacroBlend = sceneId === 3 ? Math.max(0, Math.min(1, (sceneProgress - 0.40) / 0.08)) : 0;
  const s5BurstBlend = sceneId === 5 ? Math.max(0, Math.min(1, (sceneProgress - 0.40) / 0.09)) : 0;

  return (
    <group>
      <CameraRigV3 sceneId={sceneId} sceneProgress={sceneProgress} timeSec={timeSec} />

      {/* 1. PAINTERLY WORLD BACKDROP LAYER(S) */}
      {sceneId === 2 ? (
        <>
          <PainterlyBackdropPlane envKey="s01" timeSec={timeSec} opacity={1 - s2DayBlend} zDepth={-10.2} />
          <PainterlyBackdropPlane envKey="s02" timeSec={timeSec} opacity={s2DayBlend} zDepth={-10.0} />
        </>
      ) : sceneId === 3 ? (
        <>
          <PainterlyBackdropPlane envKey="s03a" timeSec={timeSec} opacity={1 - s3MacroBlend} zDepth={-10.2} />
          <PainterlyBackdropPlane envKey="s03b" timeSec={timeSec} opacity={s3MacroBlend} zDepth={-10.0} />
        </>
      ) : sceneId === 5 ? (
        <>
          <PainterlyBackdropPlane envKey="s05a" timeSec={timeSec} fireFlicker={1.2} opacity={1 - s5BurstBlend} zDepth={-10.2} />
          <PainterlyBackdropPlane envKey="s05b" timeSec={timeSec} opacity={s5BurstBlend} zDepth={-10.0} />
        </>
      ) : (
        <PainterlyBackdropPlane
          envKey={envKey}
          timeSec={timeSec}
          lightningFlash={stormFlash}
          bloodTint={sceneId === 9 ? redBloodBlend : 0}
          fireFlicker={isIndoor ? 0.9 : 0}
        />
      )}

      {/* 2. REAL-TIME 3D PERSPECTIVE MICRO-RIPPLE RIVER & ORGANIC INK-IN-WATER DARAH MERAH */}
      {!isIndoor && !isStreetScene && !(sceneId === 3 && sceneProgress >= 0.45) && (
        <LiveRiverSurfaceOverlay
          timeSec={timeSec}
          vortex={sceneId === 3 ? 0.35 : sceneId === 6 ? 0.30 : sceneId === 8 ? 0.95 : 0.08}
          dualOmen={sceneId === 7 ? 1.0 : 0.0}
          bloodMix={sceneId === 9 ? redBloodBlend : 0.0}
          shimmerColor={
            sceneId === 8
              ? "#D4EEFA"
              : sceneId === 9
                ? "#8FA4B2"
                : (sceneId === 2 && s2DayBlend > 0.5) || sceneId === 10
                  ? "#FFF0C2"
                  : sceneId === 5
                    ? "#FFC27A"
                    : "#BCEEFF"
          }
          sunX={sceneId === 2 && s2DayBlend < 0.5 ? 0.64 : sceneId === 7 ? 0.74 : sceneId === 5 ? 0.24 : 0.54}
          lightningFlash={stormFlash}
          opacity={sceneId === 5 ? s5BurstBlend : 1.0}
        />
      )}

      {/* 3. LIVING MYTHICAL BORNEO DRAGONS & KANDANGAN BAARAK NAGA CEREMONIAL PARADE! */}

      {/* SCENE 01 OPENING BOOKEND: Dramatic Intimate CLOSE-UP of Illuminated Baarak Naga Head carried HIGH by real 2D illustrated bearers! */}
      {sceneId === 1 && (
        <group>
          <LivingDragon3D
            variant="baarak_replica"
            timeSec={timeSec}
            position={[-1.25 + sceneProgress * 1.10, -0.14 + Math.sin(timeSec * 2.0) * 0.08, -3.1]}
            rotation={[0.02, 0.08, 0.0]}
            scale={1.16}
            swimSpeed={2.3}
            swimAmp={0.44}
            roarIntensity={0.22}
            glowBoost={1.48}
            rimColor="#FFDC8A"
          />
          <GentleNightRain3D timeSec={timeSec} intensity={1.0} />
          <VolumetricMistSheets3D timeSec={timeSec} color="#E6A65C" opacity={0.18} z={-2.6} y={-2.0} />
        </group>
      )}

      {/* SCENE 02 FLASHBACK START: Shadowy Naga Asli gliding gracefully beneath emerald Sungai Amandit before afternoon couple! */}
      {sceneId === 2 && s2DayBlend < 0.96 && (
        <group>
          <LivingDragon3D
            variant="naga_asli"
            timeSec={timeSec}
            position={[-1.8 + sceneProgress * 6.0, -1.95 + Math.sin(timeSec * 0.9) * 0.22, -4.6]}
            rotation={[0.08, 0.08, -0.05]}
            scale={1.34}
            swimSpeed={2.3}
            swimAmp={1.02}
            roarIntensity={0.22}
            submerge={0.62}
            glowBoost={1.35}
            opacity={0.90 * (1 - s2DayBlend)}
          />
          <VolumetricMistSheets3D timeSec={timeSec} color="#46C8D4" opacity={0.24 * (1 - s2DayBlend)} z={-3.4} y={-1.8} />
        </group>
      )}

      {/* SCENE 05B TRANSFORMASI: Twin Crimson-Gold Couple Dragons bursting out of exploding stilt house into the river! */}
      {sceneId === 5 && s5BurstBlend > 0.05 && (
        <group>
          <FlyingTimberDebris3D timeSec={timeSec} progress={(sceneProgress - 0.40) / 0.60} />
          {/* Husband Dragon surging powerfully out from left shattered house across the fiery night river */}
          <LivingDragon3D
            variant="pasangan_male"
            timeSec={timeSec}
            position={[-2.2 + ((sceneProgress - 0.40) / 0.60) * 3.4, 0.75 - ((sceneProgress - 0.40) / 0.60) * 1.15, -4.2]}
            rotation={[0.05, 0.12, -0.18]}
            scale={1.26}
            swimSpeed={3.8}
            swimAmp={1.15}
            roarIntensity={1.0}
            glowBoost={1.45}
            opacity={s5BurstBlend}
            rimColor="#FFA442"
          />
          {/* Wife Dragon coiling gracefully just beside/behind him plunging into Sungai Amandit */}
          <LivingDragon3D
            variant="pasangan_female"
            timeSec={timeSec + 1.1}
            position={[-2.9 + ((sceneProgress - 0.40) / 0.60) * 3.1, -0.55 - ((sceneProgress - 0.40) / 0.60) * 0.85, -4.8]}
            rotation={[0.04, 0.08, -0.14]}
            scale={1.12}
            swimSpeed={3.5}
            swimAmp={1.10}
            roarIntensity={0.85}
            glowBoost={1.35}
            opacity={s5BurstBlend}
            rimColor="#FFD27A"
          />
          <DragonSplashWake3D timeSec={timeSec} position={[0.4, -2.5, -4.0]} color="#FFC070" intensity={s5BurstBlend} scale={1.25} />
          <VolumetricMistSheets3D timeSec={timeSec} color="#FF7A30" opacity={0.22 * s5BurstBlend} z={-3.2} y={-2.2} />
        </group>
      )}

      {/* SCENE 06 SANG PENGUASA SUNGAI: Colossal Naga Asli framed 100% inside moonlit Liang Naga waterfall gorge! */}
      {sceneId === 6 && (
        <group>
          <LivingDragon3D
            variant="naga_asli"
            timeSec={timeSec}
            position={[-0.78 + Math.sin(timeSec * 0.7) * 0.18, -0.75 + sceneProgress * 1.05, -4.4]}
            rotation={[0.04, -0.06 + sceneProgress * 0.10, 0.05]}
            scale={1.14}
            swimSpeed={2.7}
            swimAmp={1.08}
            roarIntensity={1.05}
            glowBoost={1.55}
            waterClipY={-2.85}
            rimColor="#78F8FF"
          />
          <DragonSplashWake3D timeSec={timeSec} position={[0, -2.75, -3.9]} color="#88F6FF" intensity={1.1} scale={1.35} />
          <VolumetricMistSheets3D timeSec={timeSec} color="#66E4F8" opacity={0.28} z={-3.0} y={-2.4} />
        </group>
      )}

      {/* SCENE 07 SUMPAH DARAH BIRU & MERAH: Sovereign Blue Dragon looming left vs Twin Parent Dragons bowing warmly right */}
      {sceneId === 7 && (
        <group>
          {/* Naga Asli watching ominously from the moonlit left side of the river */}
          <LivingDragon3D
            variant="naga_asli"
            timeSec={timeSec}
            position={[-1.95, 1.35 + Math.sin(timeSec * 1.1) * 0.15, -5.6]}
            rotation={[0, 0.06, -0.06]}
            scale={0.96}
            swimSpeed={2.1}
            swimAmp={0.85}
            roarIntensity={0.45}
            glowBoost={1.35}
            rimColor="#5CEEFF"
          />
          {/* Parent Dragons (facing LEFT toward their tearful child standing on the left riverbank!) */}
          <LivingDragon3D
            variant="pasangan_male"
            timeSec={timeSec + 0.5}
            position={[1.55, 0.65 + Math.sin(timeSec * 1.2) * 0.12, -4.2]}
            rotation={[0, -0.05, 0.08]}
            scale={1.04}
            flipX
            swimSpeed={2.0}
            swimAmp={0.78}
            roarIntensity={0.35}
            glowBoost={1.3}
            rimColor="#FFA458"
          />
          <LivingDragon3D
            variant="pasangan_female"
            timeSec={timeSec + 1.6}
            position={[2.05, -0.45 + Math.cos(timeSec * 1.1) * 0.12, -4.6]}
            rotation={[0, -0.04, 0.05]}
            scale={0.88}
            flipX
            swimSpeed={1.9}
            swimAmp={0.74}
            roarIntensity={0.28}
            glowBoost={1.25}
            rimColor="#FFD88A"
          />
          <VolumetricMistSheets3D timeSec={timeSec} color="#5CA0C8" opacity={0.20} z={-3.4} y={-1.6} />
        </group>
      )}

      {/* SCENE 08 PERTARUNGAN LUBUK AMANDIT: EPIC 3-ANGLE STORM CLASH + 3D RAIN + LIGHTNING + WATER SPRAY! */}
      {sceneId === 8 && (
        <group>
          <StormTempestVFX3D timeSec={timeSec} flash={stormFlash} />
          {(() => {
            const p = sceneProgress;
            const plungeY = p > 0.70 ? -((p - 0.70) / 0.30) * 3.1 : 0;
            const clashPulse = Math.sin(timeSec * 4.4) * 0.42;
            const closeZoom = p >= 0.36 && p < 0.70 ? 1.18 : 1.0;

            return (
              <group position={[0, plungeY, 0]}>
                {/* Colossal Sovereign Blue Dragon (head on right!) diving jaws-first from upper-left toward center clash! */}
                <LivingDragon3D
                  variant="naga_asli"
                  timeSec={timeSec}
                  position={[-1.45 + clashPulse * 0.55, 1.15 + Math.sin(timeSec * 3.6) * 0.28, -4.2]}
                  rotation={[0.06, 0.08, -0.22 + Math.sin(timeSec * 4.0) * 0.10]}
                  scale={1.06 * closeZoom}
                  swimSpeed={4.6}
                  swimAmp={1.30}
                  roarIntensity={1.25}
                  lightningFlash={stormFlash}
                  glowBoost={1.7}
                  waterClipY={-3.2}
                />
                {/* Husband Crimson-Gold Dragon (flipX -> head on left!) surging jaws-to-jaws from right toward center clash! */}
                <LivingDragon3D
                  variant="pasangan_male"
                  timeSec={timeSec + 0.6}
                  position={[1.45 - clashPulse * 0.55, -0.25 + Math.cos(timeSec * 3.8) * 0.30, -3.8]}
                  rotation={[-0.05, -0.08, 0.22 - Math.cos(timeSec * 4.2) * 0.10]}
                  scale={1.04 * closeZoom}
                  flipX
                  swimSpeed={4.8}
                  swimAmp={1.32}
                  roarIntensity={1.25}
                  lightningFlash={stormFlash}
                  glowBoost={1.65}
                  waterClipY={-3.2}
                />
                {/* Wife Dragon striking dynamically from lower-right vortex flank! */}
                <LivingDragon3D
                  variant="pasangan_female"
                  timeSec={timeSec + 1.4}
                  position={[1.75 - clashPulse * 0.35, -1.75 + Math.sin(timeSec * 4.2) * 0.24, -4.5]}
                  rotation={[0, -0.06, 0.16]}
                  scale={0.86 * closeZoom}
                  flipX
                  swimSpeed={4.4}
                  swimAmp={1.22}
                  roarIntensity={1.0}
                  lightningFlash={stormFlash}
                  glowBoost={1.45}
                  waterClipY={-3.2}
                />
                {/* Soft radial glowing storm clash aura right between colliding dragon jaws (NO hard white ring!) */}
                <DragonSplashWake3D
                  timeSec={timeSec * 1.4}
                  position={[0, 0.15, -3.5]}
                  color={stormFlash > 0.3 ? "#E4FAFF" : "#78ECFF"}
                  intensity={0.95 + stormFlash * 0.9}
                  scale={0.85 + Math.abs(clashPulse) * 0.45}
                />
              </group>
            );
          })()}
          <DragonSplashWake3D timeSec={timeSec} position={[0, -2.95, -3.5]} color="#C8F6FF" intensity={1.45} scale={1.7} />
          <VolumetricMistSheets3D timeSec={timeSec} color="#82D4F4" opacity={0.30} z={-2.8} y={-2.5} />
        </group>
      )}

      {/* SCENE 09 TAKDIR DARAH MERAH: Quiet mourning mist over expanding GLSL crimson river */}
      {sceneId === 9 && (
        <VolumetricMistSheets3D
          timeSec={timeSec}
          color={redBloodBlend > 0.25 ? "#8C1A1C" : "#304454"}
          opacity={0.22 + redBloodBlend * 0.14}
          z={-3.5}
          y={-2.1}
        />
      )}

      {/* SCENE 10 KEPERGIAN & WARISAN LOKLUA: Twin golden dragons swimming gracefully downstream into golden sunrise mist! */}
      {sceneId === 10 && (
        <group>
          <LivingDragon3D
            variant="pasangan_male"
            timeSec={timeSec}
            position={[0.75 + sceneProgress * 1.35, -0.55 + sceneProgress * 0.52, -4.8 - sceneProgress * 2.8]}
            rotation={[0.04, 0.25, 0.06]}
            scale={0.82 * (1 - sceneProgress * 0.45)}
            swimSpeed={2.2}
            swimAmp={1.05}
            roarIntensity={0.15}
            glowBoost={1.2}
            opacity={Math.max(0.18, 1 - sceneProgress * 0.65)}
            rimColor="#FFE296"
          />
          <LivingDragon3D
            variant="pasangan_female"
            timeSec={timeSec + 1.2}
            position={[0.15 + sceneProgress * 1.15, -1.15 + sceneProgress * 0.48, -5.2 - sceneProgress * 2.8]}
            rotation={[0.04, 0.22, 0.04]}
            scale={0.70 * (1 - sceneProgress * 0.45)}
            swimSpeed={2.1}
            swimAmp={1.00}
            roarIntensity={0.12}
            glowBoost={1.15}
            opacity={Math.max(0.16, 1 - sceneProgress * 0.65)}
            rimColor="#FFF0B8"
          />
          <VolumetricMistSheets3D timeSec={timeSec} color="#FFD892" opacity={0.24} z={-3.4} y={-1.9} />
        </group>
      )}

      {/* SCENE 11 CLOSING BOOKEND: Kandangan Baarak Naga Parade carried HIGH by lively 2D crowd + Ethereal Spectral Naga Loklua in Rain Sky! */}
      {sceneId === 11 && (
        <group>
          {/* Illuminated Ceremonial Baarak Naga Replica gliding proudly HIGH overhead above bearers & umbrellas */}
          <LivingDragon3D
            variant="baarak_replica"
            timeSec={timeSec}
            position={[-1.10 + sceneProgress * 2.05, -0.18 + Math.sin(timeSec * 2.0) * 0.09, -4.0]}
            rotation={[0.02, 0.04, 0.0]}
            scale={0.98}
            swimSpeed={2.4}
            swimAmp={0.48}
            roarIntensity={0.18}
            glowBoost={1.42}
            rimColor="#FFD888"
          />
          {/* Ethereal Spectral Ancestral Naga Loklua gliding softly through the rainy midnight sky above Kandangan rooftops! */}
          {sceneProgress > 0.22 && (
            <LivingDragon3D
              variant="pasangan_female"
              timeSec={timeSec * 0.85}
              position={[-1.65 + ((sceneProgress - 0.22) / 0.78) * 3.2, 2.55 + Math.sin(timeSec * 0.9) * 0.22, -6.2]}
              rotation={[0.04, 0.08, -0.06]}
              scale={1.15}
              swimSpeed={1.8}
              swimAmp={0.95}
              roarIntensity={0.14}
              submerge={0.32}
              glowBoost={1.35}
              opacity={Math.min(1, (sceneProgress - 0.22) / 0.22) * 0.36}
              rimColor="#98ECFF"
            />
          )}
          <GentleNightRain3D timeSec={timeSec} intensity={1.05} />
          <VolumetricMistSheets3D timeSec={timeSec} color="#E6AA62" opacity={0.19} z={-3.2} y={-2.3} />
        </group>
      )}
    </group>
  );
};
