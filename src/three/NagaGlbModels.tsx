/**
 * NAGA LOKLUA V2 — THREE.JS HIGH-DETAIL SCULPTED GLB LOADER & PBR ANIMATOR
 * Loads all 5 binary glTF 2.0 (.glb) models from `public/assets/models/`:
 *   - naga_asli_amandit.glb      (12,060 tris — Sovereign River Dragon, Emerald-Sapphire + Darah Biru fins)
 *   - naga_pasangan_jelmaan.glb  (12,060 tris — Transformed Couple Dragon, Gold-Crimson + Darah Merah fins)
 *   - telur_naga_loklua.glb      (6,720 tris  — Two Giant Luminous Dragon Eggs in woven rattan Tangguk)
 *   - jukung_amandit.glb         (1,408 tris  — Authentic curved Kalimantan wooden river canoe)
 *   - tungku_belanga.glb         (3,656 tris  — Banjar earthen hearth stove, glowing embers & clay Belanga pot)
 *
 * Uses true PBR `meshStandardMaterial` with `vertexColors`, sculptural roughness/metalness,
 * and Remotion `delayRender`/`continueRender` for 100% deterministic frame rendering!
 */
import React, { useEffect, useMemo, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import * as THREE from "three";

type ParsedGlb = {
  geometry: THREE.BufferGeometry;
  metallic: number;
  roughness: number;
};

const glbCache = new Map<string, ParsedGlb>();

async function loadBinaryGlb(url: string): Promise<ParsedGlb> {
  if (glbCache.has(url)) return glbCache.get(url)!;
  const res = await fetch(url);
  const buf = await res.arrayBuffer();
  const dv = new DataView(buf);
  if (dv.getUint32(0, true) !== 0x46546c67) throw new Error(`Invalid GLB header: ${url}`);

  const jsonLen = dv.getUint32(12, true);
  const gltf = JSON.parse(new TextDecoder("utf-8").decode(new Uint8Array(buf, 20, jsonLen)));
  const binOffset = 20 + jsonLen + 8;

  const bv0 = gltf.bufferViews[0];
  const bv1 = gltf.bufferViews[1];
  const bv2 = gltf.bufferViews[2];
  const bv3 = gltf.bufferViews[3];

  const pos = new Float32Array(buf, binOffset + bv0.byteOffset, bv0.byteLength / 4);
  const nrm = new Float32Array(buf, binOffset + bv1.byteOffset, bv1.byteLength / 4);
  const col4 = new Float32Array(buf, binOffset + bv2.byteOffset, bv2.byteLength / 4);
  const idx = new Uint32Array(buf, binOffset + bv3.byteOffset, bv3.byteLength / 4);

  const vCount = pos.length / 3;
  const col3 = new Float32Array(vCount * 3);
  for (let i = 0; i < vCount; i++) {
    col3[i * 3] = col4[i * 4];
    col3[i * 3 + 1] = col4[i * 4 + 1];
    col3[i * 3 + 2] = col4[i * 4 + 2];
  }

  const geom = new THREE.BufferGeometry();
  geom.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3));
  geom.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(nrm), 3));
  geom.setAttribute("color", new THREE.BufferAttribute(col3, 3));
  geom.setIndex(new THREE.BufferAttribute(new Uint32Array(idx), 1));
  geom.computeVertexNormals();
  geom.computeBoundingSphere();

  const pbr = gltf.materials?.[0]?.pbrMetallicRoughness ?? {};
  const parsed: ParsedGlb = {
    geometry: geom,
    metallic: pbr.metallicFactor ?? 0.28,
    roughness: pbr.roughnessFactor ?? 0.34,
  };
  glbCache.set(url, parsed);
  return parsed;
}

function useLoadedGlb(assetPath: string): ParsedGlb | null {
  const url = staticFile(assetPath);
  const [data, setData] = useState<ParsedGlb | null>(() => glbCache.get(url) ?? null);

  useEffect(() => {
    if (glbCache.has(url)) {
      setData(glbCache.get(url)!);
      return;
    }
    const handle = delayRender(`Loading GLB ${assetPath}`);
    loadBinaryGlb(url)
      .then((d) => {
        setData(d);
        continueRender(handle);
      })
      .catch((err) => {
        console.error(err);
        continueRender(handle);
      });
  }, [url, assetPath]);

  return data;
}

export const NagaDragonGLB: React.FC<{
  variant: "sovereign_blue" | "couple_red";
  timeSec: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
  swimSpeed?: number;
  swimAmp?: number;
  emissiveBoost?: number;
}> = ({
  variant,
  timeSec,
  position = [0, 0, 0],
  rotation = [0, 0, 0],
  scale = 1.0,
  swimSpeed = 2.6,
  swimAmp = 0.32,
  emissiveBoost = 1.0,
}) => {
  const meshData = useLoadedGlb(
    variant === "sovereign_blue"
      ? "assets/models/naga_asli_amandit.glb"
      : "assets/models/naga_pasangan_jelmaan.glb",
  );

  const workingGeom = useMemo(() => {
    if (!meshData) return null;
    const g = meshData.geometry.clone();
    g.userData.basePos = new Float32Array((g.attributes.position as THREE.BufferAttribute).array);
    return g;
  }, [meshData]);

  if (!workingGeom || !meshData) return null;

  // Frame-deterministic organic serpentine undulation (stronger along torso & tail, regal head sway)
  const basePos = workingGeom.userData.basePos as Float32Array;
  const posAttr = workingGeom.attributes.position as THREE.BufferAttribute;
  const arr = posAttr.array as Float32Array;
  for (let i = 0; i < arr.length; i += 3) {
    const bx = basePos[i];
    const by = basePos[i + 1];
    const bz = basePos[i + 2];
    const tailFactor = Math.max(0.28, Math.min(1.25, (2.8 - bx) * 0.16));
    const wave = bx * 0.78 - timeSec * swimSpeed;
    arr[i] = bx;
    arr[i + 1] = by + Math.sin(wave) * swimAmp * 0.48 * tailFactor;
    arr[i + 2] = bz + Math.cos(wave) * swimAmp * tailFactor;
  }
  posAttr.needsUpdate = true;

  const emHex = variant === "sovereign_blue" ? "#0C6482" : "#7A2210";

  return (
    <group position={position} rotation={rotation} scale={scale}>
      <mesh geometry={workingGeom} castShadow receiveShadow>
        <meshStandardMaterial
          vertexColors
          metalness={0.34}
          roughness={0.34}
          emissive={emHex}
          emissiveIntensity={0.34 * emissiveBoost}
        />
      </mesh>
    </group>
  );
};

export const TelurNagaTanggukGLB: React.FC<{
  timeSec: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
}> = ({ timeSec, position = [0, 0, 0], rotation = [0, 0, 0], scale = 1.0 }) => {
  const data = useLoadedGlb("assets/models/telur_naga_loklua.glb");
  if (!data) return null;
  const pulse = 0.8 + 0.35 * Math.sin(timeSec * 3.8);
  return (
    <group
      position={[position[0], position[1] + Math.sin(timeSec * 2.0) * 0.12, position[2]]}
      rotation={[rotation[0], rotation[1] + timeSec * 0.42, rotation[2]]}
      scale={scale}
    >
      <mesh geometry={data.geometry} castShadow receiveShadow>
        <meshStandardMaterial
          vertexColors
          metalness={0.16}
          roughness={0.28}
          emissive="#A85A14"
          emissiveIntensity={0.34 * pulse}
        />
      </mesh>
    </group>
  );
};

export const JukungAmanditGLB: React.FC<{
  timeSec: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
}> = ({ timeSec, position = [0, 0, 0], rotation = [0, 0, 0], scale = 1.0 }) => {
  const data = useLoadedGlb("assets/models/jukung_amandit.glb");
  if (!data) return null;
  const bob = Math.sin(timeSec * 1.9) * 0.06;
  const rock = Math.sin(timeSec * 1.5 + 0.6) * 0.04;
  return (
    <group
      position={[position[0], position[1] + bob, position[2]]}
      rotation={[rotation[0] + rock, rotation[1], rotation[2]]}
      scale={scale}
    >
      <mesh geometry={data.geometry} castShadow receiveShadow>
        <meshStandardMaterial vertexColors metalness={0.05} roughness={0.78} />
      </mesh>
    </group>
  );
};

export const TungkuBelangaGLB: React.FC<{
  timeSec: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
}> = ({ timeSec, position = [0, 0, 0], rotation = [0, 0, 0], scale = 1.0 }) => {
  const data = useLoadedGlb("assets/models/tungku_belanga.glb");
  if (!data) return null;
  const flicker = 0.8 + 0.25 * Math.sin(timeSec * 11.5);
  return (
    <group position={position} rotation={rotation} scale={scale}>
      <mesh geometry={data.geometry} castShadow receiveShadow>
        <meshStandardMaterial
          vertexColors
          metalness={0.08}
          roughness={0.55}
          emissive="#B84210"
          emissiveIntensity={0.38 * flicker}
        />
      </mesh>
    </group>
  );
};
