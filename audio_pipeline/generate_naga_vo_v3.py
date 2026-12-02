"""
NAGA LOKLUA V3 — SANI'S REAL VOICE + ZERO-SHOT F5-TTS INDONESIAN STORYTELLING VO
- Opens with Sani's REAL uploaded voice recording (audio_pipeline/ref_sani_v3.wav):
  "Halo, perkenalkan saya Sani, mahasiswa Politeknik Negeri Banjarmasin, asal saya dari Kandangan."
- Seamlessly continues in Sani's exact voice across all 10 dramatic folklore scenes using
  Eempostor/F5-TTS-INDO-FINETUNE-V2 on local RTX 3050 CUDA GPU conditioned on ref_sani_v3.wav!
- Generates:
  - public/audio/vo.wav (48 kHz mono broadcast-EQ'd Sani master VO)
  - public/audio/timing.json (exact 10-scene frame bounds & cues)
  - src/subtitles/words.ts (synced subtitle chunks + 30fps amplitude envelope)

Run:
  "D:\\animasi dari AI\\.venv_f5tts\\Scripts\\python.exe" audio_pipeline/generate_naga_vo_v3.py
"""
import json
import os
import re
import sys
import time
import wave
from math import gcd

_WORKSPACE_PARENT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["HF_HOME"] = os.path.join(_WORKSPACE_PARENT, ".hf_cache")
os.environ["HUGGINGFACE_HUB_CACHE"] = os.path.join(_WORKSPACE_PARENT, ".hf_cache", "hub")
os.environ["TORCH_HOME"] = os.path.join(_WORKSPACE_PARENT, ".torch_cache")
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
_FFMPEG_DIR = os.path.join(_WORKSPACE_PARENT, "tools", "ffmpeg")
if os.path.isdir(_FFMPEG_DIR) and _FFMPEG_DIR not in os.environ.get("PATH", ""):
    os.environ["PATH"] = _FFMPEG_DIR + os.pathsep + os.environ.get("PATH", "")

import numpy as np
import soundfile as sf
import torch
from huggingface_hub import hf_hub_download
from scipy.signal import butter, resample_poly, sosfiltfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, "public", "audio")
REF_WAV = os.path.join(ROOT, "audio_pipeline", "ref_sani_v3.wav")
REF_TEXT = "Halo, perkenalkan saya Sani, mahasiswa Politeknik Negeri Banjarmasin, asal saya dari Kandangan."
TS_OUT = os.path.join(ROOT, "src", "subtitles", "words.ts")
BEATS_CACHE = os.path.join(AUDIO_DIR, "_sani_v3_beats")
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(BEATS_CACHE, exist_ok=True)

SR = 48000
FPS = 30

# 10 Cinematic Scenes — concise, crisp Indonesian clauses ideal for zero-artifact F5-TTS cloning!
# Tuple: (scene_id, is_real_ref, pre_pause, speed, spoken_text, display_text, post_pause)
SCRIPT_BEATS = [
    # SCENE 01 — PROLOG: PERKENALAN SANI & MISTERI SUNGAI AMANDIT
    (1, True, 0.55, 1.00,
     REF_TEXT,
     "Halo, perkenalkan saya Sani, mahasiswa Politeknik Negeri Banjarmasin, asal saya dari Kandangan.",
     0.55),
    (1, False, 0.00, 0.94,
     "Di bawah arus tenang Sungai Amandit, konon ada penjaga tua yang tak pernah benar benar tidur.",
     "Di bawah arus tenang Sungai Amandit... konon, ada penjaga tua yang tak pernah benar-benar tidur.",
     0.45),
    (1, False, 0.00, 0.92,
     "Inilah legenda dari Kandangan, kisah Naga Loklua.",
     "Inilah legenda dari Kandangan... kisah Naga Loklua.",
     0.95),

    # SCENE 02 — TEPIAN AMANDIT
    (2, False, 0.35, 0.96,
     "Dahulu kala, hiduplah sepasang suami istri pencari ikan di tepian Sungai Amandit.",
     "Dahulu kala, hiduplah sepasang suami istri pencari ikan di tepian Sungai Amandit.",
     0.32),
    (2, False, 0.00, 0.95,
     "Dari pagi hingga senja mereka menangguk tanpa lelah, namun tak seekor ikan pun singgah.",
     "Dari pagi hingga senja, mereka menangguk tanpa lelah... namun tak seekor ikan pun singgah.",
     0.55),

    # SCENE 03 — DUA TELUR MISTERIUS
    (3, False, 0.30, 0.96,
     "Hingga tangguk mereka tiba tiba terasa berat. Bukan ikan, melainkan dua butir telur raksasa yang berpendar aneh.",
     "Hingga tangguk mereka tiba-tiba terasa berat. Bukan ikan... melainkan dua butir telur raksasa yang berpendar aneh.",
     0.38),
    (3, False, 0.00, 0.94,
     "Sempat dibuang karena takut, namun keduanya selalu kembali. Akhirnya mereka membawanya pulang.",
     "Sempat dibuang karena takut... namun keduanya selalu kembali. Akhirnya, mereka membawanya pulang.",
     0.55),

    # SCENE 04 — MALAM DI RUMAH PANGGUNG
    (4, False, 0.35, 0.94,
     "Malam itu, di tengah rasa lapar dan letih, keduanya merebus lalu memakan telur misterius tersebut.",
     "Malam itu, di tengah rasa lapar dan letih, keduanya merebus lalu memakan telur misterius tersebut...",
     0.28),
    (4, False, 0.00, 0.92,
     "Tanpa mengetahui petaka besar yang sedang menanti.",
     "tanpa mengetahui petaka besar yang sedang menanti.",
     0.55),

    # SCENE 05 — KUTUKAN & TRANSFORMASI
    (5, False, 0.25, 1.00,
     "Seketika, panas membara membakar tubuh mereka, sisik keras pun bermunculan.",
     "Seketika, panas membara membakar tubuh mereka! Sisik keras pun bermunculan...",
     0.32),
    (5, False, 0.00, 1.00,
     "Tubuh mereka membesar, menjebol dinding rumah, dan meluncur ke sungai sebagai sepasang naga.",
     "Tubuh mereka membesar, menjebol dinding rumah, dan meluncur ke sungai sebagai sepasang naga!",
     0.65),

    # SCENE 06 — SANG PENGUASA SUNGAI
    (6, False, 0.45, 0.92,
     "Namun Sungai Amandit telah memiliki penguasa. Dari dasar lubuk yang gelap, bangkitlah Naga Asli.",
     "Namun Sungai Amandit telah memiliki penguasa. Dari dasar lubuk yang gelap, bangkitlah Naga Asli...",
     0.35),
    (6, False, 0.00, 0.93,
     "Murka melihat wilayah kekuasaannya terusik.",
     "murka melihat wilayah kekuasaannya terusik.",
     0.65),

    # SCENE 07 — SUMPAH DARAH BIRU & DARAH MERAH
    (7, False, 0.35, 0.94,
     "Sebelum menyelam ke pertarungan hidup dan mati, pasangan naga itu berpesan pilu kepada anak mereka.",
     "Sebelum menyelam ke pertarungan hidup dan mati, pasangan naga itu berpesan pilu kepada anak mereka.",
     0.38),
    (7, False, 0.00, 0.92,
     "Jika darah biru yang naik ke permukaan, sang naga asli yang kalah.",
     "Jika darah biru yang naik ke permukaan... sang naga asli yang kalah.",
     0.36),
    (7, False, 0.00, 0.92,
     "Namun jika darah merah yang muncul, kamilah yang kalah.",
     "Namun jika darah merah yang muncul... kamilah yang kalah.",
     0.60),

    # SCENE 08 — PERTARUNGAN LUBUK AMANDIT
    (8, False, 0.35, 1.02,
     "Badai pun pecah! Di kedalaman lubuk Sungai Amandit, pertempuran dahsyat mengguncang air dan langit malam.",
     "Badai pun pecah! Di kedalaman lubuk Sungai Amandit, pertempuran dahsyat mengguncang air dan langit malam!",
     1.20),

    # SCENE 09 — TAKDIR DARAH MERAH
    (9, False, 1.35, 0.90,
     "Lalu, semuanya mendadak hening.",
     "Lalu... semuanya mendadak hening.",
     0.65),
    (9, False, 0.00, 0.91,
     "Dari dasar lubuk, perlahan merekah warna merah darah di permukaan sungai.",
     "Dari dasar lubuk, perlahan merekah warna merah darah di permukaan sungai.",
     0.42),
    (9, False, 0.00, 0.90,
     "Pasangan naga itu telah kalah.",
     "Pasangan naga itu... telah kalah.",
     0.80),

    # SCENE 10 — KEPERGIAN & WARISAN LOKLUA
    (10, False, 0.45, 0.94,
     "Mematuhi perjanjian sungai, mereka pergi meninggalkan Sungai Amandit untuk selama lamanya.",
     "Mematuhi perjanjian sungai, mereka pergi meninggalkan Sungai Amandit untuk selama-lamanya.",
     0.40),
    (10, False, 0.00, 0.93,
     "Namun kisah kasih mereka dan anak keturunannya tetap hidup, diwariskan dari generasi ke generasi,",
     "Namun kisah kasih mereka dan anak keturunannya tetap hidup... diwariskan dari generasi ke generasi,",
     0.24),
    (10, False, 0.00, 0.91,
     "sebagai legenda Naga Loklua dari Kandangan.",
     "sebagai legenda Naga Loklua dari Kandangan.",
     2.20),
]


def trim_and_resample(wav_np: np.ndarray, src_sr: int, keep_edges: bool = False) -> np.ndarray:
    if wav_np.ndim > 1:
        wav_np = wav_np.mean(axis=1)
    wav_np = wav_np.astype(np.float64)
    if src_sr != SR:
        g = gcd(SR, src_sr)
        wav_np = resample_poly(wav_np, SR // g, src_sr // g)

    if not keep_edges:
        win = int(0.010 * SR)
        cs = np.concatenate(([0.0], np.cumsum(wav_np ** 2)))
        rms = np.sqrt(np.maximum(0.0, (cs[win:] - cs[:-win]) / win))
        active = np.where(rms > 0.007)[0]
        if len(active) > 0:
            a0 = max(0, active[0] - int(0.03 * SR))
            a1 = min(len(wav_np), active[-1] + win + int(0.11 * SR))
            trimmed = wav_np[a0:a1].copy()
        else:
            trimmed = wav_np.copy()
    else:
        trimmed = wav_np.copy()

    fe = min(int(0.010 * SR), len(trimmed) // 4)
    if fe > 0:
        ramp = np.linspace(0.0, 1.0, fe)
        trimmed[:fe] *= ramp
        trimmed[-fe:] *= ramp[::-1]

    # Match active-speech RMS uniformly across real recording and cloned beats!
    win = int(0.020 * SR)
    cs = np.concatenate(([0.0], np.cumsum(trimmed ** 2)))
    rms_env = np.sqrt(np.maximum(0.0, (cs[win:] - cs[:-win]) / win))
    voiced = rms_env[rms_env > 0.015]
    act_rms = float(np.median(voiced)) if len(voiced) > 10 else float(np.sqrt(np.mean(trimmed ** 2) + 1e-12))
    if act_rms > 1e-5:
        trimmed = trimmed * (0.145 / act_rms)
    return np.clip(trimmed, -0.96, 0.96)


def studio_vocal_eq(audio: np.ndarray) -> np.ndarray:
    """Warm cinema narration EQ + smooth leveling preserving Sani's authentic vocal timbre."""
    sos_hp = butter(3, 72.0 / (SR * 0.5), btype="highpass", output="sos")
    y = sosfiltfilt(sos_hp, audio)
    sos_warm = butter(2, [130.0 / (SR * 0.5), 290.0 / (SR * 0.5)], btype="bandpass", output="sos")
    sos_pres = butter(2, [2400.0 / (SR * 0.5), 5400.0 / (SR * 0.5)], btype="bandpass", output="sos")
    y = y + 0.14 * sosfiltfilt(sos_warm, y) + 0.15 * sosfiltfilt(sos_pres, y)

    w = int(0.028 * SR)
    yp = np.pad(y ** 2, (w // 2, w - 1 - w // 2), mode="edge")
    cs = np.concatenate(([0.0], np.cumsum(yp)))
    env = np.sqrt(np.maximum(1e-12, (cs[w:] - cs[:-w]) / w))
    thresh = 0.14
    ratio = 2.4
    gain = np.where(env > thresh, (thresh * ((env / thresh) ** (1.0 / ratio))) / env, 1.0)
    y = y * gain
    pk = np.max(np.abs(y)) + 1e-9
    return y * (10 ** (-2.0 / 20.0) / pk)


def align_words_energy_weighted(display_text: str, seg: np.ndarray, beat_start: float):
    tokens = display_text.split()
    dur = len(seg) / SR
    win = int(0.015 * SR)
    cs = np.concatenate(([0.0], np.cumsum(seg ** 2)))
    rms = np.sqrt(np.maximum(0.0, (cs[win:] - cs[:-win]) / win))
    act = np.where(rms > 0.016)[0]
    t0 = beat_start + (act[0] / SR if len(act) > 0 else 0.02)
    t1 = beat_start + (min(len(seg), act[-1] + win) / SR if len(act) > 0 else max(0.15, dur - 0.02))
    span = max(0.18, t1 - t0)

    weights = []
    for tok in tokens:
        clean = re.sub(r"[^a-zA-Z0-9]", "", tok)
        w = max(2.0, len(clean))
        if tok.endswith((",", "—")):
            w += 2.2
        elif tok.endswith((".", "!", "?", "...")):
            w += 3.2
        weights.append(w)
    tot = sum(weights)
    out = []
    cur = t0
    for tok, wt in zip(tokens, weights):
        dt = span * (wt / tot)
        out.append({"w": tok, "s": round(cur, 3), "e": round(cur + max(0.05, dt), 3)})
        cur += dt
    return out


def split_subtitle_chunks(beat_words: list, max_words: int = 6):
    if len(beat_words) <= max_words:
        return [{"start": beat_words[0]["s"], "end": beat_words[-1]["e"], "words": beat_words}]
    chunks = []
    cur = []
    for i, wd in enumerate(beat_words):
        cur.append(wd)
        rem = len(beat_words) - 1 - i
        is_punct = wd["w"].endswith((",", ".", "?", "!", "—", ":"))
        if (len(cur) >= max_words) or (is_punct and len(cur) >= 3 and rem >= 3):
            chunks.append({"start": cur[0]["s"], "end": cur[-1]["e"], "words": cur})
            cur = []
    if cur:
        if chunks and len(cur) <= 2:
            chunks[-1]["words"].extend(cur)
            chunks[-1]["end"] = cur[-1]["e"]
        else:
            chunks.append({"start": cur[0]["s"], "end": cur[-1]["e"], "words": cur})
    return chunks


def load_f5_indonesian():
    import gc
    import struct
    import safetensors.torch as st_torch
    from f5_tts.api import F5TTS

    vocab_file = hf_hub_download("Eempostor/F5-TTS-INDO-FINETUNE-V2", "vocab.txt", local_files_only=True)
    stripped_path = os.path.join(os.environ["HF_HOME"], "f5_indo_v2_ema_fp16.safetensors")

    _DTYPE_MAP = {
        "F16": torch.float16,
        "BF16": torch.bfloat16,
        "F32": torch.float32,
        "I64": torch.int64,
        "I32": torch.int32,
        "BOOL": torch.bool,
    }

    # Zero-mmap direct-to-VRAM safetensors reader (bypasses Windows pagefile os error 1455 completely!)
    def _zero_mmap_load_file(path, device="cpu"):
        out = {}
        target = torch.device(device) if device is not None else torch.device("cpu")
        with open(path, "rb") as f:
            header_len = struct.unpack("<Q", f.read(8))[0]
            header = json.loads(f.read(header_len).decode("utf-8"))
            data_base = 8 + header_len
            for k, meta in header.items():
                if k == "__metadata__":
                    continue
                s0, s1 = meta["data_offsets"]
                f.seek(data_base + s0)
                raw = bytearray(f.read(s1 - s0))
                dt = _DTYPE_MAP[meta["dtype"]]
                t = torch.frombuffer(raw, dtype=dt).reshape(meta["shape"])
                out[k] = t.to(target)
        return out

    st_torch.load_file = _zero_mmap_load_file
    gc.collect()
    torch.cuda.empty_cache()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"F5-TTS Device: {device} ({torch.cuda.get_device_name(0) if device == 'cuda' else 'CPU'})")
    tts = F5TTS(model="F5TTS_v1_Base", ckpt_file=stripped_path, vocab_file=vocab_file, device=device)
    print("Loaded F5-TTS Indonesian (F5TTS_v1_Base) cleanly via zero-mmap CUDA loader!")
    return tts


def main():
    assert os.path.exists(REF_WAV), f"Missing reference Sani WAV: {REF_WAV}"

    regen_set = None
    if "--regen" in sys.argv:
        regen_set = {int(x.strip()) for x in sys.argv[sys.argv.index("--regen") + 1].split(",") if x.strip()}
        print(f"Selective regeneration of beat indices: {sorted(regen_set)}")

    need_tts = any(
        (not is_ref) and (regen_set is None or i in regen_set or not os.path.exists(os.path.join(BEATS_CACHE, f"sani_v3_{i:02d}.wav")))
        for i, (_, is_ref, *_rest) in enumerate(SCRIPT_BEATS)
    )
    tts = load_f5_indonesian() if need_tts else None

    pieces = []
    all_words = []
    sub_chunks = []
    scene_spans = {}
    cur_sample = 0
    t_start = time.time()

    for idx, (scene_id, is_real_ref, pre_s, speed, spoken, display, post_s) in enumerate(SCRIPT_BEATS):
        if scene_id not in scene_spans:
            scene_spans[scene_id] = {"scene": scene_id, "startSec": round(cur_sample / SR, 3)}

        if pre_s > 0:
            n_pre = int(round(pre_s * SR))
            pieces.append(np.zeros(n_pre, dtype=np.float64))
            cur_sample += n_pre

        beat_wav_path = os.path.join(BEATS_CACHE, f"sani_v3_{idx:02d}.wav")

        if is_real_ref:
            raw_ref, rsr = sf.read(REF_WAV, dtype="float64")
            seg = trim_and_resample(raw_ref, rsr, keep_edges=False)
            sf.write(beat_wav_path, seg, SR, subtype="PCM_16")
            print(f"  [REAL  {idx+1:02d}/{len(SCRIPT_BEATS)}] Scene {scene_id:02d} | {len(seg)/SR:5.2f}s | Sani original upload")
        else:
            should_gen = (regen_set is None) or (idx in regen_set) or (not os.path.exists(beat_wav_path))
            if should_gen:
                t0 = time.time()
                seed_val = (211 + idx * 17) if regen_set is not None else (53 + idx * 11)
                wav, sr, _ = tts.infer(
                    ref_file=REF_WAV,
                    ref_text=REF_TEXT,
                    gen_text=spoken,
                    nfe_step=36,
                    cfg_strength=2.0,
                    speed=speed,
                    seed=seed_val,
                    remove_silence=False,
                )
                seg = trim_and_resample(np.asarray(wav), sr)
                sf.write(beat_wav_path, seg, SR, subtype="PCM_16")
                print(f"  [CLONE {idx+1:02d}/{len(SCRIPT_BEATS)}] Scene {scene_id:02d} | {len(seg)/SR:5.2f}s ({time.time()-t0:.1f}s) | {spoken[:52]}...")
            else:
                raw_cached, csr = sf.read(beat_wav_path, dtype="float64")
                seg = raw_cached if csr == SR else trim_and_resample(raw_cached, csr)
                print(f"  [CACHE {idx+1:02d}/{len(SCRIPT_BEATS)}] Scene {scene_id:02d} | {len(seg)/SR:5.2f}s | cached")

        beat_start = cur_sample / SR
        aligned = align_words_energy_weighted(display, seg, beat_start)
        all_words.extend(aligned)
        sub_chunks.extend(split_subtitle_chunks(aligned, max_words=6))

        pieces.append(seg)
        cur_sample += len(seg)

        if post_s > 0:
            n_post = int(round(post_s * SR))
            pieces.append(np.zeros(n_post, dtype=np.float64))
            cur_sample += n_post

        scene_spans[scene_id]["endSec"] = round(cur_sample / SR, 3)

    full = studio_vocal_eq(np.concatenate(pieces))
    total_frames = int(np.ceil((len(full) / SR) * FPS))
    target_samples = int(round((total_frames / FPS) * SR))
    if len(full) < target_samples:
        full = np.pad(full, (0, target_samples - len(full)))
    else:
        full = full[:target_samples]
    total_sec = total_frames / FPS
    scene_spans[10]["endSec"] = round(total_sec, 3)

    # 30fps vocal amplitude envelope (0..10)
    spf = SR // FPS
    lipsync = []
    for f_idx in range(total_frames):
        seg = full[f_idx * spf : (f_idx + 1) * spf]
        rms = float(np.sqrt(np.mean(seg ** 2) + 1e-12))
        lipsync.append(int(np.clip(round((rms - 0.015) / 0.14 * 10.0), 0, 10)))

    scenes_list = []
    prev_f = 0
    for sid in range(1, 11):
        sp = scene_spans[sid]
        end_f = total_frames if sid == 10 else int(round(sp["endSec"] * FPS))
        scenes_list.append({
            "id": sid,
            "startFrame": prev_f,
            "endFrame": end_f,
            "durationFrames": end_f - prev_f,
            "startSec": round(prev_f / FPS, 3),
            "endSec": round(end_f / FPS, 3),
        })
        prev_f = end_f

    vo_wav = os.path.join(AUDIO_DIR, "vo.wav")
    i16 = np.clip(np.round(full * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(vo_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(i16.tobytes())

    # Dynamic drama cues
    s9_start = scenes_list[8]["startSec"]
    blood_cue_sec = round(s9_start + 1.45, 3)
    for wd in all_words:
        if wd["s"] >= s9_start and wd["w"].lower().startswith("merah"):
            blood_cue_sec = round(max(s9_start + 1.30, wd["s"] - 0.35), 3)
            break

    s5_start = scenes_list[4]["startSec"]
    transform_cue_sec = round(s5_start + 1.2, 3)
    for wd in all_words:
        if wd["s"] >= s5_start and wd["w"].lower().startswith("sisik"):
            transform_cue_sec = round(wd["s"], 3)
            break

    timing = {
        "fps": FPS,
        "sampleRate": SR,
        "totalFrames": total_frames,
        "totalSec": round(total_sec, 3),
        "voice": "Sani (Original Upload + F5-TTS-INDO-FINETUNE-V2 Zero-Shot Clone)",
        "bloodCueSec": blood_cue_sec,
        "transformCueSec": transform_cue_sec,
        "scenes": scenes_list,
        "wordCount": len(all_words),
        "words": all_words,
        "subtitleChunks": sub_chunks,
    }
    with open(os.path.join(AUDIO_DIR, "timing.json"), "w", encoding="utf-8") as f:
        json.dump(timing, f, ensure_ascii=False, indent=2)

    ts_code = (
        "// AUTO-GENERATED by audio_pipeline/generate_naga_vo_v3.py (Sani Original + F5-TTS Clone)\n"
        "export type WordCue = { w: string; s: number; e: number };\n"
        "export type SubtitleChunk = { start: number; end: number; words: WordCue[] };\n"
        "export type SceneBound = {\n"
        "  id: number;\n"
        "  startFrame: number;\n"
        "  endFrame: number;\n"
        "  durationFrames: number;\n"
        "  startSec: number;\n"
        "  endSec: number;\n"
        "};\n\n"
        f"export const MASTER_FPS = {FPS};\n"
        f"export const TOTAL_FRAMES = {total_frames};\n"
        f"export const TOTAL_DURATION_SEC = {total_sec:.3f};\n"
        f"export const BLOOD_CUE_SEC = {blood_cue_sec:.3f};\n"
        f"export const TRANSFORM_CUE_SEC = {transform_cue_sec:.3f};\n\n"
        "export const SCENE_BOUNDS: SceneBound[] = "
        + json.dumps(scenes_list, ensure_ascii=False, indent=2)
        + ";\n\n"
        "export const SUBTITLE_CHUNKS: SubtitleChunk[] = "
        + json.dumps(sub_chunks, ensure_ascii=False, indent=2)
        + ";\n\n"
        "export const VO_LIPSYNC: number[] = "
        + json.dumps(lipsync)
        + ";\n"
    )
    with open(TS_OUT, "w", encoding="utf-8") as f:
        f.write(ts_code)

    print(f"\nSANI V3 VO COMPLETE in {time.time()-t_start:.1f}s -> {total_sec:.2f}s ({total_frames}f @ {FPS}fps)")
    for sc in scenes_list:
        print(f"  Scene {sc['id']:02d}: {sc['startSec']:6.2f}s - {sc['endSec']:6.2f}s ({sc['endSec']-sc['startSec']:5.2f}s)")


if __name__ == "__main__":
    main()
