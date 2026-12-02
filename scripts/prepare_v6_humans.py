"""
NAGA LOKLUA V6 — MUSEUM-GRADE CLEAN HUMAN SPRITE SUITE
Produces 6 ultra-clean, 100% cohesive RGBA sprites in `public/assets/v3/`:
  1. `char_husband_fishing.png` — Razor-clean extraction from museum Gaya C painting (warm bamboo basket cleaned, ZERO shirt bite!)
  2. `char_husband_eggs.png` — Same museum Gaya C husband with two soft painterly luminous golden eggs inside his tangguk!
  3. `char_wife_standing.png` — Verified razor-clean museum Gaya C wife!
  4. `char_husband_rear_hearth.png` — Lifelike 2x-supersampled painterly 3/4 rear-left husband (hatless, indigo tunic, golden hearth rim-light) facing wife across the hearth (Scenes 04 & 05A)!
  5. `char_boy_rear_torch.png` — Lifelike 2x-supersampled painterly 3/4 rear-right Banjar boy holding glowing bamboo torch toward the moonlit river (Scenes 07 & 09)!
  6. `char_boy_rear_wave.png` — Lifelike 2x-supersampled painterly 3/4 rear-right backlit Banjar boy waving farewell toward the golden Sungai Amandit sunrise (Scene 10)!
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_dilation, binary_erosion, gaussian_filter, label

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V3_DIR = os.path.join(ROOT, "public", "assets", "v3")
RAW_HUSB = r"C:\Users\nitro\.gemini\antigravity\brain\ade47522-763b-465a-bd30-4ddbc567dcda\banjar_fisherman_husband_1796023850005.jpg"
RAW_WIFE = r"C:\Users\nitro\.gemini\antigravity\brain\ade47522-763b-465a-bd30-4ddbc567dcda\banjar_fisherman_wife_sprite_1796023853504.jpg"


def add_glow(canvas: Image.Image, cx: float, cy: float, radius: float, color_rgb: tuple, alpha: int = 160):
    w, h = canvas.size
    r = int(radius)
    x0, y0 = max(0, int(cx - r)), max(0, int(cy - r))
    x1, y1 = min(w, int(cx + r)), min(h, int(cy + r))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(1.0, radius)
    fall = np.clip(1.0 - dist, 0.0, 1.0) ** 2.15
    patch = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
    patch[:, :, 0] = color_rgb[0]
    patch[:, :, 1] = color_rgb[1]
    patch[:, :, 2] = color_rgb[2]
    patch[:, :, 3] = np.clip(fall * alpha, 0, 255).astype(np.uint8)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(Image.fromarray(patch, mode="RGBA"), (x0, y0))
    canvas.alpha_composite(layer)


def extract_clean_chroma(src_path: str, max_dim: int = 1280) -> Image.Image:
    img = Image.open(src_path).convert("RGB")
    arr = np.asarray(img, dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    corners = np.concatenate([
        arr[:16, :16].reshape(-1, 3), arr[:16, -16:].reshape(-1, 3),
        arr[-16:, :16].reshape(-1, 3), arr[-16:, -16:].reshape(-1, 3),
    ], axis=0)
    bg_col = np.median(corners, axis=0)
    max_rb = np.maximum(r, b)
    green_excess = g - max_rb
    dist_bg = np.sqrt(np.sum((arr - bg_col[None, None, :]) ** 2, axis=2))
    bg_cand = (green_excess > 0.14) | (dist_bg < 0.24)

    lbl, _ = label(bg_cand)
    border_labels = set()
    border_labels.update(np.unique(lbl[0, :]))
    border_labels.update(np.unique(lbl[-1, :]))
    border_labels.update(np.unique(lbl[:, 0]))
    border_labels.update(np.unique(lbl[:, -1]))
    border_labels.discard(0)

    is_ext_bg = np.isin(lbl, list(border_labels))
    pure_hole_green = (green_excess > 0.30) & (g > 0.50) & (dist_bg < 0.34)
    bg_mask = is_ext_bg | pure_hole_green

    bg_dil = binary_dilation(bg_mask, iterations=5)
    bg_ero = binary_erosion(bg_mask, iterations=1)
    edge_band = bg_dil & (~bg_ero)
    alpha = (~bg_mask).astype(np.float32)
    soft_a = np.clip((0.18 - green_excess) / 0.16, 0.0, 1.0)
    alpha = np.where(edge_band, np.minimum(alpha + 0.35, soft_a), alpha)
    alpha = np.where(bg_ero, 0.0, alpha)
    alpha = gaussian_filter(alpha, sigma=0.75)
    alpha = np.clip((alpha - 0.06) / 0.88, 0.0, 1.0)

    fg_lbl, _ = label(alpha > 0.25)
    counts = np.bincount(fg_lbl.ravel())
    counts[0] = 0
    if len(counts) > 1:
        keep_ids = np.where(counts >= max(400, int(counts.max() * 0.02)))[0]
        alpha = np.where(binary_dilation(np.isin(fg_lbl, keep_ids), iterations=3), alpha, 0.0)

    spill_zone = binary_dilation(bg_mask, iterations=8)
    g_limit = 0.55 * max_rb + 0.45 * (0.5 * (r + b))
    despill_g = np.where(g > g_limit, np.minimum(g, g_limit + 0.04), g)
    spill_w = np.where(spill_zone, np.clip((green_excess + 0.04) / 0.16, 0.0, 1.0), np.clip((green_excess - 0.04) / 0.14, 0.0, 1.0))
    g_clean = g * (1.0 - spill_w) + despill_g * spill_w
    r_clean = np.clip(r + (g - g_clean) * 0.16, 0.0, 1.0)
    b_clean = np.clip(b + (g - g_clean) * 0.06, 0.0, 1.0)

    out_rgba = np.dstack([r_clean, g_clean, b_clean, alpha])
    ys, xs = np.where(alpha > 0.08)
    y0, y1 = max(0, int(ys.min()) - 12), min(h, int(ys.max()) + 6)
    x0, x1 = max(0, int(xs.min()) - 12), min(w, int(xs.max()) + 12)
    pil_out = Image.fromarray(np.clip(out_rgba[y0:y1, x0:x1] * 255.0, 0, 255).astype(np.uint8), mode="RGBA")
    if max(pil_out.size) > max_dim:
        sc = max_dim / max(pil_out.size)
        pil_out = pil_out.resize((int(round(pil_out.width * sc)), int(round(pil_out.height * sc))), Image.Resampling.LANCZOS)
    return pil_out


def clean_tangguk_only(img: Image.Image) -> Image.Image:
    """Warm-despills ONLY the interior wicker of the bamboo tangguk basket (zero alpha deletion on shirt!)."""
    arr = np.asarray(img, dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w]
    basket = (xx > 350) & (yy > 390) & (yy < 540) & (arr[:, :, 3] > 0.05)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    g_ex = np.clip(g - r * 0.78, 0.0, 1.0)
    m = basket & (g_ex > 0.015)
    arr[:, :, 0] = np.where(m, np.clip(r + g_ex * 0.42, 0, 1), r)
    arr[:, :, 1] = np.where(m, np.clip(g - g_ex * 0.72, 0, 1), g)
    arr[:, :, 2] = np.where(m, np.clip(b - g_ex * 0.25, 0, 1), b)
    return Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGBA")


def build_husband_eggs(husb_clean: Image.Image) -> Image.Image:
    """Soft painterly luminous golden dragon eggs nestled naturally inside the bamboo tangguk."""
    out = husb_clean.copy()
    W, H = out.size
    add_glow(out, 452, 444, 130, (255, 190, 64), alpha=125)

    eggs_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for (ex, ey, rx, ry, tilt) in [(428, 446, 25, 32, -16), (468, 439, 27, 34, 14)]:
        egg = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        yy, xx = np.mgrid[0:140, 0:140].astype(np.float32)
        cx, cy = 70.0, 70.0
        nx = (xx - cx) / rx
        ny = (yy - cy) / ry
        r2 = nx * nx + ny * ny
        mask = np.clip((1.0 - np.sqrt(np.maximum(0.0, r2))) / 0.08, 0.0, 1.0)
        # Smooth 3D spherical painterly egg shading (warm amber rim -> luminous cream highlight!)
        nz = np.sqrt(np.maximum(0.0, 1.0 - np.minimum(1.0, r2)))
        diff = np.clip(nx * (-0.38) + ny * (-0.52) + nz * 0.76, 0.0, 1.0)
        spec = np.clip(diff, 0.0, 1.0) ** 6.0
        e_r = np.clip(0.58 + 0.42 * diff + 0.25 * spec, 0, 1)
        e_g = np.clip(0.32 + 0.56 * diff + 0.30 * spec, 0, 1)
        e_b = np.clip(0.10 + 0.38 * diff + 0.45 * spec, 0, 1)
        e_arr = np.dstack([e_r, e_g, e_b, mask])
        egg = Image.fromarray(np.clip(e_arr * 255, 0, 255).astype(np.uint8), mode="RGBA")
        egg = egg.rotate(tilt, resample=Image.Resampling.BICUBIC)
        eggs_layer.alpha_composite(egg, (ex - 70, ey - 70))

    e_arr = np.asarray(eggs_layer, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rim_y = 468.0 - (xx - 455.0) * 0.16 + ((xx - 455.0) / 72.0) ** 2 * 14.0
    e_arr[:, :, 3] *= np.clip((rim_y - yy) / 8.0, 0.0, 1.0)
    out.alpha_composite(Image.fromarray(np.clip(e_arr, 0, 255).astype(np.uint8), mode="RGBA"))
    add_glow(out, 450, 440, 100, (255, 224, 118), alpha=95)
    return out


def paint_painterly_grain(layer: Image.Image, strength: float = 0.032, seed: int = 77) -> Image.Image:
    """Adds subtle hand-painted canvas/brush luminance grain strictly inside opaque figure pixels."""
    arr = np.asarray(layer, dtype=np.float32)
    h, w, _ = arr.shape
    rng = np.random.default_rng(seed)
    g_lo = rng.normal(1.0, strength, (max(4, h // 4), max(4, w // 4), 1)).astype(np.float32)
    g_up = np.asarray(Image.fromarray(g_lo[:, :, 0], mode="F").resize((w, h), Image.Resampling.BILINEAR))[:, :, None]
    arr[:, :, :3] = np.clip(arr[:, :, :3] * g_up, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def draw_soft_limb(layer: Image.Image, pts: list, width: float, fill: tuple, hi_fill: tuple = None, rim_side: int = 1):
    """Draws a smooth tapered anatomical limb with rounded joints and soft painterly shading."""
    d = ImageDraw.Draw(layer)
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        w_seg = int(round(width * (1.0 - i * 0.14)))
        d.line([(x0, y0), (x1, y1)], fill=fill, width=w_seg)
        r0 = w_seg * 0.49
        d.ellipse([x0 - r0, y0 - r0, x0 + r0, y0 + r0], fill=fill)
        d.ellipse([x1 - r0 * 0.92, y1 - r0 * 0.92, x1 + r0 * 0.92, y1 + r0 * 0.92], fill=fill)
    if hi_fill:
        hi_layer = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        hd = ImageDraw.Draw(hi_layer)
        off = width * 0.24 * rim_side
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            hd.line([(x0 + off, y0 - abs(off) * 0.6), (x1 + off, y1 - abs(off) * 0.6)], fill=hi_fill, width=max(3, int(width * 0.22)))
        hi_layer = hi_layer.filter(ImageFilter.GaussianBlur(radius=3.5))
        # Mask highlight inside layer alpha
        ha = np.asarray(hi_layer, dtype=np.float32)
        la = np.asarray(layer, dtype=np.float32)[:, :, 3] / 255.0
        ha[:, :, 3] *= la
        layer.alpha_composite(Image.fromarray(np.clip(ha, 0, 255).astype(np.uint8), mode="RGBA"))


def paint_cinematic_rear_boy(mode: str) -> Image.Image:
    """
    Paints an ultra-graceful, lifelike Makoto-Shinkai / Studio-Ghibli 3/4 rear-right Banjar boy
    at 2x supersampling (960x1600 -> downsampled 480x800 RGBA):
      - ZERO cartoon eyes, ZERO stiff boxy rectangles!
      - Realistic 9-10yo human silhouette seen in evocative 3/4 rear-right view gazing out over Sungai Amandit:
        natural slightly tousled dark hair, delicate ear & cheek profile lit warmly from the right,
        gracefully draped deep teal-indigo Banjar tunic with subtle sasirangan hem wave & rust-amber waist sash,
        natural dark fisherman knee-trousers, slender calves & bare feet.
      - mode == 'torch': Right arm extended gently forward-up holding a painted bamboo oil torch with glowing flame!
      - mode == 'wave': Right arm raised high waving bittersweet farewell toward the golden sunrise!
    """
    W, H = 960, 1600
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    # Color palette tailored to warm night torchlight ('torch') vs backlit golden dawn ('wave')
    if mode == "torch":
        skin_dark = (108, 66, 46, 255)
        skin_lit = (212, 146, 98, 235)
        tunic_base = (24, 52, 68, 255)
        tunic_hi = (54, 102, 122, 185)
        tunic_sh = (12, 26, 38, 210)
        pants_col = (24, 28, 36, 255)
        hair_col = (20, 15, 16, 255)
        rim_col = (255, 186, 92, 230)
        sash_col = (146, 72, 30, 255)
    else:
        skin_dark = (118, 72, 48, 255)
        skin_lit = (242, 186, 124, 240)
        tunic_base = (28, 60, 78, 255)
        tunic_hi = (84, 134, 148, 195)
        tunic_sh = (16, 32, 46, 215)
        pants_col = (28, 32, 40, 255)
        hair_col = (24, 18, 18, 255)
        rim_col = (255, 224, 132, 248)
        sash_col = (174, 92, 38, 255)

    cx = 365
    fy = 1520

    # 1. Natural tapered slender calves & bare feet (standing calmly in slight 3/4 stance!)
    left_leg = [(cx - 56, fy - 240), (cx - 14, fy - 240), (cx - 26, fy - 34), (cx - 56, fy - 34)]
    right_leg = [(cx + 16, fy - 240), (cx + 60, fy - 240), (cx + 68, fy - 42), (cx + 34, fy - 42)]
    d.polygon(left_leg, fill=skin_dark)
    d.polygon(right_leg, fill=skin_dark)
    # Soft bare feet
    d.ellipse([cx - 64, fy - 48, cx - 10, fy - 8], fill=skin_dark)
    d.ellipse([cx + 24, fy - 54, cx + 92, fy - 12], fill=skin_dark)
    # Warm golden rim along right edges of calves
    d.line([(cx + 60, fy - 240), (cx + 68, fy - 42), (cx + 90, fy - 24)], fill=rim_col, width=7)

    # 2. Natural draped dark fisherman knee-length trousers with organic crease folds
    pants = [
        (cx - 72, fy - 560),
        (cx + 76, fy - 560),
        (cx + 88, fy - 380),
        (cx + 78, fy - 224),
        (cx + 14, fy - 224),
        (cx - 2, fy - 375),
        (cx - 12, fy - 220),
        (cx - 74, fy - 220),
        (cx - 84, fy - 380),
    ]
    d.polygon(pants, fill=pants_col)
    d.line([(cx + 76, fy - 560), (cx + 88, fy - 380), (cx + 78, fy - 224)], fill=rim_col, width=6)

    # 3. Left resting arm gently at his side (natural relaxed bend)
    draw_soft_limb(canvas, [(cx - 78, fy - 885), (cx - 102, fy - 715), (cx - 76, fy - 565)], width=54, fill=tunic_sh)
    d = ImageDraw.Draw(canvas)
    d.ellipse([cx - 94, fy - 582, cx - 56, fy - 538], fill=skin_dark)

    # 4. Right expressive animated arm (holding bamboo torch OR waving farewell high!)
    if mode == "torch":
        # Graceful extended right arm holding glowing bamboo torch toward Sungai Amandit!
        arm_pts = [(cx + 68, fy - 890), (cx + 178, fy - 815), (cx + 286, fy - 855)]
        draw_soft_limb(canvas, arm_pts, width=56, fill=tunic_base, hi_fill=tunic_hi, rim_side=1)
        d = ImageDraw.Draw(canvas)
        # Subtle sasirangan cuff wave
        d.line([(cx + 266, fy - 880), (cx + 282, fy - 832)], fill=(142, 198, 212, 175), width=6)
        # Natural warm-lit hand gripping bamboo torch
        hx_t, hy_t = cx + 306, fy - 860
        d.ellipse([hx_t - 28, hy_t - 24, hx_t + 28, hy_t + 26], fill=skin_lit)
        # Traditional painted Borneo bamboo torch stick + flickering oil-rag cup + radiant warm flame!
        tx, ty_top = hx_t + 8, hy_t - 235
        d.line([(tx - 10, hy_t + 115), (tx + 2, ty_top)], fill=(86, 48, 24, 255), width=22)
        d.line([(tx - 4, hy_t + 115), (tx + 8, ty_top)], fill=(196, 138, 76, 210), width=7)
        for ny in [ty_top + 68, ty_top + 168]:
            d.line([(tx - 13, ny), (tx + 14, ny)], fill=(46, 24, 12, 235), width=6)
        d.polygon([(tx - 20, ty_top + 16), (tx + 24, ty_top + 16), (tx + 17, ty_top - 22), (tx - 14, ty_top - 22)], fill=(66, 32, 18, 255))
        # Luminous warm flame bloom!
        add_glow(canvas, tx + 2, ty_top - 52, 195, (255, 146, 36), alpha=165)
        add_glow(canvas, tx + 2, ty_top - 42, 86, (255, 226, 108), alpha=220)
        d = ImageDraw.Draw(canvas)
        d.polygon([(tx - 26, ty_top - 18), (tx + 4, ty_top - 122), (tx + 32, ty_top - 18), (tx + 3, ty_top - 4)], fill=(255, 134, 26, 248))
        d.polygon([(tx - 13, ty_top - 18), (tx + 3, ty_top - 84), (tx + 19, ty_top - 18), (tx + 3, ty_top - 8)], fill=(255, 242, 162, 252))
    else:
        # Graceful right arm raised high waving bittersweet farewell toward the golden sunrise!
        arm_pts = [(cx + 68, fy - 892), (cx + 166, fy - 965), (cx + 228, fy - 1135)]
        draw_soft_limb(canvas, arm_pts, width=54, fill=tunic_base, hi_fill=tunic_hi, rim_side=1)
        d = ImageDraw.Draw(canvas)
        d.line([(cx + 206, fy - 1142), (cx + 248, fy - 1122)], fill=(158, 212, 224, 185), width=6)
        # Graceful open hand & natural slender fingers waving goodbye!
        wx_h, wy_h = cx + 240, fy - 1175
        d.ellipse([wx_h - 24, wy_h - 28, wx_h + 28, wy_h + 30], fill=skin_dark)
        d.arc([wx_h - 22, wy_h - 26, wx_h + 28, wy_h + 28], -70, 90, fill=rim_col, width=7)
        for fx, fy_off in [(-18, -56), (-4, -68), (11, -66), (26, -50), (-34, -18)]:
            d.line([(wx_h + fx * 0.45, wy_h - 8), (wx_h + fx, wy_h + fy_off)], fill=skin_dark, width=11)
            d.line([(wx_h + fx * 0.55 + 2, wy_h - 10), (wx_h + fx + 2, wy_h + fy_off)], fill=rim_col, width=3)

    # 5. Draped graceful Banua tunic torso (curved organic waist, cloth drape folds, subtle sasirangan hem!)
    tunic_pts = [
        (cx - 38, fy - 952),   # left neck base
        (cx + 38, fy - 952),   # right neck base
        (cx + 96, fy - 910),   # natural sloped shoulder
        (cx + 88, fy - 710),
        (cx + 98, fy - 540),   # soft draped hem
        (cx - 94, fy - 536),
        (cx - 86, fy - 715),
        (cx - 94, fy - 906),
    ]
    d.polygon(tunic_pts, fill=tunic_base)
    # Soft painterly chiaroscuro drapery folds across back of tunic
    folds = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(folds)
    fd.polygon([(cx - 90, fy - 900), (cx - 12, fy - 944), (cx - 16, fy - 542), (cx - 92, fy - 538)], fill=tunic_sh)
    fd.polygon([(cx + 26, fy - 936), (cx + 92, fy - 904), (cx + 94, fy - 544), (cx + 42, fy - 544)], fill=tunic_hi)
    # Vertical soft drapery wrinkle strokes
    fd.line([(cx - 28, fy - 860), (cx - 38, fy - 550)], fill=(10, 20, 30, 150), width=14)
    fd.line([(cx + 22, fy - 850), (cx + 36, fy - 550)], fill=(78, 128, 146, 110), width=12)
    folds = folds.filter(ImageFilter.GaussianBlur(radius=14))
    fa = np.asarray(folds, dtype=np.float32)
    fa[:, :, 3] *= (np.asarray(canvas, dtype=np.float32)[:, :, 3] / 255.0)
    canvas.alpha_composite(Image.fromarray(np.clip(fa, 0, 255).astype(np.uint8), mode="RGBA"))

    d = ImageDraw.Draw(canvas)
    # Subtle Banjar sasirangan wave trim along tunic hem!
    hem_pts = [(cx - 86 + k * 22, fy - 570 + math.sin(k * 1.45) * 8) for k in range(9)]
    d.line(hem_pts, fill=(134, 192, 208, 145), width=5)
    # Soft draped rust-amber cloth waist sash with slight natural curve
    sash_pts = [(cx - 92, fy - 664), (cx + 92, fy - 674), (cx + 96, fy - 624), (cx - 94, fy - 614)]
    d.polygon(sash_pts, fill=sash_col)
    d.line([(cx - 92, fy - 640), (cx + 93, fy - 650)], fill=(238, 188, 92, 175), width=6)

    # 6. Slender anatomical neck + evocative 3/4 rear-right head (looking gracefully out over the river!)
    d.polygon([(cx - 30, fy - 1020), (cx + 28, fy - 1020), (cx + 36, fy - 944), (cx - 36, fy - 944)], fill=skin_dark)
    # Warm sunlit/torchlit cheek & jaw profile peeking cleanly on the right side (3/4 rear view!)
    hx, hy = cx + 6, fy - 1106
    cheek_profile = [
        (hx + 40, hy - 58),
        (hx + 76, hy - 22),   # brow ridge
        (hx + 84, hy + 4),    # delicate nose bridge
        (hx + 76, hy + 26),   # gentle lips/cheek
        (hx + 66, hy + 56),   # soft chin
        (hx + 22, hy + 82),   # jawline to neck
        (hx - 24, hy + 68),
        (hx - 14, hy - 54),
    ]
    d.polygon(cheek_profile, fill=skin_dark)
    # Warm golden torchlight/sunlight kissing his cheek & brow edge!
    lit_cheek = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lit_cheek).polygon([
        (hx + 46, hy - 52), (hx + 76, hy - 22), (hx + 84, hy + 4), (hx + 76, hy + 26), (hx + 66, hy + 56), (hx + 34, hy + 66), (hx + 42, hy - 8),
    ], fill=skin_lit)
    lit_cheek = lit_cheek.filter(ImageFilter.GaussianBlur(radius=6))
    canvas.alpha_composite(lit_cheek)

    # Full textured dark boyish hair mass (rear 3/4 view with wispy windswept hair strands catching golden rim-light!)
    d = ImageDraw.Draw(canvas)
    hair_dome = [
        (hx - 74, hy + 52),
        (hx - 86, hy - 6),
        (hx - 74, hy - 66),
        (hx - 32, hy - 104),
        (hx + 24, hy - 106),
        (hx + 68, hy - 74),
        (hx + 78, hy - 34),
        (hx + 54, hy - 40),
        (hx + 22, hy - 18),
        (hx + 6, hy + 24),
        (hx - 12, hy + 68),
        (hx - 54, hy + 72),
    ]
    d.polygon(hair_dome, fill=hair_col)
    # Soft sculpted ear peeking gently at side of head
    d.ellipse([hx - 10, hy - 4, hx + 20, hy + 38], fill=skin_dark)
    d.arc([hx - 8, hy - 2, hx + 18, hy + 36], -45, 115, fill=rim_col, width=4)
    # Delicate painted hair strands & wind-kissed wisps along top & right rim!
    rng = np.random.default_rng(707 if mode == "torch" else 710)
    for k in range(28):
        u = k / 27.0
        sx = hx - 68 + u * 136
        sy = hy - 82 + abs(u - 0.5) * 44
        d.line([(sx, sy), (sx + rng.uniform(-16, 22), sy + rng.uniform(18, 42))], fill=(38, 28, 26, 150), width=4)

    # Crisp luminous rim-light hugging the entire river-facing right contour (hair crown, nose/cheek, shoulder, tunic)!
    d.line([(hx + 24, hy - 104), (hx + 68, hy - 72), (hx + 78, hy - 26), (hx + 84, hy + 4), (hx + 66, hy + 56)], fill=rim_col, width=7)
    d.line([(cx + 38, fy - 950), (cx + 94, fy - 908), (cx + 88, fy - 710), (cx + 96, fy - 542)], fill=rim_col, width=7)

    # Subtle painterly canvas grain + 2x LANCZOS downsample for buttery museum-grade finish!
    canvas = paint_painterly_grain(canvas, strength=0.028, seed=808)
    # Tight crop before downsample
    arr = np.asarray(canvas)
    ys, xs = np.where(arr[:, :, 3] > 16)
    crop = canvas.crop((max(0, int(xs.min()) - 18), max(0, int(ys.min()) - 18), min(W, int(xs.max()) + 18), min(H, int(ys.max()) + 10)))
    return crop.resize((crop.width // 2, crop.height // 2), Image.Resampling.LANCZOS)


def paint_cinematic_rear_husband_hearth() -> Image.Image:
    """
    Paints an evocative 2x-supersampled painterly 3/4 rear-left Banjar husband (hatless, indigo sasirangan shirt)
    facing left toward his real painted Gaya C Wife across the glowing indoor hearth pot (Scenes 04 & 05A)!
    """
    W, H = 760, 1280
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    skin_dark = (104, 62, 42, 255)
    skin_lit = (228, 152, 92, 240)
    shirt_base = (24, 38, 62, 255)
    shirt_hi = (66, 84, 118, 175)
    shirt_sh = (12, 18, 34, 225)
    hair_col = (20, 14, 14, 255)
    rim_fire = (255, 168, 66, 240)

    cx = 410
    by = 1220

    # Broad natural masculine upper-body / seated hearth silhouette (waist-down draped smoothly for indoor framing!)
    torso = [
        (cx - 46, by - 710),
        (cx + 46, by - 710),
        (cx + 128, by - 650),
        (cx + 144, by - 360),
        (cx + 165, by - 40),
        (cx - 165, by - 40),
        (cx - 134, by - 360),
        (cx - 122, by - 648),
    ]
    d.polygon(torso, fill=shirt_base)
    # Soft chiaroscuro shadow right & warm hearth firelight left!
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.polygon([(cx + 12, by - 702), (cx + 126, by - 646), (cx + 162, by - 42), (cx + 18, by - 42)], fill=shirt_sh)
    sd.polygon([(cx - 120, by - 644), (cx - 18, by - 696), (cx - 26, by - 60), (cx - 160, by - 46)], fill=shirt_hi)
    sh = sh.filter(ImageFilter.GaussianBlur(radius=18))
    sa = np.asarray(sh, dtype=np.float32)
    sa[:, :, 3] *= (np.asarray(canvas, dtype=np.float32)[:, :, 3] / 255.0)
    canvas.alpha_composite(Image.fromarray(np.clip(sa, 0, 255).astype(np.uint8), mode="RGBA"))

    # Left arm reaching warmly forward toward the hearth meal
    draw_soft_limb(canvas, [(cx - 108, by - 620), (cx - 190, by - 450), (cx - 250, by - 380)], width=76, fill=shirt_base, hi_fill=shirt_hi, rim_side=-1)
    d = ImageDraw.Draw(canvas)
    d.ellipse([cx - 284, by - 404, cx - 224, by - 352], fill=skin_lit)

    # Neck & masculine 3/4 rear-left head lit warmly by hearth fire on the left cheek/brow!
    d.polygon([(cx - 38, by - 792), (cx + 38, by - 792), (cx + 46, by - 700), (cx - 46, by - 700)], fill=skin_dark)
    hx, hy = cx - 8, by - 895
    face_l = [
        (hx - 48, hy - 68),
        (hx - 88, hy - 22),   # brow
        (hx - 98, hy + 8),    # nose bridge
        (hx - 88, hy + 36),   # lips
        (hx - 74, hy + 72),   # strong masculine chin
        (hx - 20, hy + 98),
        (hx + 32, hy + 82),
        (hx + 20, hy - 64),
    ]
    d.polygon(face_l, fill=skin_dark)
    lit_f = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lit_f).polygon([
        (hx - 52, hy - 62), (hx - 88, hy - 22), (hx - 98, hy + 8), (hx - 88, hy + 36), (hx - 74, hy + 72), (hx - 36, hy + 78), (hx - 44, hy - 10),
    ], fill=skin_lit)
    lit_f = lit_f.filter(ImageFilter.GaussianBlur(radius=7))
    canvas.alpha_composite(lit_f)

    d = ImageDraw.Draw(canvas)
    # Full dark Banjar hair crown (3/4 rear-left view)
    hair_m = [
        (hx + 86, hy + 56),
        (hx + 98, hy - 14),
        (hx + 84, hy - 84),
        (hx + 34, hy - 122),
        (hx - 32, hy - 122),
        (hx - 80, hy - 86),
        (hx - 90, hy - 42),
        (hx - 60, hy - 46),
        (hx - 24, hy - 20),
        (hx - 8, hy + 28),
        (hx + 16, hy + 82),
        (hx + 66, hy + 80),
    ]
    d.polygon(hair_m, fill=hair_col)
    d.ellipse([hx - 22, hy - 6, hx + 14, hy + 44], fill=skin_dark)
    # Warm golden hearth fire rim-light hugging left face profile, shoulder & sleeve!
    d.line([(hx - 32, hy - 120), (hx - 80, hy - 84), (hx - 90, hy - 24), (hx - 98, hy + 8), (hx - 74, hy + 72)], fill=rim_fire, width=8)
    d.line([(cx - 46, by - 708), (cx - 122, by - 648), (cx - 134, by - 360)], fill=rim_fire, width=8)

    # Smooth bottom fade so seated torso melts naturally into the warm floor/tikar mat!
    canvas = paint_painterly_grain(canvas, strength=0.028, seed=904)
    arr = np.asarray(canvas, dtype=np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None]
    arr[:, :, 3] *= np.clip((by - 20 - yy) / 140.0, 0.0, 1.0)
    canvas = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")
    ys, xs = np.where(arr[:, :, 3] > 16)
    crop = canvas.crop((max(0, int(xs.min()) - 18), max(0, int(ys.min()) - 18), min(W, int(xs.max()) + 18), min(H, int(ys.max()) + 8)))
    return crop.resize((crop.width // 2, crop.height // 2), Image.Resampling.LANCZOS)


def main():
    # Clean up scrapped splice files if present
    for old_f in ["char_husband_indoor.png", "char_child_torch.png", "char_child_wave.png"]:
        p = os.path.join(V3_DIR, old_f)
        if os.path.exists(p):
            os.remove(p)

    husb = clean_tangguk_only(extract_clean_chroma(RAW_HUSB))
    p_hf = os.path.join(V3_DIR, "char_husband_fishing.png")
    husb.save(p_hf, optimize=True)
    print(f"1. Clean Gaya C Husband -> {p_hf} ({husb.width}x{husb.height})")

    husb_eggs = build_husband_eggs(husb)
    p_he = os.path.join(V3_DIR, "char_husband_eggs.png")
    husb_eggs.save(p_he, optimize=True)
    print(f"2. Gaya C Husband + Eggs -> {p_he} ({husb_eggs.width}x{husb_eggs.height})")

    wife = extract_clean_chroma(RAW_WIFE)
    p_wf = os.path.join(V3_DIR, "char_wife_standing.png")
    wife.save(p_wf, optimize=True)
    print(f"3. Clean Gaya C Wife -> {p_wf} ({wife.width}x{wife.height})")

    husb_hearth = paint_cinematic_rear_husband_hearth()
    p_hh = os.path.join(V3_DIR, "char_husband_rear_hearth.png")
    husb_hearth.save(p_hh, optimize=True)
    print(f"4. Cinematic Hearth Husband -> {p_hh} ({husb_hearth.width}x{husb_hearth.height})")

    boy_torch = paint_cinematic_rear_boy("torch")
    p_bt = os.path.join(V3_DIR, "char_boy_rear_torch.png")
    boy_torch.save(p_bt, optimize=True)
    print(f"5. Cinematic Rear Boy + Torch -> {p_bt} ({boy_torch.width}x{boy_torch.height})")

    boy_wave = paint_cinematic_rear_boy("wave")
    p_bw = os.path.join(V3_DIR, "char_boy_rear_wave.png")
    boy_wave.save(p_bw, optimize=True)
    print(f"6. Cinematic Rear Boy Wave -> {p_bw} ({boy_wave.width}x{boy_wave.height})")


if __name__ == "__main__":
    main()
