# PRODUCTION REPORT — NAGA LOKLUA: THE LEGEND OF SUNGAI AMANDIT (V14 FINAL)
**11-Scene Baarak Naga Bookend · 80×40 GLSL Serpentine 3D Dragons · Articulated Illustrated Banjar Citizens · Gemini 3.8 Gen-Z VO · Google Lyria RealTime Studio Nusantara Score · Synced Typewriter Storybook Dialogue SFX**

---

## 1. Ringkasan Eksekutif & Status Produksi (V14 Final)
- **Status Akhir:** **SELESAI & LULUS QA OTOMATIS (`QA STATUS: PASS`)**
- **Video Master Final (Native 1080×1920 @ 30 FPS):** `out/Naga_Loklua_FINAL_1080x1920.mp4` (salinan identik di `out/final/Naga_Loklua_FINAL_1080x1920.mp4`)
- **Salinan Preview Ringan (540×960 @ 24 FPS):** `out/Naga_Loklua_PREVIEW_540x960.mp4`
- **Poster Hero Native Full-HD (1080×1920):**
  - `out/stills/01b_baarak_opening_title.jpg` (Pembuka *Baarak Naga* & Judul)
  - `out/stills/08_pertarungan_badai_clash.jpg` (Klimaks Pertarungan Lubuk Amandit)
  - `out/stills/11b_baarak_closing_spirit_title.jpg` (Penutup *Baarak Naga*, Roh Leluhur & Kredit Cerita Rakyat)
- **Spesifikasi Video Master:**
  - Resolusi: **1080×1920** (Vertical Full HD 9:16, native render `scale=1.0`, H.264 `yuv420p`)
  - Frame Rate & Durasi: **30 FPS** | **3.787 frame** (11 chunk) | **126,23 detik** (2 menit 6,23 detik)
  - Ukuran File: **182,35 MB** (Master Final 1080×1920) | **23,60 MB** (Preview 540×960)
- **Spesifikasi Audio Master (4-Stem Broadcast Mix):**
  - **VO Narator:** **Gemini 3.8 Flash TTS Voice Design — Gen-Z Male Creator (`voice_hui8nzl7ksab`)** dengan ritme bercerita interaktif, 15 beat emosional lintas 11 adegan, dan sinkronisasi kata-per-kata via `faster_whisper` (`audio_pipeline/generate_naga_vo_gemini_genz.py`).
  - **Soundtrack Musik:** **Google Lyria RealTime (`models/lyria-realtime-exp`)**, 100% instrumental 48 kHz stereo *Cinematic Nusantara Orchestra* (Babak I–III D Minor → Babak IV Fajar & Penutup D Mayor, dilengkapi hentian hening dramatis 1,5 detik sebelum *Darah Merah* `88,36 dtk` + gong perunggu) (`audio_pipeline/compose_naga_music_lyria.py`).
  - **World SFX:** Hujan gerimis Kandangan non-hissy, aliran Sungai Amandit, perapian & rebusan belanga, kayu jebol, auman naga, petir & badai (`audio_pipeline/build_naga_sfx_v2.py`).
  - **Storybook Dialogue SFX:** Efek pop balon organik + ketikan kayu/marimba bernada pentatonik harmonis per karakter (*Abah*, *Uma*, *Anak*, *Warga*, adaptif emosi panik/sedih/tidur) yang sinkron 1:1 dengan animasi ketik huruf-per-huruf (`audio_pipeline/build_dialogue_sfx.py` + `src/timeline/dialogueCues.json`).
  - **Format & Loudness:** **48.000 Hz Stereo AAC** (dari `public/audio/mix.wav`) · **-14.00 LUFS** · Peak **-1.01 dBFS** (`audio_pipeline/mix_master.py`).

---

## 2. Highlight Kualitas Visual, Budaya & Audio (V8 → V14)
1. **Kesetiaan Cerita Rakyat & Bingkai Budaya Hidup (11 Adegan Bookend):**
   - Setia pada alur cerita rakyat lokal Sungai Amandit Kandangan versi **Akhmad Solihin** & tuturan **Kai Lihin** tanpa mengarang fakta sejarah fiktif, dibingkai tradisi nyata **Baarak Naga & kepercayaan hujan** di Scene 01 (pembuka *close-up*) dan Scene 11 (penutup lebar bersama 19 warga Kandangan, roh leluhur Naga Loklua, dan kredit inspirasi cerita rakyat).
2. **Karakter Ayah, Ibu & Anak yang Berbeda Jelas (`src/character/FolkloreCharacters2D.tsx`):**
   - Proporsi wajah, bahu, busana khas Banjar (*baju kurung* & *selendang* emas untuk Ibu, tunik nelayan & kumis rapi untuk Ayah, baju lengan pendek & ikat pinggang zamrud untuk Anak), rim-light akurat mengikuti kontur wajah, dan ekspresi dinamis tiap adegan.
3. **Keramaian *Baarak Naga* Beranimasi Kinematika Penuh (`src/character/BaarakCrowd2D.tsx`):**
   - 19 warga ilustrasi asli dengan kaki berjalan terartikulasi 2-segmen, tangan IK 2-sendi menopang 5 tiang bambu yang tersinkronisasi matematis secara 3D→2D ke soket naga replika, penabuh *hadrah/rebana* berirama, ayunan *tanglong*, serta keluarga Kandangan berpayung di latar depan yang menatap & menunjuk kepala naga secara langsung.
4. **Efek Visual Klimaks GLSL 3D (`src/three/LivingDragon3D.tsx`, `src/three/PainterlyWorldsV3.tsx`):**
   - Naga lukisan detail tinggi pada mesh 80×40 subdivisi dengan shader GLSL *serpentine*, kilatan petir bercabang prosedural GLSL di Scene 08, semburan serpihan kayu & api pintu jebol di Scene 05B, serta difusi *Darah Merah* di permukaan Sungai Amandit pada detik `88,36`.
5. **Balon Dialog Storybook Berketik Sinkron (`src/typography/StorySpeechBubble.tsx`):**
   - 13 balon dialog di 9 adegan dengan sapaan khas Banjar hangat (*Abah, Uma, banar, Nak*), animasi ketik huruf-per-huruf stabil tanpa goyang kotak balon, dan sinkronisasi milidetik dengan suara pop & ketikan kayu/marimba.

---

## 3. Hasil Pemeriksaan QA Otomatis (`scripts/qa_check.py`)
```text
================ AUTOMATED VIDEO QA REPORT ================
File       : Naga_Loklua_FINAL_1080x1920.mp4 (182.35 MB)
Video      : 1080x1920 @ 30/1 fps | 3786 frames | 126.23s | h264
Audio      : aac 48000Hz 2ch
Luminance  : mean=0.206 | min=0.084 | max=0.816 (adaptive bright balance)
Motion     : mean frame-delta=0.0308 | black glitches=0 | frozen ticks=0
QA STATUS  : PASS
===========================================================
Total frames across 11 chunks: 3787 (expected 3787)
```
- Audit dengar penuh 5 klip campuran (`0:00–2:06`): VO Gen-Z jernih & alami, soundtrack Lyria RealTime megah tanpa artefak vokal, pop & ketikan dialog renyah harmonis, jeda hening *Darah Merah* tepat sasaran.
- Audit visual 3 poster Full-HD `1080×1920` & still dialog ketik: tajam, komposisi bersih, bebas tumpang tindih dengan wajah, payung, naga, maupun subtitle.
