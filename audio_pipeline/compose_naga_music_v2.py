"""
NAGA LOKLUA V2 — 10-Movement Cinematic Folklore Orchestral & Ethnic Banjar Score
Matches exact 10-scene timestamps in `public/audio/timing.json`:
  01. Prolog (Mystery Drone + Bronze Gong + River Shimmer)
  02. Tepian Amandit (Warm Golden-Hour Banjar Panting + Lyrical Suling)
  03. Dua Telur Misterius (Mystical Gamelan Harmonics + Suspense Pad)
  04. Malam di Rumah Panggung (Intimate Hearth Minor Strings + Warm Pulse)
  05. Transformasi Naga (Accelerating Heartbeat Drums + Rising Dramatic Crescendo)
  06. Sang Penguasa Sungai (Deep Regal Brass-like Sub-Drone + Sovereign Gong)
  07. Sumpah Darah Biru & Merah (Deeply Emotional Suling Lament + Tender Panting)
  08. Pertarungan Lubuk Amandit (Fierce Storm Kendang/Taiko Percussion + Epic Tension)
  09. Takdir Darah Merah (1.5s Chilling Drop into Silence -> Mournful Gong & Weeping Elegy)
  10. Kepergian & Warisan (Radiant Golden Dawn D-Major Resolution + Lush Hall Reverb)
"""
import json
import os
import wave
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, "public", "audio")
SR = 48000

NOTE = {
    "D1": 36.71, "A1": 55.00,
    "D2": 73.42, "E2": 82.41, "F2": 87.31, "F#2": 92.50, "G2": 98.00, "A2": 110.00, "Bb2": 116.54, "B2": 123.47,
    "C3": 130.81, "C#3": 138.59, "D3": 146.83, "E3": 164.81, "F3": 174.61, "F#3": 185.00, "G3": 196.00, "A3": 220.00, "Bb3": 233.08, "B3": 246.94,
    "C4": 261.63, "C#4": 277.18, "D4": 293.66, "E4": 329.63, "F4": 349.23, "F#4": 369.99, "G4": 392.00, "A4": 440.00, "Bb4": 466.16, "B4": 493.88,
    "C5": 523.25, "C#5": 554.37, "D5": 587.33, "E5": 659.25, "F5": 698.46, "F#5": 739.99, "A5": 880.00,
}


def add_stereo(buf: np.ndarray, sig: np.ndarray, start_s: float, pan: float = 0.0, gain: float = 1.0):
    i0 = int(round(start_s * SR))
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    if i0 >= buf.shape[1] or len(sig) == 0:
        return
    i1 = min(buf.shape[1], i0 + len(sig))
    if i1 <= i0:
        return
    seg = sig[: i1 - i0] * gain
    ang = (pan + 1.0) * 0.25 * np.pi
    buf[0, i0:i1] += seg * np.cos(ang)
    buf[1, i0:i1] += seg * np.sin(ang)


def cinema_strings(freq: float, dur: float, bright: float = 0.38) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    vib = 1.0 + 0.003 * np.sin(2 * np.pi * 4.4 * t)
    ph = 2 * np.pi * freq * np.cumsum(vib) / SR
    sig = (
        0.52 * np.sin(ph)
        + 0.24 * np.sin(2 * ph + 0.3)
        + 0.14 * bright * np.sin(3 * ph + 0.7)
        + 0.07 * bright * np.sin(4 * ph)
        + 0.30 * np.sin(ph * 1.0035)
        + 0.22 * np.sin(ph * 0.9968)
    )
    atk = min(int(0.8 * SR), n // 3)
    rel = min(int(1.0 * SR), n // 3)
    env = np.ones(n)
    if atk > 0:
        env[:atk] = np.sin(np.linspace(0, np.pi / 2, atk)) ** 2
    if rel > 0:
        env[-rel:] = np.cos(np.linspace(0, np.pi / 2, rel)) ** 2
    sos = butter(2, min(4200.0, 800.0 + bright * 2800.0) / (SR * 0.5), btype="lowpass", output="sos")
    return sosfilt(sos, sig * env)


def brass_swell(freq: float, dur: float) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    ph = 2 * np.pi * freq * t
    sig = np.tanh(1.8 * (0.65 * np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.20 * np.sin(3 * ph)))
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.15
    sos = butter(2, 950.0 / (SR * 0.5), btype="lowpass", output="sos")
    return sosfilt(sos, sig * env)


def panting_pluck(freq: float, dur: float = 1.25) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    env = np.exp(-t * 3.5) * (1.0 - np.exp(-t * 240.0))
    sig = (
        0.58 * np.sin(2 * np.pi * freq * t)
        + 0.30 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 2.4)
        + 0.16 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 5.0)
    )
    sos = butter(2, 3400.0 / (SR * 0.5), btype="lowpass", output="sos")
    return sosfilt(sos, sig * env)


def suling_note(freq: float, dur: float) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    vib = 1.0 + 0.007 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.35, 0, 1)
    ph = 2 * np.pi * freq * np.cumsum(vib) / SR
    rng = np.random.default_rng(int(freq * 41))
    breath = sosfilt(
        butter(2, [max(180.0, freq * 0.7) / (SR * 0.5), min(6000.0, freq * 2.6) / (SR * 0.5)], btype="bandpass", output="sos"),
        rng.normal(0, 0.065, n),
    )
    sig = 0.78 * np.sin(ph) + 0.18 * np.sin(2 * ph) + breath
    atk = min(int(0.18 * SR), n // 3)
    rel = min(int(0.28 * SR), n // 3)
    env = np.ones(n)
    if atk > 0:
        env[:atk] = np.linspace(0, 1, atk) ** 1.4
    if rel > 0:
        env[-rel:] = np.linspace(1, 0, rel) ** 1.6
    return sig * env


def bronze_gong(freq: float = 65.4, dur: float = 5.0) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    env = np.exp(-t * 0.75) * (1.0 - np.exp(-t * 95.0))
    mod = 1.0 + 0.012 * np.sin(2 * np.pi * 2.3 * t)
    ph = 2 * np.pi * freq * np.cumsum(mod) / SR
    return (0.65 * np.sin(ph) + 0.25 * np.sin(1.52 * ph) + 0.12 * np.sin(2.38 * ph)) * env


def war_drum(pitch: float = 72.0, dur: float = 0.34, slap: bool = False) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    f = pitch * (1.0 + 0.95 * np.exp(-t * 32.0))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (10.0 if not slap else 19.0))
    if slap:
        rng = np.random.default_rng(int(pitch * 23))
        nz = sosfilt(butter(2, [550 / (SR * 0.5), 3200 / (SR * 0.5)], btype="bandpass", output="sos"), rng.normal(0, 0.36, n))
        body += nz * np.exp(-t * 34.0)
    return body


def rebana_hadrah(kind: str = "dung", dur: float = 0.30) -> np.ndarray:
    """Rich, warm traditional Banjar Sinoman Hadrah / Rebana frame drum ('dung' deep warm skin or 'tak' woody rim)."""
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    if kind == "dung":
        f = 122.0 * (1.0 + 0.52 * np.exp(-t * 32.0))
        body = (
            0.78 * np.sin(2 * np.pi * np.cumsum(f) / SR)
            + 0.30 * np.sin(2 * np.pi * 1.98 * np.cumsum(f) / SR) * np.exp(-t * 4.0)
            + 0.14 * np.sin(2 * np.pi * 3.02 * np.cumsum(f) / SR) * np.exp(-t * 9.0)
        ) * np.exp(-t * 9.5)
        return body * (1.0 - np.exp(-t * 260.0))
    rng = np.random.default_rng(1987)
    f = 310.0 * (1.0 + 0.38 * np.exp(-t * 46.0))
    rim = 0.62 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 21.0)
    snap = sosfilt(butter(2, [750 / (SR * 0.5), 3200 / (SR * 0.5)], btype="bandpass", output="sos"), rng.normal(0, 0.34, n)) * np.exp(-t * 36.0)
    # Delicate soft brass rebana ring (warm, non-harsh)
    jingle = 0.08 * np.sin(2 * np.pi * 4320.0 * t) * np.exp(-t * 32.0)
    return (rim + snap + jingle) * (1.0 - np.exp(-t * 320.0))


def shimmer_chime(freq: float, dur: float = 2.8) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    env = np.exp(-t * 1.35) * (1.0 - np.exp(-t * 180.0))
    return (0.65 * np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * 2.003 * freq * t) + 0.10 * np.sin(2 * np.pi * 3.0 * freq * t)) * env


def hall_reverb(stereo: np.ndarray, wet: float = 0.32) -> np.ndarray:
    out = stereo.copy()
    delays_ms = [(31.1, 0.44), (47.3, 0.38), (67.9, 0.32), (97.1, 0.26), (139.7, 0.22)]
    rev = np.zeros_like(stereo)
    for k, (ms, fb) in enumerate(delays_ms):
        d = int(round((ms / 1000.0) * SR))
        ch_l = stereo[k % 2]
        ch_r = stereo[(k + 1) % 2]
        tap_l = np.zeros_like(ch_l)
        tap_r = np.zeros_like(ch_r)
        if d < len(ch_l):
            tap_l[d:] = ch_l[:-d] * fb
            tap_r[d:] = ch_r[:-d] * fb
        d2 = d * 2
        if d2 < len(ch_l):
            tap_l[d2:] += ch_l[:-d2] * (fb * fb * 0.85)
            tap_r[d2:] += ch_r[:-d2] * (fb * fb * 0.85)
        rev[0] += tap_l
        rev[1] += tap_r
    sos = butter(2, 4600.0 / (SR * 0.5), btype="lowpass", output="sos")
    rev[0] = sosfilt(sos, rev[0])
    rev[1] = sosfilt(sos, rev[1])
    return (1.0 - wet) * out + wet * rev


def main():
    with open(os.path.join(AUDIO_DIR, "timing.json"), "r", encoding="utf-8") as f:
        timing = json.load(f)

    total_sec = timing["totalSec"]
    n_samples = int(round(total_sec * SR))
    buf = np.zeros((2, n_samples), dtype=np.float64)
    sc = {s["id"]: s for s in timing["scenes"]}

    # 01. PEMBUKA BOOKEND: MALAM BAARAK NAGA KANDANGAN — Mystical warm Banjar hadrah/rebana + gamelan chimes + deep gong!
    s1a, s1b = sc[1]["startSec"], sc[1]["endSec"]
    add_stereo(buf, bronze_gong(73.42, 4.8), s1a + 0.12, pan=0.0, gain=0.28)
    add_stereo(buf, cinema_strings(NOTE["D2"], s1b - s1a + 1.0, 0.28), s1a, pan=-0.16, gain=0.24)
    add_stereo(buf, cinema_strings(NOTE["A2"], s1b - s1a + 1.0, 0.34), s1a + 0.35, pan=0.16, gain=0.19)
    # Authentic fuller warm Banjar Sinoman Hadrah rhythmic pulse (dung - tak - tak - dung - tak)
    hadrah_pat = [(0.00, "dung", 0.34, -0.22), (0.36, "tak", 0.23, 0.24), (0.58, "tak", 0.19, 0.18), (0.86, "dung", 0.31, -0.18), (1.18, "tak", 0.24, 0.25)]
    cycle = 1.48
    t_h = s1a + 0.25
    while t_h < s1b - 1.1:
        for off, kind, g, pn in hadrah_pat:
            if t_h + off < s1b - 0.9:
                add_stereo(buf, rebana_hadrah(kind), t_h + off, pan=pn, gain=g)
        t_h += cycle
    for dt, nt, pn in [(0.75, "A4", -0.32), (2.55, "D5", 0.32), (4.60, "F4", -0.22), (6.10, "A4", 0.25)]:
        if s1a + dt < s1b - 0.3:
            add_stereo(buf, shimmer_chime(NOTE[nt], 2.8), s1a + dt, pan=pn, gain=0.12)
    # Deep mystical transition gong into flashback
    add_stereo(buf, bronze_gong(65.4, 4.2), max(s1a, s1b - 0.65), pan=0.0, gain=0.26)

    # 02. TEPIAN AMANDIT — Warm golden afternoon panting lute + suling
    s2a, s2b = sc[2]["startSec"], sc[2]["endSec"]
    ch2 = [("D2", "F3", "A3"), ("Bb2", "F3", "D4"), ("G2", "D3", "Bb3"), ("A2", "E3", "C#4")]
    dt2 = (s2b - s2a) / len(ch2)
    for idx, ch in enumerate(ch2):
        t0 = s2a + idx * dt2
        add_stereo(buf, cinema_strings(NOTE[ch[0]], dt2 + 0.7, 0.34), t0, pan=0.0, gain=0.22)
        add_stereo(buf, cinema_strings(NOTE[ch[2]], dt2 + 0.7, 0.38), t0, pan=-0.22 if idx % 2 == 0 else 0.22, gain=0.13)
    arp2 = ["D4", "F4", "A4", "D5", "A4", "F4", "E4", "D4"]
    t, k = s2a + 0.2, 0
    while t < s2b - 0.3:
        add_stereo(buf, panting_pluck(NOTE[arp2[k % len(arp2)]], 1.2), t, pan=-0.3 + 0.6 * ((k % 3) / 2.0), gain=0.16)
        t += 0.44
        k += 1
    for dt, nt, dr in [(0.8, "A4", 2.0), (3.4, "F4", 2.2), (6.2, "E4", 2.2)]:
        if s2a + dt < s2b - 0.3:
            add_stereo(buf, suling_note(NOTE[nt], dr), s2a + dt, pan=0.22, gain=0.14)

    # 03. DUA TELUR MISTERIUS — Magical crystalline gamelan shimmer + low wonder pad
    s3a, s3b = sc[3]["startSec"], sc[3]["endSec"]
    add_stereo(buf, bronze_gong(87.31, 4.2), s3a + 0.2, pan=0.0, gain=0.22)
    add_stereo(buf, cinema_strings(NOTE["F2"], s3b - s3a + 0.8, 0.40), s3a, pan=-0.2, gain=0.22)
    add_stereo(buf, cinema_strings(NOTE["C3"], s3b - s3a + 0.8, 0.44), s3a, pan=0.2, gain=0.16)
    chime3 = ["A4", "D5", "F#4", "E5", "A4", "C#5", "D5", "F#5"]
    t, k = s3a + 0.25, 0
    while t < s3b - 0.3:
        add_stereo(buf, shimmer_chime(NOTE[chime3[k % len(chime3)]], 2.2), t, pan=-0.38 + 0.76 * ((k % 4) / 3.0), gain=0.10)
        t += 0.65
        k += 1

    # 04. MALAM DI RUMAH PANGGUNG — Intimate dark hearth strings & subtle dread
    s4a, s4b = sc[4]["startSec"], sc[4]["endSec"]
    add_stereo(buf, cinema_strings(NOTE["D2"], s4b - s4a + 0.8, 0.28), s4a, pan=0.0, gain=0.24)
    add_stereo(buf, cinema_strings(NOTE["Bb2"], s4b - s4a + 0.8, 0.34), s4a + 1.5, pan=-0.25, gain=0.17)
    add_stereo(buf, cinema_strings(NOTE["F3"], s4b - s4a, 0.34), s4a + 2.5, pan=0.25, gain=0.13)
    for dt in [0.8, 2.6, 4.4, 6.2]:
        if s4a + dt < s4b:
            add_stereo(buf, war_drum(62.0, 0.32, slap=False), s4a + dt, pan=0.0, gain=0.16)

    # 05. TRANSFORMASI NAGA — Accelerating heartbeat drums + brass swell + gong impact!
    s5a, s5b = sc[5]["startSec"], sc[5]["endSec"]
    add_stereo(buf, brass_swell(NOTE["D2"], s5b - s5a), s5a, pan=0.0, gain=0.28)
    add_stereo(buf, bronze_gong(73.42, 4.5), s5a + (s5b - s5a) * 0.42, pan=0.0, gain=0.35)
    t, step = s5a, 0
    while t < s5b - 0.2:
        p = (t - s5a) / max(1.0, s5b - s5a)
        beat = 0.34 - 0.11 * p
        add_stereo(buf, war_drum(74.0 if step % 2 == 0 else 118.0, 0.24, slap=(step % 2 == 1)), t, pan=-0.15 if step % 2 == 0 else 0.15, gain=0.24 + 0.10 * p)
        t += beat
        step += 1

    # 06. SANG PENGUASA SUNGAI — Towering low brass & sovereign bronze gong
    s6a, s6b = sc[6]["startSec"], sc[6]["endSec"]
    add_stereo(buf, bronze_gong(65.4, 5.5), s6a + 0.1, pan=0.0, gain=0.36)
    add_stereo(buf, brass_swell(NOTE["D2"], s6b - s6a + 0.6), s6a, pan=-0.2, gain=0.30)
    add_stereo(buf, cinema_strings(NOTE["A2"], s6b - s6a + 0.6, 0.52), s6a + 0.4, pan=0.2, gain=0.22)
    add_stereo(buf, cinema_strings(NOTE["F3"], s6b - s6a, 0.48), s6a + 1.2, pan=0.0, gain=0.14)

    # 07. SUMPAH DARAH BIRU & DARAH MERAH — Deeply emotional suling lament & tender panting
    s7a, s7b = sc[7]["startSec"], sc[7]["endSec"]
    add_stereo(buf, cinema_strings(NOTE["Bb2"], s7b - s7a + 0.8, 0.36), s7a, pan=-0.2, gain=0.22)
    add_stereo(buf, cinema_strings(NOTE["F3"], s7b - s7a + 0.8, 0.40), s7a, pan=0.2, gain=0.16)
    add_stereo(buf, cinema_strings(NOTE["D3"], s7b - s7a + 0.8, 0.36), s7a + 0.6, pan=0.0, gain=0.15)
    for dt, nt, dr in [(0.6, "A4", 2.2), (3.1, "Bb4", 2.0), (5.4, "A4", 2.4), (8.2, "F4", 2.5), (10.8, "D4", 2.6)]:
        if s7a + dt < s7b - 0.3:
            add_stereo(buf, suling_note(NOTE[nt], dr), s7a + dt, pan=0.15, gain=0.16)
            add_stereo(buf, panting_pluck(NOTE[nt] * 0.5, 1.4), s7a + dt, pan=-0.22, gain=0.15)

    # 08. PERTARUNGAN LUBUK AMANDIT — Epic storm war drums + fierce brass swells (cuts SHARP at end of Scene 08!)
    s8a, s8b = sc[8]["startSec"], sc[8]["endSec"]
    add_stereo(buf, bronze_gong(73.42, 4.0), s8a + 0.05, pan=0.0, gain=0.35)
    t, step = s8a, 0
    b8 = ["D2", "F2", "G2", "A2", "Bb2", "A2"]
    while t < s8b - 0.35:
        add_stereo(buf, war_drum(66.0 if step % 2 == 0 else 132.0, 0.28, slap=(step % 2 == 1)), t, pan=-0.2 if step % 2 == 0 else 0.2, gain=0.34 if step % 2 == 0 else 0.25)
        if step % 4 == 0:
            add_stereo(buf, brass_swell(NOTE[b8[(step // 4) % len(b8)]], 1.05), t, pan=0.0, gain=0.28)
        t += 0.23
        step += 1

    # 09. TAKDIR DARAH MERAH — CHILLING SILENCE for first 1.5s, then mournful gong & weeping string elegy!
    s9a, s9b = sc[9]["startSec"], sc[9]["endSec"]
    red_cue = timing.get("bloodCueSec", timing.get("redBloodCueSec", s9a + 3.2))
    add_stereo(buf, bronze_gong(73.42, 5.8), red_cue, pan=0.0, gain=0.32)
    dur9 = max(2.0, s9b - red_cue)
    for j, nt in enumerate(["D2", "A2", "D3", "F3", "A3", "D4"]):
        add_stereo(buf, cinema_strings(NOTE[nt], dur9 + 0.8, 0.36), red_cue + 0.15, pan=-0.4 + j * 0.16, gain=0.19 if j < 2 else 0.12)
    add_stereo(buf, suling_note(NOTE["F4"], min(3.0, dur9 * 0.45)), red_cue + 0.5, pan=0.15, gain=0.17)
    add_stereo(buf, suling_note(NOTE["E4"], min(2.8, dur9 * 0.45)), red_cue + 3.2, pan=-0.15, gain=0.16)

    # 10. KEPERGIAN DI FAJAR — Serene golden-dawn D-major strings & Banjar suling bridge
    s10a, s10b = sc[10]["startSec"], sc[10]["endSec"]
    dur10 = s10b - s10a
    prog10 = [
        ("D2", "A2", "D3", "F#3", "A3", "D4"),
        ("G2", "D3", "G3", "B3", "D4", "F#4"),
    ]
    dt10 = dur10 / len(prog10)
    for idx, ch in enumerate(prog10):
        t0 = s10a + idx * dt10
        for j, nt in enumerate(ch):
            add_stereo(buf, cinema_strings(NOTE[nt], dt10 + 1.1, 0.48), t0, pan=-0.42 + j * 0.16, gain=0.18 if j < 2 else 0.11)
        add_stereo(buf, shimmer_chime(NOTE[ch[-1]], 2.8), t0 + 0.1, pan=0.25 if idx % 2 else -0.25, gain=0.10)
    for dt, nt, dr in [(0.55, "F#4", 2.1), (2.8, "A4", 2.4)]:
        if s10a + dt < s10b - 0.3:
            add_stereo(buf, suling_note(NOTE[nt], dr), s10a + dt, pan=0.14, gain=0.15)
            add_stereo(buf, panting_pluck(NOTE[nt] * 0.5, 1.4), s10a + dt, pan=-0.22, gain=0.14)

    # 11. PENUTUP BOOKEND: TRADISI BAARAK NAGA & HUJAN HARI INI — Warm D-major Banjar hadrah + gamelan + emotional resolution!
    s11a, s11b = sc[11]["startSec"], sc[11]["endSec"]
    dur11 = s11b - s11a
    add_stereo(buf, bronze_gong(73.42, 5.4), s11a + 0.12, pan=0.0, gain=0.30)
    prog11 = [
        ("D2", "A2", "D3", "F#3", "A3", "D4"),
        ("G2", "D3", "G3", "B3", "D4", "F#4"),
        ("A2", "E3", "A3", "C#4", "E4", "A4"),
        ("D2", "A2", "D3", "F#3", "A3", "D4"),
    ]
    dt11 = dur11 / len(prog11)
    for idx, ch in enumerate(prog11):
        t0 = s11a + idx * dt11
        for j, nt in enumerate(ch):
            add_stereo(buf, cinema_strings(NOTE[nt], dt11 + 1.3, 0.50), t0, pan=-0.44 + j * 0.17, gain=0.19 if j < 2 else 0.12)
        add_stereo(buf, shimmer_chime(NOTE[ch[-1]], 3.2), t0 + 0.15, pan=0.26 if idx % 2 else -0.26, gain=0.11)
    # Warm festive-reverent Banjar Hadrah rhythm accompanying the Baarak Naga parade (gently fades out for final 2.5s gong!)
    t_h = s11a + 0.35
    while t_h < s11b - 2.6:
        fade_end = min(1.0, max(0.0, (s11b - 2.4 - t_h) / 2.2))
        for off, kind, g, pn in hadrah_pat:
            if t_h + off < s11b - 2.4:
                add_stereo(buf, rebana_hadrah(kind), t_h + off, pan=pn, gain=g * 0.88 * fade_end)
        t_h += cycle
    for dt, nt, dr in [(0.9, "F#4", 2.2), (3.8, "A4", 2.4), (7.0, "B4", 2.4), (10.2, "D5", 3.4)]:
        if s11a + dt < s11b - 1.0:
            add_stereo(buf, suling_note(NOTE[nt], dr), s11a + dt, pan=0.14, gain=0.15)
            add_stereo(buf, panting_pluck(NOTE[nt] * 0.5, 1.5), s11a + dt, pan=-0.20, gain=0.14)
    add_stereo(buf, bronze_gong(73.42, 5.5), max(s11a, s11b - 2.8), pan=0.0, gain=0.28)

    stereo = hall_reverb(buf, wet=0.32)
    fi = int(0.8 * SR)
    fo = int(2.6 * SR)
    stereo[:, :fi] *= np.linspace(0.0, 1.0, fi) ** 1.4
    stereo[:, -fo:] *= np.linspace(1.0, 0.0, fo) ** 1.8

    pk = np.max(np.abs(stereo)) + 1e-9
    stereo *= (10 ** (-6.0 / 20.0)) / pk

    out_wav = os.path.join(AUDIO_DIR, "music.wav")
    interleaved = np.clip(np.round(stereo.T * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(interleaved.tobytes())
    print(f"NAGA LOKLUA V2 MUSIC SCORE GENERATED: {out_wav} ({total_sec:.2f}s stereo 48kHz)")


if __name__ == "__main__":
    main()
