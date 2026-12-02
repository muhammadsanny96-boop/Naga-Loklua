"""
NAGA LOKLUA V2 — COMPLETE VOICE-OVER REDESIGN PIPELINE
Generates a brand-new, studio-grade adult Indonesian cinematic narration from scratch using
`id-ID-ArdiNeural` (Microsoft Neural TTS) with scene-specific emotional prosody (`rate` & `pitch`),
baritone broadcast EQ & warm dynamics mastering, exact millisecond WordBoundary timestamps,
and tight cinematic pacing across 10 narrative scenes (~102-108s total).

Run with:
  "D:\\animasi dari AI\\.venv\\Scripts\\python.exe" audio_pipeline/generate_naga_vo_v2.py
"""
import asyncio
import json
import os
import re
import subprocess
import wave
import edge_tts
import numpy as np
from scipy.signal import butter, sosfiltfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, "public", "audio")
BEATS_DIR = os.path.join(AUDIO_DIR, "_v2_beats")
TS_OUT = os.path.join(ROOT, "src", "subtitles", "words.ts")
FFMPEG = os.path.join(os.path.dirname(ROOT), "tools", "ffmpeg", "ffmpeg.exe")

os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(BEATS_DIR, exist_ok=True)
os.makedirs(os.path.dirname(TS_OUT), exist_ok=True)

SR = 48000
FPS = 30
VOICE = "fr-FR-RemyMultilingualNeural"

# 11-Scene V5 Bookend Script (~88-92s total) with NATURAL warm Remy baritone prosody!
# Bookend structure: Scene 01 (Baarak Naga Kandangan Hook) -> Scenes 02-10 (Tightened 9-Element Legend) -> Scene 11 (Living Tradition & Rain Belief)
# Tuple: (scene_id, pre_pause, rate, pitch, spoken_text, display_text, post_pause)
SCRIPT_BEATS = [
    # SCENE 01 — PEMBUKA BOOKEND: MALAM BAARAK NAGA KANDANGAN (~7.6s)
    (1, 0.40, "+3%", "-2Hz",
     "Di Kandangan, warga percaya, saat tradisi Baarak Naga digelar, langit kerap turun hujan.",
     "Di Kandangan, warga percaya... saat tradisi Baarak Naga digelar, langit kerap turun hujan.", 0.25),
    (1, 0.00, "+0%", "-3Hz",
     "Dari mana kisahnya bermula?",
     "Dari mana kisahnya bermula?", 0.45),

    # SCENE 02 — FLASHBACK: TEPIAN SUNGAI AMANDIT (~6.4s)
    (2, 0.22, "+3%", "-2Hz",
     "Dahulu di tepian Sungai Amandit, sepasang suami istri menangguk ikan tanpa hasil.",
     "Dahulu di tepian Sungai Amandit... sepasang suami istri menangguk ikan tanpa hasil.", 0.35),

    # SCENE 03 — DUA TELUR MISTERIUS (~8.5s)
    (3, 0.20, "+3%", "-2Hz",
     "Tiba-tiba tangguk terasa berat oleh dua telur raksasa berpendar aneh.",
     "Tiba-tiba tangguk terasa berat... oleh dua telur raksasa berpendar aneh.", 0.20),
    (3, 0.00, "+3%", "-2Hz",
     "Sempat dibuang karena takut, namun selalu kembali, hingga dibawa pulang.",
     "Sempat dibuang karena takut, namun selalu kembali... hingga dibawa pulang.", 0.30),

    # SCENE 04 — MALAM DI RUMAH PANGGUNG (~5.6s)
    (4, 0.20, "+2%", "-2Hz",
     "Malamnya, karena lapar, mereka merebus dan memakan telur misterius itu.",
     "Malamnya, karena lapar... mereka merebus dan memakan telur misterius itu.", 0.35),

    # SCENE 05 — KUTUKAN & TRANSFORMASI (~7.8s)
    (5, 0.15, "+5%", "-1Hz",
     "Seketika tubuh mereka membara! Sisik keras bermunculan!",
     "Seketika tubuh mereka membara! Sisik keras bermunculan...", 0.18),
    (5, 0.00, "+4%", "-2Hz",
     "Mereka membesar, menjebol rumah, dan meluncur ke sungai sebagai sepasang naga!",
     "Mereka membesar, menjebol rumah, dan meluncur ke sungai sebagai sepasang naga!", 0.35),

    # SCENE 06 — SANG PENGUASA SUNGAI (~6.2s)
    (6, 0.22, "+2%", "-3Hz",
     "Namun sungai telah berpenguasa. Dari lubuk gelap, bangkitlah Naga Asli dengan murka.",
     "Namun sungai telah berpenguasa. Dari lubuk gelap, bangkitlah Naga Asli... dengan murka.", 0.35),

    # SCENE 07 — SUMPAH DARAH BIRU & DARAH MERAH (~10.2s)
    (7, 0.22, "+1%", "-2Hz",
     "Sebelum bertarung hidup dan mati, keduanya berpesan pilu pada sang anak.",
     "Sebelum bertarung hidup dan mati, keduanya berpesan pilu pada sang anak.", 0.22),
    (7, 0.00, "+0%", "-3Hz",
     "Jika darah biru naik, naga asli kalah. Jika darah merah muncul, kamilah yang kalah.",
     "Jika darah biru naik... naga asli kalah. Jika darah merah muncul... kamilah yang kalah.", 0.38),

    # SCENE 08 — PERTARUNGAN LUBUK AMANDIT (~5.4s)
    (8, 0.22, "+5%", "-2Hz",
     "Badai pun pecah! Pertempuran dahsyat mengguncang lubuk Sungai Amandit!",
     "Badai pun pecah! Pertempuran dahsyat mengguncang lubuk Sungai Amandit!", 0.78),

    # SCENE 09 — TAKDIR DARAH MERAH (~8.4s)
    (9, 0.78, "-3%", "-3Hz",
     "Lalu, semuanya mendadak hening.",
     "Lalu... semuanya mendadak hening.", 0.50),
    (9, 0.00, "-1%", "-3Hz",
     "Perlahan, warna merah darah merekah di permukaan sungai. Mereka telah kalah.",
     "Perlahan, warna merah darah merekah di permukaan sungai. Mereka telah kalah.", 0.60),

    # SCENE 10 — KEPERGIAN DI FAJAR (~5.4s)
    (10, 0.20, "+3%", "-2Hz",
     "Menepati janji sungai, pasangan naga pergi selamanya, meninggalkan kisah bagi keturunannya.",
     "Menepati janji sungai, pasangan naga pergi selamanya... meninggalkan kisah bagi keturunannya.", 0.32),

    # SCENE 11 — PENUTUP BOOKEND: TRADISI BAARAK NAGA & HUJAN HARI INI (~14.5s)
    (11, 0.26, "+4%", "-2Hz",
     "Hingga kini, warisan itu hidup dalam tradisi Baarak Naga di Kandangan, pada pawai tanglong malam maupun adat perkawinan keturunan.",
     "Hingga kini, warisan itu hidup dalam tradisi Baarak Naga di Kandangan... pada pawai tanglong malam maupun adat perkawinan keturunan.", 0.22),
    (11, 0.00, "+3%", "-2Hz",
     "Warga meyakini mitos hujan lebat bila adat diabaikan, dan melihat gerimis saat naga diarak sebagai sapaan lembut Naga Loklua.",
     "Warga meyakini mitos hujan lebat bila adat diabaikan... dan melihat gerimis saat naga diarak sebagai sapaan lembut Naga Loklua.", 1.55),
]


async def synth_beat(idx: int, rate: str, pitch: str, text: str):
    mp3_path = os.path.join(BEATS_DIR, f"beat_{idx:02d}.mp3")
    wav_path = os.path.join(BEATS_DIR, f"beat_{idx:02d}.wav")
    comm = edge_tts.Communicate(text, voice=VOICE, rate=rate, pitch=pitch, boundary="WordBoundary")
    word_events = []
    audio_bytes = bytearray()
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio_bytes.extend(chunk["data"])
        elif chunk["type"] == "WordBoundary":
            word_events.append({
                "w": chunk["text"],
                "s": chunk["offset"] / 1e7,
                "e": (chunk["offset"] + chunk["duration"]) / 1e7,
            })
    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)

    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", mp3_path, "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", wav_path],
        check=True,
    )
    with wave.open(wav_path, "rb") as w:
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    return raw, word_events


def trim_beat_and_shift_words(seg: np.ndarray, words: list):
    win = int(0.010 * SR)
    cs = np.concatenate(([0.0], np.cumsum(seg ** 2)))
    rms = np.sqrt(np.maximum(0.0, (cs[win:] - cs[:-win]) / win))
    active = np.where(rms > 0.006)[0]
    if len(active) > 0:
        a0 = max(0, active[0] - int(0.025 * SR))
        a1 = min(len(seg), active[-1] + win + int(0.085 * SR))
    else:
        a0, a1 = 0, len(seg)
    trimmed = seg[a0:a1].copy()
    offset_s = a0 / SR

    fe = min(int(0.008 * SR), len(trimmed) // 4)
    if fe > 0:
        r = np.linspace(0, 1, fe)
        trimmed[:fe] *= r
        trimmed[-fe:] *= r[::-1]

    # Consistent baritone broadcast loudness per beat
    cur_rms = float(np.sqrt(np.mean(trimmed ** 2) + 1e-12))
    if cur_rms > 1e-5:
        trimmed *= 0.145 / cur_rms

    shifted = []
    for wd in words:
        s = max(0.0, wd["s"] - offset_s)
        e = max(s + 0.05, wd["e"] - offset_s)
        shifted.append({"w": wd["w"], "s": s, "e": e})
    return np.clip(trimmed, -0.95, 0.95), shifted


def map_display_words(display_text: str, raw_words: list, beat_start: float, seg_dur: float):
    """Maps formatted display tokens (preserving punctuation like '...' and '!') onto exact Edge-TTS timings."""
    disp_tokens = display_text.split()
    if not raw_words:
        # Fallback uniform-weighted
        out = []
        t0 = beat_start + 0.03
        span = max(0.2, seg_dur - 0.06)
        dt = span / max(1, len(disp_tokens))
        for i, tok in enumerate(disp_tokens):
            out.append({"w": tok, "s": round(t0 + i * dt, 3), "e": round(t0 + (i + 1) * dt, 3)})
        return out

    # Match sequentially (handling hyphenated compounds like "benar-benar" / "selama-lamanya")
    out = []
    r_idx = 0
    for tok in disp_tokens:
        sub_parts = [p for p in re.split(r"[^a-zA-Z0-9]+", tok) if p]
        n_consume = max(1, len(sub_parts))
        if r_idx < len(raw_words):
            s = raw_words[r_idx]["s"]
            end_i = min(len(raw_words) - 1, r_idx + n_consume - 1)
            e = raw_words[end_i]["e"]
            r_idx = min(len(raw_words), end_i + 1)
        else:
            s = out[-1]["e"] if out else 0.0
            e = min(seg_dur, s + 0.18)
        out.append({"w": tok, "s": round(beat_start + s, 3), "e": round(beat_start + e, 3)})
    return out


def split_cinematic_subtitles(beat_words: list, max_words: int = 4):
    """Short, punchy, cinema-grade 2-4 word subtitle phrases (clean, legible, zero wall-of-text!)."""
    if len(beat_words) <= max_words:
        return [{"start": beat_words[0]["s"], "end": beat_words[-1]["e"], "words": beat_words}]
    chunks = []
    cur = []
    for i, wd in enumerate(beat_words):
        cur.append(wd)
        rem = len(beat_words) - 1 - i
        is_punct = wd["w"].endswith((",", ".", "?", "!", "—", "..."))
        if (len(cur) >= max_words) or (is_punct and len(cur) >= 2 and rem >= 2):
            chunks.append({"start": cur[0]["s"], "end": cur[-1]["e"], "words": cur})
            cur = []
    if cur:
        if chunks and len(cur) == 1:
            chunks[-1]["words"].extend(cur)
            chunks[-1]["end"] = cur[-1]["e"]
        else:
            chunks.append({"start": cur[0]["s"], "end": cur[-1]["e"], "words": cur})
    return chunks


def baritone_cinema_eq(audio: np.ndarray) -> np.ndarray:
    """Rich documentary baritone voice mastering: deep chest warmth + crisp diction + smooth compression."""
    sos_hp = butter(3, 68.0 / (SR * 0.5), btype="highpass", output="sos")
    y = sosfiltfilt(sos_hp, audio)
    # Warm cinematic chest resonance (120-260 Hz)
    sos_chest = butter(2, [120.0 / (SR * 0.5), 260.0 / (SR * 0.5)], btype="bandpass", output="sos")
    # Broadcast intelligibility presence (2600-5200 Hz)
    sos_pres = butter(2, [2600.0 / (SR * 0.5), 5200.0 / (SR * 0.5)], btype="bandpass", output="sos")
    y = y + 0.18 * sosfiltfilt(sos_chest, y) + 0.14 * sosfiltfilt(sos_pres, y)

    # Smooth optical-style vocal compression
    w = int(0.025 * SR)
    yp = np.pad(y ** 2, (w // 2, w - 1 - w // 2), mode="edge")
    cs = np.concatenate(([0.0], np.cumsum(yp)))
    env = np.sqrt(np.maximum(1e-12, (cs[w:] - cs[:-w]) / w))
    thresh = 0.14
    ratio = 2.5
    gain = np.where(env > thresh, (thresh * ((env / thresh) ** (1.0 / ratio))) / env, 1.0)
    y = y * gain
    pk = np.max(np.abs(y)) + 1e-9
    return y * (10 ** (-1.8 / 20.0) / pk)


async def main():
    pieces = []
    all_words = []
    sub_chunks = []
    scene_spans = {}
    cur_sample = 0

    print("=== GENERATING BRAND-NEW CINEMATIC VO (V2 — id-ID-ArdiNeural Baritone) ===")
    for idx, (scene_id, pre_s, rate, pitch, spoken, display, post_s) in enumerate(SCRIPT_BEATS):
        if scene_id not in scene_spans:
            scene_spans[scene_id] = {"scene": scene_id, "startSec": round(cur_sample / SR, 3)}

        if pre_s > 0:
            n_pre = int(round(pre_s * SR))
            pieces.append(np.zeros(n_pre, dtype=np.float64))
            cur_sample += n_pre

        raw_seg, raw_words = await synth_beat(idx, rate, pitch, spoken)
        seg, shifted_words = trim_beat_and_shift_words(raw_seg, raw_words)
        beat_start = cur_sample / SR
        dur_s = len(seg) / SR

        aligned = map_display_words(display, shifted_words, beat_start, dur_s)
        all_words.extend(aligned)
        sub_chunks.extend(split_cinematic_subtitles(aligned, max_words=4))

        print(f"  [Beat {idx+1:02d}/{len(SCRIPT_BEATS)}] Scene {scene_id:02d} ({rate}, {pitch}) | {dur_s:5.2f}s | {display[:54]}...")

        pieces.append(seg)
        cur_sample += len(seg)

        if post_s > 0:
            n_post = int(round(post_s * SR))
            pieces.append(np.zeros(n_post, dtype=np.float64))
            cur_sample += n_post

        scene_spans[scene_id]["endSec"] = round(cur_sample / SR, 3)

    full = baritone_cinema_eq(np.concatenate(pieces))
    total_frames = int(np.ceil((len(full) / SR) * FPS))
    target_samples = int(round((total_frames / FPS) * SR))
    if len(full) < target_samples:
        full = np.pad(full, (0, target_samples - len(full)))
    else:
        full = full[:target_samples]

    total_sec = total_frames / FPS
    scene_spans[11]["endSec"] = round(total_sec, 3)

    scenes_list = []
    prev_f = 0
    for sid in range(1, 12):
        sp = scene_spans[sid]
        end_f = total_frames if sid == 11 else int(round(sp["endSec"] * FPS))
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

    # Exact timestamp when "merah darah" blooms in Scene 09
    s9 = scenes_list[8]
    red_cue_sec = round(s9["startSec"] + (s9["endSec"] - s9["startSec"]) * 0.42, 3)
    for wd in all_words:
        if wd["s"] >= s9["startSec"] and ("merekah" in wd["w"].lower() or "merah" in wd["w"].lower()):
            red_cue_sec = round(wd["s"] - 0.15, 3)
            break

    timing = {
        "fps": FPS,
        "sampleRate": SR,
        "totalFrames": total_frames,
        "totalSec": round(total_sec, 3),
        "voice": f"Indonesian Cinematic Baritone ({VOICE})",
        "bloodCueSec": red_cue_sec,
        "redBloodCueSec": red_cue_sec,
        "scenes": scenes_list,
        "wordCount": len(all_words),
        "words": all_words,
        "subtitleChunks": sub_chunks,
    }
    with open(os.path.join(AUDIO_DIR, "timing.json"), "w", encoding="utf-8") as f:
        json.dump(timing, f, ensure_ascii=False, indent=2)

    ts_code = (
        "// AUTO-GENERATED by audio_pipeline/generate_naga_vo_v2.py (Cinematic Baritone Redesign)\n"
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
        f"export const BLOOD_CUE_SEC = {red_cue_sec:.3f};\n"
        f"export const RED_BLOOD_CUE_SEC = {red_cue_sec:.3f};\n\n"
        "export const SCENE_BOUNDS: SceneBound[] = "
        + json.dumps(scenes_list, ensure_ascii=False, indent=2)
        + ";\n\n"
        "export const SUBTITLE_CHUNKS: SubtitleChunk[] = "
        + json.dumps(sub_chunks, ensure_ascii=False, indent=2)
        + ";\n"
    )
    with open(TS_OUT, "w", encoding="utf-8") as f:
        f.write(ts_code)

    print(f"\nNAGA LOKLUA V2 VO COMPLETE -> {total_sec:.2f}s ({total_frames} frames @ {FPS}fps)")
    for sc in scenes_list:
        print(f"  Scene {sc['id']:02d}: {sc['startSec']:6.2f}s - {sc['endSec']:6.2f}s ({sc['endSec']-sc['startSec']:5.2f}s)")


if __name__ == "__main__":
    asyncio.run(main())
