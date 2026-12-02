"""
NAGA LOKLUA V2 — 10-Scene Layered Cinematic Sound Design
Synthesizes physically-modeled stereo 48 kHz SFX strictly synced to `public/audio/timing.json`:
  - Scene 01: Deep Sungai Amandit current + nocturnal insects + underwater dragon glide rumble
  - Scene 02: Golden afternoon river + birdsong + rhythmic tangguk water scoops
  - Scene 03: Heavy tangguk lift splash + crystalline glowing egg hum + splash back into river
  - Scene 04: Warm hearth firewood crackle + boiling clay belanga pot simmer
  - Scene 05: Erupting fire whoosh + shattering wooden walls + twin dragon roars + huge river plunge
  - Scene 06: Massive foaming waterfall surge + deep sovereign Naga Asli roar echoing in gorge
  - Scene 07: Night river current + crackling bamboo torch + soft emotional wind
  - Scene 08: Torrential rain + jagged thunder strikes + colliding dragon roars + roaring whirlpool
  - Scene 09: Sudden eerie silence -> slow underwater crimson blood surfacing ripple
  - Scene 10: Serene golden morning river + gentle farewell wake + tropical dawn birdsong
"""
import json
import os
import wave
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, "public", "audio")
SR = 48000
RNG = np.random.default_rng(202611302)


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


def env_fade(n: int, atk_s: float = 0.15, rel_s: float = 0.25) -> np.ndarray:
    e = np.ones(n)
    a = min(int(atk_s * SR), n // 3)
    r = min(int(rel_s * SR), n // 3)
    if a > 0:
        e[:a] = np.linspace(0, 1, a) ** 1.3
    if r > 0:
        e[-r:] = np.linspace(1, 0, r) ** 1.5
    return e


def river_ambience(dur: float, mode: str = "day") -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    nz = RNG.normal(0, 1.0, n)
    flow = sosfilt(butter(2, [220 / (SR * 0.5), 2200 / (SR * 0.5)], btype="bandpass", output="sos"), nz)
    ripple = 0.72 + 0.28 * np.sin(2 * np.pi * 0.36 * t) * np.cos(2 * np.pi * 0.17 * t)
    nature = np.zeros(n)
    if mode == "night":
        cr = np.sin(2 * np.pi * 4120.0 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 15.0 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * t))
        nature += 0.04 * cr
    elif mode == "storm":
        rain = sosfilt(butter(2, [1400 / (SR * 0.5), 8500 / (SR * 0.5)], btype="bandpass", output="sos"), RNG.normal(0, 0.65, n))
        wind = sosfilt(butter(2, [140 / (SR * 0.5), 620 / (SR * 0.5)], btype="bandpass", output="sos"), RNG.normal(0, 0.55, n)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.55 * t))
        nature += 0.75 * rain + 0.65 * wind
    else:
        for bt in [1.4, 4.6, 7.8, 11.2]:
            if bt < dur - 0.5:
                p = int(bt * SR)
                ln = int(0.15 * SR)
                tt = np.arange(ln) / SR
                f = 2450 + 950 * np.sin(2 * np.pi * 11.0 * tt)
                nature[p : p + ln] += 0.12 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.15) ** 2
    return (0.28 * flow * ripple + nature) * env_fade(n, 0.5, 0.7)


def hearth_fire_and_boil(dur: float) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    low = sosfilt(butter(2, 220 / (SR * 0.5), btype="lowpass", output="sos"), RNG.normal(0, 0.45, n))
    snaps = np.zeros(n)
    for pos in RNG.integers(0, max(1, n - 400), size=int(dur * 12)):
        ln = int(RNG.integers(80, 240))
        snaps[pos : pos + ln] += RNG.normal(0, RNG.uniform(0.3, 0.9), ln) * np.exp(-np.arange(ln) / (ln * 0.22))
    snaps = sosfilt(butter(2, [1200 / (SR * 0.5), 7200 / (SR * 0.5)], btype="bandpass", output="sos"), snaps)
    # Boiling clay pot bubbles
    bubbles = np.zeros(n)
    for _ in range(int(dur * 9)):
        p = int(RNG.uniform(0.1, dur - 0.15) * SR)
        ln = int(RNG.uniform(0.03, 0.06) * SR)
        tt = np.arange(ln) / SR
        f = RNG.uniform(220, 460) * (1.0 + 1.0 * (tt / (ln / SR)))
        if p + ln < n:
            bubbles[p : p + ln] += 0.30 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / (ln / SR)) ** 2
    return (0.30 * low + 0.65 * snaps + 0.55 * bubbles) * env_fade(n, 0.4, 0.5)


def water_splash(dur: float = 1.35, heavy: bool = False) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    nz = RNG.normal(0, 1.0, n)
    lo = sosfilt(butter(2, [110 / (SR * 0.5), 680 / (SR * 0.5)], btype="bandpass", output="sos"), nz)
    hi = sosfilt(butter(2, [750 / (SR * 0.5), 4800 / (SR * 0.5)], btype="bandpass", output="sos"), nz)
    env = np.exp(-t * (2.5 if heavy else 4.0)) * (1.0 - np.exp(-t * 140.0))
    return ((0.68 * lo + 0.45 * hi) if heavy else (0.38 * lo + 0.62 * hi)) * env


def dragon_roar(dur: float = 2.6, pitch_hz: float = 68.0) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    f_curve = pitch_hz * (1.18 - 0.28 * (t / dur) + 0.08 * np.sin(2 * np.pi * 6.5 * t))
    ph = 2 * np.pi * np.cumsum(f_curve) / SR
    growl = 0.58 * np.sin(ph) + 0.34 * np.tanh(2.6 * np.sin(0.5 * ph)) + 0.24 * np.sin(2 * ph)
    breath = sosfilt(butter(2, [200 / (SR * 0.5), 1850 / (SR * 0.5)], btype="bandpass", output="sos"), RNG.normal(0, 0.55, n))
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.72 * np.exp(-t * 0.45)
    return (growl + breath) * env


def magical_egg_hum(dur: float = 4.0) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    pulse = 0.65 + 0.35 * np.sin(2 * np.pi * 2.4 * t)
    sig = 0.5 * np.sin(2 * np.pi * 440.0 * t) + 0.35 * np.sin(2 * np.pi * 659.25 * t) + 0.25 * np.sin(2 * np.pi * 880.0 * t + np.sin(2 * np.pi * 4.2 * t))
    return sig * pulse * env_fade(n, 0.4, 0.6)


def timber_shatter(dur: float = 2.6) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    nz = RNG.normal(0, 1.0, n)
    rumble = sosfilt(butter(2, [55 / (SR * 0.5), 340 / (SR * 0.5)], btype="bandpass", output="sos"), nz) * np.exp(-t * 1.3)
    cracks = np.zeros(n)
    for pos in [0.12, 0.38, 0.68, 1.02, 1.42]:
        if pos < dur - 0.15:
            p = int(pos * SR)
            ln = int(0.12 * SR)
            cr = sosfilt(butter(2, [450 / (SR * 0.5), 4200 / (SR * 0.5)], btype="bandpass", output="sos"), RNG.normal(0, 0.95, ln))
            cracks[p : p + ln] += cr * np.exp(-np.arange(ln) / (ln * 0.24))
    return (0.65 * rumble + 0.88 * cracks) * env_fade(n, 0.05, 0.35)


def thunder_strike(dur: float = 2.8) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    nz = RNG.normal(0, 1.0, n)
    crack = sosfilt(butter(2, [600 / (SR * 0.5), 5500 / (SR * 0.5)], btype="bandpass", output="sos"), nz) * np.exp(-t * 9.5)
    roll = sosfilt(butter(2, [42 / (SR * 0.5), 250 / (SR * 0.5)], btype="bandpass", output="sos"), nz) * np.exp(-t * 1.15)
    return 0.78 * crack + 0.82 * roll


def cinematic_whoosh(dur: float = 0.85, lo_f: float = 150.0, hi_f: float = 1500.0) -> np.ndarray:
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    nz = RNG.normal(0, 1.0, n)
    lo = sosfilt(butter(2, [lo_f / (SR * 0.5), 650 / (SR * 0.5)], btype="bandpass", output="sos"), nz)
    hi = sosfilt(butter(2, [650 / (SR * 0.5), hi_f / (SR * 0.5)], btype="bandpass", output="sos"), nz)
    env = np.sin(np.pi * t / dur) ** 1.6
    u = np.clip(t / dur, 0, 1)
    return ((1 - u) * lo + u * hi) * env


def gentle_kandangan_rain(dur: float) -> np.ndarray:
    """Warm, silky, non-hissy tropical Kandangan rain on wooden eaves & wet street + soft distant thunder."""
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    nz = RNG.normal(0, 1.0, n)
    # Warm pink-tilted low-mid rain bed (220 - 2100 Hz ONLY — ZERO harsh 4-8 kHz white-noise static hiss!)
    warm_bed = sosfilt(butter(3, [220 / (SR * 0.5), 2100 / (SR * 0.5)], btype="bandpass", output="sos"), nz)
    eaves_body = sosfilt(butter(2, [140 / (SR * 0.5), 680 / (SR * 0.5)], btype="bandpass", output="sos"), RNG.normal(0, 0.75, n))
    mod = 0.84 + 0.16 * np.sin(2 * np.pi * 0.24 * t)

    # Organic individual raindrops pattering gently on wet leaves & puddles (warm musical water ticks)
    drops = np.zeros(n)
    for _ in range(int(dur * 34)):
        p = int(RNG.uniform(0.04, max(0.1, dur - 0.08)) * SR)
        ln = int(RNG.uniform(0.010, 0.024) * SR)
        if p + ln < n:
            tt = np.arange(ln) / SR
            f = RNG.uniform(950, 2250)
            amp = RNG.uniform(0.06, 0.16)
            drops[p : p + ln] += amp * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 175.0)

    # Subtle distant soft rolling thunder murmur (pure warm cinematic atmosphere, never loud!)
    thunder = np.zeros(n)
    if dur > 4.0:
        tp = int(min(dur * 0.35, 2.2) * SR)
        tln = min(n - tp, int(3.8 * SR))
        if tln > 100:
            tt = np.arange(tln) / SR
            rmb = sosfilt(butter(2, [42 / (SR * 0.5), 145 / (SR * 0.5)], btype="bandpass", output="sos"), RNG.normal(0, 1.0, tln))
            thunder[tp : tp + tln] = rmb * np.sin(np.pi * tt / (tln / SR)) ** 1.3 * 0.34

    return (0.28 * warm_bed * mod + 0.24 * eaves_body + 0.85 * drops + thunder) * env_fade(n, 0.45, 0.85)


def main():
    with open(os.path.join(AUDIO_DIR, "timing.json"), "r", encoding="utf-8") as f:
        timing = json.load(f)

    total_sec = timing["totalSec"]
    n_samples = int(round(total_sec * SR))
    buf = np.zeros((2, n_samples), dtype=np.float64)
    sc = {s["id"]: s for s in timing["scenes"]}

    # 01: Opening Bookend — Warm silky Kandangan night rain (non-hissy!) + mystical flashback whoosh
    s1a, s1b = sc[1]["startSec"], sc[1]["endSec"]
    add_stereo(buf, gentle_kandangan_rain(s1b - s1a + 0.35), s1a, pan=0.0, gain=0.19)
    add_stereo(buf, cinematic_whoosh(0.95, 130, 1200), s1b - 0.55, gain=0.20)

    # 02: Flashback Sungai Amandit — misty underwater glide -> golden afternoon river + tangguk scoops
    s2a, s2b = sc[2]["startSec"], sc[2]["endSec"]
    add_stereo(buf, dragon_roar(2.0, 56.0), s2a + 0.15, pan=0.10, gain=0.18)
    add_stereo(buf, river_ambience(s2b - s2a, "day"), s2a, gain=0.25)
    for dt in [2.6, 5.2]:
        if s2a + dt < s2b - 0.4:
            add_stereo(buf, water_splash(1.0, False), s2a + dt, pan=-0.15 + 0.08 * dt, gain=0.23)

    # 03: Heavy lift + glowing dragon egg hum + splash back
    s3a, s3b = sc[3]["startSec"], sc[3]["endSec"]
    add_stereo(buf, river_ambience(s3b - s3a, "night"), s3a, gain=0.20)
    add_stereo(buf, water_splash(1.4, True), s3a + 0.9, pan=-0.15, gain=0.28)
    add_stereo(buf, magical_egg_hum(5.0), s3a + 2.4, pan=0.1, gain=0.20)
    add_stereo(buf, water_splash(1.2, False), s3a + (s3b - s3a) * 0.58, pan=0.2, gain=0.24)

    # 04: Warm stilt house interior hearth fire & boiling belanga pot
    s4a, s4b = sc[4]["startSec"], sc[4]["endSec"]
    add_stereo(buf, hearth_fire_and_boil(s4b - s4a), s4a, pan=0.0, gain=0.28)

    # 05: Metamorphosis — timber walls shattering + twin dragon roars + huge plunge into Sungai Amandit!
    s5a, s5b = sc[5]["startSec"], sc[5]["endSec"]
    add_stereo(buf, cinematic_whoosh(1.0, 120, 2200), s5a + 0.1, gain=0.30)
    add_stereo(buf, timber_shatter(2.8), s5a + (s5b - s5a) * 0.35, gain=0.38)
    add_stereo(buf, dragon_roar(2.4, 82.0), s5a + (s5b - s5a) * 0.48, pan=-0.2, gain=0.32)
    add_stereo(buf, water_splash(2.0, True), s5b - 1.8, pan=0.15, gain=0.36)

    # 06: Sovereign Naga Asli rises from deep liang cavern
    s6a, s6b = sc[6]["startSec"], sc[6]["endSec"]
    add_stereo(buf, river_ambience(s6b - s6a, "night"), s6a, gain=0.22)
    add_stereo(buf, water_splash(1.8, True), s6a + 0.6, gain=0.32)
    add_stereo(buf, dragon_roar(3.2, 52.0), s6a + 1.2, pan=0.0, gain=0.36)

    # 07: Intimate riverbank oath — night water + flickering torch crackle
    s7a, s7b = sc[7]["startSec"], sc[7]["endSec"]
    add_stereo(buf, river_ambience(s7b - s7a, "night"), s7a, gain=0.20)
    add_stereo(buf, hearth_fire_and_boil(s7b - s7a) * 0.35, s7a, pan=-0.35, gain=0.14)

    # 08: Epic Storm Battle! Rain + thunder + colliding dragon roars + churning vortex
    s8a, s8b = sc[8]["startSec"], sc[8]["endSec"]
    add_stereo(buf, river_ambience(s8b - s8a, "storm"), s8a, gain=0.36)
    add_stereo(buf, thunder_strike(2.8), s8a + 0.15, pan=-0.2, gain=0.40)
    add_stereo(buf, dragon_roar(2.2, 58.0), s8a + 1.5, pan=0.25, gain=0.34)
    add_stereo(buf, water_splash(1.8, True), s8a + 2.6, pan=-0.2, gain=0.34)
    add_stereo(buf, dragon_roar(2.0, 86.0), s8a + 4.4, pan=-0.25, gain=0.32)
    add_stereo(buf, thunder_strike(2.4), s8a + 5.6, pan=0.25, gain=0.36)
    add_stereo(buf, water_splash(2.0, True), s8b - 1.5, pan=0.0, gain=0.38)

    # 09: Sudden chilling silence -> gentle crimson blood surfacing ripple
    s9a, s9b = sc[9]["startSec"], sc[9]["endSec"]
    red_cue = timing.get("bloodCueSec", timing.get("redBloodCueSec", s9a + 3.2))
    add_stereo(buf, water_splash(1.6, False), red_cue, pan=0.0, gain=0.18)
    add_stereo(buf, river_ambience(max(1.5, s9b - red_cue), "night"), red_cue, gain=0.16)

    # 10: Golden sunrise river + distant farewell wake + dawn birdsong
    s10a, s10b = sc[10]["startSec"], sc[10]["endSec"]
    add_stereo(buf, river_ambience(s10b - s10a, "day"), s10a, gain=0.24)
    add_stereo(buf, water_splash(1.4, False), s10a + 1.4, pan=0.2, gain=0.15)
    add_stereo(buf, cinematic_whoosh(0.85, 160, 1200), s10b - 0.45, gain=0.18)

    # 11: Closing Bookend — Warm silky Kandangan night rain (non-hissy!) + subtle night ambience
    s11a, s11b = sc[11]["startSec"], sc[11]["endSec"]
    add_stereo(buf, gentle_kandangan_rain(s11b - s11a), s11a, pan=0.0, gain=0.20)
    add_stereo(buf, river_ambience(s11b - s11a, "night"), s11a, pan=0.0, gain=0.06)

    pk = np.max(np.abs(buf)) + 1e-9
    buf *= (10 ** (-4.0 / 20.0)) / pk

    out_wav = os.path.join(AUDIO_DIR, "sfx.wav")
    interleaved = np.clip(np.round(buf.T * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(interleaved.tobytes())
    print(f"NAGA LOKLUA V2 SFX GENERATED: {out_wav} ({total_sec:.2f}s stereo 48kHz)")


if __name__ == "__main__":
    main()
