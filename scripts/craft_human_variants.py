"""
NAGA LOKLUA V6 — MUSEUM-GRADE GAYA C COMPANION SPRITE CRAFTER
Builds 100% art-consistent companion RGBA sprites directly from our museum-grade extracted
`char_husband_fishing.png` (562x1090) and `char_wife_standing.png` (333x1080):
  1. Cleans the faint green reflection inside the bamboo tangguk basket of `char_husband_fishing.png`.
  2. `char_husband_eggs.png` — Places two luminous golden dragon eggs nestled inside his woven tangguk
     with warm amber light bounce on the basket & forearm (Scene 03A!).
  3. `char_husband_indoor.png` — Hatless & tangguk-free husband with natural textured dark hair crown
     matching his painted hair for indoor hearth (Scene 04) & dragon metamorphosis (Scene 05A).
  4. `char_child_torch.png` — Youthful ~9-10yo Banjar boy crafted with 100% matching painted brushwork
     (1.18x youthful head-to-body ratio, teal-indigo sasirangan tunic + rust-gold waist sash, glistening
     tears on cheeks, holding a painted bamboo oil torch in outstretched hand!) for Scenes 07 & 09.
  5. `char_child_wave.png` — Same painted Banjar boy with right arm raised waving farewell toward
     the golden Sungai Amandit dawn (Scene 10!).
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V3_DIR = os.path.join(ROOT, "public", "assets", "v3")


def add_glow(canvas: Image.Image, cx: float, cy: float, radius: float, color_rgb: tuple, alpha: int = 160):
    w, h = canvas.size
    r = int(radius)
    x0, y0 = max(0, int(cx - r)), max(0, int(cy - r))
    x1, y1 = min(w, int(cx + r)), min(h, int(cy + r))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(1.0, radius)
    fall = np.clip(1.0 - dist, 0.0, 1.0) ** 2.1
    patch = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
    patch[:, :, 0] = color_rgb[0]
    patch[:, :, 1] = color_rgb[1]
    patch[:, :, 2] = color_rgb[2]
    patch[:, :, 3] = np.clip(fall * alpha, 0, 255).astype(np.uint8)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(Image.fromarray(patch, mode="RGBA"), (x0, y0))
    canvas.alpha_composite(layer)


def clean_tangguk_green_tint(img: Image.Image) -> Image.Image:
    """Neutralizes the faint chroma-green tint showing through the woven bamboo tangguk basket."""
    arr = np.asarray(img, dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w]
    # Basket zone: right side x > 340, y in 390..540
    basket_zone = (xx > 335) & (yy > 385) & (yy < 545) & (arr[:, :, 3] > 0.05)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    # Wherever green is noticeably higher than warm bamboo ratio (g > r * 0.88) inside the basket
    g_excess = np.clip(g - r * 0.82, 0.0, 1.0)
    mask = basket_zone & (g_excess > 0.02)
    arr[:, :, 0] = np.where(mask, np.clip(r + g_excess * 0.35, 0, 1), r)
    arr[:, :, 1] = np.where(mask, np.clip(g - g_excess * 0.65, 0, 1), g)
    arr[:, :, 2] = np.where(mask, np.clip(b - g_excess * 0.25, 0, 1), b)
    # Also clean tiny 3px green speck near right hip/hand gap (x in 280..315, y in 580..620)
    gap_zone = (xx > 278) & (xx < 316) & (yy > 578) & (yy < 630) & (arr[:, :, 1] > arr[:, :, 0] + 0.04)
    arr[:, :, 3] = np.where(gap_zone, 0.0, arr[:, :, 3])
    return Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGBA")


def build_husband_eggs(husb_clean: Image.Image) -> Image.Image:
    """Places two luminous glowing dragon eggs nestled inside the husband's woven bamboo tangguk!"""
    out = husb_clean.copy()
    W, H = out.size

    # Soft warm golden radiance inside the basket (x ~ 445, y ~ 455)
    add_glow(out, 448, 448, 125, (255, 198, 72), alpha=125)

    # Paint two realistic pearlescent golden dragon eggs resting inside the bamboo scoop
    eggs_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ed = ImageDraw.Draw(eggs_layer)
    for (ex, ey, rx, ry, tilt) in [(426, 446, 26, 33, -14), (468, 438, 28, 35, 12)]:
        egg = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
        gd = ImageDraw.Draw(egg)
        cx, cy = 60, 60
        # Base warm amber shell
        gd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(224, 152, 54, 255))
        # Mid warm cream-gold glow
        gd.ellipse([cx - rx * 0.82, cy - ry * 0.84, cx + rx * 0.68, cy + ry * 0.64], fill=(252, 214, 118, 240))
        # Pearlescent specular top highlight
        gd.ellipse([cx - rx * 0.45, cy - ry * 0.62, cx + rx * 0.16, cy - ry * 0.08], fill=(255, 250, 220, 235))
        # Delicate organic mystic scale/vein sheen
        gd.arc([cx - rx * 0.6, cy - ry * 0.3, cx + rx * 0.6, cy + ry * 0.5], 20, 160, fill=(255, 240, 168, 180), width=2)
        gd.arc([cx - rx * 0.5, cy - ry * 0.1, cx + rx * 0.5, cy + ry * 0.7], 35, 145, fill=(176, 98, 28, 130), width=2)
        egg = egg.rotate(tilt, resample=Image.Resampling.BICUBIC)
        eggs_layer.alpha_composite(egg, (ex - 60, ey - 60))

    # Mask eggs cleanly behind the front lower rim of the tangguk basket (so they sit INSIDE the basket!)
    e_arr = np.asarray(eggs_layer, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Front woven rim sits below curve y ~ 468 + (x - 455)*(-0.14) + ((x - 455)/75)^2 * 12
    rim_y = 468.0 - (xx - 455.0) * 0.16 + ((xx - 455.0) / 72.0) ** 2 * 14.0
    inside_mask = np.clip((rim_y - yy) / 8.0, 0.0, 1.0)
    e_arr[:, :, 3] *= inside_mask
    out.alpha_composite(Image.fromarray(np.clip(e_arr, 0, 255).astype(np.uint8), mode="RGBA"))

    # Add luminous outer bloom over eggs
    add_glow(out, 448, 442, 95, (255, 224, 120), alpha=95)
    return out


def build_husband_indoor(husb_clean: Image.Image) -> Image.Image:
    """
    Removes the conical tanggui hat (painting natural textured dark Banjar hair crown matching his
    real painted sideburns/brow!) and removes the bamboo tangguk handle & basket for indoor Scenes 04 & 05A.
    """
    arr = np.asarray(husb_clean, dtype=np.float32).copy()
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # 1. Remove the conical bamboo hat strictly OUTSIDE the head silhouette!
    # Head center is around (x=208, y=156), rx=68, ry=74
    head_el = ((xx - 208.0) / 68.0) ** 2 + ((yy - 160.0) / 74.0) ** 2
    hat_zone = (yy < 205) & (head_el > 1.0)
    # Also remove upper-hat peak directly above scalp (y < 92)
    hat_peak = (yy < 98) & (head_el > 0.78)
    arr[hat_zone | hat_peak, 3] = 0.0

    # 2. Remove the bamboo tangguk basket (right side x > 335) and left protruding pole tip (x < 72, y > 550)
    arr[xx > 336, 3] = 0.0
    # Left pole stick extending past his left hip/sleeve (x < 92, y in 550..660)
    left_stick = (xx < 92) & (yy > 545) & (yy < 665)
    arr[left_stick, 3] = 0.0
    # Short bamboo stick segment between hand (x=250) and right sleeve edge (x=336) around y=480..545
    mid_stick = (xx > 246) & (xx < 340) & (yy > 470) & (yy < 545)
    # Keep shirt blue pixels (b > r + 15) and only clear warm brown bamboo pole pixels!
    is_bamboo = mid_stick & (arr[:, :, 0] > arr[:, :, 2] + 18)
    # Fill cleared bamboo pixels across the blue sleeve with local clean sleeve indigo!
    sleeve_col = np.array([42.0, 56.0, 88.0], dtype=np.float32)
    # If inside sleeve (x < 326, y > 475), paint clean dark indigo fold; if outside sleeve (x >= 326), make transparent!
    in_sleeve = is_bamboo & (xx < 320) & (yy > 480)
    arr[in_sleeve, :3] = sleeve_col
    arr[is_bamboo & (~in_sleeve), 3] = 0.0

    base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")

    # 3. Paint a rich, multi-layered, textured dark Banjar hair crown fitting seamlessly over his real brow & ear!
    hair = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hair)
    # Base voluminous dark hair dome (matching real hair tone #1E1614 -> #382A24!)
    hair_poly = [
        (134, 168), (132, 134), (144, 102), (170, 80), (206, 72),
        (242, 78), (264, 98), (272, 126), (264, 140),
        # Natural parted fringe curve above eyebrows (preserving his real painted forehead & wispy bangs!)
        (248, 122), (220, 114), (186, 118), (158, 134), (146, 162),
    ]
    hd.polygon(hair_poly, fill=(28, 20, 18, 255))
    # Subtle soft parted hair volume & layered warm highlights (painterly brushstrokes!)
    rng = np.random.default_rng(604)
    for k in range(36):
        u = k / 35.0
        sx = 142 + u * 124
        sy = 122 - math.sin(u * math.pi) * 44
        ex = sx + rng.uniform(-14, 18)
        ey = sy + rng.uniform(18, 36)
        col = (46, 34, 28, 155) if (0.28 < u < 0.72 and k % 3 == 0) else (18, 12, 12, 185)
        hd.line([(sx, sy), (ex, ey)], fill=col, width=int(rng.integers(3, 6)))
    # Soft backlit crown highlight
    hd.arc([148, 76, 260, 140], 205, 330, fill=(78, 58, 46, 135), width=4)
    hair = hair.filter(ImageFilter.GaussianBlur(radius=0.85))
    base.alpha_composite(hair)

    # Crop tightly around cleaned indoor husband
    b_arr = np.asarray(base)
    ys, xs = np.where(b_arr[:, :, 3] > 20)
    y0, y1 = max(0, int(ys.min()) - 10), min(h, int(ys.max()) + 6)
    x0, x1 = max(0, int(xs.min()) - 10), min(w, int(xs.max()) + 10)
    return base.crop((x0, y0, x1, y1))


def build_painted_child_base(husb_indoor: Image.Image) -> Image.Image:
    """
    Crafts a 100% art-consistent Gaya C 9-10 year old Banjar boy from his father's museum-grade
    painted head, skin & sasirangan tunic:
      - Youthful child head-to-body ratio (head 1.18x larger relative to torso/legs -> ~5 heads tall!)
      - Softer youthful rounded cheek & chin silhouette + neat boyish haircut
      - Deep teal-indigo Banjar sasirangan tunic + woven rust-amber waist sash!
    """
    hw, hh = husb_indoor.size
    # Split head (y < 0.215 * hh) and body (y >= 0.195 * hh)
    split_y = int(hh * 0.205)
    head_part = husb_indoor.crop((0, 0, hw, split_y + 28))
    body_part = husb_indoor.crop((0, split_y - 10, hw, hh))

    # Scale body narrower & shorter (0.78x width, 0.74x height) while keeping head fuller (0.94x width, 0.90x height -> youthful ratio!)
    bw, bh = int(round(body_part.width * 0.78)), int(round(body_part.height * 0.74))
    hdw, hdh = int(round(head_part.width * 0.93)), int(round(head_part.height * 0.89))

    body_rs = body_part.resize((bw, bh), Image.Resampling.LANCZOS)
    head_rs = head_part.resize((hdw, hdh), Image.Resampling.LANCZOS)

    # Shift boy's tunic gently from deep navy-blue toward rich Banjar teal-indigo so he has distinct wardrobe!
    b_arr = np.asarray(body_rs, dtype=np.float32) / 255.0
    r, g, b, a = b_arr[:, :, 0], b_arr[:, :, 1], b_arr[:, :, 2], b_arr[:, :, 3]
    is_blue_shirt = (b > r + 0.06) & (b > g + 0.02) & (a > 0.2)
    b_arr[:, :, 0] = np.where(is_blue_shirt, np.clip(r * 0.82, 0, 1), r)
    b_arr[:, :, 1] = np.where(is_blue_shirt, np.clip(g * 1.24 + 0.04, 0, 1), g)
    b_arr[:, :, 2] = np.where(is_blue_shirt, np.clip(b * 1.06, 0, 1), b)
    body_rs = Image.fromarray(np.clip(b_arr * 255.0, 0, 255).astype(np.uint8), mode="RGBA")

    # Assemble boy onto clean generous canvas (540x940) leaving room on right for raised torch / wave!
    CW, CH = 540, 940
    boy = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    bx0 = 96
    by0 = CH - bh - 12
    boy.alpha_composite(body_rs, (bx0, by0))

    # Add traditional woven rust-amber cloth waist sash across boy's tunic waist!
    sash_y = by0 + int(bh * 0.345)
    sash = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sash)
    s_poly = [(bx0 + int(bw * 0.14), sash_y - 10), (bx0 + int(bw * 0.84), sash_y - 16), (bx0 + int(bw * 0.86), sash_y + 18), (bx0 + int(bw * 0.13), sash_y + 24)]
    sd.polygon(s_poly, fill=(168, 86, 36, 245))
    sd.line([(bx0 + int(bw * 0.14), sash_y + 4), (bx0 + int(bw * 0.85), sash_y - 2)], fill=(238, 192, 92, 215), width=4)
    sd.line([(bx0 + int(bw * 0.14), sash_y + 14), (bx0 + int(bw * 0.85), sash_y + 8)], fill=(104, 42, 18, 200), width=3)
    # Clip sash cleanly to boy's opaque torso silhouette!
    s_arr = np.asarray(sash, dtype=np.float32)
    body_a = np.asarray(boy, dtype=np.float32)[:, :, 3] / 255.0
    s_arr[:, :, 3] *= body_a
    boy.alpha_composite(Image.fromarray(np.clip(s_arr, 0, 255).astype(np.uint8), mode="RGBA"))

    # Composite youthful head cleanly onto neck
    hx0 = bx0 + int(bw * 0.50 - hdw * 0.50) + 4
    hy0 = by0 - int(hdh * 0.78)
    boy.alpha_composite(head_rs, (hx0, hy0))

    return boy, (bx0, by0, bw, bh, hx0, hy0, hdw, hdh)


def build_child_torch_and_wave(husb_indoor: Image.Image):
    """Builds both `char_child_torch.png` (weeping boy with bamboo torch) and `char_child_wave.png` (waving farewell!)."""
    boy_base, meta = build_painted_child_base(husb_indoor)
    bx0, by0, bw, bh, hx0, hy0, hdw, hdh = meta
    CW, CH = boy_base.size

    # ==================== 1. CHILD HOLDING BAMBOO TORCH (Scenes 07 & 09) ====================
    torch_boy = boy_base.copy()
    td = ImageDraw.Draw(torch_boy)

    # Extended painted right sleeve & hand holding traditional bamboo oil torch out to the right!
    sh_x, sh_y = bx0 + int(bw * 0.74), by0 + int(bh * 0.10)
    el_x, el_y = sh_x + 56, sh_y + 38
    hd_x, hd_y = el_x + 76, el_y - 26

    # Painted teal-indigo sleeve matching his tunic tone!
    arm_layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arm_layer)
    ad.line([(sh_x, sh_y), (el_x, el_y), (hd_x - 16, hd_y + 6)], fill=(34, 68, 86, 255), width=36)
    ad.line([(sh_x, sh_y - 10), (el_x, el_y - 10), (hd_x - 18, hd_y - 4)], fill=(62, 108, 128, 170), width=12)
    # Sasirangan pale cuff trim
    ad.line([(hd_x - 24, hd_y - 8), (hd_x - 12, hd_y + 18)], fill=(142, 198, 212, 195), width=5)
    # Warm tan forearm wrist + fingers gripping bamboo torch!
    ad.ellipse([hd_x - 16, hd_y - 14, hd_x + 20, hd_y + 18], fill=(196, 134, 92, 255))
    ad.arc([hd_x - 14, hd_y - 12, hd_x + 18, hd_y + 16], 200, 355, fill=(244, 188, 136, 190), width=3)

    # Traditional Borneo bamboo torch stick held cleanly upright in his hand
    tx, ty_top = hd_x + 12, hd_y - 126
    ty_bot = hd_y + 62
    ad.line([(tx - 4, ty_bot), (tx + 2, ty_top)], fill=(96, 58, 28, 255), width=14)
    ad.line([(tx - 1, ty_bot), (tx + 5, ty_top)], fill=(176, 124, 68, 195), width=4)
    # Bamboo nodes & woven oil-rag torch cup at top
    for ny in [ty_top + 38, ty_top + 96]:
        ad.line([(tx - 8, ny), (tx + 8, ny)], fill=(54, 30, 14, 235), width=4)
    ad.polygon([(tx - 12, ty_top + 10), (tx + 14, ty_top + 10), (tx + 10, ty_top - 12), (tx - 8, ty_top - 12)], fill=(72, 36, 20, 255))

    # Warm glowing painted torch flame + radial amber illumination on boy's hand & face!
    add_glow(arm_layer, tx + 2, ty_top - 26, 98, (255, 146, 38), alpha=155)
    add_glow(arm_layer, tx + 2, ty_top - 22, 42, (255, 224, 102), alpha=210)
    ad = ImageDraw.Draw(arm_layer)
    ad.polygon([(tx - 13, ty_top - 10), (tx + 2, ty_top - 64), (tx + 17, ty_top - 10), (tx + 2, ty_top - 2)], fill=(255, 138, 28, 245))
    ad.polygon([(tx - 7, ty_top - 10), (tx + 2, ty_top - 44), (tx + 11, ty_top - 10), (tx + 2, ty_top - 4)], fill=(255, 240, 152, 250))

    arm_layer = arm_layer.filter(ImageFilter.GaussianBlur(radius=0.5))
    torch_boy.alpha_composite(arm_layer)

    # Delicate glistening painted tears streaming gently down the boy's cheeks!
    face_cx = hx0 + int(hdw * 0.56)
    face_cy = hy0 + int(hdh * 0.55)
    tears = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    trd = ImageDraw.Draw(tears)
    for ox in [-15, 22]:
        trd.line([(face_cx + ox, face_cy + 4), (face_cx + ox - 2, face_cy + 26), (face_cx + ox, face_cy + 42)], fill=(216, 244, 255, 175), width=3)
        trd.ellipse([face_cx + ox - 3, face_cy + 38, face_cx + ox + 4, face_cy + 46], fill=(240, 252, 255, 215))
    tears = tears.filter(ImageFilter.GaussianBlur(radius=0.7))
    torch_boy.alpha_composite(tears)

    # Subtle warm torch bounce light across the right side of his face & chest
    glow_face = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    add_glow(glow_face, face_cx + 35, face_cy + 20, 145, (255, 178, 86), alpha=65)
    gf_arr = np.asarray(glow_face, dtype=np.float32)
    gf_arr[:, :, 3] *= (np.asarray(torch_boy, dtype=np.float32)[:, :, 3] / 255.0)
    torch_boy.alpha_composite(Image.fromarray(np.clip(gf_arr, 0, 255).astype(np.uint8), mode="RGBA"))

    # Tight clean crop
    t_arr = np.asarray(torch_boy)
    ys, xs = np.where(t_arr[:, :, 3] > 18)
    torch_boy = torch_boy.crop((max(0, int(xs.min()) - 10), max(0, int(ys.min()) - 10), min(CW, int(xs.max()) + 10), min(CH, int(ys.max()) + 6)))

    # ==================== 2. CHILD WAVING FAREWELL AT GOLDEN DAWN (Scene 10) ====================
    wave_boy = boy_base.copy()
    wa = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wa)
    # Right arm raised warmly high waving toward the sunrise!
    w_el_x, w_el_y = sh_x + 54, sh_y - 16
    w_hd_x, w_hd_y = w_el_x + 48, w_el_y - 86
    wd.line([(sh_x, sh_y), (w_el_x, w_el_y), (w_hd_x - 6, w_hd_y + 18)], fill=(36, 72, 92, 255), width=34)
    wd.line([(sh_x, sh_y - 10), (w_el_x - 4, w_el_y - 10), (w_hd_x - 10, w_hd_y + 14)], fill=(86, 134, 152, 165), width=11)
    wd.line([(w_hd_x - 18, w_hd_y + 12), (w_hd_x + 8, w_hd_y + 24)], fill=(154, 210, 224, 195), width=5)
    # Warm open waving palm & fingers
    wd.ellipse([w_hd_x - 14, w_hd_y - 20, w_hd_x + 18, w_hd_y + 18], fill=(214, 152, 108, 255))
    for fx, fy in [(-10, -28), (-2, -34), (7, -33), (15, -26)]:
        wd.line([(w_hd_x + fx * 0.5, w_hd_y - 8), (w_hd_x + fx, w_hd_y + fy)], fill=(214, 152, 108, 255), width=6)
    wa = wa.filter(ImageFilter.GaussianBlur(radius=0.5))
    wave_boy.alpha_composite(wa)

    # Warm golden morning sunrise kiss across his face & tunic
    sun_tint = np.asarray(wave_boy, dtype=np.float32) / 255.0
    sun_tint[:, :, 0] = np.clip(sun_tint[:, :, 0] * 1.07 + 0.02, 0, 1)
    sun_tint[:, :, 1] = np.clip(sun_tint[:, :, 1] * 1.04 + 0.01, 0, 1)
    wave_boy = Image.fromarray(np.clip(sun_tint * 255.0, 0, 255).astype(np.uint8), mode="RGBA")

    w_arr = np.asarray(wave_boy)
    ys, xs = np.where(w_arr[:, :, 3] > 18)
    wave_boy = wave_boy.crop((max(0, int(xs.min()) - 10), max(0, int(ys.min()) - 10), min(CW, int(xs.max()) + 10), min(CH, int(ys.max()) + 6)))

    return torch_boy, wave_boy


def main():
    husb_path = os.path.join(V3_DIR, "char_husband_fishing.png")
    husb = Image.open(husb_path).convert("RGBA")

    # 1. Clean green tint in tangguk basket & save back
    husb_clean = clean_tangguk_green_tint(husb)
    husb_clean.save(husb_path, optimize=True)
    print(f"Cleaned -> {husb_path} ({husb_clean.width}x{husb_clean.height})")

    # 2. Husband holding glowing golden eggs in tangguk (Scene 03A)
    husb_eggs = build_husband_eggs(husb_clean)
    p_eggs = os.path.join(V3_DIR, "char_husband_eggs.png")
    husb_eggs.save(p_eggs, optimize=True)
    print(f"Crafted -> {p_eggs} ({husb_eggs.width}x{husb_eggs.height})")

    # 3. Hatless indoor husband (Scenes 04 & 05A)
    husb_in = build_husband_indoor(husb_clean)
    p_in = os.path.join(V3_DIR, "char_husband_indoor.png")
    husb_in.save(p_in, optimize=True)
    print(f"Crafted -> {p_in} ({husb_in.width}x{husb_in.height})")

    # 4 & 5. Painted Gaya C Banjar Boy (torch & farewell wave!)
    child_torch, child_wave = build_child_torch_and_wave(husb_in)
    p_ct = os.path.join(V3_DIR, "char_child_torch.png")
    p_cw = os.path.join(V3_DIR, "char_child_wave.png")
    child_torch.save(p_ct, optimize=True)
    child_wave.save(p_cw, optimize=True)
    print(f"Crafted -> {p_ct} ({child_torch.width}x{child_torch.height})")
    print(f"Crafted -> {p_cw} ({child_wave.width}x{child_wave.height})")


if __name__ == "__main__":
    main()
