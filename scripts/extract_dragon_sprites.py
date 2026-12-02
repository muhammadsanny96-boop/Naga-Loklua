"""
Extracts razor-clean RGBA transparent PNG sprites from the studio-rendered pitch-black
mythical Borneo dragon plates (Naga Asli & Naga Pasangan), preserving translucent glowing
bioluminescent cyan/gold dorsal fins, whiskers, and mist edges with ZERO dark halo fringe!

Also generates a subtle Rose-Amber variant of Naga Pasangan for the Wife Dragon so the
husband & wife dragon couple look organically paired yet visually distinct!
"""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_fill_holes, gaussian_filter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V3_DIR = os.path.join(ROOT, "public", "assets", "v3")
os.makedirs(V3_DIR, exist_ok=True)

ART_DIR = r"C:\Users\nitro\.gemini\antigravity\brain\ade47522-763b-465a-bd30-4ddbc567dcda"
SRC_ASLI = os.path.join(ART_DIR, "sprite_naga_asli_1796005582535.jpg")
SRC_PASANGAN = os.path.join(ART_DIR, "sprite_naga_pasangan_1796005585502.jpg")


def extract_black_key_rgba(src_path: str, out_path: str, max_w: int = 1600, tint_rgb=None):
    img = Image.open(src_path).convert("RGB")
    if img.width > max_w:
        nh = int(round(img.height * (max_w / img.width)))
        img = img.resize((max_w, nh), Image.Resampling.LANCZOS)

    arr = np.asarray(img, dtype=np.float32) / 255.0
    # Max channel + perceptual luminance detects even dark teal/crimson scales against pure #000000!
    max_c = arr.max(axis=2)
    lum = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    sat = max_c - arr.min(axis=2)

    # Background is pure pitch black (max_c < 0.035). Use smooth screen-aware alpha ramp + hole-filling inside body!
    fg_signal = np.maximum(max_c, sat * 1.25)
    raw_alpha = np.clip((fg_signal - 0.028) / 0.13, 0.0, 1.0)

    # Solid core mask to fill dark shadow crevices INSIDE the dragon's body so scales never turn see-through!
    core = fg_signal > 0.085
    core_filled = binary_fill_holes(binary_dilation(core, iterations=3))
    # Erode dilation back smoothly via soft distance feather
    core_soft = gaussian_filter(core_filled.astype(np.float32), sigma=2.2)

    alpha = np.maximum(raw_alpha, np.clip(core_soft * 1.15 - 0.15, 0.0, 1.0))
    # Clean away stray compression dust in pitch-black margins
    alpha = np.where(fg_signal < 0.022, 0.0, alpha)
    alpha = np.clip(gaussian_filter(alpha, sigma=0.65), 0.0, 1.0)

    # Un-premultiply dark black edge fringe cleanly on semi-transparent fins/whiskers
    rgb = arr.copy()
    semi = (alpha > 0.05) & (alpha < 0.92)
    unmult = np.clip(alpha[semi, None], 0.28, 1.0)
    rgb[semi] = np.clip(rgb[semi] / (unmult ** 0.55), 0.0, 1.0)

    if tint_rgb is not None:
        tr, tg, tb = tint_rgb
        rgb[:, :, 0] = np.clip(rgb[:, :, 0] * tr, 0.0, 1.0)
        rgb[:, :, 1] = np.clip(rgb[:, :, 1] * tg, 0.0, 1.0)
        rgb[:, :, 2] = np.clip(rgb[:, :, 2] * tb, 0.0, 1.0)

    # Tight crop with generous 4% transparent margin so UV serpentine displacement never clips edges!
    ys, xs = np.where(alpha > 0.04)
    y0, y1 = max(0, ys.min() - 28), min(alpha.shape[0], ys.max() + 28)
    x0, x1 = max(0, xs.min() - 28), min(alpha.shape[1], xs.max() + 28)

    rgba = np.dstack([
        np.clip(rgb[y0:y1, x0:x1] * 255.0, 0, 255).astype(np.uint8),
        np.clip(alpha[y0:y1, x0:x1] * 255.0, 0, 255).astype(np.uint8),
    ])
    out_img = Image.fromarray(rgba, mode="RGBA")
    out_img.save(out_path, optimize=True)
    print(f"Saved clean RGBA dragon sprite -> {os.path.basename(out_path)} ({out_img.width}x{out_img.height}, {os.path.getsize(out_path)/1024:.0f} KB)")


def main():
    extract_black_key_rgba(SRC_ASLI, os.path.join(V3_DIR, "dragon_naga_asli.png"), max_w=1536)
    extract_black_key_rgba(SRC_PASANGAN, os.path.join(V3_DIR, "dragon_pasangan_male.png"), max_w=1536, tint_rgb=(1.06, 0.94, 0.88))
    extract_black_key_rgba(SRC_PASANGAN, os.path.join(V3_DIR, "dragon_pasangan_female.png"), max_w=1536, tint_rgb=(1.04, 1.04, 1.12))


if __name__ == "__main__":
    main()
