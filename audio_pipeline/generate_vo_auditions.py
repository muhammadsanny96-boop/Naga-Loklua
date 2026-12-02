"""
Generates 3 crisp ~10s VO audition clips over the real Scene 01 Sungai Amandit atmospheric
bed so the user can directly compare and pick the most natural, dignified documentary narrator:
  - Audition A: Microsoft Multilingual V2 Baritone (tests Brian & Andrew to check Indonesian fluency)
  - Audition B: id-ID-ArdiNeural at natural native Indonesian pitch/rate + warm studio analog EQ (ZERO robotic -10Hz warp!)
  - Audition C: Sani's real human Indonesian voice (F5-TTS cached Scene 01 beats, NO intro!) with gentle studio baritone warmth
"""
import asyncio
import os
import subprocess
import wave
import edge_tts
import numpy as np
from scipy.signal import butter, sosfiltfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD_DIR = os.path.join(ROOT, "out", "vo_audition")
FFMPEG = os.path.join(os.path.dirname(ROOT), "tools", "ffmpeg", "ffmpeg.exe")
SR = 48000
os.makedirs(AUD_DIR, exist_ok=True)

TEST_TEXT = (
    "Di bawah arus tenang Sungai Amandit, konon, ada penjaga tua yang tak pernah benar-benar tidur. "
    "Inilah legenda dari Kandangan. Kisah Naga Loklua."
)


def warm_studio_chain(audio: np.ndarray, chest_boost: float = 0.20) -> np.ndarray:
    sos_hp = butter(3, 68.0 / (SR * 0.5), btype="highpass", output="sos")
    y = sosfiltfilt(sos_hp, audio)
    sos_chest = butter(2, [105.0 / (SR * 0.5), 250.0 / (SR * 0.5)], btype="bandpass", output="sos")
    sos_pres = butter(2, [2500.0 / (SR * 0.5), 5200.0 / (SR * 0.5)], btype="bandpass", output="sos")
    y = y + chest_boost * sosfiltfilt(sos_chest, y) + 0.12 * sosfiltfilt(sos_pres, y)
    # Gentle smooth leveling
    w = int(0.028 * SR)
    yp = np.pad(y ** 2, (w // 2, w - 1 - w // 2), mode="edge")
    cs = np.concatenate(([0.0], np.cumsum(yp)))
    env = np.sqrt(np.maximum(1e-12, (cs[w:] - cs[:-w]) / w))
    thresh = 0.14
    gain = np.where(env > thresh, (thresh * ((env / thresh) ** (1.0 / 2.2))) / env, 1.0)
    y = y * gain
    # Normalize active speech to consistent broadcast RMS
    voiced = env[env > 0.015]
    med = float(np.median(voiced)) if len(voiced) > 10 else 0.12
    y = y * (0.145 / max(med, 1e-4))
    return np.clip(y, -0.94, 0.94)


def mix_with_prolog_bed(vo_mono: np.ndarray, out_wav: str):
    """Mixes the audition VO lightly over Scene 01 river & mystic music bed for real-world preview."""
    pad_pre = np.zeros(int(0.65 * SR), dtype=np.float64)
    pad_post = np.zeros(int(0.85 * SR), dtype=np.float64)
    vo = np.concatenate([pad_pre, vo_mono, pad_post])
    n = len(vo)

    # Load Scene 01 music & sfx beds cleanly
    music_path = os.path.join(ROOT, "public", "audio", "music.wav")
    sfx_path = os.path.join(ROOT, "public", "audio", "sfx.wav")
    bed = np.zeros((2, n), dtype=np.float64)
    for path, g in [(music_path, 0.34), (sfx_path, 0.24)]:
        if os.path.exists(path):
            with wave.open(path, "rb") as w:
                raw = np.frombuffer(w.readframes(min(n, w.getnframes())), dtype=np.int16).astype(np.float64) / 32768.0
                st = raw.reshape(-1, 2).T
                m = min(n, st.shape[1])
                bed[:, :m] += st[:, :m] * g

    # Gentle sidechain ducking when narrator speaks
    win = int(0.08 * SR)
    cs = np.concatenate(([0.0], np.cumsum(vo ** 2)))
    rms = np.sqrt(np.maximum(0.0, (cs[win:] - cs[:-win]) / win))
    rms = np.pad(rms, (0, n - len(rms)), mode="edge")
    duck = 1.0 - np.clip((rms - 0.015) / 0.09, 0.0, 1.0) * 0.45

    out = np.zeros((2, n), dtype=np.float64)
    out[0] = vo * 0.92 + bed[0] * duck
    out[1] = vo * 0.92 + bed[1] * duck
    # Smooth fade-out at tail
    fo = int(0.55 * SR)
    out[:, -fo:] *= np.linspace(1.0, 0.0, fo)
    pk = np.max(np.abs(out)) + 1e-9
    out *= (10 ** (-1.5 / 20.0)) / pk

    i16 = np.clip(np.round(out.T * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(i16.tobytes())
    print(f"Saved audition -> {os.path.basename(out_wav)} ({n/SR:.2f}s)")


async def gen_edge(voice: str, rate: str, pitch: str, tmp_name: str) -> np.ndarray:
    mp3 = os.path.join(AUD_DIR, f"_{tmp_name}.mp3")
    wav = os.path.join(AUD_DIR, f"_{tmp_name}.wav")
    kwargs = {"voice": voice, "rate": rate}
    if pitch:
        kwargs["pitch"] = pitch
    comm = edge_tts.Communicate(TEST_TEXT, **kwargs)
    await comm.save(mp3)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mp3, "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", wav], check=True)
    with wave.open(wav, "rb") as w:
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    for p in (mp3, wav):
        try:
            os.remove(p)
        except OSError:
            pass
    return raw


async def main():
    # Candidate B: id-ID-ArdiNeural at NATURAL native Indonesian pitch/rate (NO robotic -10Hz warp!)
    try:
        raw_ardi = await gen_edge("id-ID-ArdiNeural", "-3%", "", "ardi")
        mix_with_prolog_bed(warm_studio_chain(raw_ardi, 0.24), os.path.join(AUD_DIR, "audition_B_ardi_natural.wav"))
    except Exception as e:
        print(f"Ardi retry note: {e}")

    # Candidate A3: fr-FR-RemyMultilingualNeural (warm cinematic European/world documentary voice)
    try:
        raw_remy = await gen_edge("fr-FR-RemyMultilingualNeural", "-4%", "-2Hz", "remy")
        mix_with_prolog_bed(warm_studio_chain(raw_remy, 0.18), os.path.join(AUD_DIR, "audition_B2_remy_cinema.wav"))
    except Exception as e:
        print(f"Remy note: {e}")

    # Candidate C: Sani's real Indonesian voice (F5-TTS cached Scene 01 beats, NO intro!) gently deepened via FFmpeg
    b1 = os.path.join(ROOT, "public", "audio", "_sani_v3_beats", "sani_v3_01.wav")
    b2 = os.path.join(ROOT, "public", "audio", "_sani_v3_beats", "sani_v3_02.wav")
    if os.path.exists(b1) and os.path.exists(b2):
        def read_m(p):
            with wave.open(p, "rb") as w:
                return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
        sani_raw = np.concatenate([read_m(b1), np.zeros(int(0.45 * SR)), read_m(b2)])
        tmp_in = os.path.join(AUD_DIR, "_sani_in.wav")
        tmp_out = os.path.join(AUD_DIR, "_sani_deep.wav")
        with wave.open(tmp_in, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(np.clip(np.round(sani_raw * 32767), -32768, 32767).astype(np.int16).tobytes())
        # Subtle warm baritone drop (-1.5 semitones = 0.917x pitch) preserving natural human timbre
        subprocess.run(
            [FFMPEG, "-y", "-v", "error", "-i", tmp_in, "-af", "asetrate=48000*0.917,aresample=48000,atempo=1.06", tmp_out],
            check=True,
        )
        sani_deep = read_m(tmp_out)
        for p in (tmp_in, tmp_out):
            try:
                os.remove(p)
            except OSError:
                pass
        mix_with_prolog_bed(warm_studio_chain(sani_deep, 0.22), os.path.join(AUD_DIR, "audition_C_sani_baritone_f5.wav"))


if __name__ == "__main__":
    asyncio.run(main())
