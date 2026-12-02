/**
 * NAGA LOKLUA V6 — LIVING PAINTED GAYA C HUMAN CHARACTER ENGINE (THREE.JS + CUSTOM GLSL)
 * Animates our museum-grade Gaya C painterly RGBA Banjar characters on a subdivided 32x48 3D mesh:
 *  - Feet strictly anchored on jetty/floor while upper torso breathes & sways naturally
 *  - Localized tangguk fishing scoop motion (Scene 02) & tropical breeze selendang/tunic flutter
 *  - Real-time flickering torchlight glow & face illumination (Scenes 07 & 09)
 *  - Dynamic atmospheric lighting integration (sunset gold, twilight, indoor hearth flicker,
 *    moonlight, rising crimson Darah Merah bounce in Scene 09, golden sunrise in Scene 10!)
 *  - Dramatic GLSL molten-gold & crimson dragon-scale metamorphosis eruption (Scene 05A!)
 */
import React, { useEffect, useMemo, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import * as THREE from "three";

export type LivingHumanVariant =
  | "husband_fishing"
  | "husband_eggs"
  | "husband_indoor"
  | "wife"
  | "boy_torch"
  | "boy_dawn";

const HUMAN_TEXTURES: Record<LivingHumanVariant, string> = {
  husband_fishing: "assets/v3/char_husband_fishing.png",
  husband_eggs: "assets/v3/char_husband_eggs.png",
  husband_indoor: "assets/v3/char_husband_indoor.png",
  wife: "assets/v3/char_wife_standing.png",
  boy_torch: "assets/v3/char_boy_torch.png",
  boy_dawn: "assets/v3/char_boy_dawn.png",
};

const HUMAN_ASPECT: Record<LivingHumanVariant, number> = {
  husband_fishing: 562 / 1090,
  husband_eggs: 562 / 1090,
  husband_indoor: 339 / 1027,
  wife: 333 / 1080,
  boy_torch: 443 / 822,
  boy_dawn: 298 / 822,
};

const humanTexCache: Partial<Record<LivingHumanVariant, THREE.Texture>> = {};

function useHumanTexture(variant: LivingHumanVariant): THREE.Texture | null {
  const [tex, setTex] = useState<THREE.Texture | null>(() => humanTexCache[variant] ?? null);

  useEffect(() => {
    if (humanTexCache[variant]) {
      setTex(humanTexCache[variant]!);
      return;
    }
    const handle = delayRender(`Load V6 Gaya C human sprite: ${variant}`);
    let alive = true;
    new THREE.TextureLoader().load(
      staticFile(HUMAN_TEXTURES[variant]),
      (loaded) => {
        loaded.colorSpace = THREE.SRGBColorSpace;
        loaded.minFilter = THREE.LinearMipmapLinearFilter;
        loaded.magFilter = THREE.LinearFilter;
        loaded.anisotropy = 4;
        loaded.needsUpdate = true;
        humanTexCache[variant] = loaded;
        if (alive) setTex(loaded);
        continueRender(handle);
      },
      undefined,
      (err) => {
        console.error(`Failed loading human sprite ${variant}:`, err);
        continueRender(handle);
      },
    );
    return () => {
      alive = false;
    };
  }, [variant]);

  return tex;
}

const HUMAN_VERT = /* glsl */ `
  uniform float uTime;
  uniform float uPhase;
  uniform float uScoop;
  uniform float uClothBreeze;
  uniform float uTransform;
  uniform float uFlipX;
  varying vec2 vUv;

  void main() {
    vUv = uv;
    vec3 pos = position;

    // Feet strictly planted at uv.y = 0 (anchor = 0 at soles, 1 from waist upward!)
    float anchor = smoothstep(0.03, 0.28, uv.y);

    // 1. Natural gentle breathing & organic human sway
    float breath = sin(uTime * 2.0 + uPhase);
    float chestMask = exp(-pow((uv.y - 0.68) / 0.16, 2.0));
    pos.x += (uv.x - 0.5) * breath * 0.022 * chestMask;
    pos.y += breath * 0.024 * anchor;
    pos.x += sin(uTime * 1.15 + uPhase) * 0.028 * smoothstep(0.25, 0.95, uv.y);

    // 2. Gentle bamboo tangguk fishing scoop motion on right extended basket (uv.x > 0.52, uv.y in 0.42..0.72)
    if (uScoop > 0.01) {
      float ux = uFlipX > 0.5 ? (1.0 - uv.x) : uv.x;
      float basketMask = smoothstep(0.46, 0.72, ux) * smoothstep(0.38, 0.54, uv.y) * smoothstep(0.76, 0.62, uv.y);
      float dip = sin(uTime * 2.1 + uPhase);
      pos.y += dip * 0.14 * basketMask * uScoop;
      pos.x += cos(uTime * 2.1 + uPhase) * 0.05 * basketMask * uScoop;
    }

    // 3. Soft tropical river breeze rippling across draped selendang & tunic hem!
    if (uClothBreeze > 0.01) {
      float clothMask = smoothstep(0.18, 0.42, uv.y) * smoothstep(0.84, 0.56, uv.y);
      float ripple = sin(uv.y * 14.0 - uTime * 3.4 + uPhase) * 0.022 * clothMask * uClothBreeze;
      pos.x += ripple;
      pos.z += ripple * 1.4;
    }

    // 4. Dramatic Scene 05A fiery dragon-curse shudder & upward metamorphosis surge!
    if (uTransform > 0.01) {
      float tremorX = sin(uTime * 34.0 + uv.y * 16.0 + uPhase) * 0.045 * uTransform * anchor;
      float tremorY = cos(uTime * 29.0 + uv.x * 12.0) * 0.032 * uTransform * anchor;
      float swell = 1.0 + uTransform * 0.14 * smoothstep(0.25, 0.85, uv.y);
      pos.x = pos.x * swell + tremorX;
      pos.y += tremorY + uTransform * 0.16 * anchor;
    }

    gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
  }
`;

const HUMAN_FRAG = /* glsl */ `
  uniform sampler2D uMap;
  uniform float uTime;
  uniform float uOpacity;
  uniform float uFlipX;
  uniform vec3 uSceneTint;
  uniform vec3 uRimColor;
  uniform float uRimStrength;
  uniform float uRimSide;
  uniform float uFireFlicker;
  uniform float uTorchGlow;
  uniform float uEggGlow;
  uniform float uBloodBounce;
  uniform float uTransform;
  uniform float uBottomFade;

  varying vec2 vUv;

  float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
  }

  // Crisp overlapping dragon-scale lattice for Scene 05A fiery metamorphosis!
  float dragonScalePattern(vec2 p) {
    vec2 g = p * vec2(15.0, 26.0);
    g.x += mod(floor(g.y), 2.0) * 0.5;
    vec2 f = fract(g) - 0.5;
    float d = length(vec2(f.x, f.y * 1.15));
    return smoothstep(0.42, 0.54, d) * smoothstep(0.64, 0.48, d);
  }

  void main() {
    vec2 uv = vec2(uFlipX > 0.5 ? (1.0 - vUv.x) : vUv.x, vUv.y);
    vec4 tex = texture2D(uMap, uv);
    if (tex.a < 0.03) discard;

    // Gentle atmospheric color-grading so painted character belongs 100% physically inside the scene light!
    vec3 col = tex.rgb * uSceneTint;

    // Subtle directional scene rim-light hugging outer silhouette & sun/moon-facing edge
    float edgeMask = smoothstep(0.88, 0.25, tex.a);
    float sideW = uRimSide > 0.0 ? smoothstep(0.25, 0.85, vUv.x) : smoothstep(0.75, 0.15, vUv.x);
    col += uRimColor * (edgeMask * 0.52 + sideW * 0.14) * uRimStrength;

    // Scene 03A: Pulsing warm golden dragon-egg light radiating from his bamboo tangguk!
    if (uEggGlow > 0.01) {
      float ep = 0.78 + 0.22 * sin(uTime * 3.4);
      vec2 eggUv = vec2(0.80, 0.59);
      float ed = exp(-length((uv - eggUv) * vec2(1.4, 1.8)) * 2.4);
      col += vec3(1.0, 0.74, 0.26) * ed * 0.52 * uEggGlow * ep;
    }

    // Scene 04 / 05A: Warm flickering indoor hearth firelight dancing upward from lower-center pot!
    if (uFireFlicker > 0.01) {
      float flick = 0.85 + 0.15 * sin(uTime * 11.5) + 0.10 * cos(uTime * 17.8);
      float warmLift = smoothstep(0.95, 0.15, vUv.y) * (0.45 + 0.55 * sideW);
      col += vec3(0.42, 0.16, 0.03) * warmLift * flick * uFireFlicker;
    }

    // Scenes 07 & 09: Flickering warm flame glow around the boy's bamboo torch tip + warm bounce on his cheek!
    if (uTorchGlow > 0.01) {
      float tf = 0.84 + 0.16 * sin(uTime * 13.0) + 0.10 * cos(uTime * 21.0);
      vec2 flameUv = vec2(0.74, 0.72);
      float fd = exp(-length((uv - flameUv) * vec2(1.6, 1.4)) * 2.6);
      col += vec3(1.0, 0.62, 0.18) * fd * 0.55 * tf * uTorchGlow;
      // Soft firelight bounce on right cheek & tunic
      float faceWarm = exp(-length((uv - vec2(0.45, 0.82)) * vec2(2.0, 2.2)) * 2.4);
      col += vec3(0.45, 0.20, 0.05) * faceWarm * tf * uTorchGlow;
    }

    // Scene 09: Haunting crimson Darah Merah reflection creeping upward across the weeping boy!
    if (uBloodBounce > 0.01) {
      float low = smoothstep(0.92, 0.05, vUv.y);
      col = mix(col, col * vec3(1.22, 0.62, 0.60) + vec3(0.32, 0.02, 0.02), low * uBloodBounce * 0.62);
      col += vec3(0.85, 0.12, 0.10) * edgeMask * uBloodBounce * 0.48;
    }

    // Scene 05A: Blazing molten-gold & crimson glowing dragon scales erupting across arms, torso & shoulders!
    if (uTransform > 0.01) {
      float sc = dragonScalePattern(uv + vec2(0.0, -uTime * 0.04));
      float bodyFocus = smoothstep(0.08, 0.34, vUv.y) * smoothstep(0.98, 0.72, vUv.y);
      float pulse = 0.78 + 0.22 * sin(uTime * 9.0 - vUv.y * 10.0);
      vec3 scaleFire = mix(vec3(1.0, 0.34, 0.06), vec3(1.0, 0.90, 0.34), sc);
      col += scaleFire * (sc * 1.15 + 0.22) * (0.35 + 0.65 * bodyFocus) * uTransform * pulse;
      col += vec3(1.0, 0.58, 0.14) * edgeMask * uTransform * 1.05;
    }

    float alpha = tex.a * uOpacity;
    if (uBottomFade > 0.01) {
      alpha *= smoothstep(0.0, uBottomFade, vUv.y);
    }

    gl_FragColor = vec4(col, alpha);
  }
`;

export const LivingHuman3D: React.FC<{
  variant: LivingHumanVariant;
  timeSec: number;
  position: [number, number, number];
  height?: number;
  flipX?: boolean;
  phase?: number;
  scoop?: number;
  clothBreeze?: number;
  sceneTint?: string;
  rimColor?: string;
  rimStrength?: number;
  rimSide?: 1 | -1;
  fireFlicker?: number;
  torchGlow?: number;
  eggGlow?: number;
  bloodBounce?: number;
  transformAmount?: number;
  bottomFade?: number;
  opacity?: number;
  renderOrder?: number;
}> = ({
  variant,
  timeSec,
  position,
  height = 4.2,
  flipX = false,
  phase = 0,
  scoop = 0,
  clothBreeze = 0.5,
  sceneTint = "#FFFFFF",
  rimColor = "#FFD488",
  rimStrength = 0.65,
  rimSide = 1,
  fireFlicker = 0,
  torchGlow = 0,
  eggGlow = 0,
  bloodBounce = 0,
  transformAmount = 0,
  bottomFade = 0,
  opacity = 1,
  renderOrder = 8,
}) => {
  const tex = useHumanTexture(variant);
  const aspect = HUMAN_ASPECT[variant];
  const planeW = height * aspect;
  const planeH = height;

  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        side: THREE.DoubleSide,
        uniforms: {
          uMap: { value: null },
          uTime: { value: 0 },
          uPhase: { value: 0 },
          uScoop: { value: 0 },
          uClothBreeze: { value: 0.5 },
          uTransform: { value: 0 },
          uFlipX: { value: 0 },
          uOpacity: { value: 1 },
          uSceneTint: { value: new THREE.Color("#FFFFFF") },
          uRimColor: { value: new THREE.Color("#FFD488") },
          uRimStrength: { value: 0.65 },
          uRimSide: { value: 1 },
          uFireFlicker: { value: 0 },
          uTorchGlow: { value: 0 },
          uEggGlow: { value: 0 },
          uBloodBounce: { value: 0 },
          uBottomFade: { value: 0 },
        },
        vertexShader: HUMAN_VERT,
        fragmentShader: HUMAN_FRAG,
      }),
    [],
  );

  if (!tex || opacity <= 0.01) return null;

  mat.uniforms.uMap.value = tex;
  mat.uniforms.uTime.value = timeSec;
  mat.uniforms.uPhase.value = phase;
  mat.uniforms.uScoop.value = scoop;
  mat.uniforms.uClothBreeze.value = clothBreeze;
  mat.uniforms.uTransform.value = transformAmount;
  mat.uniforms.uFlipX.value = flipX ? 1.0 : 0.0;
  mat.uniforms.uOpacity.value = opacity;
  mat.uniforms.uSceneTint.value.set(sceneTint);
  mat.uniforms.uRimColor.value.set(rimColor);
  mat.uniforms.uRimStrength.value = rimStrength;
  mat.uniforms.uRimSide.value = rimSide;
  mat.uniforms.uFireFlicker.value = fireFlicker;
  mat.uniforms.uTorchGlow.value = torchGlow;
  mat.uniforms.uEggGlow.value = eggGlow;
  mat.uniforms.uBloodBounce.value = bloodBounce;
  mat.uniforms.uBottomFade.value = bottomFade;

  return (
    <group position={position}>
      {/* Grounded feet: shift plane up by planeH/2 so `position` is EXACTLY where the bare feet touch the jetty/floor! */}
      <mesh position={[0, planeH * 0.5, 0]} material={mat} renderOrder={renderOrder}>
        <planeGeometry args={[planeW, planeH, 32, 48]} />
      </mesh>
    </group>
  );
};
