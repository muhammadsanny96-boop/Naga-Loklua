"""
NAGA LOKLUA V14 — Storybook Dialogue Pop & Character-Tuned Wooden/Marimba Typing SFX
Reads exact scene boundaries from `public/audio/timing.json` and the unified 13-bubble
manifest `src/timeline/dialogueCues.json` (shared 1:1 with `StorySpeechBubble.tsx`).
Synthesizes warm, tactile, in-key (D-minor / D-major pentatonic) storybook bubble pops
and soft rosewood/marimba typewriter blips adapted per speaker & scene emotion, outputting
`public/audio/dialogue_sfx.wav` (48 kHz 16-bit stereo).
"""
import json
import os
import wave
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, "public", "audio")
CUES_PATH = os.path.join(ROOT, "src", "timeline", "dialogueCues.json")
SR = 48000
RNG = np.random.default_rng(202612014)

# Character voice palettes — tuned harmoniously to D minor / D major pentatonic
SPEAKER_PROFILES = {
    "abah": {
        "pop_hz": 265.0,
        "notes": [293.66, 329.63, 349.23, 392.00, 440.00],  # D3-A3 warm low rosewood marimba
        "lp_hz": 2800.0,
        "decay": 36.0,
        "tap_amt": 0.24,
    },
    "uma": {
        "pop_hz": 430.0,
        "notes": [440.00, 493.88, 523.25, 587.33, 659.25],  # A4-E5 gentle warm kalimba-wood
        "lp_hz": 3400.0,
        "decay": 42.0,
        "tap_amt": 0.20,
    },
    "anak": {
        "pop_hz": 560.0,
        "notes": [587.33, 659.25, 739.99, 880.00],          # D5-A5 cheerful D-major wood xylophone
        "lp_hz": 4400.0,
        "decay": 48.0,
        "tap_amt": 0.22,
    },
    "anak_sad": {
        "pop_hz": 410.0,
        "notes": [440.00, 493.88, 523.25, 587.33],          # tender delicate celesta-wood
        "lp_hz": 2300.0,
        "decay": 30.0,
        "tap_amt": 0.14,
    },
    "anak_whisper": {
        "pop_hz": 340.0,
        "notes": [349.23, 392.00, 440.00, 523.25],          # ultra-soft hushed tearful wood tap
        "lp_hz": 1750.0,
        "decay": 26.0,
        "tap_amt": 0.10,
    },
    "warga": {
        "pop_hz": 365.0,
        "notes": [349.23, 392.00, 440.00, 523.25],          # friendly mid-warm bamboo woodblock
        "lp_hz": 3300.0,
        "decay": 44.0,
        "tap_amt": 0.23,
    },
    "sleep": {
        "pop_hz": 320.0,
        "notes": [349.23],
        "lp_hz": 1500.0,
        "decay": 24.0,
        "tap_amt": 0.06,
    },
}


def compute_char_times(text: str, chars_per_sec: float, pop_delay_sec: float) -> list[float]:
    """Exact 1:1 mirror of `computeCharTimes()` in `src/typography/StorySpeechBubble.tsx`."""
    times: list[float] = []
    t = pop_delay_sec
    base_dt = 1.0 / max(1.0, chars_per_sec)
    for i, ch in enumerate(text):
        times.append(t)
        if ch == " ":
            t += base_dt * 0.55
        elif ch == ",":
            t += base_dt * 2.0
        elif ch in ".!?":
            prev_same = i > 0 and text[i - 1] == ch
            t += base_dt * (1.15 if prev_same else 1.75)
        else:
            t += base_dt
    return times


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


def storybook_bubble_pop(base_hz: float, mood: str, lp_hz: float) -> np.ndarray:
    """Warm organic wooden/parchment pop as the speech bubble springs open."""
    dur = 0.095 if mood != "urgent" else 0.080
    n = int(round(dur * SR))
    t = np.arange(n) / SR

    # Smooth upward pitch curve (rounded acoustic bubble pop, never plastic/beepy)
    sweep_hi = 1.38 if mood == "urgent" else (1.22 if mood == "warm" else 1.14)
    f_curve = base_hz * (0.68 + (sweep_hi - 0.68) * (1.0 - np.exp(-t * 58.0)))
    ph = 2.0 * np.pi * np.cumsum(f_curve) / SR

    body = (
        0.74 * np.sin(ph) * np.exp(-t * 36.0)
        + 0.24 * np.sin(2.02 * ph) * np.exp(-t * 72.0)
    )

    # Subtle tactile parchment puff (soft warm bandpass burst, ~16 ms)
    puff_n = min(n, int(0.020 * SR))
    puff = np.zeros(n)
    nz = RNG.normal(0, 1.0, puff_n) * np.exp(-np.arange(puff_n) / (0.0055 * SR))
    puff[:puff_n] = sosfilt(
        butter(2, [900.0 / (SR * 0.5), min(3200.0, lp_hz) / (SR * 0.5)], btype="bandpass", output="sos"),
        nz,
    ) * (0.22 if mood == "urgent" else 0.14)

    # Soft mallet attack (2.2 ms) prevents clicks
    atk = min(int(0.0022 * SR), n // 6)
    env = np.ones(n)
    env[:atk] = np.linspace(0.0, 1.0, atk) ** 1.2
    sig = (body + puff) * env

    cut = min(lp_hz * 1.1, 4600.0) if mood != "whisper" else min(lp_hz, 1650.0)
    sig = sosfilt(butter(2, cut / (SR * 0.5), btype="lowpass", output="sos"), sig)
    return sig


def storybook_type_blip(freq_hz: float, decay: float, lp_hz: float, tap_amt: float, mood: str, accent: float = 1.0) -> np.ndarray:
    """Cozy rosewood marimba + soft mechanical felt-key typewriter tap."""
    dur = 0.068
    n = int(round(dur * SR))
    t = np.arange(n) / SR

    # Slight organic micro pitch drop on strike (real wooden bar physics)
    f_curve = freq_hz * (1.0 + 0.035 * np.exp(-t * 140.0))
    ph = 2.0 * np.pi * np.cumsum(f_curve) / SR

    # Rosewood marimba fundamental + wooden 2nd/4th bar overtones
    marimba = (
        0.72 * np.sin(ph) * np.exp(-t * decay)
        + 0.18 * np.sin(2.0 * ph + 0.2) * np.exp(-t * decay * 1.9)
        + 0.14 * np.sin(3.98 * ph) * np.exp(-t * decay * 3.4)
    )

    # Tactile felt-hammer typewriter key tap (~10 ms warm click)
    tap_n = min(n, int(0.014 * SR))
    tap = np.zeros(n)
    raw_tap = RNG.normal(0, 1.0, tap_n) * np.exp(-np.arange(tap_n) / (0.0028 * SR))
    hi_tap = min(3800.0, max(1800.0, lp_hz * 1.15))
    tap[:tap_n] = sosfilt(
        butter(2, [950.0 / (SR * 0.5), hi_tap / (SR * 0.5)], btype="bandpass", output="sos"),
        raw_tap,
    ) * (tap_amt * (1.28 if mood == "urgent" else 1.0))

    atk = min(int(0.0018 * SR), n // 8)
    env = np.ones(n)
    env[:atk] = np.linspace(0.0, 1.0, atk) ** 1.1
    sig = (marimba + tap) * env * accent

    sig = sosfilt(butter(2, min(lp_hz, 4800.0) / (SR * 0.5), btype="lowpass", output="sos"), sig)
    return sig


def main():
    with open(os.path.join(AUDIO_DIR, "timing.json"), "r", encoding="utf-8") as f:
        timing = json.load(f)
    with open(CUES_PATH, "r", encoding="utf-8") as f:
        cues = json.load(f)

    fps = float(timing.get("fps", 30))
    total_sec = float(timing["totalSec"])
    n_samples = int(round(total_sec * SR))
    buf = np.zeros((2, n_samples), dtype=np.float64)
    sc = {s["id"]: s for s in timing["scenes"]}

    print("Synthesizing storybook dialogue pop & typewriter SFX:")
    for cue in cues:
        sid = cue["sceneId"]
        s_info = sc[sid]
        dur_frames = int(s_info["durationFrames"])
        start_frame_rel = int(round(dur_frames * float(cue["startRatio"])))
        pop_sec = float(s_info["startSec"]) + start_frame_rel / fps

        speaker = cue["speaker"]
        prof = SPEAKER_PROFILES.get(speaker, SPEAKER_PROFILES["warga"])
        mood = cue["mood"]
        vol = float(cue.get("volume", 0.9))
        # Subtle spatial stereo pan following the bubble's horizontal X position on 1080px canvas
        pan = float(np.clip((float(cue["x"]) / 1080.0 - 0.5) * 0.85, -0.42, 0.42))

        # 1. Warm storybook pop right as bubble opens
        pop_sig = storybook_bubble_pop(prof["pop_hz"], mood, prof["lp_hz"])
        pop_gain = vol * (0.95 if cue["soundMode"] == "pop_only" else 0.88)
        add_stereo(buf, pop_sig, pop_sec, pan=pan, gain=pop_gain)

        # 2. Synced character-tuned marimba/wood typing blips
        tap_count = 0
        last_tap_rel = -1.0
        if cue["soundMode"] == "pop_and_type":
            text = cue["text"]
            char_times = compute_char_times(text, float(cue["charsPerSec"]), float(cue["popDelaySec"]))
            notes = prof["notes"]
            min_gap = 0.056 if mood != "urgent" else 0.050

            for idx, (ch, ct) in enumerate(zip(text, char_times)):
                if ch == " ":
                    continue
                # Don't spam clicks on repeated ellipsis dots ("...") or repeated "!!"
                if ch in ".!?" and idx > 0 and text[idx - 1] == ch:
                    continue
                if ct - last_tap_rel < min_gap:
                    continue

                # Gentle musical pitch selection from speaker's pentatonic scale
                note_idx = (ord(ch) + idx * 2) % len(notes)
                freq = notes[note_idx]
                if ch == "?":
                    freq *= 1.122  # subtle upward whole-step curiosity lift
                elif ch == "!":
                    freq *= 1.059  # gentle emphatic semitone lift
                elif mood == "urgent":
                    freq *= 1.06

                # Organic human velocity micro-variation
                accent = 0.88 + 0.22 * RNG.random()
                if idx == 0 or (idx > 0 and text[idx - 1] == " "):
                    accent *= 1.10  # slight word-start emphasis

                blip = storybook_type_blip(
                    freq_hz=freq,
                    decay=prof["decay"],
                    lp_hz=prof["lp_hz"],
                    tap_amt=prof["tap_amt"],
                    mood=mood,
                    accent=accent,
                )
                add_stereo(buf, blip, pop_sec + ct, pan=pan, gain=vol * 0.54)
                last_tap_rel = ct
                tap_count += 1

        print(
            f"  [{cue['id']:10s}] S{sid:02d} @ {pop_sec:6.2f}s | {speaker:12s} ({mood:7s}) | "
            f"pan={pan:+.2f} | taps={tap_count:2d} | \"{cue['text']}\""
        )

    # Subtle cozy room glue (tiny 28ms early reflection so wood taps feel organic inside the film world)
    d1 = int(0.024 * SR)
    d2 = int(0.041 * SR)
    wet = np.zeros_like(buf)
    wet[0, d1:] += 0.14 * buf[1, :-d1]
    wet[1, d2:] += 0.12 * buf[0, :-d2]
    buf = buf + wet

    pk = np.max(np.abs(buf)) + 1e-12
    buf *= (10 ** (-4.0 / 20.0)) / pk

    out_wav = os.path.join(AUDIO_DIR, "dialogue_sfx.wav")
    interleaved = np.clip(np.round(buf.T * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(interleaved.tobytes())
    print(f"\nSTORYBOOK DIALOGUE SFX READY: {out_wav} ({total_sec:.2f}s stereo 48kHz)")


if __name__ == "__main__":
    main()
