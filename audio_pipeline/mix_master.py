"""
KETUPAT KANDANGAN — Broadcast Audio Master Mixer
Combines vo.wav (primary dominant narration) + music.wav (auto-ducked under VO) + sfx.wav,
applies soft-clip limiter and broadcast loudness targeting (~ -14 LUFS), and outputs:
  - public/audio/mix.wav  (48 kHz 16-bit stereo master for final FFmpeg mux)
  - public/audio/mix.mp3  (192 kbps stereo for fast Remotion Studio preview)
"""
import os
import shutil
import subprocess
import wave
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, "public", "audio")
SR = 48000


def find_ffmpeg() -> str:
    local_ff = os.path.join(os.path.dirname(ROOT), "tools", "ffmpeg", "ffmpeg.exe")
    if os.path.exists(local_ff):
        return local_ff
    found = shutil.which("ffmpeg")
    if found:
        return found
    raise FileNotFoundError("ffmpeg not found")


def read_wav(path: str) -> np.ndarray:
    with wave.open(path, "rb") as w:
        assert w.getframerate() == SR
        ch = w.getnchannels()
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    if ch == 1:
        return np.vstack([raw, raw])
    return raw.reshape(-1, ch).T[:2]


def approx_lufs(stereo: np.ndarray) -> float:
    """K-weighted integrated loudness estimate (ITU-R BS.1770 approximation)."""
    sos_hp = butter(2, 60.0 / (SR * 0.5), btype="highpass", output="sos")
    L = sosfilt(sos_hp, stereo[0])
    R = sosfilt(sos_hp, stereo[1])
    blk = int(0.4 * SR)
    step = int(0.1 * SR)
    powers = []
    for i in range(0, len(L) - blk, step):
        p = np.mean(L[i : i + blk] ** 2) + np.mean(R[i : i + blk] ** 2)
        if p > 10 ** (-70 / 10):
            powers.append(p)
    if not powers:
        return -70.0
    arr = np.array(powers)
    mean_p = np.mean(arr)
    rel_gate = mean_p * (10 ** (-10 / 10))
    gated = arr[arr >= rel_gate]
    p_final = np.mean(gated) if len(gated) else mean_p
    return -0.691 + 10.0 * np.log10(p_final + 1e-12)


def fast_moving_avg(x: np.ndarray, win: int) -> np.ndarray:
    """O(N) prefix-sum centered moving average (1000x faster than direct np.convolve)."""
    pad_l = win // 2
    pad_r = win - 1 - pad_l
    xp = np.pad(x, (pad_l, pad_r), mode="edge")
    cs = np.concatenate(([0.0], np.cumsum(xp, dtype=np.float64)))
    return (cs[win:] - cs[:-win]) / float(win)


def main():
    vo = read_wav(os.path.join(AUDIO_DIR, "vo.wav"))
    music = read_wav(os.path.join(AUDIO_DIR, "music.wav"))
    sfx = read_wav(os.path.join(AUDIO_DIR, "sfx.wav"))
    dlg_path = os.path.join(AUDIO_DIR, "dialogue_sfx.wav")
    dlg = read_wav(dlg_path) if os.path.exists(dlg_path) else np.zeros_like(sfx)

    n = min(vo.shape[1], music.shape[1], sfx.shape[1], dlg.shape[1])
    vo, music, sfx, dlg = vo[:, :n], music[:, :n], sfx[:, :n], dlg[:, :n]

    # Smooth VO activity envelope for transparent sidechain ducking (O(N))
    vo_mono = 0.5 * (vo[0] + vo[1])
    win = int(0.18 * SR)
    vo_rms = np.sqrt(np.maximum(0.0, fast_moving_avg(vo_mono ** 2, win)))
    # Speech presence 0..1
    speech = np.clip((vo_rms - 0.012) / 0.035, 0.0, 1.0)
    # Smooth release so ducking breathes naturally during pauses
    smooth_win = int(0.32 * SR)
    speech = fast_moving_avg(speech, smooth_win)

    # Lush Lyria studio soundtrack: rich cinematic presence in breaths, smooth -5.8 dB duck under active VO
    music_duck = 1.0 - 0.48 * speech
    # World SFX (rain, river, dragons, thunder) ducks gently (-3.5 dB) during narration
    sfx_duck = 1.0 - 0.34 * speech
    # Storybook dialogue pop + wooden/marimba typing SFX stays crisp & playful without masking VO
    dlg_duck = 1.0 - 0.22 * speech

    mix = (
        1.00 * vo
        + 0.40 * music * music_duck
        + 0.34 * sfx * sfx_duck
        + 0.42 * dlg * dlg_duck
    )

    # Target -14.0 LUFS broadcast streaming standard with clean brickwall limiter (-1.0 dBTP)
    cur_lufs = approx_lufs(mix)
    gain_db = np.clip(-14.0 - cur_lufs, -8.0, 9.0)
    mix *= 10 ** (gain_db / 20.0)
    # Soft tanh ceiling above 0.85 -> max ~0.89 (-1.0 dBFS)
    mix = np.where(np.abs(mix) > 0.82, np.sign(mix) * (0.82 + 0.07 * np.tanh((np.abs(mix) - 0.82) / 0.07)), mix)

    final_lufs = approx_lufs(mix)
    peak_db = 20.0 * np.log10(np.max(np.abs(mix)) + 1e-12)

    out_wav = os.path.join(AUDIO_DIR, "mix.wav")
    interleaved = np.clip(np.round(mix.T * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(interleaved.tobytes())

    out_mp3 = os.path.join(AUDIO_DIR, "mix.mp3")
    subprocess.run(
        [find_ffmpeg(), "-y", "-v", "error", "-i", out_wav, "-c:a", "libmp3lame", "-b:a", "192k", out_mp3],
        check=True,
    )
    print(f"MASTER AUDIO MIX READY: {out_wav} | {final_lufs:.2f} LUFS | Peak {peak_db:.2f} dBFS | {n / SR:.2f}s")


if __name__ == "__main__":
    main()
