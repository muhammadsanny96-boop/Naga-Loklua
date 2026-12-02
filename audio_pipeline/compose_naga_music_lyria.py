"""
NAGA LOKLUA V14 — Studio-Grade Cinematic Nusantara Film Score via Google Lyria RealTime
Streams native 48 kHz 16-bit stereo instrumental music from `models/lyria-realtime-exp`
with live scene-by-scene orchestral & Indonesian/Borneo ethnic steering:
  - Act I–III (0.00s – 98.0s, Scale: F_MAJOR_D_MINOR): Baarak Opening -> Golden River ->
    Glowing Eggs -> Stilt House -> Curse Transformation -> Sovereign Dragon -> Tearful Oath ->
    Epic Storm Battle -> Tragic Red Blood Elegy
  - Act IV (95.0s – 126.23s, Scale: D_MAJOR_B_MINOR): Golden Dawn Farewell -> Joyful
    Triumphant Baarak Naga Legacy Finale
Caches raw studio masters in `public/audio/_lyria_score/`, crossfades smoothly into D Major
at Scene 10 sunrise, locks the iconic Scene 09 chilling drop + bronze gong cue to `bloodCueSec`,
and writes `public/audio/music.wav`.
"""
import argparse
import asyncio
import json
import os
import wave
import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, "public", "audio")
CACHE_DIR = os.path.join(AUDIO_DIR, "_lyria_score")
SR = 48000


def bronze_gong(freq: float = 73.42, dur: float = 5.6) -> np.ndarray:
    """Deep resonant Indonesian bronze gong for exact dramatic cues."""
    n = max(16, int(round(dur * SR)))
    t = np.arange(n) / SR
    shimmer = 1.0 + 0.14 * np.sin(2 * np.pi * 2.1 * t)
    sig = (
        0.54 * np.sin(2 * np.pi * freq * t) * np.exp(-t * 0.55)
        + 0.30 * np.sin(2 * np.pi * freq * 1.49 * t) * np.exp(-t * 0.85)
        + 0.18 * np.sin(2 * np.pi * freq * 2.02 * t) * np.exp(-t * 1.15)
        + 0.12 * np.sin(2 * np.pi * freq * 2.94 * t) * np.exp(-t * 1.75)
    ) * shimmer
    atk = min(int(0.025 * SR), n // 8)
    env = np.ones(n)
    env[:atk] = np.linspace(0, 1, atk) ** 0.8
    sos = butter(2, 1600.0 / (SR * 0.5), btype="lowpass", output="sos")
    return sosfilt(sos, sig * env)


def save_wav(path: str, stereo: np.ndarray):
    interleaved = np.clip(np.round(stereo.T * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(interleaved.tobytes())


def read_wav(path: str) -> np.ndarray:
    with wave.open(path, "rb") as w:
        assert w.getframerate() == SR
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    return raw.reshape(-1, w.getnchannels()).T[:2]


async def record_lyria_act(
    client: genai.Client,
    act_name: str,
    target_sec: float,
    bpm: int,
    scale: types.Scale,
    cues: list[dict],
    seed: int,
) -> np.ndarray:
    """
    Stream one continuous Lyria RealTime act (48kHz stereo PCM), steering prompts and
    musical parameters smoothly ahead of each scene transition.
    `cues`: sorted list of {t_sec, prompts: [(text, weight), ...], density, brightness, mute_drums}
    """
    print(f"\n[{act_name}] Connecting to models/lyria-realtime-exp (target={target_sec:.1f}s, bpm={bpm}, scale={scale.name})...")
    pcm_chunks: list[bytes] = []
    # Discard first 1.0s warm-up if needed? No — we collect target_sec + 2.0s and trim cleanly!
    total_bytes_needed = int(round((target_sec + 2.0) * SR * 4))  # 2 ch * 2 bytes = 4 bytes/frame
    bytes_collected = 0
    next_cue_idx = 0

    async with client.aio.live.music.connect(model="models/lyria-realtime-exp") as session:
        # Apply initial cue (t=0)
        c0 = cues[0]
        next_cue_idx = 1
        await session.set_weighted_prompts(
            prompts=[types.WeightedPrompt(text=txt, weight=wt) for txt, wt in c0["prompts"]]
        )
        await session.set_music_generation_config(
            config=types.LiveMusicGenerationConfig(
                bpm=bpm,
                scale=scale,
                temperature=1.0,
                guidance=4.2,
                density=c0["density"],
                brightness=c0["brightness"],
                mute_drums=c0.get("mute_drums", False),
                music_generation_mode=types.MusicGenerationMode.QUALITY,
                seed=seed,
            )
        )
        print(f"  t=  0.0s | Cue 0: {c0['label']} (density={c0['density']}, bright={c0['brightness']}, drums={'OFF' if c0.get('mute_drums') else 'ON'})")
        await session.play()

        async for msg in session.receive():
            sc_msg = getattr(msg, "server_content", None)
            if sc_msg and getattr(sc_msg, "audio_chunks", None):
                for ch in sc_msg.audio_chunks:
                    data = ch.data
                    if data:
                        pcm_chunks.append(data)
                        bytes_collected += len(data)

                elapsed_audio_sec = bytes_collected / (SR * 4.0)

                # Steer upcoming cues ~2.0s ahead of visual cut so transitions land musically on time
                while next_cue_idx < len(cues) and elapsed_audio_sec >= max(0.0, cues[next_cue_idx]["t_sec"] - 2.0):
                    ck = cues[next_cue_idx]
                    next_cue_idx += 1
                    await session.set_weighted_prompts(
                        prompts=[types.WeightedPrompt(text=txt, weight=wt) for txt, wt in ck["prompts"]]
                    )
                    await session.set_music_generation_config(
                        config=types.LiveMusicGenerationConfig(
                            bpm=bpm,
                            scale=scale,
                            temperature=1.0,
                            guidance=4.2,
                            density=ck["density"],
                            brightness=ck["brightness"],
                            mute_drums=ck.get("mute_drums", False),
                            music_generation_mode=types.MusicGenerationMode.QUALITY,
                            seed=seed,
                        )
                    )
                    print(
                        f"  t={elapsed_audio_sec:5.1f}s | Steered -> {ck['label']} "
                        f"(density={ck['density']}, bright={ck['brightness']}, drums={'OFF' if ck.get('mute_drums') else 'ON'})"
                    )

                if bytes_collected >= total_bytes_needed:
                    print(f"[{act_name}] Collected {elapsed_audio_sec:.2f}s of studio audio. Stopping stream.")
                    await session.stop()
                    break

    raw_bytes = b"".join(pcm_chunks)
    arr = np.frombuffer(raw_bytes, dtype=np.int16).astype(np.float64) / 32768.0
    stereo = arr.reshape(-1, 2).T
    return stereo


def build_cues_from_timing(timing: dict) -> tuple[list[dict], list[dict], float, float]:
    sc = {s["id"]: s for s in timing["scenes"]}
    total_sec = float(timing["totalSec"])
    act2_start = max(0.0, float(sc[10]["startSec"]) - 1.5)  # ~94.47s (overlap 1.8s into Scene 10)
    act1_dur = float(sc[10]["startSec"]) + 2.5              # ~98.47s
    act2_dur = total_sec - act2_start + 1.5                 # ~33.26s

    act1_cues = [
        {
            "t_sec": 0.0,
            "label": "S01 Baarak Opening",
            "prompts": [
                ("Cinematic Indonesian Nusantara folklore film orchestra, warm strings, lively traditional rebana frame drums, plucked Borneo lute, shimmering bronze gamelan bells, mystical festive night atmosphere", 1.0),
            ],
            "density": 0.62,
            "brightness": 0.58,
            "mute_drums": False,
        },
        {
            "t_sec": sc[2]["startSec"],
            "label": "S02 Golden River Afternoon",
            "prompts": [
                ("Serene lyrical Indonesian bamboo suling flute solo, gentle plucked traditional acoustic lute, warm flowing Studio Ghibli style orchestral strings, peaceful tropical river afternoon", 1.0),
            ],
            "density": 0.44,
            "brightness": 0.54,
            "mute_drums": True,
        },
        {
            "t_sec": sc[3]["startSec"],
            "label": "S03 Glowing Dragon Eggs",
            "prompts": [
                ("Mystical magical fantasy film score, sparkling Indonesian bronze gamelan metallophones, delicate plucked harp and lute arpeggios, shimmering suspenseful strings, ancient wonder", 1.0),
            ],
            "density": 0.52,
            "brightness": 0.66,
            "mute_drums": True,
        },
        {
            "t_sec": sc[4]["startSec"],
            "label": "S04 Stilt House Night",
            "prompts": [
                ("Intimate tense dark cinematic chamber strings, deep mournful solo cello, subtle suspenseful wooden percussion pulse, quiet midnight foreboding atmosphere", 1.0),
            ],
            "density": 0.34,
            "brightness": 0.32,
            "mute_drums": True,
        },
        {
            "t_sec": sc[5]["startSec"],
            "label": "S05 Curse & Transformation",
            "prompts": [
                ("Dramatic epic fantasy film score crescendo, accelerating thunderous taiko and Indonesian kendang war drums, urgent tremolo strings, swelling dark brass, mythological transformation", 1.0),
            ],
            "density": 0.86,
            "brightness": 0.62,
            "mute_drums": False,
        },
        {
            "t_sec": sc[6]["startSec"],
            "label": "S06 Sovereign River Dragon",
            "prompts": [
                ("Towering majestic cinematic film orchestra, deep noble low brass and French horns, sweeping solemn epic strings, resonant bronze gong, ancient river dragon king", 1.0),
            ],
            "density": 0.70,
            "brightness": 0.46,
            "mute_drums": False,
        },
        {
            "t_sec": sc[7]["startSec"],
            "label": "S07 Tearful Farewell Oath",
            "prompts": [
                ("Deeply emotional heart-wrenching solo Indonesian bamboo suling flute lament, tender weeping solo cello and warm tragic orchestral strings, bittersweet farewell", 1.0),
            ],
            "density": 0.40,
            "brightness": 0.38,
            "mute_drums": True,
        },
        {
            "t_sec": sc[8]["startSec"],
            "label": "S08 Epic Storm Battle",
            "prompts": [
                ("Fierce epic fantasy battle film orchestra climax, thunderous pounding taiko and kendang war drums, furious driving ostinato strings, heroic soaring brass, raging storm", 1.0),
            ],
            "density": 0.94,
            "brightness": 0.72,
            "mute_drums": False,
        },
        {
            "t_sec": sc[9]["startSec"],
            "label": "S09 Tragic Red Blood Elegy",
            "prompts": [
                ("Sparse grieving tragic orchestral elegy, hushed weeping solo strings and mournful soft bamboo flute, solemn stillness and heartbreak", 1.0),
            ],
            "density": 0.28,
            "brightness": 0.28,
            "mute_drums": True,
        },
    ]

    s11_rel = max(2.0, float(sc[11]["startSec"]) - act2_start)
    act2_cues = [
        {
            "t_sec": 0.0,
            "label": "S10 Golden Dawn Farewell (D Major)",
            "prompts": [
                ("Radiant warm uplifting D-major Studio Ghibli cinematic orchestra, tender soaring legato strings, serene peaceful Indonesian bamboo suling flute, bittersweet golden sunrise resolution", 1.0),
            ],
            "density": 0.50,
            "brightness": 0.66,
            "mute_drums": True,
        },
        {
            "t_sec": s11_rel,
            "label": "S11 Baarak Naga Legacy Finale (D Major)",
            "prompts": [
                ("Joyful proud heartwarming cinematic Nusantara film score finale, lush soaring orchestral strings, lively festive Banjar rebana frame drums, shimmering bronze gamelan bells, celebratory bamboo flute, timeless cultural heritage", 1.0),
            ],
            "density": 0.78,
            "brightness": 0.74,
            "mute_drums": False,
        },
    ]
    return act1_cues, act2_cues, act1_dur, act2_dur


def assemble_score(act1: np.ndarray, act2: np.ndarray, timing: dict) -> np.ndarray:
    """Stitch Act I (D minor) -> Act II (D major) seamlessly, apply Scene 09 blood silence & gongs."""
    total_sec = float(timing["totalSec"])
    n = int(round(total_sec * SR))
    sc = {s["id"]: s for s in timing["scenes"]}
    s10_start = float(sc[10]["startSec"])
    act2_start = max(0.0, s10_start - 1.5)
    blood_cue = float(timing.get("bloodCueSec", sc[9]["startSec"] + 6.5))
    s9_start = float(sc[9]["startSec"])

    # Match RMS between Act I and Act II so crossfade is completely seamless
    rms1 = np.sqrt(np.mean(act1 ** 2)) + 1e-12
    rms2 = np.sqrt(np.mean(act2 ** 2)) + 1e-12
    act2 = act2 * (rms1 / rms2)

    out = np.zeros((2, n), dtype=np.float64)

    # Place Act I up to s10_start + 1.2s
    xf_start_s = max(s9_start + 1.0, s10_start - 0.8)
    xf_end_s = min(total_sec - 1.0, s10_start + 1.2)
    i_x0 = int(round(xf_start_s * SR))
    i_x1 = int(round(xf_end_s * SR))

    n1 = min(act1.shape[1], i_x1)
    out[:, :n1] = act1[:, :n1]

    # Crossfade out Act I and fade in Act II (starting ~0.7s into act2 so its attack is already lush)
    a2_offset = int(round(max(0.0, xf_start_s - act2_start) * SR))
    xf_len = max(1, i_x1 - i_x0)
    u = np.linspace(0.0, 1.0, xf_len)
    fade_out_1 = np.cos(u * np.pi * 0.5)
    fade_in_2 = np.sin(u * np.pi * 0.5)

    out[:, i_x0:i_x1] *= fade_out_1[None, :]
    seg2_xf = act2[:, a2_offset : a2_offset + xf_len]
    if seg2_xf.shape[1] < xf_len:
        seg2_xf = np.pad(seg2_xf, ((0, 0), (0, xf_len - seg2_xf.shape[1])))
    out[:, i_x0:i_x1] += seg2_xf * fade_in_2[None, :]

    # Remainder of Act II from i_x1 to end
    rem_len = n - i_x1
    a2_rem_start = a2_offset + xf_len
    if rem_len > 0 and a2_rem_start < act2.shape[1]:
        avail = min(rem_len, act2.shape[1] - a2_rem_start)
        out[:, i_x1 : i_x1 + avail] = act2[:, a2_rem_start : a2_rem_start + avail]

    # Surgical Scene 09 dramatic hush right before "darah merah" reveal (blood_cue)
    t = np.arange(n) / SR
    dip_start = max(s9_start + 1.0, blood_cue - 2.25)
    dip_floor_start = dip_start + 0.55
    dip_floor_end = blood_cue - 0.10
    recover_end = blood_cue + 1.25

    env = np.ones(n, dtype=np.float64)
    m_down = (t >= dip_start) & (t < dip_floor_start)
    if np.any(m_down):
        uu = (t[m_down] - dip_start) / max(1e-4, dip_floor_start - dip_start)
        env[m_down] = 1.0 - 0.88 * (0.5 - 0.5 * np.cos(np.pi * uu))
    m_floor = (t >= dip_floor_start) & (t < dip_floor_end)
    env[m_floor] = 0.12
    m_up = (t >= dip_floor_end) & (t < recover_end)
    if np.any(m_up):
        uu = (t[m_up] - dip_floor_end) / max(1e-4, recover_end - dip_floor_end)
        env[m_up] = 0.12 + 0.88 * (0.5 - 0.5 * np.cos(np.pi * uu))

    out *= env[None, :]

    # Resonant bronze gong accents strictly locked to Blood Cue (Scene 09) & Final Closing Beat (Scene 11)
    for g_time, g_gain in [(blood_cue, 0.28), (max(0.0, total_sec - 2.9), 0.24)]:
        g = bronze_gong(73.42, 5.4)
        i0 = int(round(g_time * SR))
        i1 = min(n, i0 + len(g))
        if i1 > i0:
            out[0, i0:i1] += g_gain * g[: i1 - i0]
            out[1, i0:i1] += g_gain * g[: i1 - i0]

    # Clean studio fade-in (0.4s) and graceful orchestral fade-out (2.6s)
    fi = min(int(0.4 * SR), n // 10)
    fo = min(int(2.6 * SR), n // 6)
    out[:, :fi] *= np.linspace(0.0, 1.0, fi) ** 1.3
    out[:, -fo:] *= np.linspace(1.0, 0.0, fo) ** 1.8

    # Normalize cleanly to -2.5 dBFS peak so RMS sits lush & rich
    pk = np.max(np.abs(out)) + 1e-12
    out *= (10 ** (-2.5 / 20.0)) / pk
    return out


async def main_async(force: bool):
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(os.path.join(AUDIO_DIR, "timing.json"), "r", encoding="utf-8") as f:
        timing = json.load(f)

    act1_path = os.path.join(CACHE_DIR, "lyria_act1_dminor.wav")
    act2_path = os.path.join(CACHE_DIR, "lyria_act2_dmajor.wav")

    act1_cues, act2_cues, act1_dur, act2_dur = build_cues_from_timing(timing)

    if force or not (os.path.exists(act1_path) and os.path.exists(act2_path)):
        load_dotenv(r"C:\Users\nitro\.env")
        client = genai.Client(http_options={"api_version": "v1alpha"})
        if force or not os.path.exists(act1_path):
            act1 = await record_lyria_act(
                client,
                "ACT I-III (D Minor Myth)",
                target_sec=act1_dur,
                bpm=96,
                scale=types.Scale.F_MAJOR_D_MINOR,
                cues=act1_cues,
                seed=20261201,
            )
            save_wav(act1_path, act1)
        if force or not os.path.exists(act2_path):
            act2 = await record_lyria_act(
                client,
                "ACT IV (D Major Dawn & Baarak Finale)",
                target_sec=act2_dur,
                bpm=100,
                scale=types.Scale.D_MAJOR_B_MINOR,
                cues=act2_cues,
                seed=20261202,
            )
            save_wav(act2_path, act2)

    act1 = read_wav(act1_path)
    act2 = read_wav(act2_path)
    final_music = assemble_score(act1, act2, timing)

    out_wav = os.path.join(AUDIO_DIR, "music.wav")
    save_wav(out_wav, final_music)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(final_music ** 2)) + 1e-12)
    peak_db = 20.0 * np.log10(np.max(np.abs(final_music)) + 1e-12)
    print(f"\nLYRIA REALTIME STUDIO SCORE READY: {out_wav} | {timing['totalSec']:.2f}s | RMS {rms_db:.2f} dB | Peak {peak_db:.2f} dBFS")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Force re-stream from Lyria RealTime even if cached")
    args = parser.parse_args()
    asyncio.run(main_async(force=args.force))


if __name__ == "__main__":
    main()
