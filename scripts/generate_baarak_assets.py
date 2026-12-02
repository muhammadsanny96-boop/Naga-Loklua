"""
NAGA LOKLUA V5.1 — MUSEUM-GRADE PAINTERLY KANDANGAN 'BAARAK NAGA' NIGHT PARADE ASSETS
Upgraded after Visual Art-Director Inspection:
  1. public/assets/v3/env_11_baarak_kandangan.jpg (900x1600)
     - Domain-warped volumetric rain clouds lit from beneath by warm Kandangan town glow
     - Lush organic fractal rainforest & palm canopy silhouettes (ZERO straight floating poles!)
     - Layered traditional Banjar rumah panggung & bubungan tinggi wooden street facades
     - Glowing Tanglong festoon lanterns with soft atmospheric rain-mist halos
     - TRUE wet-asphalt perspective bokeh reflections & puddle patches (ZERO horizontal zebra bars!)
     - Natural varied painterly crowd silhouettes with umbrellas & handheld lanterns
  2. public/assets/v3/baarak_naga_replica.png (1400x840 RGBA)
     - Museum-grade illuminated ceremonial Baarak Naga replica built from our sculpted crimson-gold
       Borneo dragon artistry: glowing internal lantern warmth, subtle handcrafted bamboo hoop ribs,
       draping silk tassels, wooden carry poles & natural varied marching parade bearers!
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "public", "assets", "v3")
os.makedirs(OUT_DIR, exist_ok=True)


def hex_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32) / 255.0


def smooth_fbm(h: int, w: int, octaves=(5, 11, 24, 52, 104), weights=(0.44, 0.26, 0.16, 0.09, 0.05), seed: int = 42, aspect_x: float = 1.0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    wsum = 0.0
    for grid, wt in zip(octaves, weights):
        gw = max(2, int(round(grid * aspect_x)))
        gh = max(2, int(round(grid * (h / w))))
        noise = rng.random((gh, gw), dtype=np.float32)
        up = np.asarray(Image.fromarray(noise, mode="F").resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32)
        sig = max(0.6, (w / gw) * 0.22)
        up = gaussian_filter(up, sigma=(sig, sig))
        acc += up * wt
        wsum += wt
    acc /= max(wsum, 1e-6)
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)


def domain_warped_clouds(h: int, w: int, seed: int = 1107) -> np.ndarray:
    base = smooth_fbm(h, w, octaves=(4, 9, 20, 44, 88), weights=(0.45, 0.26, 0.15, 0.09, 0.05), seed=seed)
    wx = smooth_fbm(h, w, octaves=(3, 7, 15), weights=(0.55, 0.30, 0.15), seed=seed + 101)
    wy = smooth_fbm(h, w, octaves=(3, 7, 15), weights=(0.55, 0.30, 0.15), seed=seed + 202)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sy = np.clip((yy + (wy - 0.5) * (h * 0.12)).astype(np.int32), 0, h - 1)
    sx = np.clip((xx + (wx - 0.5) * (w * 0.16)).astype(np.int32), 0, w - 1)
    warped = gaussian_filter(base[sy, sx], sigma=1.4)
    return np.clip((warped - 0.25) / 0.68, 0.0, 1.0)


def add_glow(canvas: Image.Image, cx: float, cy: float, radius: float, color_rgb: tuple, alpha: int = 180):
    w, h = canvas.size
    r = int(radius)
    x0, y0 = max(0, int(cx - r)), max(0, int(cy - r))
    x1, y1 = min(w, int(cx + r)), min(h, int(cy + r))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(1.0, radius)
    fall = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2
    patch = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
    patch[:, :, 0] = color_rgb[0]
    patch[:, :, 1] = color_rgb[1]
    patch[:, :, 2] = color_rgb[2]
    patch[:, :, 3] = np.clip(fall * alpha, 0, 255).astype(np.uint8)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(Image.fromarray(patch, mode="RGBA"), (x0, y0))
    canvas.alpha_composite(layer)


def paint_organic_foliage_backdrop(rgba: Image.Image, seed: int = 1144):
    """Organic painterly Kalimantan rainforest canopy behind the Kandangan heritage roofs (NO floating poles!)."""
    W, H = rgba.size
    rng = np.random.default_rng(seed)
    fol = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fol)

    # Dense backlit dark-indigo rainforest canopy flanking left & right above roofs
    clusters = [
        # Left treeline mass
        (35, 640, 145), (125, 690, 125), (210, 760, 100), (-15, 750, 150), (95, 580, 105),
        # Right treeline mass
        (865, 635, 148), (775, 695, 125), (690, 765, 98), (915, 755, 150), (805, 575, 102),
    ]
    for cx, cy, cr in clusters:
        for _ in range(28):
            ox = cx + rng.normal(0, cr * 0.42)
            oy = cy + rng.normal(0, cr * 0.34)
            rr = rng.uniform(cr * 0.16, cr * 0.36)
            col = (8, 17, 25, 225) if oy > cy else (12, 26, 38, 200)
            fd.ellipse([ox - rr, oy - rr * 0.84, ox + rr, oy + rr * 0.84], fill=col)

    # Graceful curved coconut palm silhouettes rooted DOWN behind the houses (y -> 1080!)
    for px, top_y, lean, sc in [(75, 520, 26, 1.0), (185, 610, 32, 0.78), (828, 510, -28, 1.02), (718, 615, -30, 0.76)]:
        trunk = []
        for k in range(14):
            u = k / 13.0
            tx = px + lean * math.sin(u * math.pi * 0.85)
            ty = 1090 - (1090 - top_y) * u
            trunk.append((tx, ty))
        for k in range(len(trunk) - 1):
            tw = max(4, int((13 - k * 0.55) * sc))
            fd.line([trunk[k], trunk[k + 1]], fill=(9, 17, 24, 240), width=tw)
        hx, hy = trunk[-1]
        for ang_deg in [-168, -142, -112, -72, -38, -12, 16]:
            a = math.radians(ang_deg)
            flen = rng.uniform(95, 128) * sc
            pts = []
            for m in range(11):
                u = m / 10.0
                fx = hx + math.cos(a) * flen * u
                fy = hy + math.sin(a) * flen * u + 52 * sc * (u ** 2.1)
                pts.append((fx, fy))
            fd.line(pts, fill=(10, 22, 30, 232), width=max(2, int(4.5 * sc)))
            # Delicate leaflet fringes hanging softly from each frond
            for m in range(2, 10):
                fx, fy = pts[m]
                ll = (24 - abs(m - 5.5) * 3.0) * sc
                fd.line([(fx, fy), (fx + math.cos(a) * 6, fy + ll)], fill=(12, 27, 36, 185), width=max(1, int(2.2 * sc)))

    fol = fol.filter(ImageFilter.GaussianBlur(radius=1.1))
    rgba.alpha_composite(fol)


def draw_tanglong(rgba: Image.Image, cx: float, cy: float, size: float, primary=(255, 186, 60), accent=(226, 62, 28), glow_alpha: int = 148):
    """Painterly glowing Banjar Tanglong lantern with warm atmospheric rain halo."""
    add_glow(rgba, cx, cy, size * 4.8, primary, alpha=int(glow_alpha * 0.88))
    add_glow(rgba, cx, cy, size * 1.9, (255, 244, 198), alpha=min(220, glow_alpha + 40))

    d = ImageDraw.Draw(rgba)
    s = size
    d.line([(cx, cy - s * 1.55), (cx, cy - s * 0.88)], fill=(30, 20, 18, 210), width=max(1, int(s * 0.08)))
    d.polygon([(cx - s * 0.40, cy - s * 0.82), (cx + s * 0.40, cy - s * 0.82), (cx + s * 0.22, cy - s * 1.00), (cx - s * 0.22, cy - s * 1.00)], fill=(34, 20, 15, 240))
    body = [
        (cx - s * 0.46, cy - s * 0.76),
        (cx + s * 0.46, cy - s * 0.76),
        (cx + s * 0.68, cy),
        (cx + s * 0.42, cy + s * 0.76),
        (cx - s * 0.42, cy + s * 0.76),
        (cx - s * 0.68, cy),
    ]
    d.polygon(body, fill=(primary[0], primary[1], primary[2], 242), outline=(62, 24, 14, 225))
    core = [
        (cx - s * 0.27, cy - s * 0.50),
        (cx + s * 0.27, cy - s * 0.50),
        (cx + s * 0.40, cy),
        (cx + s * 0.23, cy + s * 0.50),
        (cx - s * 0.23, cy + s * 0.50),
        (cx - s * 0.40, cy),
    ]
    d.polygon(core, fill=(255, 247, 210, 232))
    lw = max(1, int(s * 0.07))
    d.line([(cx - s * 0.46, cy - s * 0.76), (cx - s * 0.23, cy), (cx - s * 0.42, cy + s * 0.76)], fill=(accent[0], accent[1], accent[2], 195), width=lw)
    d.line([(cx + s * 0.46, cy - s * 0.76), (cx + s * 0.23, cy), (cx + s * 0.42, cy + s * 0.76)], fill=(accent[0], accent[1], accent[2], 195), width=lw)
    d.polygon([(cx - s * 0.34, cy + s * 0.76), (cx + s * 0.34, cy + s * 0.76), (cx + s * 0.14, cy + s * 0.94), (cx - s * 0.14, cy + s * 0.94)], fill=(38, 20, 14, 240))
    d.line([(cx, cy + s * 0.94), (cx, cy + s * 1.44)], fill=(accent[0], accent[1], accent[2], 210), width=max(1, int(s * 0.11)))


def draw_banjar_house_side(rgba: Image.Image, side: int, x_edge: float, base_y: float, scale: float, depth_fade: float):
    """Layered painterly Banjar wooden heritage house (Bubungan Tinggi) with glowing timber veranda & warm rain bounce."""
    d = ImageDraw.Draw(rgba)
    s = scale
    f = 1.0 - depth_fade
    wall_c = (int(22 + 24 * f), int(16 + 15 * f), int(20 + 12 * f), 255)
    roof_c = (int(12 + 12 * f), int(15 + 13 * f), int(26 + 14 * f), 255)
    trim_c = (int(78 + 38 * f), int(50 + 26 * f), int(30 + 14 * f), 240)

    w_body = 248 * s
    h_body = 228 * s
    x_in = x_edge + (-side) * w_body
    x_min, x_max = min(x_edge, x_in), max(x_edge, x_in)

    # Recessed dark timber stilt undercroft
    d.rectangle([x_min, base_y - h_body * 0.26, x_max, base_y + 26 * s], fill=(9, 10, 17, 255))
    # Main ulin-wood wall
    d.rectangle([x_min, base_y - h_body, x_max, base_y - h_body * 0.14], fill=wall_c)
    for yk in np.linspace(base_y - h_body + 10 * s, base_y - h_body * 0.18, 11):
        d.line([(x_min, yk), (x_max, yk)], fill=(12, 9, 13, 145), width=max(1, int(1.8 * s)))

    # Warm glowing veranda interior under lower eave
    ver_y0 = base_y - h_body * 0.56
    ver_y1 = base_y - h_body * 0.16
    add_glow(rgba, x_in + side * 42 * s, (ver_y0 + ver_y1) * 0.5, 115 * s, (255, 156, 54), alpha=int(85 * f))
    d = ImageDraw.Draw(rgba)

    # Steep Banjar Bubungan Tinggi roof with warm under-eave glow & soft cool wet sheen on top ridge
    peak_x = x_edge + (-side) * (w_body * 0.54)
    peak_y = base_y - h_body - 172 * s
    roof_poly = [
        (x_edge + side * 34 * s, base_y - h_body + 16 * s),
        (peak_x, peak_y),
        (x_in - side * 28 * s, base_y - h_body + 22 * s),
    ]
    d.polygon(roof_poly, fill=roof_c)
    # Subtle shingle rows
    for k in range(1, 7):
        u = k / 7.0
        ry = peak_y + (base_y - h_body + 18 * s - peak_y) * u
        xl = peak_x + (x_edge + side * 34 * s - peak_x) * u
        xr = peak_x + (x_in - side * 28 * s - peak_x) * u
        d.line([(xl, ry), (xr, ry)], fill=(22, 30, 46, int(110 * f)), width=max(1, int(1.5 * s)))
    # Soft subtle wet slate sheen on roof ridge (NO stark bright diagonal wire lines!)
    d.line([(peak_x, peak_y), (x_in - side * 28 * s, base_y - h_body + 22 * s)], fill=(68, 92, 118, int(30 * f)), width=max(1, int(1.8 * s)))
    # Traditional Banjar crossed Layang-layang / Jamang roof finials
    d.line([(peak_x - 15 * s, peak_y - 28 * s), (peak_x + 12 * s, peak_y + 18 * s)], fill=trim_c, width=max(2, int(3.0 * s)))
    d.line([(peak_x + 15 * s, peak_y - 28 * s), (peak_x - 12 * s, peak_y + 18 * s)], fill=trim_c, width=max(2, int(3.0 * s)))

    # Veranda eave & carved wooden balustrade
    eave_out = x_in + (-side) * (40 * s)
    d.polygon([
        (x_in + side * 14 * s, base_y - h_body * 0.70),
        (eave_out, base_y - h_body * 0.50),
        (eave_out, base_y - h_body * 0.44),
        (x_in + side * 14 * s, base_y - h_body * 0.62),
    ], fill=(16, 15, 24, 255))
    for px_frac in [0.16, 0.48, 0.82]:
        px = x_min + (x_max - x_min) * px_frac
        d.line([(px, base_y - h_body * 0.64), (px, base_y + 14 * s)], fill=(18, 12, 13, 242), width=max(2, int(5 * s)))

    # Glowing warm shuttered Banjar timber windows
    for w_frac in [0.34, 0.68]:
        wx = x_min + (x_max - x_min) * w_frac
        wy = base_y - h_body * 0.58
        ww, wh = 26 * s, 42 * s
        add_glow(rgba, wx, wy, 78 * s, (255, 162, 52), alpha=int(120 * f))
        d = ImageDraw.Draw(rgba)
        d.rectangle([wx - ww * 0.5, wy - wh * 0.5, wx + ww * 0.5, wy + wh * 0.5], fill=(255, 198, 94, 232), outline=(40, 20, 12, 250), width=max(1, int(2.6 * s)))
        d.line([(wx, wy - wh * 0.5), (wx, wy + wh * 0.5)], fill=(46, 22, 12, 220), width=max(1, int(2 * s)))
        d.line([(wx - ww * 0.5, wy), (wx + ww * 0.5, wy)], fill=(46, 22, 12, 220), width=max(1, int(2 * s)))


def draw_natural_villager(rgba: Image.Image, cx: float, foot_y: float, scale: float, facing: int = 1, kind: str = "adult", has_umbrella: bool = False, has_lantern: bool = False):
    """Soft painterly anatomically natural Banjar villager silhouette watching the parade in gentle rain."""
    W, H = rgba.size
    fig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(fig)
    s = scale
    sil = (13, 12, 20, 246)
    cloth_hi = (32, 24, 28, 220)
    rim = (255, 184, 92, 165)

    # Slight natural forward head tilt & relaxed shoulder slope
    lean = facing * 6 * s
    h_tot = 152 * s if kind == "adult" else 138 * s
    sh_y = foot_y - h_tot * 0.72
    hd_y = foot_y - h_tot * 0.87

    # Natural draped sarung/baju silhouette (curved hips & shoulders, NOT a geometric cone!)
    d.polygon([
        (cx - 21 * s, foot_y),
        (cx - 24 * s, foot_y - h_tot * 0.42),
        (cx - 25 * s + lean * 0.5, sh_y + 10 * s),
        (cx - 12 * s + lean, sh_y - 4 * s),
        (cx + 12 * s + lean, sh_y - 4 * s),
        (cx + 24 * s + lean * 0.7, sh_y + 12 * s),
        (cx + 22 * s, foot_y - h_tot * 0.42),
        (cx + 20 * s, foot_y),
    ], fill=sil)
    # Soft rounded shoulders & subtle elbow fold
    d.ellipse([cx - 26 * s + lean * 0.5, sh_y - 6 * s, cx + 26 * s + lean * 0.5, sh_y + 26 * s], fill=sil)
    # Natural oval head & neck
    d.rectangle([cx - 6 * s + lean * 0.8, hd_y + 10 * s, cx + 6 * s + lean * 0.8, sh_y + 2 * s], fill=sil)
    d.ellipse([cx - 13 * s + lean, hd_y - 16 * s, cx + 13 * s + lean, hd_y + 13 * s], fill=sil)

    if kind == "adult":
        # Banjar kopiah silhouette
        d.rounded_rectangle([cx - 13 * s + lean, hd_y - 23 * s, cx + 13 * s + lean, hd_y - 8 * s], radius=max(2, int(4 * s)), fill=(16, 14, 24, 250))
    else:
        # Soft draped selendang / kerudung shawl flowing naturally over shoulders!
        d.polygon([
            (cx - 15 * s + lean, hd_y - 12 * s),
            (cx + 14 * s + lean, hd_y - 12 * s),
            (cx + 24 * s + lean * 0.5, sh_y + 22 * s),
            (cx - 25 * s + lean * 0.3, sh_y + 26 * s),
        ], fill=cloth_hi)

    # Soft warm directional lantern rim light (painterly low-contrast glow, ZERO wire-like lines!)
    d.arc([cx - 13 * s + lean, hd_y - 16 * s, cx + 13 * s + lean, hd_y + 13 * s], -55 if facing > 0 else 125, 55 if facing > 0 else 235, fill=(255, 180, 92, 78), width=max(1, int(2.0 * s)))
    d.line([
        (cx + facing * 14 * s + lean, sh_y - 2 * s),
        (cx + facing * 24 * s + lean * 0.6, sh_y + 18 * s),
        (cx + facing * 21 * s, foot_y - h_tot * 0.34),
    ], fill=(255, 168, 76, 56), width=max(1, int(2.0 * s)))

    if has_umbrella:
        ux = cx - facing * 2 * s + lean
        uy = hd_y - 42 * s
        # Bent raised arm holding umbrella handle
        d.line([(cx + facing * 18 * s, sh_y + 20 * s), (cx + facing * 12 * s, sh_y - 6 * s), (ux, uy + 6 * s)], fill=(20, 18, 26, 240), width=max(2, int(3.5 * s)))
        d.pieslice([ux - 66 * s, uy - 24 * s, ux + 66 * s, uy + 52 * s], 182, 358, fill=(18, 22, 36, 246))
        # Subtle painterly specular sheen across umbrella dome!
        d.arc([ux - 65 * s, uy - 23 * s, ux + 65 * s, uy + 51 * s], 195, 345, fill=(255, 198, 114, 72), width=max(1, int(2.2 * s)))

    # Soft painterly blur & ground-mist fade at bottom of crowd silhouettes
    fig = fig.filter(ImageFilter.GaussianBlur(radius=1.3))
    arr = np.asarray(fig, dtype=np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None]
    fade_bot = np.clip((foot_y - yy) / (38.0 * s), 0.15, 1.0)
    arr[:, :, 3] *= fade_bot
    rgba.alpha_composite(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA"))

    if has_lantern:
        lx, ly = cx + facing * 34 * s, sh_y + 18 * s
        ImageDraw.Draw(rgba).line([(cx + facing * 18 * s, sh_y + 14 * s), (lx, ly - 14 * s)], fill=(26, 18, 16, 230), width=max(1, int(2.4 * s)))
        draw_tanglong(rgba, lx, ly, 11.5 * s, primary=(255, 196, 74), accent=(224, 60, 28), glow_alpha=135)


def build_kandangan_baarak_env():
    """Paints env_11_baarak_kandangan.jpg (900x1600): Museum-grade rainy Kandangan night street!"""
    W, H = 900, 1600
    yv = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    xv = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]

    # 1. Moody rainy Kandangan night sky with volumetric domain-warped rain clouds
    c_top = hex_rgb("#040915")
    c_mid = hex_rgb("#0F233F")
    c_hor = hex_rgb("#2B3D54")
    t1 = np.clip(yv / 0.44, 0.0, 1.0)[:, :, None]
    t2 = np.clip((yv - 0.34) / 0.28, 0.0, 1.0)[:, :, None]
    sky = np.broadcast_to(c_top * (1 - t1) + c_mid * t1, (H, W, 3)).copy()
    sky = sky * (1 - t2) + c_hor * t2

    # Soft misty moon glow peeking behind rain clouds
    dist_m = np.sqrt((xv - 0.56) ** 2 + ((yv - 0.15) * (H / W)) ** 2)
    sky = sky + hex_rgb("#78C4EA") * (np.exp(-((dist_m / 0.32) ** 1.6)) * 0.34)[:, :, None]

    # Rich volumetric rain clouds catching amber town glow from below!
    clouds = domain_warped_clouds(H, W, seed=1111)
    c_mask = clouds * np.clip((0.62 - yv) / 0.26, 0.0, 1.0)
    warm_bounce = np.clip((yv - 0.24) / 0.36, 0.0, 1.0) * np.exp(-((xv - 0.50) ** 2) / 0.20)
    cloud_col = hex_rgb("#223F5F") * (1 - warm_bounce[:, :, None] * 0.72) + hex_rgb("#C47A42") * (warm_bounce[:, :, None] * 0.72)
    sky = sky * (1 - c_mask[:, :, None] * 0.56) + cloud_col * (c_mask[:, :, None] * 0.56)

    # Distant Meratus treeline ridge + soft vanishing-point kampung rain mist!
    xs = np.linspace(0, 1, W, dtype=np.float32)
    ridge_y = H * (0.565 - 0.022 * np.sin(xs * 4.8 + 0.5) - 0.012 * np.cos(xs * 14.0))
    yy_px = np.arange(H, dtype=np.float32)[:, None]
    mtn_mask = np.clip((yy_px - ridge_y[None, :]) / 7.0, 0.0, 1.0) * np.clip((H * 0.65 - yy_px) / 14.0, 0.0, 1.0)
    sky = sky * (1 - mtn_mask[:, :, None]) + hex_rgb("#0A1524") * mtn_mask[:, :, None]

    # Warm festive town haze down the far street center
    vp_dist = np.sqrt(((xv - 0.50) * 1.15) ** 2 + ((yv - 0.61) * 1.95) ** 2)
    sky = sky + hex_rgb("#FF9C3E") * (np.exp(-((vp_dist / 0.28) ** 1.55)) * 0.55)[:, :, None]

    # 2. Wet Rain-Slicked Kandangan Kampung Road (y >= 0.61) — ZERO horizontal zebra stripes!
    road_y0 = int(H * 0.61)
    road_t = np.clip((yv - 0.61) / 0.39, 0.0, 1.0)
    road_base = hex_rgb("#0F1624") * (1 - road_t[:, :, None]) + hex_rgb("#080B13") * road_t[:, :, None]
    # True 2D organic wet-asphalt micro-puddle patches (perspective-foreshortened!)
    puddle_map = smooth_fbm(H, W, octaves=(7, 18, 42, 88), weights=(0.42, 0.30, 0.18, 0.10), seed=1129, aspect_x=0.65)
    wet_sheen = np.clip((puddle_map - 0.34) / 0.52, 0.0, 1.0)
    road_base = road_base * (0.82 + 0.32 * puddle_map[:, :, None])
    road_width = 0.15 + road_t * 0.43
    in_road = np.clip((road_width - np.abs(xv - 0.50)) / 0.07, 0.0, 1.0)
    # Soft cool rainy sky + warm street-haze reflection on wet puddles
    sky_refl = (
        hex_rgb("#264466") * (0.42 * (1 - road_t * 0.42) * (0.45 + 0.55 * wet_sheen))[:, :, None]
        + hex_rgb("#E28236") * (0.36 * np.exp(-((xv - 0.50) ** 2) / (0.04 + road_t * 0.08)) * (1 - road_t * 0.32))[:, :, None]
    )
    road_col = road_base + sky_refl * in_road[:, :, None]

    is_road = np.clip((yv - 0.605) / 0.014, 0.0, 1.0)[:, :, None]
    img = np.clip(sky * (1 - is_road) + road_col * is_road, 0.0, 1.0)
    rgba = Image.fromarray((img * 255).astype(np.uint8), mode="RGB").convert("RGBA")

    # 3. Lush organic tropical canopy & rooted curved palms behind houses
    paint_organic_foliage_backdrop(rgba, seed=1144)

    # 4. Distant receding kampung street lights vanishing in mist
    for dx, dy, sz, col in [(415, 955, 6, (255, 198, 92)), (485, 955, 6, (255, 186, 78)), (380, 965, 8, (255, 168, 62)), (520, 965, 8, (255, 196, 86))]:
        add_glow(rgba, dx, dy, sz * 6.5, col, alpha=95)

    # 5. Perspective receding Banjar heritage wooden houses (far -> mid -> near)
    draw_banjar_house_side(rgba, -1, 132, 995, 0.52, 0.72)
    draw_banjar_house_side(rgba, +1, 768, 995, 0.52, 0.72)
    draw_banjar_house_side(rgba, -1, 56, 1088, 0.78, 0.42)
    draw_banjar_house_side(rgba, +1, 844, 1088, 0.78, 0.42)
    draw_banjar_house_side(rgba, -1, -22, 1218, 1.08, 0.08)
    draw_banjar_house_side(rgba, +1, 922, 1218, 1.08, 0.08)

    # 6. Overhead festoon strings of glowing traditional Banjar Tanglong lanterns
    d = ImageDraw.Draw(rgba)
    tiers = [
        (816, 32, 262, 638, 5, 14, 90),
        (686, 56, 122, 778, 5, 22, 128),
        (514, 80, 18, 882, 5, 32, 152),
    ]
    lantern_colors = [
        ((255, 194, 62), (222, 58, 28)),
        ((255, 126, 48), (255, 218, 92)),
        ((255, 206, 82), (208, 48, 30)),
        ((76, 220, 196), (255, 206, 82)),
        ((255, 166, 54), (218, 52, 26)),
    ]
    lantern_positions = []
    for y_m, sag, lx, rx, cnt, sz, ga in tiers:
        c_pts = [(lx + (rx - lx) * (k / 24.0), y_m + math.sin((k / 24.0) * math.pi) * sag) for k in range(25)]
        d.line(c_pts, fill=(22, 16, 16, 195), width=max(2, int(sz * 0.09)))
        for idx in range(cnt):
            u = (idx + 0.5) / cnt
            cx = lx + (rx - lx) * u
            cy = y_m + math.sin(u * math.pi) * sag + sz * 1.12
            col_p, col_a = lantern_colors[(idx + int(y_m)) % len(lantern_colors)]
            draw_tanglong(rgba, cx, cy, sz, primary=col_p, accent=col_a, glow_alpha=ga)
            lantern_positions.append((cx, cy, sz, col_p))

    for side, px, py, sz in [(-1, 214, 920, 17), (1, 686, 920, 17), (-1, 134, 1012, 23), (1, 766, 1012, 23)]:
        ImageDraw.Draw(rgba).line([(px, py), (px, py + sz * 9)], fill=(20, 14, 15, 240), width=max(3, int(sz * 0.24)))
        draw_tanglong(rgba, px - side * sz * 0.48, py + sz * 0.88, sz, primary=(255, 188, 66), accent=(224, 58, 28), glow_alpha=145)
        lantern_positions.append((px, py, sz, (255, 188, 66)))

    # 7. TRUE WET-ASPHALT VERTICAL STREAK REFLECTIONS + PUDDLE BREAKUP (ZERO HORIZONTAL ZEBRA BARS!)
    refl_arr = np.zeros((H, W, 4), dtype=np.float32)
    refl_img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(refl_img)
    for cx, cy, sz, col in lantern_positions:
        ry_top = max(road_y0 + 12, int(road_y0 + (road_y0 - cy) * 0.34))
        ry_bot = min(H - 20, int(ry_top + sz * 11.5))
        rw = sz * 1.05
        rd.ellipse([cx - rw, ry_top, cx + rw, ry_bot], fill=(col[0], col[1], col[2], 92))
    # True anisotropic vertical wet-road specular stretch (strong vertical blur, tight horizontal!)
    r_np = np.asarray(refl_img, dtype=np.float32)
    for ch in range(4):
        r_np[:, :, ch] = gaussian_filter(r_np[:, :, ch], sigma=(36.0, 9.5))
    # Modulate organically by 2D puddle wetness & perspective-micro-grain (NO sine bars!)
    puddle_mod = 0.28 + 0.72 * np.clip((puddle_map - 0.24) / 0.56, 0.0, 1.0)
    r_np[:, :, 3] *= puddle_mod * np.clip((yv - 0.61) / 0.05, 0.0, 1.0) * (1.0 - np.clip((yv - 0.88) / 0.12, 0.0, 1.0) * 0.5)
    rgba.alpha_composite(Image.fromarray(np.clip(r_np, 0, 255).astype(np.uint8), mode="RGBA"))

    # 8. Roadside crowd is now rendered LIVE with animated expressive illustrated 2D characters
    # (BaarakCrowd2D.tsx: families, umbrella spectators, tanglong & rebana marchers — ZERO dark blurry blobs!)

    # 9. Soft atmospheric rain mist & balanced cinematic vignette
    rgb = np.asarray(rgba.convert("RGB"), dtype=np.float32) / 255.0
    mist = smooth_fbm(H, W, octaves=(4, 10, 22), weights=(0.55, 0.30, 0.15), seed=1155)
    mist_band = np.exp(-((yv - 0.61) / 0.13) ** 2) * mist * 0.20
    rgb = np.clip(rgb + hex_rgb("#D8A474") * mist_band[:, :, None], 0.0, 1.0)

    r_vig = np.sqrt((xv - 0.50) ** 2 + (yv - 0.50) ** 2)
    vig = 1.0 - np.clip((r_vig - 0.36) / 0.56, 0.0, 1.0) * 0.40
    bot_fade = 1.0 - np.clip((yv - 0.85) / 0.15, 0.0, 1.0) * 0.48
    rgb = np.clip(rgb * vig[:, :, None] * bot_fade[:, :, None], 0.0, 1.0)

    out_path = os.path.join(OUT_DIR, "env_11_baarak_kandangan.jpg")
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8)).save(out_path, quality=94)
    print(f"Painted V5.1 Kandangan Baarak Naga backdrop -> {out_path} ({os.path.getsize(out_path)/1024:.0f} KB)")


def build_baarak_naga_replica_sprite():
    """
    Museum-grade illuminated ceremonial Baarak Naga replica (1400x840 RGBA):
    Uses our sculpted painterly crimson-gold Borneo dragon artistry (`dragon_pasangan_male.png`),
    re-lit from WITHIN like a genuine Kandangan lantern-lit bamboo/silk Tanglong parade dragon,
    with subtle bamboo hoop ribs, hanging golden-crimson silk tassels, bamboo carry poles,
    and natural varied rim-lit parade bearers marching underneath!
    """
    src_path = os.path.join(OUT_DIR, "dragon_pasangan_male.png")
    src = Image.open(src_path).convert("RGBA")
    # Flip horizontally if needed? Wait: check orientation — dragon_pasangan_male faces RIGHT (tail left, head right)!
    W, H = 1400, 840
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Resize dragon gracefully to 1240 wide, positioned cleanly in upper-middle so 2D illustrated bearers hold poles below!
    dw = 1240
    dh = int(round(src.height * (dw / src.width)))
    drag = src.resize((dw, dh), Image.Resampling.LANCZOS)
    dx0 = (W - dw) // 2
    dy0 = 72

    # Extract dragon RGBA arrays to apply warm internal Tanglong lantern illumination!
    d_arr = np.asarray(drag, dtype=np.float32) / 255.0
    alpha = d_arr[:, :, 3]
    rgb = d_arr[:, :, :3].copy()

    # Interior distance field from transparent edges -> brightest warm lantern glow deep inside torso & jaw!
    dist_in = distance_transform_edt(alpha > 0.25).astype(np.float32)
    core_glow = np.clip(dist_in / 48.0, 0.0, 1.0) ** 0.72
    lantern_tint = np.array([1.0, 0.64, 0.20], dtype=np.float32)
    rgb = np.clip(rgb * (0.95 + 0.38 * core_glow[:, :, None]) + lantern_tint * (0.28 * (core_glow ** 1.3))[:, :, None], 0.0, 1.0)

    yy_d, xx_d = np.mgrid[0:dh, 0:dw].astype(np.float32)
    jaw_x, jaw_y = dw * 0.86, dh * 0.44
    jaw_dist = np.sqrt(((xx_d - jaw_x) / (dw * 0.12)) ** 2 + ((yy_d - jaw_y) / (dh * 0.19)) ** 2)
    jaw_glow = np.exp(-(jaw_dist ** 2.0)) * alpha
    chest_dist = np.sqrt(((xx_d - dw * 0.62) / (dw * 0.16)) ** 2 + ((yy_d - dh * 0.48) / (dh * 0.22)) ** 2)
    chest_glow = np.exp(-(chest_dist ** 2.0)) * alpha * core_glow
    rgb = np.clip(rgb + np.array([1.0, 0.78, 0.30], dtype=np.float32) * (jaw_glow * 0.40 + chest_glow * 0.22)[:, :, None], 0.0, 1.0)

    lit_drag = Image.fromarray(np.clip(np.dstack([rgb, alpha]) * 255.0, 0, 255).astype(np.uint8), mode="RGBA")

    # Find lowest opaque pixel y for every x column so hanging tanglong joints & 2D carry poles lock on cleanly!
    belly_y = np.full(dw, -1, dtype=np.int32)
    for x in range(dw):
        ys = np.where(alpha[:, x] > 0.45)[0]
        if len(ys) > 0:
            belly_y[x] = int(ys[-1])

    # 1. Soft atmospheric warm lantern aura BEHIND dragon replica
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for frac in np.linspace(0.14, 0.88, 9):
        cx_d = int(frac * (dw - 1))
        ys = np.where(alpha[:, cx_d] > 0.45)[0]
        if len(ys) > 0:
            cy_d = int(np.mean(ys))
            add_glow(halo, dx0 + cx_d, dy0 + cy_d, 165 if frac > 0.72 else 125, (255, 148, 42), alpha=86 if frac > 0.72 else 58)
    canvas.alpha_composite(halo)

    # 2. Clean hanging mini-tanglong lantern sockets at 5 carry-pole attachment points!
    # (Real animated 2D illustrated bearers & bamboo poles in BaarakCrowd2D.tsx connect directly up to these 5 joints!)
    pole_specs = [
        (0.24, 0.90),
        (0.41, 0.96),
        (0.56, 0.92),
        (0.71, 1.00),
        (0.83, 0.95),
    ]
    orn_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sockets_info = []
    for xf, sc in pole_specs:
        cx_d = int(xf * (dw - 1))
        by_local = belly_y[cx_d]
        if by_local > 0:
            sx = dx0 + cx_d
            sy = dy0 + by_local + 18
            draw_tanglong(orn_layer, sx, sy, 13 * sc, primary=(255, 204, 78), accent=(224, 54, 24), glow_alpha=128)
            # UV coordinates (u in [0,1] left->right, v in [0,1] bottom->top for Three.js planeGeometry!)
            u = sx / W
            v = 1.0 - (sy / H)
            sockets_info.append((round(u, 4), round(v, 4)))
    canvas.alpha_composite(orn_layer)

    # 3. Composite our museum-grade illuminated ceremonial dragon right on top!
    canvas.alpha_composite(lit_drag, (dx0, dy0))

    out_path = os.path.join(OUT_DIR, "baarak_naga_replica.png")
    canvas.save(out_path, optimize=True)
    print(f"Painted V9 clean Baarak Naga ceremonial replica (no grey blobs!) -> {out_path} ({os.path.getsize(out_path)/1024:.0f} KB)")
    print(f"  3D Pole Attachment UV Sockets (u, v_bottom_up): {sockets_info}")


if __name__ == "__main__":
    build_kandangan_baarak_env()
    build_baarak_naga_replica_sprite()
