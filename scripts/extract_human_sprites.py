"""
NAGA LOKLUA V6 — STUDIO CHROMA-KEY + DESPILL + ANTI-ALIASED RGBA HUMAN SPRITE EXTRACTOR
Extracts our museum-grade Gaya C painted Banjar human character plates from pure chroma-green
backgrounds with:
  - Connected-component flood-fill background detection (protects interior details!)
  - Smooth soft-alpha boundary feathering + Hollywood green-spill neutralization (despill!)
  - Auto-crop to clean padded bounding box so feet align consistently on the jetty/floor!
"""
import os
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_erosion, gaussian_filter, label

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "public", "assets", "v3")
os.makedirs(OUT_DIR, exist_ok=True)


def extract_chroma_green_rgba(src_path: str, out_name: str, max_dim: int = 1280):
    img = Image.open(src_path).convert("RGB")
    arr = np.asarray(img, dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Sample corner pixels to detect exact generated green chroma tone
    corners = np.concatenate([
        arr[:16, :16].reshape(-1, 3),
        arr[:16, -16:].reshape(-1, 3),
        arr[-16:, :16].reshape(-1, 3),
        arr[-16:, -16:].reshape(-1, 3),
    ], axis=0)
    bg_col = np.median(corners, axis=0)
    print(f"  [{out_name}] Detected BG RGB: ({bg_col[0]:.2f}, {bg_col[1]:.2f}, {bg_col[2]:.2f})")

    # Green-dominance matte: how much green exceeds max(R, B)
    max_rb = np.maximum(r, b)
    green_excess = g - max_rb
    dist_bg = np.sqrt(np.sum((arr - bg_col[None, None, :]) ** 2, axis=2))

    # Candidate background pixels: clearly green-dominant or very close to sampled BG
    bg_cand = (green_excess > 0.14) | (dist_bg < 0.24)

    # Keep ONLY connected components touching the outer image border (so any enclosed interior detail stays safe!)
    lbl, n_lbl = label(bg_cand)
    border_labels = set()
    border_labels.update(np.unique(lbl[0, :]))
    border_labels.update(np.unique(lbl[-1, :]))
    border_labels.update(np.unique(lbl[:, 0]))
    border_labels.update(np.unique(lbl[:, -1]))
    border_labels.discard(0)

    is_ext_bg = np.isin(lbl, list(border_labels))
    # Also catch clean interior green holes (like between legs or arms!) that are VERY strongly pure chroma green
    pure_hole_green = (green_excess > 0.28) & (g > 0.45) & (dist_bg < 0.36)
    bg_mask = is_ext_bg | pure_hole_green

    # Compute smooth anti-aliased alpha along the transition band around bg_mask
    bg_dil = binary_dilation(bg_mask, iterations=5)
    bg_ero = binary_erosion(bg_mask, iterations=1)
    edge_band = bg_dil & (~bg_ero)

    alpha = (~bg_mask).astype(np.float32)
    # Continuous soft ramp in the edge band driven by green_excess
    soft_a = np.clip((0.18 - green_excess) / 0.16, 0.0, 1.0)
    alpha = np.where(edge_band, np.minimum(alpha + 0.35, soft_a), alpha)
    alpha = np.where(bg_ero, 0.0, alpha)
    alpha = gaussian_filter(alpha, sigma=0.75)
    alpha = np.clip((alpha - 0.06) / 0.88, 0.0, 1.0)

    # Remove tiny detached specks
    fg_lbl, _ = label(alpha > 0.25)
    counts = np.bincount(fg_lbl.ravel())
    counts[0] = 0
    if len(counts) > 1:
        keep_thresh = max(400, int(counts.max() * 0.02))
        keep_ids = np.where(counts >= keep_thresh)[0]
        keep_mask = binary_dilation(np.isin(fg_lbl, keep_ids), iterations=3)
        alpha = np.where(keep_mask, alpha, 0.0)

    # Hollywood Green-Spill Suppression (despill!) on edge & translucent pixels:
    # Clamp green channel gently toward max(R, B) wherever green exceeds neutral tone near edges!
    spill_zone = binary_dilation(bg_mask, iterations=8)
    g_limit = 0.55 * max_rb + 0.45 * (0.5 * (r + b))
    despill_g = np.where(g > g_limit, np.minimum(g, g_limit + 0.04), g)
    spill_w = np.where(spill_zone, np.clip((green_excess + 0.04) / 0.16, 0.0, 1.0), np.clip((green_excess - 0.04) / 0.14, 0.0, 1.0))
    g_clean = g * (1.0 - spill_w) + despill_g * spill_w
    # Slight warm restoration when green spill is suppressed so skin/gold never turns dull grey!
    r_clean = np.clip(r + (g - g_clean) * 0.16, 0.0, 1.0)
    b_clean = np.clip(b + (g - g_clean) * 0.06, 0.0, 1.0)

    out_rgba = np.dstack([r_clean, g_clean, b_clean, alpha])

    # Tight clean auto-crop with small margin (12px top/sides, 6px bottom so feet anchor accurately!)
    ys, xs = np.where(alpha > 0.08)
    if len(ys) == 0:
        raise RuntimeError(f"Extraction produced empty sprite for {src_path}!")
    y0, y1 = max(0, int(ys.min()) - 12), min(h, int(ys.max()) + 6)
    x0, x1 = max(0, int(xs.min()) - 12), min(w, int(xs.max()) + 12)
    cropped = out_rgba[y0:y1, x0:x1]

    pil_out = Image.fromarray(np.clip(cropped * 255.0, 0, 255).astype(np.uint8), mode="RGBA")
    if max(pil_out.size) > max_dim:
        scale = max_dim / max(pil_out.size)
        pil_out = pil_out.resize((int(round(pil_out.width * scale)), int(round(pil_out.height * scale))), Image.Resampling.LANCZOS)

    out_path = os.path.join(OUT_DIR, out_name)
    pil_out.save(out_path, optimize=True)
    print(f"  EXTRACTED CLEAN RGBA -> {out_path} ({pil_out.width}x{pil_out.height}, {os.path.getsize(out_path)/1024:.0f} KB)")


if __name__ == "__main__":
    # Expects pairs: src_path out_name
    args = sys.argv[1:]
    for i in range(0, len(args), 2):
        extract_chroma_green_rgba(args[i], args[i + 1])
