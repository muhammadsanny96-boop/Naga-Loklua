"""
NAGA LOKLUA V6 — 3-STYLE HUMAN CHARACTER CONCEPT COMPARISON SHEET
Renders the Fisherman Husband (tanggui + tangguk) & Wife (selendang + sarung) directly over
our real `env_02_afternoon.jpg` Sungai Amandit backdrop in 3 genuinely distinct artistic directions
so the user can compare and choose visually before we rebuild `FolkloreCharacters2D.tsx`!
"""
import math
import os
import shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(ROOT, "public", "assets", "v3", "env_02_afternoon.jpg")
OUT_PATH = os.path.join(ROOT, "out", "concept_characters_3styles.jpg")
ART_PATH = r"C:\Users\nitro\.gemini\antigravity\brain\ade47522-763b-465a-bd30-4ddbc567dcda\concept_characters_3styles.jpg"


def load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\georgia.ttf" if not bold else r"C:\Windows\Fonts\georgiab.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def poly_blur_shade(canvas: Image.Image, pts: list, fill: tuple, blur: float = 0.0):
    if blur <= 0.1:
        ImageDraw.Draw(canvas).polygon(pts, fill=fill)
        return
    tmp = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(tmp).polygon(pts, fill=fill)
    tmp = tmp.filter(ImageFilter.GaussianBlur(radius=blur))
    canvas.alpha_composite(tmp)


def draw_graceful_couple(panel: Image.Image, style: str):
    """
    Draws anatomically graceful (~6.5-head) Fisherman Husband & Wife directly onto a 540x960 RGBA panel
    in one of 3 distinct artistic styles:
      - 'A': Ghibli Folklore Illustration + Subtle Fabric Grain (expressive eyes, soft thin ink, natural folds)
      - 'B': Chiaroscuro Poetic Silhouette (Prince of Egypt / Klaus — rich shadow mass + molten gold rim-light)
      - 'C': Bright Modern Storybook Semi-Realistic (lineless soft painterly shading + sasirangan fabric detail)
    """
    W, H = panel.size
    # Render characters at 2x supersampling (1080x1920) for razor-crisp painterly curves!
    S = 2
    cw, ch = W * S, H * S
    layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # Palette per artistic direction
    if style == "A":
        # Ghibli Folklore: warm earthy sunlit tones, refined thin dark-umber ink, crisp chiaroscuro folds
        ink = (36, 22, 16, 205)
        ink_w = 3
        skin_base = (212, 152, 114, 255)
        skin_sh = (154, 96, 68, 215)
        skin_hi = (244, 198, 158, 180)
        h_shirt = (36, 70, 92, 255)
        h_shirt_sh = (18, 38, 54, 210)
        h_pants = (28, 36, 46, 255)
        w_kebaya = (146, 44, 38, 255)
        w_kebaya_sh = (88, 22, 22, 210)
        w_selendang = (218, 156, 62, 245)
        w_sarung = (56, 30, 38, 255)
        hat_col = (196, 146, 76, 255)
        rim = (255, 216, 128, 210)
        rim_w = 5
        eye_mode = "ghibli"
        sasirangan = False
    elif style == "B":
        # Chiaroscuro Poetic Silhouette (Prince of Egypt / Klaus): moody shadowed masses + dramatic golden rim!
        ink = (14, 10, 14, 235)
        ink_w = 2
        skin_base = (82, 48, 38, 255)
        skin_sh = (34, 20, 22, 235)
        skin_hi = (198, 134, 82, 165)
        h_shirt = (22, 32, 46, 255)
        h_shirt_sh = (12, 16, 26, 240)
        h_pants = (14, 18, 26, 255)
        w_kebaya = (54, 20, 24, 255)
        w_kebaya_sh = (26, 10, 15, 240)
        w_selendang = (132, 82, 34, 235)
        w_sarung = (24, 14, 20, 255)
        hat_col = (74, 50, 28, 255)
        rim = (255, 212, 104, 248)
        rim_w = 7
        eye_mode = "subtle"
        sasirangan = False
    else:
        # Bright Modern Storybook Semi-Realistic: lineless painterly warmth + rich sasirangan motifs!
        ink = (96, 58, 38, 88)
        ink_w = 2
        skin_base = (226, 170, 128, 255)
        skin_sh = (176, 118, 84, 175)
        skin_hi = (254, 216, 178, 195)
        h_shirt = (46, 92, 118, 255)
        h_shirt_sh = (26, 58, 78, 185)
        h_pants = (36, 48, 62, 255)
        w_kebaya = (172, 54, 42, 255)
        w_kebaya_sh = (114, 30, 26, 185)
        w_selendang = (238, 178, 74, 248)
        w_sarung = (74, 38, 48, 255)
        hat_col = (214, 164, 88, 255)
        rim = (255, 234, 164, 195)
        rim_w = 4
        eye_mode = "realistic"
        sasirangan = True

    # Wooden river jetty deck at bottom (y=1545..1920 in 2x space)
    deck_y = 1545
    d.rectangle([0, deck_y, cw, ch], fill=(56, 36, 22, 255))
    for py in range(deck_y, ch, 44):
        d.line([(0, py), (cw, py)], fill=(34, 20, 12, 180), width=4)
    d.line([(0, deck_y), (cw, deck_y)], fill=(198, 146, 86, 150), width=5)

    # Ground contact shadows
    d.ellipse([215, 1548, 465, 1588], fill=(12, 8, 6, 125))
    d.ellipse([485, 1554, 765, 1598], fill=(12, 8, 6, 135))

    # ==================== 1. WIFE (Left, Graceful 6.5-Head Proportions, 3/4 Turn Right) ====================
    wx, wy = 340, 1565

    # Graceful draped sarung skirt (tapered waist -> gentle hip flare -> organic fabric hemline!)
    sarung_pts = [
        (wx - 54, wy - 335),
        (wx + 52, wy - 335),
        (wx + 68, wy - 220),
        (wx + 74, wy - 24),
        (wx - 70, wy - 20),
        (wx - 68, wy - 210),
    ]
    d.polygon(sarung_pts, fill=w_sarung)
    # Soft vertical drapery fold shadows & golden woven songket hem
    poly_blur_shade(layer, [(wx + 10, wy - 330), (wx + 66, wy - 220), (wx + 72, wy - 24), (wx + 18, wy - 22)], (10, 6, 10, 120), blur=8)
    d = ImageDraw.Draw(layer)
    d.line([(wx - 68, wy - 76), (wx + 72, wy - 76)], fill=(214, 158, 66, 200 if style != "B" else 110), width=8)
    d.line([(wx - 69, wy - 58), (wx + 73, wy - 58)], fill=(158, 52, 36, 200 if style != "B" else 90), width=5)
    # Delicate bare feet peeking below sarung
    d.ellipse([wx - 44, wy - 26, wx - 4, wy - 4], fill=skin_sh)
    d.ellipse([wx + 8, wy - 24, wx + 50, wy - 2], fill=skin_base)

    # Graceful sloped-shoulder kebaya torso (tapered natural waist, soft peplum!)
    kebaya_pts = [
        (wx - 24, wy - 532),  # left neck base
        (wx + 24, wy - 532),  # right neck base
        (wx + 58, wy - 504),  # sloped right shoulder
        (wx + 50, wy - 385),  # tapered waist
        (wx + 64, wy - 312),  # curved kebaya hip flare
        (wx - 62, wy - 312),
        (wx - 50, wy - 388),
        (wx - 58, wy - 504),  # sloped left shoulder
    ]
    d.polygon(kebaya_pts, fill=w_kebaya)
    if sasirangan:
        # Subtle traditional Banjar sasirangan undulating diagonal wave stripes!
        for k in range(-2, 4):
            pts_s = [(wx - 50 + j * 14, wy - 485 + k * 34 + j * 8 + math.sin(j * 1.4) * 5) for j in range(8)]
            d.line(pts_s, fill=(238, 178, 86, 125), width=4)
    poly_blur_shade(layer, [(wx + 8, wy - 522), (wx + 56, wy - 500), (wx + 62, wy - 314), (wx + 12, wy - 314)], w_kebaya_sh, blur=10)
    d = ImageDraw.Draw(layer)

    # Flowing curved golden Banjar selendang sash draping organically over shoulder & hip!
    sel_pts = [
        (wx - 48, wy - 512),
        (wx - 22, wy - 522),
        (wx + 58, wy - 356),
        (wx + 42, wy - 265),
        (wx + 14, wy - 278),
        (wx + 32, wy - 350),
    ]
    d.polygon(sel_pts, fill=w_selendang)
    if style != "C":
        d.polygon(kebaya_pts, outline=ink, width=ink_w)

    # Natural tapered sleeved arms (gently clasped/resting forward, NOT stiff cylinders!)
    # Back arm
    d.polygon([(wx + 42, wy - 500), (wx + 66, wy - 486), (wx + 94, wy - 368), (wx + 74, wy - 360)], fill=w_kebaya_sh)
    # Front arm gracefully bent toward husband
    d.polygon([(wx - 56, wy - 498), (wx - 34, wy - 492), (wx - 44, wy - 394), (wx + 14, wy - 356), (wx + 4, wy - 336), (wx - 66, wy - 384)], fill=w_kebaya)
    d.ellipse([wx + 4, wy - 356, wx + 32, wy - 332], fill=skin_base)

    # Slender anatomical neck + soft chin shadow
    d.polygon([(wx - 17, wy - 568), (wx + 17, wy - 568), (wx + 21, wy - 524), (wx - 21, wy - 524)], fill=skin_sh)

    # Graceful 3/4 sculpted head (refined oval-jawline, NOT big round ball!)
    hx, hy = wx + 4, wy - 616
    # Traditional Banjar dark hair bun (gelung) resting gracefully at back of head
    d.ellipse([hx - 68, hy - 14, hx - 16, hy + 40], fill=(22, 14, 15, 255))
    d.arc([hx - 66, hy - 12, hx - 18, hy + 38], 130, 270, fill=rim, width=4)
    # Sculpted jawline face contour
    face_w = [
        (hx - 40, hy - 22),
        (hx - 36, hy + 18),
        (hx - 14, hy + 46),
        (hx + 8, hy + 54),   # delicate chin point (3/4 right)
        (hx + 32, hy + 36),
        (hx + 42, hy + 4),
        (hx + 40, hy - 28),
        (hx, hy - 54),
    ]
    d.polygon(face_w, fill=skin_base)
    poly_blur_shade(layer, [(hx - 40, hy - 18), (hx - 34, hy + 20), (hx - 8, hy + 48), (hx + 4, hy + 52), (hx - 8, hy + 12), (hx - 16, hy - 28)], skin_sh, blur=7)
    poly_blur_shade(layer, [(hx + 10, hy - 24), (hx + 38, hy - 20), (hx + 38, hy + 14), (hx + 16, hy + 30)], skin_hi, blur=8)
    d = ImageDraw.Draw(layer)
    if style != "C":
        d.line(face_w + [face_w[0]], fill=ink, width=ink_w)

    # Sweeping dark parted hair silhouette framing forehead & cheek
    hair_w = [
        (hx - 46, hy - 4),
        (hx - 48, hy - 44),
        (hx - 14, hy - 66),
        (hx + 28, hy - 58),
        (hx + 46, hy - 26),
        (hx + 36, hy - 16),
        (hx + 14, hy - 34),
        (hx - 16, hy - 28),
        (hx - 36, hy + 4),
    ]
    d.polygon(hair_w, fill=(24, 16, 16, 255))
    # Subtle golden hair sheen
    d.arc([hx - 34, hy - 58, hx + 34, hy - 16], 205, 330, fill=rim, width=4)

    # Expressive face features (varies meaningfully by style!)
    if eye_mode == "ghibli":
        # Refined Ghibli-folklore expressive eyes (upper lash arch, warm dark iris, bright glint, delicate nose & gentle lips!)
        for ex, ey, erx in [(hx - 8, hy + 2, 10), (hx + 22, hy + 2, 9)]:
            d.ellipse([ex - erx, ey - 7, ex + erx, ey + 7], fill=(246, 240, 232, 255))
            d.ellipse([ex - 5, ey - 6, ex + 6, ey + 6], fill=(38, 22, 16, 255))
            d.ellipse([ex - 2, ey - 4, ex + 2, ey], fill=(255, 252, 242, 255))
            d.arc([ex - erx - 2, ey - 9, ex + erx + 2, ey + 5], 195, 345, fill=(24, 14, 12, 255), width=4)
            d.arc([ex - erx, ey - 18, ex + erx, ey - 6], 200, 340, fill=(38, 24, 18, 215), width=3)
        d.line([(hx + 8, hy + 6), (hx + 12, hy + 20), (hx + 6, hy + 23)], fill=(122, 74, 52, 195), width=2)
        d.arc([hx - 4, hy + 26, hx + 18, hy + 38], 15, 165, fill=(138, 62, 54, 225), width=3)
    elif eye_mode == "subtle":
        # Chiaroscuro poetic minimal eyes catching warm sunset glint!
        for ex, ey in [(hx - 6, hy + 3), (hx + 22, hy + 3)]:
            d.line([(ex - 8, ey - 2), (ex + 8, ey - 2)], fill=(16, 10, 12, 235), width=4)
            d.ellipse([ex - 2, ey - 1, ex + 4, ey + 4], fill=(255, 214, 134, 190))
        d.line([(hx + 9, hy + 8), (hx + 13, hy + 21)], fill=(255, 194, 112, 120), width=2)
        d.arc([hx - 2, hy + 28, hx + 16, hy + 38], 20, 160, fill=(176, 104, 72, 175), width=2)
    else:
        # Modern storybook realistic soft shading eyes & warm lips
        for ex, ey, erx in [(hx - 8, hy + 2, 9), (hx + 22, hy + 2, 8.5)]:
            d.ellipse([ex - erx, ey - 5.5, ex + erx, ey + 5.5], fill=(250, 244, 236, 250))
            d.ellipse([ex - 4.5, ey - 5, ex + 5, ey + 5], fill=(64, 38, 24, 255))
            d.ellipse([ex - 1.5, ey - 3.5, ex + 2, ey], fill=(255, 255, 248, 255))
            d.arc([ex - erx - 1, ey - 7, ex + erx + 1, ey + 4], 195, 345, fill=(56, 32, 24, 220), width=3)
            d.arc([ex - erx, ey - 16, ex + erx, ey - 6], 200, 340, fill=(68, 42, 28, 175), width=2)
        d.line([(hx + 8, hy + 6), (hx + 13, hy + 20), (hx + 6, hy + 23)], fill=(148, 94, 66, 165), width=2)
        d.polygon([(hx - 3, hy + 33), (hx + 7, hy + 30), (hx + 18, hy + 33), (hx + 7, hy + 38)], fill=(176, 82, 74, 215))

    # Dramatic golden sunset rim highlight hugging left/top edge of wife!
    d.line([(hx + 28, hy - 56), (hx + 44, hy - 14), (hx + 36, hy + 34)], fill=rim, width=rim_w)
    d.line([(wx - 58, wy - 504), (wx - 50, wy - 388), (wx - 70, wy - 20)], fill=rim, width=rim_w)

    # ==================== 2. HUSBAND (Right, Tall Graceful 6.8-Head Fisherman Holding Tangguk!) ====================
    mx, my = 620, 1576

    # Natural tapered muscular calves & bare feet (ZERO stick legs!)
    left_calf = [(mx - 54, my - 150), (mx - 20, my - 150), (mx - 26, my - 22), (mx - 48, my - 22)]
    right_calf = [(mx + 14, my - 150), (mx + 50, my - 150), (mx + 44, my - 22), (mx + 20, my - 22)]
    d.polygon(left_calf, fill=skin_sh)
    d.polygon(right_calf, fill=skin_base)
    d.ellipse([mx - 56, my - 28, mx - 12, my - 4], fill=skin_sh)
    d.ellipse([mx + 14, my - 26, mx + 64, my - 2], fill=skin_base)

    # Natural draped knee-length fisherman trousers (curved organic stance, soft folds!)
    pants_pts = [
        (mx - 62, my - 355),
        (mx + 62, my - 355),
        (mx + 70, my - 235),
        (mx + 62, my - 138),
        (mx + 10, my - 138),
        (mx - 2, my - 245),
        (mx - 14, my - 138),
        (mx - 66, my - 138),
        (mx - 72, my - 235),
    ]
    d.polygon(pants_pts, fill=h_pants)
    poly_blur_shade(layer, [(mx + 6, my - 350), (mx + 66, my - 235), (mx + 60, my - 140), (mx + 12, my - 140)], (8, 10, 16, 115), blur=8)
    d = ImageDraw.Draw(layer)
    if style != "C":
        d.polygon(pants_pts, outline=ink, width=ink_w)

    # Graceful broad-shouldered tapered fisherman tunic (sloped shoulders, organic folds, knotted cloth waist sash!)
    tunic_pts = [
        (mx - 28, my - 588),
        (mx + 28, my - 588),
        (mx + 78, my - 554),  # sloped natural shoulder
        (mx + 66, my - 350),
        (mx - 64, my - 348),
        (mx - 76, my - 552),
    ]
    d.polygon(tunic_pts, fill=h_shirt)
    if sasirangan:
        for k in range(3):
            d.line([(mx - 64, my - 440 + k * 24), (mx + 64, my - 462 + k * 24)], fill=(124, 184, 206, 95), width=4)
    poly_blur_shade(layer, [(mx - 72, my - 548), (mx - 12, my - 580), (mx - 16, my - 352), (mx - 62, my - 350)], h_shirt_sh, blur=12)
    d = ImageDraw.Draw(layer)
    # V-neck opening & soft draped cloth waist sash (curved, NOT flat rectangle!)
    d.polygon([(mx - 20, my - 588), (mx + 20, my - 588), (mx + 4, my - 526)], fill=skin_base)
    sash_pts = [(mx - 68, my - 392), (mx + 68, my - 386), (mx + 66, my - 352), (mx - 66, my - 358)]
    d.polygon(sash_pts, fill=(176, 106, 46, 245) if style != "B" else (86, 48, 24, 245))
    d.line([(mx - 66, my - 374), (mx + 66, my - 369)], fill=(242, 198, 98, 195 if style != "B" else 120), width=4)
    if style != "C":
        d.polygon(tunic_pts, outline=ink, width=ink_w)

    # Neck & sculpted 3/4 masculine face
    d.polygon([(mx - 20, my - 624), (mx + 20, my - 624), (mx + 24, my - 582), (mx - 24, my - 582)], fill=skin_sh)
    mhx, mhy = mx + 6, my - 674
    face_m = [
        (mhx - 42, mhy - 22),
        (mhx - 38, mhy + 22),
        (mhx - 10, mhy + 54),
        (mhx + 14, mhy + 58),  # stronger masculine jaw
        (mhx + 38, mhy + 34),
        (mhx + 44, mhy - 4),
        (mhx + 40, mhy - 30),
        (mhx, mhy - 54),
    ]
    d.polygon(face_m, fill=skin_base)
    # Soft cast shadow from woven tanggui hat brim across forehead & eyes!
    poly_blur_shade(layer, [(mhx - 44, mhy - 34), (mhx + 44, mhy - 34), (mhx + 42, mhy + 2), (mhx - 40, mhy + 4)], (28, 14, 10, 140), blur=7)
    poly_blur_shade(layer, [(mhx - 42, mhy - 18), (mhx - 36, mhy + 24), (mhx - 6, mhy + 54), (mhx - 6, mhy + 6)], skin_sh, blur=8)
    d = ImageDraw.Draw(layer)
    if style != "C":
        d.line(face_m + [face_m[0]], fill=ink, width=ink_w)

    # Short dark hair peeking under hat
    d.polygon([(mhx - 45, mhy - 22), (mhx - 36, mhy + 6), (mhx - 30, mhy - 16), (mhx + 38, mhy - 18), (mhx + 44, mhy - 28), (mhx, mhy - 50)], fill=(22, 14, 14, 255))

    # Expressive masculine eyes, brows & gentle determined mouth
    if eye_mode == "ghibli":
        for ex, ey, erx in [(mhx - 6, mhy + 4, 10), (mhx + 24, mhy + 4, 9)]:
            d.ellipse([ex - erx, ey - 6, ex + erx, ey + 6], fill=(244, 238, 230, 255))
            d.ellipse([ex - 5, ey - 5.5, ex + 5.5, ey + 5.5], fill=(34, 20, 14, 255))
            d.ellipse([ex - 2, ey - 3.5, ex + 2, ey], fill=(255, 252, 240, 255))
            d.line([(ex - erx - 2, ey - 10), (ex + erx + 2, ey - 12)], fill=(28, 16, 12, 240), width=4)
        d.line([(mhx + 11, mhy + 8), (mhx + 16, mhy + 24), (mhx + 9, mhy + 27)], fill=(116, 68, 46, 205), width=2)
        d.arc([mhx - 2, mhy + 32, mhy * 0 + mhx + 22, mhy + 42], 12, 168, fill=(108, 52, 42, 220), width=3)
    elif eye_mode == "subtle":
        for ex, ey in [(mhx - 4, mhy + 5), (mhx + 24, mhy + 5)]:
            d.line([(ex - 9, ey - 4), (ex + 9, ey - 5)], fill=(14, 9, 10, 240), width=4)
            d.ellipse([ex - 2, ey - 1, ex + 4, ey + 4], fill=(255, 212, 126, 185))
        d.line([(mhx + 12, mhy + 10), (mhx + 16, mhy + 25)], fill=(255, 194, 112, 120), width=2)
        d.line([(mhx + 1, mhy + 37), (mhx + 20, mhy + 36)], fill=(166, 98, 66, 175), width=3)
    else:
        for ex, ey, erx in [(mhx - 6, mhy + 4, 9), (mhx + 24, mhy + 4, 8.5)]:
            d.ellipse([ex - erx, ey - 5.5, ex + erx, ey + 5.5], fill=(248, 242, 234, 250))
            d.ellipse([ex - 4.5, ey - 5, ex + 5, ey + 5], fill=(58, 34, 22, 255))
            d.ellipse([ex - 1.5, ey - 3.5, ex + 2, ey], fill=(255, 255, 246, 255))
            d.line([(ex - erx - 1, ey - 10), (ex + erx + 1, ey - 12)], fill=(54, 32, 22, 200), width=4)
        d.line([(mhx + 11, mhy + 8), (mhx + 16, mhy + 24), (mhx + 9, mhy + 27)], fill=(144, 90, 62, 175), width=2)
        d.arc([mhx - 2, mhy + 32, mhx + 22, mhy + 42], 12, 168, fill=(146, 72, 58, 210), width=3)

    # Woven conical Kalimantan Tanggui hat with graceful curved silhouette!
    hat_pts = [
        (mhx - 152, mhy - 18),
        (mhx - 4, mhy - 124),
        (mhx + 158, mhy - 14),
        (mhx + 4, mhy - 28),
    ]
    d.polygon(hat_pts, fill=hat_col)
    # Woven bamboo ribs & warm sunlit rim!
    for u in np.linspace(-0.85, 0.85, 9):
        bx = mhx + u * 145
        by = mhy - 18 - (1 - abs(u)) * 10
        d.line([(mhx - 4, mhy - 122), (bx, by)], fill=(72, 44, 20, 125 if style != "B" else 95), width=2)
    d.line([(mhx - 152, mhy - 18), (mhx - 4, mhy - 124), (mhx + 158, mhy - 14)], fill=rim, width=rim_w)

    # Extended natural arm holding bamboo Tangguk fish scoop!
    arm_pts = [
        (mx + 58, my - 556),
        (mx + 78, my - 538),
        (mx + 165, my - 486),
        (mx + 228, my - 466),
        (mx + 222, my - 442),
        (mx + 152, my - 458),
        (mx + 52, my - 512),
    ]
    d.polygon(arm_pts, fill=h_shirt)
    # Bare forearm near wrist + hand gripping tangguk handle
    d.polygon([(mx + 165, my - 484), (mx + 228, my - 466), (mx + 222, my - 442), (mx + 158, my - 458)], fill=skin_base)
    d.ellipse([mx + 214, my - 472, mx + 246, my - 440], fill=skin_base)
    # Bamboo Tangguk scoop extending gracefully over Sungai Amandit!
    d.line([(mx + 218, my - 458), (mx + 332, my - 372)], fill=(96, 56, 26, 250), width=11)
    d.pieslice([mx + 278, my - 414, mx + 448, my - 294], 12, 198, fill=(176, 126, 62, 245) if style != "B" else (62, 42, 24, 245))
    d.arc([mx + 278, my - 414, mx + 448, my - 294], 12, 198, fill=rim, width=rim_w)

    # Dramatic golden rim-light along right/sunward contour of husband!
    d.line([(mx + 78, my - 554), (mx + 66, my - 350), (mx + 62, my - 138)], fill=rim, width=rim_w)
    d.line([(mhx + 40, mhy - 26), (mhx + 44, mhy + 2), (mhx + 36, mhy + 34)], fill=rim, width=rim_w)

    # For Style A & C, apply a subtle organic painterly cloth/brush grain over opaque pixels!
    if style in ("A", "C"):
        arr = np.asarray(layer, dtype=np.float32)
        rng = np.random.default_rng(600 + ord(style))
        grain = rng.normal(1.0, 0.032 if style == "A" else 0.024, (ch // 2, cw // 2, 1)).astype(np.float32)
        grain_up = np.repeat(np.repeat(grain, 2, axis=0), 2, axis=1)
        arr[:, :, :3] = np.clip(arr[:, :, :3] * grain_up, 0, 255)
        layer = Image.fromarray(arr.astype(np.uint8), mode="RGBA")

    # Downsample 2x -> 1x with LANCZOS for buttery-smooth cinema anti-aliasing!
    layer_1x = layer.resize((W, H), Image.Resampling.LANCZOS)
    panel.alpha_composite(layer_1x)


def main():
    bg_src = Image.open(ENV_PATH).convert("RGB").resize((540, 960), Image.Resampling.LANCZOS)
    PW, PH = 540, 960
    GAP = 24
    TOP_H = 126
    BOT_H = 112
    total_w = PW * 3 + GAP * 4
    total_h = PH + TOP_H + BOT_H

    sheet = Image.new("RGB", (total_w, total_h), (12, 16, 22))
    sd = ImageDraw.Draw(sheet)

    f_title = load_font(38, bold=True)
    f_sub = load_font(22, bold=False)
    f_badge = load_font(28, bold=True)
    f_cap = load_font(19, bold=False)

    sd.text((GAP, 24), "PILIHAN GAYA KARAKTER MANUSIA — NAGA LOKLUA V6", fill=(248, 242, 228), font=f_title)
    sd.text((GAP, 74), "Perbandingan langsung di atas latar Sungai Amandit asli (proporsi anggun ~6,5 kepala, tanpa kesan kotak/kartun)", fill=(208, 198, 178), font=f_sub)

    specs = [
        ("A", "GAYA A (Recommended)", "Ilustrasi Folklore Ghibli + Tekstur Kain", "Proporsi anggun, mata ekspresif, lipatan organik", (246, 194, 88)),
        ("B", "GAYA B", "Chiaroscuro / Siluet Puitis (Prince of Egypt)", "Bayangan dalam & rim-light emas tajam, sangat mistis", (255, 164, 72)),
        ("C", "GAYA C", "Semi-Realistis Cerah & Sasirangan Detil", "Tanpa garis tebal, warna cerah, motif kain Banjar", (116, 224, 214)),
    ]

    for idx, (code, label, title, desc, accent) in enumerate(specs):
        x0 = GAP + idx * (PW + GAP)
        y0 = TOP_H
        panel = bg_src.copy().convert("RGBA")
        draw_graceful_couple(panel, code)

        # Subtle dark bottom bar for caption legibility
        sheet.paste(panel.convert("RGB"), (x0, y0))
        sd.rectangle([x0 - 2, y0 - 2, x0 + PW + 2, y0 + PH + 2], outline=accent, width=3)

        # Top badge pill on panel
        sd.rounded_rectangle([x0 + 18, y0 + 18, x0 + PW - 18, y0 + 70], radius=10, fill=(14, 18, 26))
        sd.text((x0 + 32, y0 + 27), label, fill=accent, font=f_badge)

        # Bottom description under panel
        sd.text((x0 + 4, y0 + PH + 16), title, fill=(248, 242, 228), font=f_badge)
        sd.text((x0 + 4, y0 + PH + 54), desc, fill=(196, 188, 172), font=f_cap)

    sheet.save(OUT_PATH, quality=94)
    shutil.copy2(OUT_PATH, ART_PATH)
    print(f"Saved 3-style character concept sheet -> {OUT_PATH} ({os.path.getsize(OUT_PATH)/1024:.0f} KB)")


if __name__ == "__main__":
    main()
