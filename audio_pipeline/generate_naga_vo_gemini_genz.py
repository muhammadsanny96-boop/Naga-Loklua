"""
NAGA LOKLUA V12 — GEMINI 3.8 FLASH TTS GEN-Z VOICE-OVER + WHISPER WORD-SYNC PIPELINE
Uses our custom-designed persistent Indonesian Gen-Z Male Creator voice (`voice_hui8nzl7ksab`)
via `gemini-3.8-flash-tts`, scene-by-scene emotional acting styles (`speech_metadata.style`),
studio creator EQ mastering, and local `faster_whisper` millisecond word-timestamp alignment
to generate:
  - public/audio/vo.wav (48 kHz studio mastered mono)
  - public/audio/timing.json (exact 11-scene bounds + bloodCueSec + word cues)
  - src/subtitles/words.ts (millisecond-locked karaoke subtitle chunks)

Run with:
  "D:\\animasi dari AI\\.venv\\Scripts\\python.exe" audio_pipeline/generate_naga_vo_gemini_genz.py
"""
import argparse
import base64
import difflib
import json
import os
import re
import subprocess
import time
import wave
from dotenv import load_dotenv
from faster_whisper import WhisperModel
import numpy as np
import requests
from scipy.signal import butter, resample_poly, sosfiltfilt

load_dotenv(os.path.expanduser("~/.env"))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, "public", "audio")
BEATS_DIR = os.path.join(AUDIO_DIR, "_gemini_genz_beats")
VOICES_JSON = os.path.join(ROOT, "audio_pipeline", "gemini_voices.json")
TS_OUT = os.path.join(ROOT, "src", "subtitles", "words.ts")
FFMPEG = os.path.join(os.path.dirname(ROOT), "tools", "ffmpeg", "ffmpeg.exe")

os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(BEATS_DIR, exist_ok=True)
os.makedirs(os.path.dirname(TS_OUT), exist_ok=True)

SR = 48000
FPS = 30

# 11-Scene Gen-Z Edutainment Bookend Script (Approved by User!)
# Tuple: (scene_id, pre_pause, rms_target, style, spoken_text, display_text, post_pause)
SCRIPT_BEATS = [
    # SCENE 01 — PEMBUKA BOOKEND: MALAM BAARAK NAGA KANDANGAN
    (
        1, 0.35, 0.148,
        "curious, energetic, warm Indonesian Gen-Z TikTok and Reels storyteller hooking viewers naturally",
        "Tahukah kamu? Di Kandangan, Kalimantan Selatan, ada tradisi Baarak Naga yang katanya sering banget bikin hujan turun! <short pause> Nah, awal mulanya dari mana sih?",
        "Tahukah kamu? Di Kandangan, Kalimantan Selatan, ada tradisi Baarak Naga yang katanya sering banget bikin hujan turun! Nah, awal mulanya dari mana sih?",
        0.40,
    ),
    # SCENE 02 — FLASHBACK: TEPIAN SUNGAI AMANDIT
    (
        2, 0.20, 0.142,
        "relaxed, friendly, conversational Indonesian Gen-Z storyteller beginning a fascinating local legend",
        "Berdasarkan cerita rakyat Sungai Amandit, zaman dulu ada sepasang suami istri yang lagi menangguk ikan, tapi seharian gak dapet apa-apa.",
        "Berdasarkan cerita rakyat Sungai Amandit, zaman dulu ada sepasang suami istri yang lagi menangguk ikan, tapi seharian gak dapet apa-apa.",
        0.30,
    ),
    # SCENE 03 — DUA TELUR MISTERIUS
    (
        3, 0.18, 0.146,
        "curious, slightly amazed, suspenseful Indonesian Gen-Z storyteller building intrigue",
        "Eh, pas diangkat, tangguk mereka mendadak berat banget! Isinya dua telur raksasa yang berpendar aneh.",
        "Eh, pas diangkat, tangguk mereka mendadak berat banget! Isinya dua telur raksasa yang berpendar aneh.",
        0.18,
    ),
    (
        3, 0.00, 0.146,
        "playful intrigued Indonesian Gen-Z storyteller emphasizing an eerie plot twist",
        "Sempat mereka buang karena takut, tapi plot twist-nya... <short pause> telur itu balik lagi, balik lagi, sampai akhirnya mereka bawa pulang.",
        "Sempat mereka buang karena takut, tapi plot twist-nya... telur itu balik lagi, balik lagi, sampai akhirnya mereka bawa pulang.",
        0.28,
    ),
    # SCENE 04 — MALAM DI RUMAH PANGGUNG
    (
        4, 0.18, 0.138,
        "intimate, cozy, slightly hushed Indonesian Gen-Z storytelling tone at night",
        "Malamnya, karena udah kelaparan banget, mereka nekat merebus dan memakan dua telur misterius tadi.",
        "Malamnya, karena udah kelaparan banget, mereka nekat merebus dan memakan dua telur misterius tadi.",
        0.30,
    ),
    # SCENE 05 — KUTUKAN & TRANSFORMASI
    (
        5, 0.14, 0.156,
        "dramatic, shocked, urgent Indonesian Gen-Z storyteller narrating a sudden terrifying curse",
        "Gak lama kemudian, badan mereka langsung panas membara! Sisik keras bermunculan di seluruh tubuh!",
        "Gak lama kemudian, badan mereka langsung panas membara! Sisik keras bermunculan di seluruh tubuh...",
        0.16,
    ),
    (
        5, 0.00, 0.156,
        "intense, breathless, wide-eyed amazement as giant twin dragons burst out of the house",
        "Mereka membesar, menjebol rumah panggung, dan meluncur ke sungai sebagai sepasang naga!",
        "Mereka membesar, menjebol rumah panggung, dan meluncur ke sungai sebagai sepasang naga!",
        0.34,
    ),
    # SCENE 06 — SANG PENGUASA SUNGAI
    (
        6, 0.22, 0.145,
        "ominous, lowered suspenseful Indonesian Gen-Z storytelling voice introducing a mighty guardian",
        "Tapi ternyata, Sungai Amandit udah ada penguasanya. Dari lubuk yang gelap, bangkitlah Naga Asli dengan penuh amarah.",
        "Tapi ternyata, Sungai Amandit udah ada penguasanya. Dari lubuk yang gelap, bangkitlah Naga Asli dengan penuh amarah.",
        0.34,
    ),
    # SCENE 07 — SUMPAH DARAH BIRU & DARAH MERAH
    (
        7, 0.20, 0.136,
        "somber, heartfelt, gentle and deeply emotional Indonesian storyteller",
        "Sebelum bertarung hidup dan mati, pasangan naga ini sempat berpesan pilu ke anak mereka.",
        "Sebelum bertarung hidup dan mati, pasangan naga ini sempat berpesan pilu ke anak mereka.",
        0.20,
    ),
    (
        7, 0.00, 0.134,
        "poignant, sincere, slightly trembling emotional farewell tone",
        "Kalau yang muncul darah biru, berarti Naga Asli kalah. <short pause> Tapi kalau darah merah yang naik... berarti kami yang kalah.",
        "Kalau yang muncul darah biru, berarti Naga Asli kalah. Tapi kalau darah merah yang naik... berarti kami yang kalah.",
        0.36,
    ),
    # SCENE 08 — PERTARUNGAN LUBUK AMANDIT
    (
        8, 0.20, 0.158,
        "high-energy, thrilling, epic climax narration over a fierce storm battle",
        "Badai besar pun langsung pecah! Pertempuran dahsyat mengguncang lubuk Sungai Amandit!",
        "Badai besar pun langsung pecah! Pertempuran dahsyat mengguncang lubuk Sungai Amandit!",
        0.72,
    ),
    # SCENE 09 — TAKDIR DARAH MERAH (Combined into one chilling emotional breath with natural pause!)
    (
        9, 0.72, 0.128,
        "quiet, hushed sudden silence after a storm, slowly turning into soft heartbroken Indonesian storytelling",
        "Lalu, semuanya mendadak hening. <short pause> Pelan-pelan, warna merah darah merekah di permukaan sungai. <short pause> Pasangan naga itu... kalah.",
        "Lalu... semuanya mendadak hening. Pelan-pelan, warna merah darah merekah di permukaan sungai. Pasangan naga itu... kalah.",
        0.58,
    ),
    # SCENE 10 — KEPERGIAN DI FAJAR
    (
        10, 0.18, 0.138,
        "gentle, warm, bittersweet sunrise farewell tone with clear crisp Indonesian pronunciation",
        "Menepati janji sungai, mereka pun pergi selamanya saat fajar menyingsing, meninggalkan kisah turun-temurun bagi keturunannya.",
        "Menepati janji sungai, mereka pun pergi selamanya saat fajar menyingsing, meninggalkan kisah turun-temurun bagi keturunannya.",
        0.28,
    ),
    # SCENE 11 — PENUTUP BOOKEND: TRADISI BAARAK NAGA & HUJAN HARI INI
    (
        11, 0.24, 0.144,
        "warm, engaging, proud Indonesian Gen-Z cultural storyteller connecting legend to living tradition",
        "Nah, sampai hari ini, kisah itu tetap hidup lewat tradisi Baarak Naga di Kandangan, mulai dari pawai tanglong malam sampai adat perkawinan keturunan.",
        "Nah, sampai hari ini, kisah itu tetap hidup lewat tradisi Baarak Naga di Kandangan — mulai dari pawai tanglong malam sampai adat perkawinan keturunan.",
        0.22,
    ),
    (
        11, 0.00, 0.142,
        "warm, heartfelt, reflective closing narration filled with cultural wonder and gentle affection",
        "Warga setempat masih menjaga kepercayaan soal hujan lebat kalau adatnya diabaikan, dan memaknai gerimis saat naga diarak... sebagai sapaan lembut dari Naga Loklua.",
        "Warga setempat masih menjaga kepercayaan soal hujan lebat kalau adatnya diabaikan, dan memaknai gerimis saat naga diarak... sebagai sapaan lembut dari Naga Loklua.",
        1.55,
    ),
]


def load_voice_id(voice_key: str) -> str:
    with open(VOICES_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data[voice_key]["id"]


def synth_gemini_beat(api_key: str, voice_id: str, idx: int, style: str, spoken_text: str, tempo: float = 1.16, force: bool = False):
    raw_wav = os.path.join(BEATS_DIR, f"beat_{idx:02d}_raw.wav")
    wav_48k = os.path.join(BEATS_DIR, f"beat_{idx:02d}_48k.wav")

    if force or not os.path.exists(raw_wav) or os.path.getsize(raw_wav) < 4000:
        url = "https://generativelanguage.googleapis.com/v1beta/interactions"
        headers = {"x-goog-api-key": api_key, "Content-Type": "application/json"}
        payload = {
            "model": "gemini-3.8-flash-lite-tts",
            "input": [
                {
                    "type": "user_input",
                    "content": [
                        {
                            "type": "text",
                            "text": spoken_text,
                            "annotations": [{"type": "speech_metadata", "style": style}],
                        }
                    ],
                }
            ],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice_id}]},
        }
        for attempt in range(1, 5):
            try:
                print(f"    -> Calling Gemini 3.8 TTS REST for beat {idx:02d} (attempt {attempt})...", flush=True)
                resp = requests.post(url, headers=headers, json=payload, timeout=40)
                if resp.status_code != 200:
                    raise RuntimeError(f"HTTP {resp.status_code}: {resp.text[:220]}")
                data = resp.json()
                audio_b64 = None
                for step in data.get("steps", []):
                    if step.get("type") == "model_output":
                        for item in step.get("content", []):
                            if item.get("type") == "audio" and item.get("data"):
                                audio_b64 = item["data"]
                if not audio_b64:
                    raise RuntimeError("No audio payload in Gemini response")
                audio_bytes = base64.b64decode(audio_b64)
                with open(raw_wav, "wb") as f:
                    f.write(audio_bytes)
                time.sleep(2.0)
                break
            except Exception as e:
                wait_s = 12.0 * attempt if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e) else 4.0 * attempt
                print(f"    [retry {attempt}/4 beat {idx:02d}, waiting {wait_s:.0f}s]: {e}", flush=True)
                if attempt == 4:
                    raise
                time.sleep(wait_s)

    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error", "-i", raw_wav,
            "-af", f"atempo={tempo:.3f}",
            "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", wav_48k,
        ],
        check=True,
    )
    with wave.open(wav_48k, "rb") as w:
        seg = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    return wav_48k, seg


def trim_and_normalize_beat(seg: np.ndarray, rms_target: float):
    win = int(0.012 * SR)
    cs = np.concatenate(([0.0], np.cumsum(seg ** 2)))
    rms = np.sqrt(np.maximum(0.0, (cs[win:] - cs[:-win]) / win))
    active = np.where(rms > 0.0055)[0]
    if len(active) > 0:
        a0 = max(0, active[0] - int(0.030 * SR))
        a1 = min(len(seg), active[-1] + win + int(0.095 * SR))
    else:
        a0, a1 = 0, len(seg)
    trimmed = seg[a0:a1].copy()
    offset_s = a0 / SR

    fe = min(int(0.010 * SR), len(trimmed) // 4)
    if fe > 0:
        r = np.linspace(0, 1, fe)
        trimmed[:fe] *= r
        trimmed[-fe:] *= r[::-1]

    cur_rms = float(np.sqrt(np.mean(trimmed ** 2) + 1e-12))
    if cur_rms > 1e-5:
        trimmed *= rms_target / cur_rms
    return np.clip(trimmed, -0.95, 0.95), offset_s


def norm_word(w: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", w.lower())


def align_display_words_with_whisper(
    whisper_model: WhisperModel,
    raw_seg_48k: np.ndarray,
    display_text: str,
    offset_s: float,
    beat_start: float,
    seg_dur: float,
):
    """
    Runs local faster_whisper with word_timestamps=True on a 16kHz float32 NumPy array (bypassing PyAV)
    and aligns our exact cleanly spelled Indonesian display tokens onto real spoken timestamps!
    """
    audio_16k = resample_poly(raw_seg_48k, 1, 3).astype(np.float32)
    segments, _ = whisper_model.transcribe(
        audio_16k,
        language="id",
        word_timestamps=True,
        vad_filter=False,
        beam_size=3,
    )
    w_words = []
    for seg in segments:
        for wd in seg.words or []:
            s = max(0.0, wd.start - offset_s)
            e = min(seg_dur, max(s + 0.05, wd.end - offset_s))
            if s < seg_dur:
                w_words.append({"w": wd.word.strip(), "n": norm_word(wd.word), "s": s, "e": e})

    transcript_preview = " ".join(w["w"] for w in w_words)
    disp_tokens = [tok for tok in display_text.split() if tok != "—"]
    disp_norm = [norm_word(t) for t in disp_tokens]
    w_norm = [w["n"] for w in w_words]

    if not w_words:
        # Pure proportional fallback
        out = []
        weights = [max(2, len(n)) for n in disp_norm]
        tot = sum(weights)
        acc = 0.03
        span = max(0.2, seg_dur - 0.06)
        for tok, wt in zip(disp_tokens, weights):
            dt = span * (wt / tot)
            out.append({"w": tok, "s": round(beat_start + acc, 3), "e": round(beat_start + acc + dt, 3)})
            acc += dt
        return out, transcript_preview

    # SequenceMatcher alignment between normalized display words & Whisper recognized words
    sm = difflib.SequenceMatcher(None, disp_norm, w_norm, autojunk=False)
    anchors = [None] * len(disp_tokens)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                anchors[i1 + k] = (w_words[j1 + k]["s"], w_words[j1 + k]["e"])
        elif tag == "replace":
            # Span from first replaced Whisper word start to last replaced Whisper word end
            t_start = w_words[j1]["s"]
            t_end = w_words[j2 - 1]["e"]
            span = max(0.08, t_end - t_start)
            sub_weights = [max(2, len(disp_norm[idx])) for idx in range(i1, i2)]
            sub_tot = sum(sub_weights)
            acc = t_start
            for idx, wt in zip(range(i1, i2), sub_weights):
                dt = span * (wt / sub_tot)
                anchors[idx] = (acc, acc + dt)
                acc += dt

    # Fill any unmatched deleted display tokens cleanly by interpolating between neighboring anchors
    n_tok = len(disp_tokens)
    i = 0
    while i < n_tok:
        if anchors[i] is None:
            j = i
            while j < n_tok and anchors[j] is None:
                j += 1
            t0 = anchors[i - 1][1] if i > 0 and anchors[i - 1] else 0.02
            t1 = anchors[j][0] if j < n_tok and anchors[j] else seg_dur - 0.02
            span = max(0.08 * (j - i), t1 - t0)
            sub_w = [max(2, len(disp_norm[k])) for k in range(i, j)]
            sub_tot = sum(sub_w)
            acc = t0
            for k, wt in zip(range(i, j), sub_w):
                dt = span * (wt / sub_tot)
                anchors[k] = (acc, min(seg_dur, acc + dt))
                acc += dt
            i = j
        else:
            i += 1

    out = []
    prev_s = 0.0
    for tok, (s, e) in zip(disp_tokens, anchors):
        s = max(prev_s, min(seg_dur - 0.04, s))
        e = max(s + 0.05, min(seg_dur, e))
        prev_s = s
        out.append({"w": tok, "s": round(beat_start + s, 3), "e": round(beat_start + e, 3)})
    return out, transcript_preview


def split_cinematic_subtitles(beat_words: list, max_words: int = 4):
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


def creator_studio_eq(audio: np.ndarray) -> np.ndarray:
    """Clean, natural Gen-Z creator podcast/Reels mastering: crisp air + warm chest + smooth transparent dynamics."""
    sos_hp = butter(3, 72.0 / (SR * 0.5), btype="highpass", output="sos")
    y = sosfiltfilt(sos_hp, audio)
    # Subtle natural vocal warmth (140-260 Hz)
    sos_warm = butter(2, [140.0 / (SR * 0.5), 260.0 / (SR * 0.5)], btype="bandpass", output="sos")
    # Crisp airy creator diction (3000-6400 Hz)
    sos_pres = butter(2, [3000.0 / (SR * 0.5), 6400.0 / (SR * 0.5)], btype="bandpass", output="sos")
    y = y + 0.11 * sosfiltfilt(sos_warm, y) + 0.12 * sosfiltfilt(sos_pres, y)

    # Gentle transparent broadcast leveling
    w = int(0.025 * SR)
    yp = np.pad(y ** 2, (w // 2, w - 1 - w // 2), mode="edge")
    cs = np.concatenate(([0.0], np.cumsum(yp)))
    env = np.sqrt(np.maximum(1e-12, (cs[w:] - cs[:-w]) / w))
    thresh = 0.15
    ratio = 2.2
    gain = np.where(env > thresh, (thresh * ((env / thresh) ** (1.0 / ratio))) / env, 1.0)
    y = y * gain
    pk = np.max(np.abs(y)) + 1e-9
    return y * (10 ** (-1.6 / 20.0) / pk)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--voice-key", default="male_genz")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--only-beats", default="")
    args = parser.parse_args()

    only_set = set(int(x) for x in args.only_beats.split(",") if x.strip()) if args.only_beats else None
    voice_id = load_voice_id(args.voice_key)
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in ~/.env")

    print(f"=== NAGA LOKLUA V12 — GEMINI 3.8 FLASH TTS GEN-Z VO ({args.voice_key}: {voice_id}) ===", flush=True)
    print("Loading local faster_whisper (small) for exact Indonesian word-timestamp sync...", flush=True)
    whisper_model = WhisperModel("small", device="cpu", compute_type="int8")

    pieces = []
    all_words = []
    sub_chunks = []
    scene_spans = {}
    cur_sample = 0

    for idx, (scene_id, pre_s, rms_tgt, style, spoken, display, post_s) in enumerate(SCRIPT_BEATS):
        if scene_id not in scene_spans:
            scene_spans[scene_id] = {"scene": scene_id, "startSec": round(cur_sample / SR, 3)}

        if pre_s > 0:
            n_pre = int(round(pre_s * SR))
            pieces.append(np.zeros(n_pre, dtype=np.float64))
            cur_sample += n_pre

        regen = args.force or (only_set is not None and idx in only_set)
        # Crisp Gen-Z Reels pacing (1.16x pitch-preserving), keeping Scene 09 hushed tragedy unhurried (1.06x)!
        beat_tempo = 1.06 if scene_id == 9 else 1.17 if scene_id in (1, 3, 5, 8, 11) else 1.14
        wav_48k, raw_seg = synth_gemini_beat(api_key, voice_id, idx, style, spoken, tempo=beat_tempo, force=regen)
        seg, offset_s = trim_and_normalize_beat(raw_seg, rms_tgt)
        beat_start = cur_sample / SR
        dur_s = len(seg) / SR

        aligned, heard = align_display_words_with_whisper(whisper_model, raw_seg, display, offset_s, beat_start, dur_s)
        all_words.extend(aligned)
        sub_chunks.extend(split_cinematic_subtitles(aligned, max_words=4))

        print(f"  [Beat {idx+1:02d}/{len(SCRIPT_BEATS)}] Sc {scene_id:02d} | {dur_s:5.2f}s | Heard: {heard}", flush=True)

        pieces.append(seg)
        cur_sample += len(seg)

        if post_s > 0:
            n_post = int(round(post_s * SR))
            pieces.append(np.zeros(n_post, dtype=np.float64))
            cur_sample += n_post

        scene_spans[scene_id]["endSec"] = round(cur_sample / SR, 3)

    full = creator_studio_eq(np.concatenate(pieces))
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
        "voice": f"Gemini 3.8 Flash TTS Gen-Z Male Creator ({voice_id})",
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
        "// AUTO-GENERATED by audio_pipeline/generate_naga_vo_gemini_genz.py (Gemini 3.8 Flash TTS Gen-Z)\n"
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

    print(f"\nNAGA LOKLUA V12 GEMINI GEN-Z VO COMPLETE -> {total_sec:.2f}s ({total_frames} frames @ {FPS}fps) | Blood Cue: {red_cue_sec:.2f}s")
    for sc in scenes_list:
        print(f"  Scene {sc['id']:02d}: {sc['startSec']:6.2f}s - {sc['endSec']:6.2f}s ({sc['endSec']-sc['startSec']:5.2f}s)")


if __name__ == "__main__":
    main()
