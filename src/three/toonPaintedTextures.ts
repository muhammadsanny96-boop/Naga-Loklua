/**
 * LIGHTWEIGHT HAND-PAINTED 2D-IN-3D CANVAS TEXTURES (V6)
 * Cached ONCE per tab (<8ms total!) to transform plain solid meshes into rich,
 * vibrant, hand-painted Ghibli/editorial illustrated surfaces with crisp ink seams!
 */
import * as THREE from "three";

export type PaintedToonTextureSet = {
  woodPlanks: THREE.CanvasTexture;
  roofShingles: THREE.CanvasTexture;
  forestHills: THREE.CanvasTexture;
  kitchenWall: THREE.CanvasTexture;
  courtyardGrass: THREE.CanvasTexture;
};

let cachedSet: PaintedToonTextureSet | null = null;

function makeCanvas(w: number, h: number): [HTMLCanvasElement, CanvasRenderingContext2D] {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d")!;
  return [c, ctx];
}

function toTex(c: HTMLCanvasElement, rx = 1, ry = 1): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  return t;
}

export function getPaintedToonTextures(): PaintedToonTextureSet {
  if (cachedSet) return cachedSet;

  // 1. Hand-painted warm honey-teak timber planks with ink seams & wood grain
  const [cWood, wCtx] = makeCanvas(512, 512);
  wCtx.fillStyle = "#E8B874";
  wCtx.fillRect(0, 0, 512, 512);
  const plankH = 64;
  for (let row = 0; row < 8; row++) {
    const y = row * plankH;
    wCtx.fillStyle = row % 2 === 0 ? "#EBBF7E" : "#DFA962";
    wCtx.fillRect(0, y, 512, plankH);
    // Warm sunlit upper highlight band
    wCtx.fillStyle = "rgba(255, 245, 214, 0.28)";
    wCtx.fillRect(0, y + 3, 512, 10);
    // Subtle wood grain strokes
    wCtx.strokeStyle = "rgba(138, 78, 32, 0.25)";
    wCtx.lineWidth = 3;
    for (let g = 0; g < 4; g++) {
      wCtx.beginPath();
      const gy = y + 16 + g * 12;
      wCtx.moveTo(0, gy);
      wCtx.bezierCurveTo(170, gy + ((row + g) % 2 === 0 ? 5 : -5), 340, gy - 4, 512, gy);
      wCtx.stroke();
    }
    // Crisp dark ink plank seam
    wCtx.fillStyle = "#3A2218";
    wCtx.fillRect(0, y, 512, 4);
    // Staggered vertical plank join
    const vx = ((row * 173 + 90) % 420) + 40;
    wCtx.fillRect(vx, y, 4, plankH);
  }
  const woodPlanks = toTex(cWood, 2, 2);

  // 2. Traditional Banjar Sirap / Terracotta scalloped roof shingles with crisp ink arcs
  const [cRoof, rCtx] = makeCanvas(512, 512);
  rCtx.fillStyle = "#C6522C";
  rCtx.fillRect(0, 0, 512, 512);
  const shH = 42;
  const shW = 64;
  for (let row = 0; row < 13; row++) {
    const y = row * shH;
    const offset = (row % 2) * (shW / 2);
    for (let col = -1; col < 10; col++) {
      const x = col * shW + offset;
      rCtx.fillStyle = (row + col) % 3 === 0 ? "#D45E34" : (row + col) % 3 === 1 ? "#BC4826" : "#CB552E";
      rCtx.beginPath();
      rCtx.roundRect(x + 2, y, shW - 4, shH + 6, [0, 0, 18, 18]);
      rCtx.fill();
      // Sunlit lip highlight
      rCtx.strokeStyle = "rgba(255, 214, 152, 0.35)";
      rCtx.lineWidth = 3;
      rCtx.beginPath();
      rCtx.moveTo(x + 8, y + 6);
      rCtx.lineTo(x + shW - 10, y + 6);
      rCtx.stroke();
      // Ink shingle border
      rCtx.strokeStyle = "#2D1814";
      rCtx.lineWidth = 3.5;
      rCtx.beginPath();
      rCtx.roundRect(x + 2, y, shW - 4, shH + 4, [0, 0, 16, 16]);
      rCtx.stroke();
    }
  }
  const roofShingles = toTex(cRoof, 2, 2);

  // 3. Lush hand-painted tropical Meratus forest hill canopy texture!
  const [cHill, hCtx] = makeCanvas(512, 512);
  const hGrad = hCtx.createLinearGradient(0, 0, 0, 512);
  hGrad.addColorStop(0, "#68CC62");
  hGrad.addColorStop(0.55, "#48B256");
  hGrad.addColorStop(1, "#32944D");
  hCtx.fillStyle = hGrad;
  hCtx.fillRect(0, 0, 512, 512);
  // Overlapping illustrated tree-canopy puffs across the hillside
  const shades = ["#7AD668", "#5CC25A", "#46AD52", "#88DF70", "#3D9D4C"];
  for (let row = 0; row < 11; row++) {
    for (let col = 0; col < 9; col++) {
      const cx = col * 64 + ((row % 2) * 32) + ((row * 17 + col * 11) % 16) - 8;
      const cy = row * 48 + ((col * 13) % 14);
      const rad = 26 + ((row * 7 + col * 5) % 14);
      hCtx.fillStyle = shades[(row + col * 2) % shades.length];
      hCtx.beginPath();
      hCtx.arc(cx, cy, rad, 0, Math.PI * 2);
      hCtx.fill();
      // Crisp partial upper cartoon ink highlight & shadow arc
      hCtx.strokeStyle = "rgba(26, 54, 34, 0.38)";
      hCtx.lineWidth = 3;
      hCtx.beginPath();
      hCtx.arc(cx, cy, rad, Math.PI * 1.1, Math.PI * 1.9);
      hCtx.stroke();
      // Sunlit dot gleam on tree crown
      hCtx.fillStyle = "rgba(232, 255, 168, 0.36)";
      hCtx.beginPath();
      hCtx.arc(cx - rad * 0.25, cy - rad * 0.28, rad * 0.34, 0, Math.PI * 2);
      hCtx.fill();
    }
  }
  const forestHills = toTex(cHill, 2, 2);

  // 4. Warm illustrated Banjar kitchen wall with wooden planking + decorative Sasirangan frieze band!
  const [cKit, kCtx] = makeCanvas(512, 512);
  const kGrad = kCtx.createLinearGradient(0, 0, 0, 512);
  kGrad.addColorStop(0, "#FBE1A8");
  kGrad.addColorStop(0.65, "#F2C578");
  kGrad.addColorStop(1, "#D89A52");
  kCtx.fillStyle = kGrad;
  kCtx.fillRect(0, 0, 512, 512);
  // Subtle vertical traditional board-and-batten timber seams
  for (let x = 0; x < 512; x += 64) {
    kCtx.fillStyle = "rgba(148, 86, 36, 0.16)";
    kCtx.fillRect(x, 0, 5, 512);
    kCtx.fillStyle = "rgba(255, 248, 224, 0.22)";
    kCtx.fillRect(x + 5, 0, 4, 512);
  }
  // Decorative Banjar terracotta & gold Sasirangan wainscot frieze band
  kCtx.fillStyle = "#C6512B";
  kCtx.fillRect(0, 348, 512, 46);
  kCtx.fillStyle = "#2E1A12";
  kCtx.fillRect(0, 346, 512, 5);
  kCtx.fillRect(0, 392, 512, 5);
  kCtx.fillStyle = "#F4C244";
  for (let dx = 16; dx < 512; dx += 48) {
    kCtx.beginPath();
    kCtx.moveTo(dx, 355);
    kCtx.lineTo(dx + 16, 371);
    kCtx.lineTo(dx, 387);
    kCtx.lineTo(dx - 16, 371);
    kCtx.closePath();
    kCtx.fill();
  }
  // Lower honey-wood dado paneling
  kCtx.fillStyle = "#BA783C";
  kCtx.fillRect(0, 397, 512, 115);
  for (let x = 0; x < 512; x += 64) {
    kCtx.strokeStyle = "#4A2A14";
    kCtx.lineWidth = 4;
    kCtx.strokeRect(x + 6, 408, 52, 92);
  }
  const kitchenWall = toTex(cKit, 2, 1);

  // 5. Lush sunlit meadow grass with subtle clover/blade strokes & flower dots
  const [cGrass, gCtx] = makeCanvas(512, 512);
  gCtx.fillStyle = "#76CC5E";
  gCtx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 140; i++) {
    const gx = (i * 97) % 512;
    const gy = (i * 139) % 512;
    gCtx.fillStyle = i % 3 === 0 ? "#8EE06C" : i % 3 === 1 ? "#5FB850" : "#69C256";
    gCtx.beginPath();
    gCtx.ellipse(gx, gy, 24, 10, (i % 5) * 0.2, 0, Math.PI * 2);
    gCtx.fill();
    if (i % 9 === 0) {
      gCtx.fillStyle = i % 18 === 0 ? "#FFF39E" : "#FFFFFF";
      gCtx.beginPath();
      gCtx.arc(gx + 6, gy - 3, 4.5, 0, Math.PI * 2);
      gCtx.fill();
    }
  }
  const courtyardGrass = toTex(cGrass, 4, 4);

  cachedSet = { woodPlanks, roofShingles, forestHills, kitchenWall, courtyardGrass };
  return cachedSet;
}
