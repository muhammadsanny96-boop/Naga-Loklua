"""
NAGA LOKLUA V3.1 — STUDIO PAINTERLY MATTE ENVIRONMENT GENERATOR
Upgraded after Visual Inspection:
  - ZERO bicubic cloud ringing (smooth bilinear+Gaussian multi-octave domain-warped fBM clouds)
  - ZERO oval blob trees (true high-res organic fractal rainforest canopy with dappled light & tapered banyan trunks)
  - ZERO water blotches (silky horizontal 9:1 rippled specular reflections matching Makoto Shinkai / Ghibli water)
  - ZERO zig-zag polygon cliffs (continuous 1600-row fractal rock silhouettes with bump-mapped basalt strata & wispy waterfalls)
  - Crisp clipped woven pandan tikar mat & warm volumetric oil-lamp chiaroscuro for 100% indoor Banjar stilt house!
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "public", "assets", "v3")
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 900, 1600


def hex_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32) / 255.0


def smooth_fbm(h: int, w: int, octaves=(5, 11, 24, 52, 110), weights=(0.44, 0.26, 0.16, 0.09, 0.05), seed: int = 42, aspect_x: float = 1.0) -> np.ndarray:
    """Ringing-free smooth multi-octave value noise via bilinear resize + Gaussian smoothing."""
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
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    return acc


def domain_warped_clouds(h: int, w: int, seed: int = 7) -> np.ndarray:
    base = smooth_fbm(h, w, octaves=(4, 9, 20, 44, 88), weights=(0.45, 0.26, 0.15, 0.09, 0.05), seed=seed)
    wx = smooth_fbm(h, w, octaves=(3, 7, 15), weights=(0.55, 0.30, 0.15), seed=seed + 101)
    wy = smooth_fbm(h, w, octaves=(3, 7, 15), weights=(0.55, 0.30, 0.15), seed=seed + 202)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sy = np.clip((yy + (wy - 0.5) * (h * 0.12)).astype(np.int32), 0, h - 1)
    sx = np.clip((xx + (wx - 0.5) * (w * 0.16)).astype(np.int32), 0, w - 1)
    warped = gaussian_filter(base[sy, sx], sigma=1.4)
    return np.clip((warped - 0.26) / 0.66, 0.0, 1.0)


def fractal_ridge_y(w: int, base_y: float, amp: float, seed: int, canopy_detail: float = 0.0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    xs = np.linspace(0, 1, w, dtype=np.float32)
    y = np.full(w, base_y, dtype=np.float32)
    for freq, a in [(1.2, 0.48), (2.7, 0.27), (5.9, 0.14), (13.0, 0.07), (28.0, 0.04)]:
        ph = rng.uniform(0, math.tau)
        y -= np.sin(xs * math.tau * freq + ph) * (amp * a)
    if canopy_detail > 0:
        # Organic soft jungle treeline bumps (no harsh comb spikes!)
        n1 = rng.random(max(8, w // 9)).astype(np.float32)
        c1 = np.asarray(Image.fromarray(n1[None, :], mode="F").resize((w, 1), Image.Resampling.BILINEAR))[0]
        n2 = rng.random(max(16, w // 4)).astype(np.float32)
        c2 = np.asarray(Image.fromarray(n2[None, :], mode="F").resize((w, 1), Image.Resampling.BILINEAR))[0]
        y -= (c1 * 0.65 + c2 * 0.35) * canopy_detail
    return y


def paint_sky_and_clouds(
    top_hex: str,
    mid_hex: str,
    hor_hex: str,
    cloud_hi_hex: str,
    cloud_lo_hex: str,
    celestial_xy=(0.55, 0.20),
    celestial_r: float = 0.09,
    celestial_hex: str = "#FFF6E2",
    glow_hex: str = "#FFB866",
    stars: float = 0.0,
    cloud_density: float = 0.62,
    seed: int = 11,
) -> np.ndarray:
    img = np.zeros((H, W, 3), dtype=np.float32)
    yv = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    xv = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]

    c_top, c_mid, c_hor = hex_rgb(top_hex), hex_rgb(mid_hex), hex_rgb(hor_hex)
    t1 = np.clip(yv / 0.45, 0.0, 1.0)[:, :, None]
    t2 = np.clip((yv - 0.34) / 0.30, 0.0, 1.0)[:, :, None]
    sky = c_top * (1.0 - t1) + c_mid * t1
    sky = sky * (1.0 - t2) + c_hor * t2
    img[:] = sky

    if stars > 0.01:
        rng = np.random.default_rng(seed + 77)
        n_stars = int(260 * stars)
        sxs = rng.integers(2, W - 2, n_stars)
        sys = rng.integers(2, int(H * 0.50), n_stars)
        sbr = rng.uniform(0.30, 1.0, n_stars) * stars
        for x0, y0, b0 in zip(sxs, sys, sbr):
            fade_h = max(0.0, 1.0 - (y0 / (H * 0.50)) ** 1.5)
            col = np.array([0.86, 0.94, 1.0], dtype=np.float32) * (b0 * fade_h)
            img[y0, x0] = np.clip(img[y0, x0] + col, 0, 1)
            if b0 > 0.78:
                img[y0 - 1 : y0 + 2, x0 - 1 : x0 + 2] = np.clip(img[y0 - 1 : y0 + 2, x0 - 1 : x0 + 2] + col * 0.32, 0, 1)

    # Soft realistic celestial Moon / Sun with atmospheric Mie scattering + subtle surface texture
    cx, cy = celestial_xy
    aspect = H / W
    dist = np.sqrt((xv - cx) ** 2 + ((yv - cy) * aspect) ** 2)
    halo_wide = np.exp(-((dist / (celestial_r * 4.8)) ** 1.55)) * 0.52
    halo_mid = np.exp(-((dist / (celestial_r * 2.05)) ** 1.85)) * 0.65
    disc = np.clip((celestial_r - dist) / (celestial_r * 0.16), 0.0, 1.0)
    surf = smooth_fbm(H, W, octaves=(12, 26), weights=(0.65, 0.35), seed=seed + 55)
    disc_tex = disc * (0.90 + 0.14 * surf)
    c_cel, c_glow = hex_rgb(celestial_hex), hex_rgb(glow_hex)
    img += c_glow[None, None, :] * (halo_wide + halo_mid)[:, :, None]
    img = img * (1.0 - disc[:, :, None] * 0.86) + c_cel[None, None, :] * disc_tex[:, :, None]

    # Silky billowing volumetric fBM clouds (zero ringing!)
    cloud_h = int(H * 0.60)
    cl = domain_warped_clouds(cloud_h, W, seed=seed)
    dist_cl = dist[:cloud_h, :]
    rim = np.exp(-((dist_cl / (celestial_r * 3.8)) ** 1.45))
    # Soft directional cloud lighting (underside illuminated by horizon/celestial body!)
    cl_shift = np.roll(cl, -14, axis=0)
    lit = np.clip((cl - cl_shift) * 1.65 + 0.42 + rim * 0.78, 0.0, 1.0)
    c_hi, c_lo = hex_rgb(cloud_hi_hex), hex_rgb(cloud_lo_hex)
    cloud_col = c_lo[None, None, :] * (1.0 - lit[:, :, None]) + c_hi[None, None, :] * lit[:, :, None]
    vert_mask = np.clip(1.0 - (np.linspace(0, 1, cloud_h, dtype=np.float32)[:, None] ** 2.1), 0.0, 1.0)
    cl_alpha = np.clip((cl - (0.58 - cloud_density * 0.34)) * 2.15, 0.0, 0.88) * vert_mask
    img[:cloud_h] = img[:cloud_h] * (1.0 - cl_alpha[:, :, None]) + cloud_col * cl_alpha[:, :, None]

    return np.clip(img, 0.0, 1.0)


def layer_meratus_mountains(img: np.ndarray, layers: list, fog_hex: str, sun_x: float = 0.55):
    c_fog = hex_rgb(fog_hex)
    yy = np.arange(H, dtype=np.float32)[:, None]
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    tex = smooth_fbm(H, W, octaves=(10, 26, 62), weights=(0.5, 0.3, 0.2), seed=303)

    for base_frac, amp_frac, col_hex, rim_hex, fog_amt, canopy_det, seed in layers:
        ridge = fractal_ridge_y(W, H * base_frac, H * amp_frac, seed=seed, canopy_detail=canopy_det)
        mask = np.clip((yy - ridge[None, :]) / 2.6, 0.0, 1.0)
        slope = np.gradient(ridge)
        light_dir = np.where(xx < sun_x, -1.0, 1.0)
        rim_band = np.exp(-np.maximum(0.0, yy - ridge[None, :]) / 30.0) * np.clip(0.55 - slope[None, :] * light_dir * 0.22, 0.15, 1.0)
        depth_t = np.clip((yy - ridge[None, :]) / (H * 0.22), 0.0, 1.0)

        c_mtn = hex_rgb(col_hex)
        c_rim = hex_rgb(rim_hex)
        mtn_col = c_mtn[None, None, :] * (0.76 + 0.38 * tex[:, :, None]) + c_rim[None, None, :] * (rim_band[:, :, None] * 0.44)
        mtn_col = mtn_col * (1.0 - depth_t[:, :, None] * fog_amt) + c_fog[None, None, :] * (depth_t[:, :, None] * fog_amt)
        img[:] = img * (1.0 - mask[:, :, None]) + mtn_col * mask[:, :, None]

        # Soft drifting mist veil resting at the foot of each mountain valley!
        mist_y = H * (base_frac + 0.052)
        mist_band = np.exp(-((yy - mist_y) / (H * 0.052)) ** 2) * (fog_amt * 0.65) * (0.60 + 0.60 * tex)
        img[:] = img * (1.0 - mist_band[:, :, None]) + c_fog[None, None, :] * mist_band[:, :, None]


def paint_silky_river(
    img: np.ndarray,
    waterline_frac: float,
    shallow_hex: str,
    deep_hex: str,
    reflect_hex: str,
    sun_x: float = 0.55,
    reflection_strength: float = 0.78,
    seed: int = 88,
):
    """Paints realistic 3D-perspective dark reflective river water with micro-ripples & broken glints (ZERO horizontal zebra bars!)."""
    y0 = int(H * waterline_frac)
    sub_h = H - y0
    yv = np.linspace(0.0, 1.0, sub_h, dtype=np.float32)[:, None]
    xv = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]

    # True mirrored sky + mountain reflection
    ref_src = img[max(0, y0 - sub_h) : y0][::-1].copy()
    if ref_src.shape[0] < sub_h:
        ref_src = np.asarray(
            Image.fromarray(np.clip(ref_src * 255, 0, 255).astype(np.uint8)).resize((W, sub_h), Image.Resampling.BILINEAR),
            dtype=np.float32,
        ) / 255.0

    # Perspective-foreshortened multi-scale micro-ripple heightfield (fine near horizon, broader near viewer!)
    rip_macro = smooth_fbm(sub_h, W, octaves=(6, 16, 36), weights=(0.45, 0.35, 0.20), seed=seed, aspect_x=0.35)
    rip_micro = smooth_fbm(sub_h, W, octaves=(18, 48, 110), weights=(0.40, 0.38, 0.22), seed=seed + 31, aspect_x=0.16)
    persp = 0.20 + 0.80 * (yv ** 0.75)
    h_field = rip_macro * 0.55 + rip_micro * 0.45

    # Subtle organic lateral refraction warp on the mirror reflection (zero sine zebra bands!)
    dx = ((h_field - 0.5) * 24.0 * persp).astype(np.int32)
    dy = ((rip_micro - 0.5) * 8.0 * persp).astype(np.int32)
    xx_i = np.clip(np.arange(W)[None, :] + dx, 0, W - 1)
    yy_i = np.clip(np.arange(sub_h)[:, None] + dy, 0, sub_h - 1)
    ref_warped = ref_src[yy_i, xx_i]
    for ch in range(3):
        ref_warped[:, :, ch] = gaussian_filter(ref_warped[:, :, ch], sigma=(1.0, 3.8))

    c_sh, c_dp, c_rf = hex_rgb(shallow_hex), hex_rgb(deep_hex), hex_rgb(reflect_hex)
    # Realistic Fresnel darkening: deeper dark water near viewer & banks, brighter reflection near distant horizon
    fresnel = 0.72 * ((1.0 - yv) ** 0.55) + 0.22
    center_ch = np.clip(1.0 - np.abs(xv - 0.5) * 1.45, 0.0, 1.0)
    water = c_dp[None, None, :] * (0.48 + 0.52 * yv[:, :, None]) + c_sh[None, None, :] * (center_ch[:, :, None] * (1.0 - yv[:, :, None]) * 0.36)
    ref_mix = reflection_strength * fresnel[:, :, None]
    water = water * (1.0 - ref_mix) + ref_warped * ref_mix

    # Analytical surface normal slope -> delicate broken specular glints along moon/sun reflection path!
    gy, gx = np.gradient(h_field)
    sparkle = np.clip((gy * 26.0 + 0.15), 0.0, 1.0) ** 3.2 * (0.35 + 0.65 * rip_micro)
    beam_w = 0.045 + (yv ** 1.1) * 0.22
    col_env = np.exp(-((xv - sun_x) / beam_w) ** 2)
    soft_sheen = col_env * (0.14 + sparkle * 0.95) * (1.0 - yv * 0.28)
    water += c_rf[None, None, :] * soft_sheen[:, :, None] * 0.52

    # Soft horizon mist seam blending waterline seamlessly into mountain valley
    seam = np.clip(yv / 0.055, 0.0, 1.0)[:, :, None]
    img[y0:] = img[y0:] * (1.0 - seam) + np.clip(water, 0.0, 1.0) * seam


def paint_organic_banyan_canopy(img: np.ndarray, bank_y: int, dark_hex: str, mid_hex: str, rim_hex: str, seed: int = 12):
    """Paints true organic Ghibli-style overhanging Borneo rainforest canopy & gnarled trunks via fractal leaf noise (ZERO cartoon blobs!)."""
    c_dk, c_md, c_rm = hex_rgb(dark_hex), hex_rgb(mid_hex), hex_rgb(rim_hex)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # High-detail fractal leaf cluster texture
    leaf_macro = smooth_fbm(H, W, octaves=(8, 22, 54, 118), weights=(0.35, 0.30, 0.22, 0.13), seed=seed)
    leaf_micro = smooth_fbm(H, W, octaves=(48, 115, 220), weights=(0.45, 0.35, 0.20), seed=seed + 19)

    # Left & right overhanging rainforest canopy envelope shapes (framing upper-mid edges, keeping center wide open!)
    mask_total = np.zeros((H, W), dtype=np.float32)
    centers = [
        # Left overhanging banyan bough clusters
        (0.02, (bank_y - 165) / H, 0.26, 0.11),
        (0.16, (bank_y - 115) / H, 0.20, 0.085),
        (0.06, (bank_y - 60) / H, 0.16, 0.075),
        # Right overhanging banyan bough clusters
        (0.98, (bank_y - 155) / H, 0.26, 0.11),
        (0.84, (bank_y - 105) / H, 0.20, 0.085),
        (0.94, (bank_y - 50) / H, 0.16, 0.075),
    ]
    xn, yn = xx / W, yy / H
    for cx, cy, rx, ry in centers:
        d = np.sqrt(((xn - cx) / rx) ** 2 + ((yn - cy) / ry) ** 2)
        blob = np.clip(1.0 - d + (leaf_macro - 0.5) * 0.72 + (leaf_micro - 0.5) * 0.38, 0.0, 1.0)
        mask_total = np.maximum(mask_total, blob)

    canopy_alpha = np.clip((mask_total - 0.18) / 0.18, 0.0, 1.0)
    # Soft directional leaf lighting: brighter dappled rim near top/inner edges facing the sky!
    top_lit = np.clip((leaf_micro - 0.48) * 3.0, 0.0, 1.0) * np.clip(1.0 - (yn - (bank_y - 280) / H) / 0.22, 0.0, 1.0)
    mid_lit = np.clip((leaf_macro - 0.38) * 1.8, 0.0, 1.0)
    foliage_col = c_dk[None, None, :] * (1.0 - mid_lit[:, :, None] * 0.65) + c_md[None, None, :] * (mid_lit[:, :, None] * 0.65)
    foliage_col = foliage_col * (1.0 - top_lit[:, :, None] * 0.55) + c_rm[None, None, :] * (top_lit[:, :, None] * 0.55)

    # Paint gnarled curved dark trunks & hanging aerial vines cleanly behind/into the canopy
    rgba = Image.fromarray(np.clip(img * 255.0, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(rgba)
    dk_t = tuple(int(v * 255) for v in c_dk) + (245,)
    rng = np.random.default_rng(seed + 7)
    for is_left in (True, False):
        rx = -18 if is_left else W + 18
        dx = 1 if is_left else -1
        # Tapered organic curved riverbank trunk
        pts = [(rx, bank_y + 210), (rx + dx * 48, bank_y + 45), (rx + dx * 105, bank_y - 95), (rx + dx * 215, bank_y - 160)]
        for i in range(len(pts) - 1):
            d.line([pts[i], pts[i + 1]], fill=dk_t, width=max(7, 32 - i * 8))
        # Delicate wispy hanging aerial banyan vines
        for k in range(9):
            vx = rx + dx * int(rng.uniform(55, 255))
            vy0 = bank_y - int(rng.uniform(85, 165))
            vy1 = vy0 + int(rng.uniform(75, 175))
            d.line([(vx, vy0), (vx + int(rng.uniform(-9, 9)), vy1)], fill=(dk_t[0], dk_t[1], dk_t[2], 165), width=2)
    base_rgb = np.asarray(rgba.convert("RGB"), dtype=np.float32) / 255.0

    # Composite organic fractal foliage cleanly over trunks & sky!
    img[:] = base_rgb * (1.0 - canopy_alpha[:, :, None]) + foliage_col * canopy_alpha[:, :, None]


def paint_sculpted_liang_naga_cliffs(img: np.ndarray, dark_hex: str, rock_hi_hex: str, mist_hex: str, waterfall: bool = True, seed: int = 606):
    """Paints true organic 1600-row fractal basalt cliffs with stratified bump lighting & wispy mist waterfalls."""
    c_dk, c_hi, c_mist = hex_rgb(dark_hex), hex_rgb(rock_hi_hex), hex_rgb(mist_hex)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    yn = yy / H

    # Smooth fractal cliff edge profiles for left & right gorge walls (widening naturally at the river mouth!)
    ys_1d = np.linspace(0, 1, H, dtype=np.float32)
    l_edge = 175.0 + np.sin(ys_1d * 7.5 + 0.4) * 42.0 + np.sin(ys_1d * 19.0 + 1.1) * 18.0 + np.sin(ys_1d * 46.0) * 7.0
    r_edge = (W - 185.0) - np.sin(ys_1d * 6.8 + 2.1) * 44.0 - np.sin(ys_1d * 17.5 + 0.6) * 19.0 - np.sin(ys_1d * 43.0) * 7.0
    # Open wider near the lower river surface (y > 68%) so the gorge merges organically into dark riverbank rocks!
    mouth_open = np.clip((ys_1d - 0.66) / 0.34, 0.0, 1.0) ** 1.6
    l_edge -= mouth_open * 155.0
    r_edge += mouth_open * 155.0

    # Stratified rock bump texture (horizontal geological layers + vertical cliff cracks)
    strata = smooth_fbm(H, W, octaves=(14, 38, 86), weights=(0.45, 0.35, 0.20), seed=seed, aspect_x=0.35)
    bump = np.clip(np.gradient(strata, axis=1) * 18.0 + 0.35, 0.0, 1.0)

    l_mask = np.clip((l_edge[:, None] - xx) / 3.5, 0.0, 1.0)
    r_mask = np.clip((xx - r_edge[:, None]) / 3.5, 0.0, 1.0)

    # Moonlight rim catching the inner cliff face edges!
    l_rim = np.exp(-np.maximum(0.0, l_edge[:, None] - xx) / 32.0) * (0.45 + 0.55 * bump)
    r_rim = np.exp(-np.maximum(0.0, xx - r_edge[:, None]) / 32.0) * (0.45 + 0.55 * bump)

    l_col = c_dk[None, None, :] * (0.65 + 0.55 * strata[:, :, None]) + c_hi[None, None, :] * (l_rim[:, :, None] * 0.85)
    r_col = c_dk[None, None, :] * (0.65 + 0.55 * strata[:, :, None]) + c_hi[None, None, :] * (r_rim[:, :, None] * 0.85)

    img[:] = img * (1.0 - l_mask[:, :, None]) + l_col * l_mask[:, :, None]
    img[:] = img * (1.0 - r_mask[:, :, None]) + r_col * r_mask[:, :, None]

    if waterfall:
        # Organic multi-strand misty silver waterfalls cascading down mossy ledges into frothy gorge mist!
        wf_noise = smooth_fbm(H, W, octaves=(16, 48), weights=(0.55, 0.45), seed=seed + 13, aspect_x=3.2)
        for wx, wy0, wy1, ww in [(165.0, 440.0, 1080.0, 26.0), (W - 178.0, 470.0, 1095.0, 24.0)]:
            vert = np.clip((yy - wy0) / 55.0, 0.0, 1.0) * np.clip((wy1 - yy) / 65.0, 0.0, 1.0)
            w_spread = ww * (0.55 + 0.85 * np.clip((yy - wy0) / (wy1 - wy0), 0.0, 1.0))
            ribbon = np.exp(-((xx - wx) / w_spread) ** 2) * vert * (0.40 + 0.75 * wf_noise) * 0.65
            # Billowing waterfall base mist plume
            plume = np.exp(-((xx - wx) / 95.0) ** 2 - ((yy - wy1) / 52.0) ** 2) * (0.45 + 0.55 * wf_noise) * 0.58
            a_wf = np.clip(ribbon + plume, 0.0, 0.82)[:, :, None]
            img[:] = img * (1.0 - a_wf) + c_mist[None, None, :] * a_wf


def draw_banjar_stilt_house(draw: ImageDraw.ImageDraw, x: int, y: int, scale: float, silhouette_col, roof_col, win_glow, flipped=False, shattered=False):
    s = scale
    dir_x = -1 if flipped else 1
    for px in (-50, -17, 17, 50):
        sx = x + int(px * s)
        draw.rectangle([sx - int(4 * s), y, sx + int(4 * s), y + int(64 * s)], fill=silhouette_col)
    bl, br = x - int(58 * s), x + int(58 * s)
    bt, bb = y - int(62 * s), y + int(4 * s)
    draw.rectangle([bl, bt, br, bb], fill=silhouette_col)
    if not shattered:
        roof_pts = [(bl - int(18 * s), bt + int(6 * s)), (x - int(16 * s), bt - int(58 * s)), (x, bt - int(80 * s)), (x + int(16 * s), bt - int(58 * s)), (br + int(18 * s), bt + int(6 * s))]
        draw.polygon(roof_pts, fill=roof_col)
        draw.line([(x, bt - int(80 * s)), (x, bt - int(98 * s))], fill=roof_col, width=max(2, int(3 * s)))
    else:
        draw.polygon([(bl - int(18 * s), bt + int(6 * s)), (x - int(26 * s), bt - int(54 * s)), (x - int(6 * s), bt + int(2 * s))], fill=roof_col)
        for dx, dy, ang_l in [(46, -66, 40), (92, -32, 48), (70, -98, 34), (122, -68, 44), (138, -16, 38)]:
            px0 = x + int(dx * s * dir_x)
            py0 = bt + int(dy * s)
            draw.line([(px0, py0), (px0 + int(ang_l * s * dir_x), py0 - int(15 * s))], fill=roof_col, width=max(3, int(6 * s)))
    for wx in (-26, 20):
        wl, wt = x + int(wx * s), bt + int(18 * s)
        draw.rectangle([wl, wt, wl + int(20 * s), wt + int(26 * s)], fill=win_glow)


def draw_suspension_bridge(rgba: Image.Image, y_deck: int, dark_col, glow_col):
    draw = ImageDraw.Draw(rgba)
    for tx in (88, W - 88):
        draw.rectangle([tx - 14, y_deck - 126, tx + 14, y_deck + 105], fill=dark_col)
        draw.rectangle([tx - 22, y_deck - 134, tx + 22, y_deck - 118], fill=dark_col)
    draw.rectangle([66, y_deck - 7, W - 66, y_deck + 9], fill=dark_col)
    pts_top = []
    for xi in range(88, W - 87, 12):
        t = (xi - W * 0.5) / (W * 0.5 - 88)
        cy = y_deck - 118 + int((1.0 - t * t) * 78)
        pts_top.append((xi, cy))
        if (xi - 88) % 44 == 0:
            draw.line([(xi, cy), (xi, y_deck)], fill=dark_col, width=2)
    draw.line(pts_top, fill=dark_col, width=4)

    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    for lx in (185, 348, 552, 715):
        t = (lx - W * 0.5) / (W * 0.5 - 88)
        ly = y_deck - 114 + int((1.0 - t * t) * 78) + 28
        draw.line([(lx, ly - 28), (lx, ly)], fill=dark_col, width=2)
        gd.ellipse([lx - 36, ly - 36, lx + 36, ly + 36], fill=(*glow_col[:3], 135))
        gd.ellipse([lx - 10, ly - 10, lx + 10, ly + 10], fill=(255, 245, 200, 255))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=14))
    rgba.alpha_composite(glow_layer)
    for lx in (185, 348, 552, 715):
        t = (lx - W * 0.5) / (W * 0.5 - 88)
        ly = y_deck - 114 + int((1.0 - t * t) * 78) + 28
        draw.ellipse([lx - 6, ly - 8, lx + 6, ly + 8], fill=(255, 246, 212, 255))


def add_ambient_glow(base: Image.Image, cx: int, cy: int, rad: int, rgb, alpha: int = 145):
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(rgb[0], rgb[1], rgb[2], alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=int(rad * 0.45)))
    base.alpha_composite(glow)


def build_outdoor_scene(
    filename: str,
    sky_cfg: dict,
    mtn_layers: list,
    fog_hex: str,
    river_cfg: dict,
    canopy_cols=("#061318", "#0F2B34", "#2D7882"),
    houses: list = None,
    bridge_y: int = None,
    bridge_glow=(255, 178, 72),
    cliffs: tuple = None,
    vignette: float = 0.40,
):
    arr = paint_sky_and_clouds(**sky_cfg)
    layer_meratus_mountains(arr, mtn_layers, fog_hex=fog_hex, sun_x=sky_cfg["celestial_xy"][0])
    paint_silky_river(arr, sun_x=sky_cfg["celestial_xy"][0], **river_cfg)

    rgba = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    if houses:
        hd = ImageDraw.Draw(rgba)
        for hx, hy, sc, scol, rcol, wcol, fl, sh in houses:
            draw_banjar_stilt_house(hd, hx, hy, sc, scol, rcol, wcol, flipped=fl, shattered=sh)
            add_ambient_glow(rgba, hx, hy - int(22 * sc), int(85 * sc), wcol[:3], alpha=125 if not sh else 200)
            add_ambient_glow(rgba, hx, hy + int(110 * sc), int(68 * sc), wcol[:3], alpha=85 if not sh else 145)

    if bridge_y is not None:
        dk_rgb = tuple(int(v * 255) for v in hex_rgb(canopy_cols[0])) + (245,)
        draw_suspension_bridge(rgba, bridge_y, dk_rgb, bridge_glow)

    arr = np.asarray(rgba.convert("RGB"), dtype=np.float32) / 255.0

    if cliffs is not None:
        c_dk, c_hi, c_mist, has_wf = cliffs
        paint_sculpted_liang_naga_cliffs(arr, c_dk, c_hi, c_mist, waterfall=has_wf, seed=sky_cfg["seed"])
    else:
        bank_y = int(H * river_cfg["waterline_frac"]) + 10
        paint_organic_banyan_canopy(arr, bank_y, canopy_cols[0], canopy_cols[1], canopy_cols[2], seed=sky_cfg["seed"] + 5)

    # Atmospheric film vignette & subtle lower-third subtitle shadow
    yv = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    xv = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    r_vig = np.sqrt((xv - 0.5) ** 2 + (yv - 0.46) ** 2)
    vig = 1.0 - np.clip((r_vig - 0.36) / 0.55, 0.0, 1.0) * vignette
    bot_shadow = 1.0 - np.clip((yv - 0.78) / 0.22, 0.0, 1.0) * 0.56
    arr = np.clip(arr * vig[:, :, None] * bot_shadow[:, :, None], 0.0, 1.0)

    out_path = os.path.join(OUT_DIR, filename)
    Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8)).save(out_path, quality=94)
    print(f"Painted V3.1 environment -> {filename} ({os.path.getsize(out_path)/1024:.0f} KB)")


def build_indoor_stilt_house(filename: str, curse_mode: bool = False):
    """Paints a richly textured 100% indoor Banjar wooden stilt house with clipped woven tikar & shaded clay belanga."""
    arr = np.zeros((H, W, 3), dtype=np.float32)
    wood_grain = smooth_fbm(H, W, octaves=(10, 42, 108), weights=(0.35, 0.40, 0.25), seed=404, aspect_x=0.18)

    yv = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    xv = np.linspace(0, 1, W, dtype=np.float32)[None, :]

    wall_base = np.array([0.23, 0.105, 0.055], dtype=np.float32) if not curse_mode else np.array([0.31, 0.09, 0.048], dtype=np.float32)
    arr[:] = wall_base[None, None, :] * (0.62 + 0.68 * wood_grain[:, :, None])

    for py in range(0, int(H * 0.76), 72):
        arr[py : py + 4, :] *= 0.36
        arr[py + 4 : py + 7, :] *= 1.16
    for px in (72, 430, 810):
        arr[: int(H * 0.76), px - 18 : px + 18] *= 0.56

    arr[:120, :] *= 0.38
    fl_y = int(H * 0.76)
    arr[fl_y:, :] = np.array([0.14, 0.07, 0.04], dtype=np.float32)[None, None, :] * (0.72 + 0.45 * wood_grain[fl_y:, :, None])

    rgba = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(rgba)

    # Moonlit wooden-slatted window upper-left + soft diagonal volumetric moonlight beam
    wx0, wy0, wx1, wy1 = 76, 195, 295, 495
    d.rectangle([wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14], fill=(26, 13, 8, 255))
    d.rectangle([wx0, wy0, wx1, wy1], fill=(14, 44, 68, 255))
    d.ellipse([wx0 + 135, wy0 + 46, wx0 + 182, wy0 + 93], fill=(220, 244, 255, 255))
    d.ellipse([wx0 + 148, wy0 + 40, wx0 + 190, wy0 + 84], fill=(14, 44, 68, 255))
    for bar_x in (wx0 + 55, wx0 + 110, wx0 + 165):
        d.rectangle([bar_x - 4, wy0, bar_x + 4, wy1], fill=(30, 15, 9, 255))
    d.rectangle([wx0, wy0 + 148, wx1, wy0 + 160], fill=(30, 15, 9, 255))

    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([(wx0, wy1), (wx1, wy0), (wx1 + 295, wy1 + 390), (wx0 + 150, wy1 + 430)], fill=(125, 200, 240, 38))
    beam = beam.filter(ImageFilter.GaussianBlur(radius=24))
    rgba.alpha_composite(beam)

    # Hanging traditional oil lamp (lampu teplok) upper-right
    lx, ly = 655, 415
    d.line([(lx, 0), (lx, ly - 32)], fill=(24, 15, 11, 255), width=5)
    d.ellipse([lx - 22, ly - 10, lx + 22, ly + 28], fill=(138, 86, 32, 255))
    d.polygon([(lx - 14, ly - 34), (lx + 14, ly - 34), (lx + 20, ly - 4), (lx - 20, ly - 4)], fill=(255, 224, 140, 225))
    add_ambient_glow(rgba, lx, ly - 10, 280, (255, 148, 44), alpha=140)
    add_ambient_glow(rgba, lx, ly - 12, 95, (255, 238, 165), alpha=190)

    # Shaded Earthen Hearth (Tungku) + Clay Boiling Pot (Belanga) on right midground
    hx, hy = 720, 1170
    d.polygon([(hx - 142, hy + 86), (hx - 112, hy - 18), (hx + 112, hy - 18), (hx + 142, hy + 86)], fill=(58, 30, 20, 255))
    d.pieslice([hx - 60, hy - 4, hx + 60, hy + 108], 180, 360, fill=(255, 108, 22, 255))
    d.pieslice([hx - 36, hy + 20, hx + 36, hy + 94], 180, 360, fill=(255, 228, 120, 255))
    # Shaded clay pot with warm rim highlight
    d.ellipse([hx - 95, hy - 118, hx + 95, hy + 2], fill=(54, 28, 16, 255))
    d.arc([hx - 92, hy - 115, hx + 92, hy - 2], 140, 240, fill=(142, 82, 42, 220), width=6)
    d.ellipse([hx - 76, hy - 114, hx + 76, hy - 70], fill=(34, 16, 9, 255))
    # Shaded luminous golden eggs inside belanga
    for ex, ey, erx, ery in [(hx - 24, hy - 118, 30, 38), (hx + 24, hy - 114, 30, 37)]:
        d.ellipse([ex - erx, ey - ery, ex + erx, ey + ery], fill=(240, 178, 72, 255))
        d.ellipse([ex - erx + 8, ey - ery + 6, ex + erx - 14, ey + ery - 14], fill=(255, 238, 164, 255))
    add_ambient_glow(rgba, hx, hy - 95, 255, (255, 144, 36), alpha=155 if not curse_mode else 220)

    # Soft rising steam wisps above belanga
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    for sx_off, sy_off, sr in [(-24, -220, 50), (18, -320, 64), (-10, -445, 76)]:
        sd.ellipse([hx + sx_off - sr, hy + sy_off - sr, hx + sx_off + sr, hy + sy_off + sr], fill=(255, 226, 186, 46))
    st = st.filter(ImageFilter.GaussianBlur(radius=24))
    rgba.alpha_composite(st)

    if curse_mode:
        # Organic blazing fiery amber-crimson aura erupting through the timber room (NO rigid yellow X lines!)
        add_ambient_glow(rgba, W // 2, int(H * 0.54), 420, (255, 76, 18), alpha=190)
        add_ambient_glow(rgba, W // 2, int(H * 0.56), 240, (255, 204, 78), alpha=165)
        add_ambient_glow(rgba, int(W * 0.34), int(H * 0.58), 160, (255, 130, 32), alpha=125)
        add_ambient_glow(rgba, int(W * 0.66), int(H * 0.58), 160, (255, 130, 32), alpha=125)

    # Crisp perspective-clipped woven pandan tikar mat (warm golden-straw weave strictly inside polygon!)
    mat_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mat_layer)
    mat_poly = [(115, fl_y + 12), (765, fl_y + 12), (835, fl_y + 225), (45, fl_y + 225)]
    md.polygon(mat_poly, fill=(138, 98, 58, 245))
    mask_mat = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask_mat).polygon(mat_poly, fill=255)
    weave = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(weave)
    for k in range(-40, 920, 24):
        wd.line([(k, fl_y + 12), (k - 45, fl_y + 226)], fill=(92, 60, 32, 115), width=4)
    for r in range(fl_y + 26, fl_y + 224, 22):
        wd.line([(45, r), (835, r)], fill=(176, 134, 86, 72), width=2)
    wd.polygon(mat_poly, outline=(74, 46, 22, 235), width=6)
    weave_clipped = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    weave_clipped.paste(weave, (0, 0), mask_mat)
    mat_layer.alpha_composite(weave_clipped)
    rgba.alpha_composite(mat_layer)

    rgb = np.asarray(rgba.convert("RGB"), dtype=np.float32) / 255.0
    r_vig = np.sqrt((xv - 0.52) ** 2 + (yv - 0.52) ** 2)
    vig = 1.0 - np.clip((r_vig - 0.30) / 0.55, 0.0, 1.0) * 0.55
    bot_shadow = 1.0 - np.clip((yv - 0.80) / 0.20, 0.0, 1.0) * 0.62
    rgb = np.clip(rgb * vig[:, :, None] * bot_shadow[:, :, None], 0.0, 1.0)

    out_path = os.path.join(OUT_DIR, filename)
    Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8)).save(out_path, quality=94)
    print(f"Painted V3.1 indoor environment -> {filename} ({os.path.getsize(out_path)/1024:.0f} KB)")


def main():
    build_outdoor_scene(
        "env_01_prolog.jpg",
        sky_cfg=dict(top_hex="#040B14", mid_hex="#092334", hor_hex="#154D58", cloud_hi_hex="#4EB8BA", cloud_lo_hex="#071926", celestial_xy=(0.64, 0.20), celestial_r=0.072, celestial_hex="#E4FFFF", glow_hex="#36C8D4", stars=0.85, cloud_density=0.66, seed=101),
        mtn_layers=[(0.41, 0.09, "#113742", "#4AC4C8", 0.72, 0.0, 11), (0.47, 0.08, "#0B2933", "#329EA6", 0.55, 8.0, 22), (0.53, 0.06, "#061C24", "#227880", 0.35, 14.0, 33)],
        fog_hex="#1C5B66",
        river_cfg=dict(waterline_frac=0.57, shallow_hex="#1E8C9E", deep_hex="#051722", reflect_hex="#7CF6FF", reflection_strength=0.74, seed=101),
        canopy_cols=("#051218", "#0C2933", "#2D7A84"),
        houses=[(160, 882, 0.74, (9, 20, 26, 255), (6, 14, 18, 255), (255, 198, 92, 255), False, False), (742, 895, 0.68, (9, 20, 26, 255), (6, 14, 18, 255), (255, 188, 82, 255), True, False)],
    )
    build_outdoor_scene(
        "env_02_afternoon.jpg",
        sky_cfg=dict(top_hex="#1E4B68", mid_hex="#D97E3C", hor_hex="#FFD584", cloud_hi_hex="#FFE8A6", cloud_lo_hex="#8E4E34", celestial_xy=(0.52, 0.23), celestial_r=0.088, celestial_hex="#FFFBE8", glow_hex="#FFB444", stars=0.0, cloud_density=0.62, seed=202),
        mtn_layers=[(0.41, 0.09, "#486852", "#F4B864", 0.76, 0.0, 41), (0.47, 0.08, "#28503A", "#C8984C", 0.52, 9.0, 42), (0.53, 0.06, "#163828", "#7E7838", 0.28, 14.0, 43)],
        fog_hex="#E2AC6C",
        river_cfg=dict(waterline_frac=0.57, shallow_hex="#2E96A4", deep_hex="#104458", reflect_hex="#FFE49C", reflection_strength=0.80, seed=202),
        canopy_cols=("#122618", "#23492B", "#7A9848"),
        houses=[(155, 880, 0.80, (46, 28, 18, 255), (72, 34, 22, 255), (255, 222, 134, 255), False, False), (750, 892, 0.72, (46, 28, 18, 255), (72, 34, 22, 255), (255, 212, 118, 255), True, False)],
        vignette=0.30,
    )
    build_outdoor_scene(
        "env_03_twilight.jpg",
        sky_cfg=dict(top_hex="#0C0A1E", mid_hex="#2B1C48", hor_hex="#864A3E", cloud_hi_hex="#E89A56", cloud_lo_hex="#1B1230", celestial_xy=(0.48, 0.19), celestial_r=0.075, celestial_hex="#FFECC2", glow_hex="#E68840", stars=0.45, cloud_density=0.72, seed=303),
        mtn_layers=[(0.42, 0.09, "#241E3C", "#C87A54", 0.68, 0.0, 51), (0.48, 0.07, "#16162E", "#7C4E48", 0.46, 9.0, 52), (0.54, 0.05, "#0C0F20", "#4A3A44", 0.28, 14.0, 53)],
        fog_hex="#4C3250",
        river_cfg=dict(waterline_frac=0.58, shallow_hex="#346888", deep_hex="#0D142E", reflect_hex="#FFD26E", reflection_strength=0.74, seed=303),
        canopy_cols=("#0E0C1D", "#221A34", "#6E4B5A"),
    )
    build_indoor_stilt_house("env_04_indoor.jpg", curse_mode=False)
    build_indoor_stilt_house("env_05a_curse.jpg", curse_mode=True)
    build_outdoor_scene(
        "env_05b_shatter.jpg",
        sky_cfg=dict(top_hex="#140507", mid_hex="#4C140C", hor_hex="#BE481A", cloud_hi_hex="#FF943C", cloud_lo_hex="#280908", celestial_xy=(0.24, 0.44), celestial_r=0.11, celestial_hex="#FFE294", glow_hex="#FF641C", stars=0.0, cloud_density=0.78, seed=505),
        mtn_layers=[(0.43, 0.08, "#341414", "#D86228", 0.62, 0.0, 61), (0.50, 0.06, "#1E0C0E", "#9C3C1C", 0.40, 12.0, 62)],
        fog_hex="#682212",
        river_cfg=dict(waterline_frac=0.56, shallow_hex="#8A3C1E", deep_hex="#1A0B0D", reflect_hex="#FFA844", reflection_strength=0.80, seed=505),
        canopy_cols=("#160808", "#3B1510", "#B64D22"),
        houses=[(182, 875, 1.05, (28, 12, 9, 255), (46, 18, 12, 255), (255, 174, 52, 255), False, True)],
    )
    build_outdoor_scene(
        "env_06_gorge.jpg",
        sky_cfg=dict(top_hex="#020812", mid_hex="#09243A", hor_hex="#145674", cloud_hi_hex="#6AE2FF", cloud_lo_hex="#061828", celestial_xy=(0.56, 0.21), celestial_r=0.098, celestial_hex="#ECFFFF", glow_hex="#48D8FF", stars=0.90, cloud_density=0.64, seed=606),
        mtn_layers=[(0.45, 0.08, "#0A2B3E", "#44C4E2", 0.72, 0.0, 71), (0.52, 0.06, "#061C2B", "#268CA8", 0.48, 10.0, 72)],
        fog_hex="#144F68",
        river_cfg=dict(waterline_frac=0.58, shallow_hex="#1C88A8", deep_hex="#041524", reflect_hex="#8CF8FF", reflection_strength=0.78, seed=606),
        cliffs=("#06131C", "#247694", "#A4F2FF", True),
    )
    build_outdoor_scene(
        "env_07_oath.jpg",
        sky_cfg=dict(top_hex="#050B18", mid_hex="#0E213C", hor_hex="#243852", cloud_hi_hex="#6CA8D4", cloud_lo_hex="#091426", celestial_xy=(0.74, 0.16), celestial_r=0.082, celestial_hex="#F4FAFF", glow_hex="#72C4EC", stars=0.80, cloud_density=0.60, seed=707),
        mtn_layers=[(0.42, 0.08, "#12273C", "#4E92B8", 0.66, 0.0, 81), (0.49, 0.06, "#0A1B2C", "#306684", 0.42, 11.0, 82)],
        fog_hex="#1E3A54",
        river_cfg=dict(waterline_frac=0.57, shallow_hex="#1E6488", deep_hex="#061426", reflect_hex="#92E6FF", reflection_strength=0.74, seed=707),
        canopy_cols=("#060E1A", "#132940", "#38688C"),
        bridge_y=845, bridge_glow=(255, 190, 86),
    )
    build_outdoor_scene(
        "env_08_storm.jpg",
        sky_cfg=dict(top_hex="#030710", mid_hex="#0B1C32", hor_hex="#1F4260", cloud_hi_hex="#9CE6FF", cloud_lo_hex="#07111F", celestial_xy=(0.50, 0.24), celestial_r=0.14, celestial_hex="#D2F4FF", glow_hex="#56BAEE", stars=0.0, cloud_density=0.90, seed=808),
        mtn_layers=[(0.45, 0.08, "#0C1E32", "#62B8DC", 0.65, 0.0, 91)],
        fog_hex="#16344E",
        river_cfg=dict(waterline_frac=0.57, shallow_hex="#1C5272", deep_hex="#040D1A", reflect_hex="#C4F4FF", reflection_strength=0.78, seed=808),
        cliffs=("#050D17", "#367BA0", "#BCEFFF", False),
    )
    build_outdoor_scene(
        "env_09_blood.jpg",
        sky_cfg=dict(top_hex="#04060A", mid_hex="#0D141C", hor_hex="#1D1820", cloud_hi_hex="#5A4854", cloud_lo_hex="#070A0F", celestial_xy=(0.52, 0.19), celestial_r=0.068, celestial_hex="#D8E0E8", glow_hex="#4C5868", stars=0.25, cloud_density=0.72, seed=909),
        mtn_layers=[(0.42, 0.08, "#10161E", "#3E4A56", 0.72, 0.0, 95), (0.49, 0.06, "#090E14", "#28323B", 0.48, 11.0, 96)],
        fog_hex="#1B2028",
        river_cfg=dict(waterline_frac=0.56, shallow_hex="#14222D", deep_hex="#05080D", reflect_hex="#708090", reflection_strength=0.62, seed=909),
        canopy_cols=("#05080D", "#121A22", "#303E48"),
        bridge_y=835, bridge_glow=(210, 120, 74),
        vignette=0.52,
    )
    build_outdoor_scene(
        "env_10_dawn.jpg",
        sky_cfg=dict(top_hex="#1D3A58", mid_hex="#D87442", hor_hex="#FFE29E", cloud_hi_hex="#FFF2C4", cloud_lo_hex="#9A5440", celestial_xy=(0.54, 0.25), celestial_r=0.105, celestial_hex="#FFFDF0", glow_hex="#FFBC54", stars=0.0, cloud_density=0.58, seed=1010),
        mtn_layers=[(0.41, 0.09, "#4A6458", "#F8C26E", 0.78, 0.0, 111), (0.47, 0.08, "#29523F", "#D69E52", 0.56, 9.0, 112), (0.53, 0.06, "#163B2D", "#888040", 0.32, 14.0, 113)],
        fog_hex="#ECC082",
        river_cfg=dict(waterline_frac=0.57, shallow_hex="#2E98AC", deep_hex="#104C66", reflect_hex="#FFF0B4", reflection_strength=0.82, seed=1010),
        canopy_cols=("#12261C", "#244D36", "#8BA856"),
        bridge_y=850, bridge_glow=(255, 224, 134),
        vignette=0.28,
    )


if __name__ == "__main__":
    main()
