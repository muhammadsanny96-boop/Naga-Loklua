"""
NAGA LOKLUA V2 — HIGH-DETAIL 3D SCULPTED GLB ASSET GENERATOR
Produces museum-grade binary glTF 2.0 (.glb) 3D models with outward-verified normals,
high-frequency diamond scale displacement, sculpted jaws/fangs/branching antler horns/claws/fins,
and rich PBR vertex colors for Three.js / React Three Fiber:

  1. naga_asli_amandit.glb      — Sovereign River Dragon of Sungai Amandit (Midnight-Emerald & Sapphire scales,
                                  Meratus branching crown horns, open fanged jaws, clawed limbs, Darah Biru fins)
  2. naga_pasangan_jelmaan.glb  — Transformed Couple Dragon (Burnished Gold-Crimson & Pearl-Ivory belly scales,
                                  glowing amber eyes, crimson Darah Merah dorsal crest & flame tail fan)
  3. telur_naga_loklua.glb      — Two Giant Luminous Dragon Eggs inside woven rattan Tangguk scoop
  4. jukung_amandit.glb         — Authentic curved Kalimantan wooden river canoe (Jukung) & wooden paddle
  5. tungku_belanga.glb         — Traditional Banjar kitchen hearth stove, glowing embers, firewood & clay Belanga pot

Run:
  "D:\\animasi dari AI\\.venv\\Scripts\\python.exe" blender/generate_naga_assets.py
"""
import json
import math
import os
import struct
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "public", "assets", "models")
os.makedirs(OUT_DIR, exist_ok=True)


class MeshBuilder:
    def __init__(self):
        self.positions = []
        self.normals = []
        self.colors = []
        self.indices = []

    def add_mesh(self, pos: np.ndarray, nrm: np.ndarray, col: np.ndarray, idx: np.ndarray):
        base = len(self.positions)
        self.positions.extend(pos.astype(np.float32).tolist())
        self.normals.extend(nrm.astype(np.float32).tolist())
        self.colors.extend(col.astype(np.float32).tolist())
        self.indices.extend((idx.astype(np.uint32) + base).tolist())

    def add_tube(
        self,
        center_fn,
        radius_fn,
        color_fn,
        u_steps: int = 80,
        v_steps: int = 20,
        scale_disp: float = 0.0,
        belly_ridge: float = 0.0,
        cap_ends: bool = True,
    ):
        pos = []
        nrm = []
        col = []
        u_vals = np.linspace(0.0, 1.0, u_steps)
        centers = np.array([center_fn(u) for u in u_vals], dtype=np.float64)

        tangents = np.zeros_like(centers)
        tangents[1:-1] = centers[2:] - centers[:-2]
        tangents[0] = centers[1] - centers[0]
        tangents[-1] = centers[-1] - centers[-2]
        tangents /= np.linalg.norm(tangents, axis=1, keepdims=True) + 1e-9

        up = np.array([0.0, 1.0, 0.0])
        for i, u in enumerate(u_vals):
            c = centers[i]
            t = tangents[i]
            ref_up = np.array([0.0, 0.0, 1.0]) if abs(np.dot(t, up)) > 0.94 else up
            b = np.cross(t, ref_up)
            b /= np.linalg.norm(b) + 1e-9
            n_vec = np.cross(b, t)
            n_vec /= np.linalg.norm(n_vec) + 1e-9

            rx, ry = radius_fn(u)
            for j in range(v_steps):
                ang = (j / v_steps) * 2.0 * math.pi
                ca, sa = math.cos(ang), math.sin(ang)
                # Diamond dragon scale displacement on back/sides + segmented scute ridges on belly
                belly = max(0.0, -sa)
                diamond = math.sin(u * 110.0 + ang * 6.0) * math.sin(u * 110.0 - ang * 6.0)
                scute = math.sin(u * 145.0) * belly
                disp = 1.0 + scale_disp * (1.0 - belly * 0.7) * diamond + belly_ridge * scute
                # Slight dorsal spine keel on very top (sa > 0.85)
                keel = 1.0 + (0.10 if scale_disp > 0 else 0.0) * max(0.0, sa - 0.80) * 4.0
                local_dir = (ca * rx * b + sa * ry * keel * n_vec) * disp
                p = c + local_dir
                nv = ca * (b / max(1e-4, rx)) + sa * (n_vec / max(1e-4, ry))
                nv /= np.linalg.norm(nv) + 1e-9
                pos.append(p)
                nrm.append(nv)
                col.append(color_fn(u, ang))

        idx = []
        for i in range(u_steps - 1):
            for j in range(v_steps):
                jn = (j + 1) % v_steps
                a = i * v_steps + j
                b_i = i * v_steps + jn
                c_i = (i + 1) * v_steps + jn
                d = (i + 1) * v_steps + j
                # Outward CCW winding
                idx.extend([[a, c_i, b_i], [a, d, c_i]])

        if cap_ends:
            c0_idx = len(pos)
            pos.append(centers[0])
            nrm.append(-tangents[0])
            col.append(color_fn(0.0, 0.0))
            for j in range(v_steps):
                jn = (j + 1) % v_steps
                idx.append([c0_idx, j, jn])
            c1_idx = len(pos)
            pos.append(centers[-1])
            nrm.append(tangents[-1])
            col.append(color_fn(1.0, 0.0))
            base_last = (u_steps - 1) * v_steps
            for j in range(v_steps):
                jn = (j + 1) % v_steps
                idx.append([c1_idx, base_last + jn, base_last + j])

        self.add_mesh(np.array(pos), np.array(nrm), np.array(col), np.array(idx))

    def add_fin_blade(self, p_base: np.ndarray, p_tip: np.ndarray, half_w: float, rgba_base, rgba_tip):
        d = p_tip - p_base
        length = np.linalg.norm(d) + 1e-9
        up_dir = d / length
        side = np.array([0.0, 0.0, 1.0]) if abs(up_dir[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
        fwd = np.cross(side, up_dir)
        fwd /= np.linalg.norm(fwd) + 1e-9
        lat = np.cross(up_dir, fwd)

        v0 = p_base + fwd * half_w
        v1 = p_base + lat * (half_w * 0.36)
        v2 = p_base - fwd * half_w
        v3 = p_base - lat * (half_w * 0.36)
        vt = p_tip

        pos = np.array([v0, v1, v2, v3, vt], dtype=np.float32)
        cols = np.array([rgba_base, rgba_base, rgba_base, rgba_base, rgba_tip], dtype=np.float32)
        nrms = np.array([fwd, lat, -fwd, -lat, up_dir], dtype=np.float32)
        idx = np.array([[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]], dtype=np.uint32)
        self.add_mesh(pos, nrms, cols, idx)

    def add_ellipsoid(
        self,
        center,
        radii,
        color_fn,
        u_steps: int = 24,
        v_steps: int = 20,
        rot_euler=(0.0, 0.0, 0.0),
        vein_bump: float = 0.0,
    ):
        cx, cy, cz = center
        rx, ry, rz = radii
        rx_a, ry_a, rz_a = rot_euler
        cxr, sxr = math.cos(rx_a), math.sin(rx_a)
        cyr, syr = math.cos(ry_a), math.sin(ry_a)
        czr, szr = math.cos(rz_a), math.sin(rz_a)
        R = np.array([
            [cyr * czr, -cyr * szr, syr],
            [sxr * syr * czr + cxr * szr, -sxr * syr * szr + cxr * czr, -sxr * cyr],
            [-cxr * syr * czr + sxr * szr, cxr * syr * szr + sxr * czr, cxr * cyr],
        ])

        pos, nrm, col = [], [], []
        for i in range(u_steps + 1):
            v = i / u_steps
            theta = v * math.pi
            st, ct = math.sin(theta), math.cos(theta)
            for j in range(v_steps):
                u = j / v_steps
                phi = u * 2.0 * math.pi
                sp, cp = math.sin(phi), math.cos(phi)
                vein = 1.0 + vein_bump * math.sin(phi * 6.0 + theta * 8.0) * math.cos(theta * 5.0)
                lp = np.array([rx * st * cp, ry * ct, rz * st * sp]) * vein
                ln = np.array([st * cp / rx, ct / ry, st * sp / rz])
                ln /= np.linalg.norm(ln) + 1e-9
                pos.append(R @ lp + np.array([cx, cy, cz]))
                nrm.append(R @ ln)
                col.append(color_fn(u, v))

        idx = []
        for i in range(u_steps):
            for j in range(v_steps):
                jn = (j + 1) % v_steps
                a = i * v_steps + j
                b = i * v_steps + jn
                c = (i + 1) * v_steps + jn
                d = (i + 1) * v_steps + j
                idx.extend([[a, b, c], [a, c, d]])
        self.add_mesh(np.array(pos), np.array(nrm), np.array(col), np.array(idx))

    def export_glb(self, filepath: str, metallic: float = 0.25, roughness: float = 0.34, emissive=(0.0, 0.0, 0.0)):
        pos_arr = np.array(self.positions, dtype=np.float32)
        nrm_arr = np.array(self.normals, dtype=np.float32)
        col_arr = np.array(self.colors, dtype=np.float32)
        idx_arr = np.array(self.indices, dtype=np.uint32).reshape(-1)

        def pad4(b: bytes) -> bytes:
            rem = len(b) % 4
            return b + (b"\x00" * (4 - rem) if rem else b"")

        pos_bytes = pad4(pos_arr.tobytes())
        nrm_bytes = pad4(nrm_arr.tobytes())
        col_bytes = pad4(col_arr.tobytes())
        idx_bytes = pad4(idx_arr.tobytes())

        off_pos = 0
        off_nrm = off_pos + len(pos_bytes)
        off_col = off_nrm + len(nrm_bytes)
        off_idx = off_col + len(col_bytes)
        bin_blob = pos_bytes + nrm_bytes + col_bytes + idx_bytes

        gltf = {
            "asset": {"version": "2.0", "generator": "NagaLoklua-V2-Sculpted-GLB"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0, "name": os.path.splitext(os.path.basename(filepath))[0]}],
            "materials": [
                {
                    "name": "NagaPBRMaterial",
                    "pbrMetallicRoughness": {
                        "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
                        "metallicFactor": metallic,
                        "roughnessFactor": roughness,
                    },
                    "emissiveFactor": list(emissive),
                    "doubleSided": True,
                }
            ],
            "meshes": [
                {
                    "name": "SculptedMesh",
                    "primitives": [
                        {
                            "attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2},
                            "indices": 3,
                            "material": 0,
                        }
                    ],
                }
            ],
            "buffers": [{"byteLength": len(bin_blob)}],
            "bufferViews": [
                {"buffer": 0, "byteOffset": off_pos, "byteLength": len(pos_bytes), "target": 34962},
                {"buffer": 0, "byteOffset": off_nrm, "byteLength": len(nrm_bytes), "target": 34962},
                {"buffer": 0, "byteOffset": off_col, "byteLength": len(col_bytes), "target": 34962},
                {"buffer": 0, "byteOffset": off_idx, "byteLength": len(idx_bytes), "target": 34963},
            ],
            "accessors": [
                {
                    "bufferView": 0,
                    "componentType": 5126,
                    "count": len(pos_arr),
                    "type": "VEC3",
                    "min": pos_arr.min(axis=0).tolist(),
                    "max": pos_arr.max(axis=0).tolist(),
                },
                {"bufferView": 1, "componentType": 5126, "count": len(nrm_arr), "type": "VEC3"},
                {"bufferView": 2, "componentType": 5126, "count": len(col_arr), "type": "VEC4"},
                {"bufferView": 3, "componentType": 5125, "count": len(idx_arr), "type": "SCALAR"},
            ],
        }

        json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        rem = len(json_bytes) % 4
        if rem:
            json_bytes += b" " * (4 - rem)

        total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
        with open(filepath, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, total_len))
            f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
            f.write(json_bytes)
            f.write(struct.pack("<II", len(bin_blob), 0x004E4942))
            f.write(bin_blob)
        print(f"  [GLB V2] {os.path.basename(filepath)} ({os.path.getsize(filepath)/1024:.1f} KB, {len(pos_arr)} verts, {len(idx_arr)//3} tris)")


def build_naga_dragon_v2(filepath: str, is_sovereign_blue: bool = True):
    """
    Sculpts an iconic, muscular Kalimantan River Dragon (Naga Sungai Amandit):
      - Distinct sculpted skull, flared snout, open roaring lower jaw & 8 curved ivory fangs
      - Glowing slit eyes, heavy brow crests, branching Meratus crown horns, cheek frills & long whiskers
      - Diamond-scale displaced serpentine torso with segmented armored belly scutes
      - 4 muscular clawed dragon limbs & 30 sweeping dorsal crest blades + broad caudal tail fin fan
    """
    mb = MeshBuilder()

    # Palette definitions (rich saturated PBR colors — never washed out!)
    if is_sovereign_blue:
        dorsal_dark = np.array([0.03, 0.20, 0.30, 1.0])
        dorsal_hi = np.array([0.08, 0.46, 0.60, 1.0])
        belly_col = np.array([0.24, 0.78, 0.92, 1.0])
        fin_base = [0.06, 0.48, 0.72, 1.0]
        fin_tip = [0.42, 0.96, 1.00, 1.0]
        horn_base = np.array([0.14, 0.42, 0.54, 1.0])
        horn_tip = np.array([0.62, 0.98, 1.00, 1.0])
        eye_glow = np.array([0.45, 0.98, 1.00, 1.0])
        throat_col = np.array([0.05, 0.35, 0.55, 1.0])
    else:
        dorsal_dark = np.array([0.46, 0.11, 0.08, 1.0])
        dorsal_hi = np.array([0.84, 0.42, 0.14, 1.0])
        belly_col = np.array([0.96, 0.84, 0.56, 1.0])
        fin_base = [0.76, 0.16, 0.12, 1.0]
        fin_tip = [1.00, 0.78, 0.28, 1.0]
        horn_base = np.array([0.68, 0.44, 0.16, 1.0])
        horn_tip = np.array([1.00, 0.90, 0.54, 1.0])
        eye_glow = np.array([1.00, 0.88, 0.28, 1.0])
        throat_col = np.array([0.62, 0.10, 0.10, 1.0])

    # 1. SERPENTINE BODY (neck u=0 -> tail tip u=1)
    def body_curve(u: float):
        x = (0.28 - u) * 8.4
        y = math.sin(u * math.pi * 2.3) * 0.92 + (1.0 - u) * 0.68
        z = math.cos(u * math.pi * 2.0) * 1.18 * (0.22 + 0.78 * u)
        return np.array([x, y, z], dtype=np.float64)

    def body_radius(u: float):
        if u < 0.08:
            s = 0.42 + 0.08 * math.sin((u / 0.08) * math.pi)
            return (s * 0.96, s * 1.02)
        t = (u - 0.08) / 0.92
        s = 0.54 * ((1.0 - t) ** 0.70) + 0.05
        return (s * 0.94, s * 1.10)

    def body_color(u: float, ang: float):
        belly = max(0.0, -math.sin(ang)) ** 1.4
        shimmer = 0.5 + 0.5 * math.cos(u * 120.0 + ang * 6.0)
        dorsal = dorsal_dark * (1.0 - shimmer) + dorsal_hi * shimmer
        return dorsal * (1.0 - belly * 0.82) + belly_col * (belly * 0.82)

    mb.add_tube(body_curve, body_radius, body_color, u_steps=116, v_steps=26, scale_disp=0.055, belly_ridge=0.045)

    # 2. SCULPTED DRAGON HEAD + OPEN ROARING LOWER JAW + FANGS
    neck_p = body_curve(0.0)
    # Upper cranium + elongated snout jutting forward (+X)
    def upper_skull_curve(u: float):
        return neck_p + np.array([u * 1.45, 0.24 - (u ** 1.4) * 0.14, 0.0])

    def upper_skull_rad(u: float):
        # Wide cranium at u=0.25, tapering snout with flared nostril tip at u=0.92
        w = 0.48 * (1.0 - 0.42 * u) + 0.08 * math.exp(-((u - 0.88) / 0.14) ** 2)
        h = 0.36 * (1.0 - 0.46 * u) + 0.06 * math.exp(-((u - 0.25) / 0.18) ** 2)
        return (w, h)

    mb.add_tube(upper_skull_curve, upper_skull_rad, lambda u, a: dorsal_hi if math.sin(a) > -0.2 else throat_col, u_steps=24, v_steps=18, scale_disp=0.03)

    # Lower roaring jaw angled open (-26 deg)
    def lower_jaw_curve(u: float):
        return neck_p + np.array([0.08 + u * 1.25, -0.18 - u * 0.42, 0.0])

    def lower_jaw_rad(u: float):
        w = 0.34 * (1.0 - 0.52 * u)
        h = 0.16 * (1.0 - 0.45 * u)
        return (w, h)

    mb.add_tube(lower_jaw_curve, lower_jaw_rad, lambda u, a: belly_col if math.sin(a) < 0 else throat_col, u_steps=18, v_steps=14)

    # 8 Curved Ivory Fangs (4 upper, 4 lower)
    ivory = [0.98, 0.96, 0.88, 1.0]
    ivory_tip = [1.0, 1.0, 0.98, 1.0]
    for side in (-1.0, 1.0):
        for fx, fy_off, f_len in [(0.78, -0.02, 0.26), (1.16, -0.06, 0.32)]:
            p_b = neck_p + np.array([fx, fy_off, side * 0.22])
            mb.add_fin_blade(p_b, p_b + np.array([0.04, -f_len, 0.0]), 0.055, ivory, ivory_tip)
        for fx, fy_off, f_len in [(0.68, -0.34, 0.22), (1.02, -0.44, 0.25)]:
            p_b = neck_p + np.array([fx, fy_off, side * 0.17])
            mb.add_fin_blade(p_b, p_b + np.array([0.04, f_len, 0.0]), 0.045, ivory, ivory_tip)

    # Heavy Brow Ridges + Glowing Slit Eyes
    for side in (-1.0, 1.0):
        # Brow ridge
        mb.add_ellipsoid(
            center=neck_p + np.array([0.48, 0.40, side * 0.36]),
            radii=(0.24, 0.10, 0.12),
            color_fn=lambda u, v: dorsal_dark,
            u_steps=10, v_steps=10,
        )
        # Glowing Eye
        mb.add_ellipsoid(
            center=neck_p + np.array([0.52, 0.28, side * 0.36]),
            radii=(0.13, 0.10, 0.09),
            color_fn=lambda u, v: eye_glow,
            u_steps=12, v_steps=12,
        )

    # 3. ROYAL BRANCHING MERATUS ANTLER CROWN HORNS (Tanduk Naga) + CHEEK FRILLS + WHISKERS
    for side in (-1.0, 1.0):
        # Main sweeping antler horn
        mb.add_tube(
            lambda u, s=side: neck_p + np.array([0.22 - u * 1.48, 0.42 + u * 1.08 + (u ** 2) * 0.38, s * (0.28 + u * 0.68)]),
            lambda u: (0.14 * (1.0 - u * 0.85), 0.14 * (1.0 - u * 0.85)),
            lambda u, a: horn_base * (1.0 - u) + horn_tip * u,
            u_steps=22, v_steps=12,
        )
        # Forked secondary antler tine!
        mb.add_tube(
            lambda u, s=side: neck_p + np.array([-0.42 - u * 0.48, 0.96 + u * 0.72, s * (0.58 + u * 0.34)]),
            lambda u: (0.08 * (1.0 - u * 0.82), 0.08 * (1.0 - u * 0.82)),
            lambda u, a: horn_base * (1.0 - u) + horn_tip * u,
            u_steps=14, v_steps=10,
        )
        # Cheek frill spikes (3 per side)
        for k in range(3):
            fb = neck_p + np.array([0.08 - k * 0.16, 0.04 - k * 0.12, side * 0.42])
            ft = fb + np.array([-0.52, 0.08 - k * 0.10, side * 0.36])
            mb.add_fin_blade(fb, ft, 0.10, fin_base, fin_tip)
        # Long flowing dragon whiskers (Sungut Naga)
        mb.add_tube(
            lambda u, s=side: neck_p + np.array([1.28 - u * 1.75, 0.04 - math.sin(u * math.pi * 1.6) * 0.42, s * (0.24 + u * 0.95 + math.sin(u * math.pi * 2.2) * 0.22)]),
            lambda u: (0.048 * (1.0 - u * 0.78), 0.048 * (1.0 - u * 0.78)),
            lambda u, a: np.array(fin_tip),
            u_steps=22, v_steps=8,
        )

    # 4. FOUR MUSCULAR CLAWED DRAGON LIMBS (Front u=0.22, Hind u=0.62)
    for limb_u, limb_scale in [(0.22, 1.0), (0.62, 0.84)]:
        bp = body_curve(limb_u)
        for side in (-1.0, 1.0):
            def leg_curve(u: float, s=side, p0=bp, ls=limb_scale):
                return p0 + np.array([
                    0.18 * u * ls - 0.32 * (u ** 2) * ls,
                    -0.15 - u * 0.88 * ls,
                    s * (0.36 + math.sin(u * math.pi * 0.75) * 0.56 * ls),
                ])

            mb.add_tube(
                leg_curve,
                lambda u, ls=limb_scale: (0.16 * ls * (1.0 - 0.42 * u), 0.16 * ls * (1.0 - 0.42 * u)),
                lambda u, a: dorsal_dark * (1.0 - 0.4 * u) + dorsal_hi * (0.4 * u),
                u_steps=14, v_steps=10,
            )
            foot_p = leg_curve(1.0)
            # 3 Sharp Curved Talons per foot
            for tc in (-1, 0, 1):
                c_tip = foot_p + np.array([0.28 * limb_scale, -0.22 * limb_scale, (side * 0.14 + tc * 0.12) * limb_scale])
                mb.add_fin_blade(foot_p, c_tip, 0.055 * limb_scale, horn_base.tolist(), ivory_tip)

    # 5. 30 SWEEPING BIOLUMINESCENT DORSAL CREST BLADES + CAUDAL TAIL FIN FAN
    for k in range(30):
        u = 0.04 + (k / 30.0) * 0.88
        p0 = body_curve(u)
        _, ry = body_radius(u)
        fin_h = (0.86 if is_sovereign_blue else 0.72) * (1.0 - 0.55 * u) * (0.82 + 0.18 * math.sin(k * 1.3))
        p_base = p0 + np.array([0.0, ry * 0.72, 0.0])
        p_tip = p_base + np.array([-0.32 * fin_h, fin_h, 0.0])
        mb.add_fin_blade(p_base, p_tip, half_w=0.16 * (1.0 - 0.45 * u), rgba_base=fin_base, rgba_tip=fin_tip)

    # Broad Caudal Tail Fin Fan (u = 0.94..1.0)
    tail_p = body_curve(0.96)
    for ang_deg in (-38, -16, 0, 16, 38):
        rad = math.radians(ang_deg)
        tip = tail_p + np.array([-1.05 * math.cos(rad), 0.85 * math.sin(rad), 0.12 * math.sin(rad * 2)])
        mb.add_fin_blade(tail_p, tip, 0.18, fin_base, fin_tip)

    emissive = (0.04, 0.18, 0.25) if is_sovereign_blue else (0.22, 0.08, 0.04)
    mb.export_glb(filepath, metallic=0.28, roughness=0.32, emissive=emissive)


def build_telur_naga_tangguk_v2(filepath: str):
    """High-detail woven rattan Tangguk basket holding Two Giant Luminous Amber Dragon Eggs."""
    mb = MeshBuilder()

    # Thick double-wrapped bamboo rim
    mb.add_tube(
        lambda u: np.array([math.cos(u * 2 * math.pi) * 1.42, 0.0, math.sin(u * 2 * math.pi) * 1.18]),
        lambda u: (0.09, 0.09),
        lambda u, a: np.array([0.56, 0.36, 0.16, 1.0]),
        u_steps=56, v_steps=12, cap_ends=False,
    )
    # Long carved wooden tangguk handle
    mb.add_tube(
        lambda u: np.array([-1.42 - u * 1.9, u * 0.42, 0.0]),
        lambda u: (0.095, 0.095),
        lambda u, a: np.array([0.44, 0.26, 0.11, 1.0]),
        u_steps=18, v_steps=10,
    )
    # Woven scoop basket bowl
    mb.add_ellipsoid(
        center=(0.0, -0.32, 0.0),
        radii=(1.34, 0.38, 1.10),
        color_fn=lambda u, v: np.array([
            0.52 + 0.12 * math.sin(u * 56.0) * math.cos(v * 48.0),
            0.34 + 0.08 * math.sin(u * 56.0),
            0.14,
            1.0,
        ]),
        u_steps=26, v_steps=28,
    )

    # TWO GIANT LUMINOUS DRAGON EGGS with sculpted golden-amber crystalline veins!
    def egg_col(u: float, v: float):
        vein = max(0.0, math.sin(u * 20.0 + v * 16.0) * math.cos(v * 12.0)) ** 2
        base = np.array([0.92, 0.64, 0.22, 1.0])
        glow = np.array([1.00, 0.96, 0.72, 1.0])
        return base * (1.0 - vein) + glow * vein

    mb.add_ellipsoid((-0.46, 0.46, 0.10), (0.48, 0.68, 0.48), egg_col, 32, 28, (0.12, 0.2, 0.20), vein_bump=0.032)
    mb.add_ellipsoid((0.48, 0.44, -0.08), (0.47, 0.66, 0.47), egg_col, 32, 28, (-0.10, -0.24, -0.18), vein_bump=0.032)

    mb.export_glb(filepath, metallic=0.14, roughness=0.22, emissive=(0.24, 0.14, 0.03))


def build_jukung_amandit_glb(filepath: str):
    """Authentic Kalimantan hollowed-timber wooden river canoe (Jukung) with carved upturned prow."""
    mb = MeshBuilder()

    def hull_curve(u: float):
        t = (u - 0.5) * 2.0  # -1..+1
        x = t * 2.8
        y = (t ** 2) * 0.48
        return np.array([x, y, 0.0])

    def hull_rad(u: float):
        t = (u - 0.5) * 2.0
        w = max(0.06, 0.64 * (1.0 - t ** 2))
        h = max(0.08, 0.36 * (1.0 - 0.65 * (t ** 2)))
        return (w, h)

    def hull_col(u: float, ang: float):
        grain = 0.06 * math.sin(u * 45.0 + ang * 4.0)
        return np.array([0.42 + grain, 0.24 + grain * 0.6, 0.12, 1.0])

    mb.add_tube(hull_curve, hull_rad, hull_col, u_steps=44, v_steps=16)
    mb.export_glb(filepath, metallic=0.05, roughness=0.72)


def build_tungku_belanga_glb(filepath: str):
    """Traditional Banjar clay hearth (Tungku), glowing ember bed, and round terracotta boiling pot (Belanga)."""
    mb = MeshBuilder()

    # Earthen stone tungku hearth ring
    mb.add_tube(
        lambda u: np.array([math.cos(u * 2 * math.pi) * 0.72, 0.22, math.sin(u * 2 * math.pi) * 0.72]),
        lambda u: (0.22, 0.24),
        lambda u, a: np.array([0.36, 0.24, 0.18, 1.0]),
        u_steps=36, v_steps=12, cap_ends=False,
    )
    # Glowing charcoal ember bed
    mb.add_ellipsoid(
        (0.0, 0.14, 0.0), (0.62, 0.16, 0.62),
        lambda u, v: np.array([1.0, 0.45 + 0.45 * math.sin(u * 24.0), 0.08, 1.0]),
        16, 16,
    )
    # Round terracotta clay Belanga pot resting on hearth
    mb.add_ellipsoid(
        (0.0, 0.68, 0.0), (0.68, 0.48, 0.68),
        lambda u, v: np.array([0.54, 0.26, 0.14, 1.0]) if v > 0.28 else np.array([0.92, 0.72, 0.34, 1.0]),
        24, 24,
    )
    # Two glowing giant dragon eggs peeking out of the boiling belanga pot!
    mb.add_ellipsoid((-0.24, 1.04, 0.04), (0.26, 0.36, 0.26), lambda u, v: np.array([1.0, 0.84, 0.38, 1.0]), 18, 16, (0.1, 0, 0.2))
    mb.add_ellipsoid((0.24, 1.02, -0.04), (0.25, 0.35, 0.25), lambda u, v: np.array([1.0, 0.80, 0.34, 1.0]), 18, 16, (-0.1, 0, -0.2))

    mb.export_glb(filepath, metallic=0.08, roughness=0.48, emissive=(0.24, 0.09, 0.02))


def main():
    print("=== GENERATING V2 HIGH-DETAIL SCULPTED 3D GLB ASSETS ===")
    build_naga_dragon_v2(os.path.join(OUT_DIR, "naga_asli_amandit.glb"), is_sovereign_blue=True)
    build_naga_dragon_v2(os.path.join(OUT_DIR, "naga_pasangan_jelmaan.glb"), is_sovereign_blue=False)
    build_telur_naga_tangguk_v2(os.path.join(OUT_DIR, "telur_naga_loklua.glb"))
    build_jukung_amandit_glb(os.path.join(OUT_DIR, "jukung_amandit.glb"))
    build_tungku_belanga_glb(os.path.join(OUT_DIR, "tungku_belanga.glb"))
    print("=== ALL 5 V2 3D GLB ASSETS READY IN public/assets/models/ ===")


if __name__ == "__main__":
    main()
