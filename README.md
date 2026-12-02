# NAGA LOKLUA — The Legend of Sungai Amandit (V2)
**Cinematic Illustrated 2.5D/3D Hybrid Animated Folklore Film — Kandangan, Hulu Sungai Selatan, Kalimantan Selatan**

---

## 1. Gambaran Proyek & Identitas Visual
**Naga Loklua: The Legend of Sungai Amandit (V2)** adalah film animasi cerita rakyat sinematik beresolusi **1080×1920 Vertical Full HD @ 30 FPS** (durasi **124,53 detik / 3.736 frame**) yang menghidupkan kembali legenda lokal dari tepian **Sungai Amandit (Loklua), Kota Kandangan, Kabupaten Hulu Sungai Selatan, Kalimantan Selatan**.

Mengusung arahan visual orisinal **"Banua Mythic Chiaroscuro"**, versi V2 merupakan perombakan total dari prototipe awal:
- **Karakter 2.5D Ilustratif Matang (`src/character/FolkloreCharacters2D.tsx`)**: Menggantikan desain stickman dengan proporsi manusia ilustratif yang ekspresif, lengan bersambung *de Casteljau Bezier*, kostum tradisional masyarakat tepian sungai Kalimantan, kedipan mata, pose duduk bersila di rumah panggung, anak tidur di sudut rumah, hingga transisi transformasi bersisik.
- **10 Babak Lingkungan 3D Bervariasi (`src/three/NagaLokluaWorlds3D.tsx`)**: Dari kabut zamrud prolog Sungai Amandit, senja pusaran air, interior penuh rumah panggung kayu Banjar (Scene 04), ledakan papan rumah saat metamorfosis (Scene 05), ngarai batu *Liang Naga* (Scene 06), tepian jembatan gantung bulan purnama (Scene 07), badai hujan & petir 3D (Scene 08), difusi **Darah Merah** di sungai (Scene 09), hingga fajar keemasan perpisahan (Scene 10).
- **5 Model 3D Sculpted PBR GLB (`public/assets/models/`)**: Dua naga 3D raksasa berdetail tinggi (**12.060 segitiga** masing-masing) lengkap dengan rahang bertaring terbuka, tanduk bercabang, kumis, 4 kaki bercakar, 30 sirip punggung, dan relief sisik intan, ditambah telur naga di dalam *tangguk* rotan, *jukung* Amandit, dan *tungku belanga*.
- **Narasi Bariton Sinematik & Audio Broadcast (-14.00 LUFS)**: Naskah puitis baru dari nol (`docs/VO_SCRIPT_FINAL.md`) dengan suara narator pria dewasa yang tenang, berwibawa, dan dramatis, dipadu musik etnik Banjar + orkestra 10 gerakan, SFX berlapis, serta subtitle *lower-third* sinematik yang sinkron per kata.

---

## 2. Landasan Cerita Rakyat & Batasan Akurasi
Alur utama film disusun setia pada tradisi cerita rakyat lokal tanpa mencampuradukkan versi atau menciptakan klaim sejarah palsu:
1. **Sumber Utama**: *"Kisah Legenda Naga Sungai Amandit Kandangan di Hulu Sungai Selatan"* tulisan **Akhmad Solihin**.
2. **Sumber Pendukung**: *"Legenda Lok Si Naga"* yang dibawakan pendongeng **Kai Lihin** melalui RRI Banjarmasin (Juni 2025).
3. **Referensi Pembanding**: Komik *"Naga Luklua Kandangan"* (Badan Pengembangan dan Pembinaan Bahasa, 2021).

Seluruh 9 peristiwa inti legenda terjaga utuh: kehidupan pasangan pencari ikan di Sungai Amandit, penemuan dua telur misterius yang selalu kembali meski dibuang, membawa telur pulang ke rumah panggung, merebus dan memakannya hingga berubah menjadi naga, kemunculan Naga Asli penguasa sungai, konflik wilayah, sumpah petunjuk **Darah Biru** vs **Darah Merah** kepada sang anak, kekalahan pasangan naga saat darah merah muncul ke permukaan, kepergian mereka dari Sungai Amandit, serta warisan cerita bagi keturunan dan masyarakat Kandangan.

---

## 3. Arsitektur Teknologi & Pipeline Produksi Lokal

```text
Blender bpy / Python GLB Sculptor -> Three.js (R3F + GLSL) -> React + Remotion -> FFmpeg -> Final MP4
```

1. **Blender & Python 3D GLB Pipeline (`blender/`)**
   - `blender/naga_loklua_blender_master.py`: Skrip master Blender 4.2+ (`bpy`) siap pakai untuk membangun `.blend` & mengekspor 5 aset `.glb` (dengan fallback mandiri jika Blender CLI belum terpasang di mesin lokal).
   - `blender/generate_naga_assets.py`: Sculptor 3D deterministik penghasil 5 file binary glTF 2.0 (`.glb`) PBR siap muat di Three.js:
     - `public/assets/models/naga_asli_amandit.glb` (12.060 tris — Naga Asli Zamrud-Safir, *Darah Biru*)
     - `public/assets/models/naga_pasangan_jelmaan.glb` (12.060 tris — Pasangan Naga Emas-Merah, *Darah Merah*)
     - `public/assets/models/telur_naga_loklua.glb` (6.720 tris — Dua Telur Naga raksasa & *tangguk* rotan)
     - `public/assets/models/jukung_amandit.glb` (1.408 tris — Perahu *jukung* kayu Kalimantan)
     - `public/assets/models/tungku_belanga.glb` (3.656 tris — Tungku tanah liat, bara api, belanga & telur rebus)

2. **Three.js / React Three Fiber (`src/three/`)**
   - `NagaGlbModels.tsx`: Loader GLB deterministik (`delayRender`/`continueRender`), material PBR `meshStandardMaterial`, dan animasi gelombang tubuh naga (*serpentine undulation*).
   - `NagaLokluaWorlds3D.tsx`: 10 set lingkungan 3D, *custom GLSL river shader* (termasuk pusaran badai, pantulan dual *Darah Biru/Merah*, dan difusi *Darah Merah* Scene 09), hujan & petir 3D, serta kamera sinematik multi-sudut (`CameraRig3D`).
   - `MasterThreeVfxLayer.tsx`: Satu `<ThreeCanvas>` persisten dengan *volumetric light shafts*, kabut sungai, spora bercahaya, dan bara api tungku.

3. **React + Remotion Visual & Typography Engine (`src/`)**
   - `src/character/FolkloreCharacters2D.tsx`: Mesin karakter ilustratif 2.5D (`husband`, `wife`, `child`).
   - `src/scenes/FolkloreScenesV2.tsx`: 10 komposisi adegan sinematik bebas klise presentasi/kartu stiker.
   - `src/typography/CinematicTitles.tsx`: Judul pembuka/penutup sinematik & *chapter header* minimalis kiri atas.
   - `src/subtitles/SubtitleTrack.tsx` & `src/subtitles/words.ts`: Subtitle *lower-third* bersih tanpa kotak kaku, tersinkronisasi per milidetik dengan `WordBoundary` VO.

4. **Audio Pipeline V2 (`audio_pipeline/`)**
   - `generate_naga_vo_v2.py`: Sintesis narasi bariton sinematik (`id-ID-ArdiNeural` via `edge-tts` + prosodi dinamis per adegan + EQ bariton studio + generator otomatis `timing.json` & `src/subtitles/words.ts`).
   - `compose_naga_music_v2.py`: Skor musik 10 gerakan (petikan *panting*, *suling* bambu, gong perunggu, kendang badai, jeda hening 1,5 detik sebelum elegi Scene 09, dan fajar D-mayor).
   - `build_naga_sfx_v2.py`: SFX berlapis sesuai aksi tiap adegan (arus Sungai Amandit, cipratan tangguk, bara tungku, kayu rumah pecah, auman naga, hujan badai, petir, riak darah, kicau fajar).
   - `mix_master.py`: *Auto-ducking* sidechain & mastering broadcast **-14.00 LUFS** (`public/audio/mix.wav` & `mix.mp3`).

5. **Remotion & FFmpeg Local Chunked Renderer (`scripts/`)**
   - `render_stills.mjs`: Render 13 still frame kunci untuk inspeksi visual sebelum render penuh.
   - `render_chunks.mjs`: Renderer lokal terbagi per chunk (*resumable*) dengan pembersihan otomatis profil Chrome sementara.
   - `assemble_final.py` & `qa_check.py`: Penggabungan video lossless + muxing audio 48 kHz AAC 256 kbps + pemeriksaan kualitas otomatis.

---

## 4. Struktur Direktori Proyek

```text
naga-loklua/
├── audio_pipeline/
│   ├── generate_naga_vo_v2.py     # Generator VO bariton + timing.json + words.ts
│   ├── compose_naga_music_v2.py   # Skor musik 10 gerakan (etnik Banjar + orkestra)
│   ├── build_naga_sfx_v2.py       # Generator SFX 10 adegan tersinkronisasi
│   └── mix_master.py              # Sidechain mixer & -14.00 LUFS master
├── blender/
│   ├── naga_loklua_blender_master.py # Skrip Blender 4.2+ (bpy) master scene
│   └── generate_naga_assets.py       # Sculptor 5 aset PBR 3D GLB
├── config/
│   ├── render.preview.config.ts   # Konfigurasi Preview (540x960 @ 24fps)
│   └── render.final.config.ts     # Konfigurasi Final (1080x1920 @ 30fps)
├── docs/
│   ├── PHASE1_AUDIT_AND_REDESIGN_V2.md
│   ├── PHASE1_RESEARCH_AND_STORY.md
│   ├── PHASE2_3_STORYBOARD_AND_ART_DIRECTION.md
│   ├── VO_SCRIPT_FINAL.md
│   └── PRODUCTION_REPORT.md
├── out/
│   ├── Naga_Loklua_FINAL_1080x1920.mp4     # Video final 1080x1920 @ 30fps (136.51 MB)
│   ├── Naga_Loklua_PREVIEW_540x960.mp4     # Salinan preview ringan 540x960 (18.52 MB)
│   ├── final/Naga_Loklua_FINAL_1080x1920.mp4
│   └── stills/                             # 13 still frame inspeksi QA V2
├── public/
│   ├── assets/models/             # 5 file 3D GLB PBR
│   ├── audio/                     # vo.wav, music.wav, sfx.wav, mix.wav, mix.mp3, timing.json
│   └── fonts/                     # PlayfairDisplay-Bold.ttf & PlusJakartaSans-Variable.ttf
├── scripts/
│   ├── render_stills.mjs
│   ├── render_chunks.mjs
│   ├── assemble_final.py
│   └── qa_check.py
├── src/
│   ├── audio/AudioManager.tsx
│   ├── camera/CinematicCameraRig.tsx
│   ├── character/FolkloreCharacters2D.tsx
│   ├── compositions/NagaLokluaMaster.tsx
│   ├── props/FolkloreStageProps.tsx
│   ├── scenes/FolkloreScenesV2.tsx
│   ├── subtitles/                 # SubtitleTrack.tsx & words.ts
│   ├── three/                     # NagaGlbModels.tsx, NagaLokluaWorlds3D.tsx, MasterThreeVfxLayer.tsx, effects/
│   ├── timeline/palettes.ts
│   ├── transitions/SceneTransitions.tsx
│   ├── typography/                # CinematicTitles.tsx & fonts.ts
│   ├── Root.tsx
│   └── index.ts
├── package.json
├── remotion.config.ts
└── tsconfig.json
```

---

## 5. Panduan Menjalankan & Merender Ulang Proyek

### A. Membuka Preview Interaktif (Remotion Studio)
```bash
npm install
npm run studio
```

### B. Membangun Ulang 5 Model 3D GLB
```bash
python blender/generate_naga_assets.py
# Atau jika Blender 4.2+ CLI terpasang di sistem:
blender --background --python blender/naga_loklua_blender_master.py
```

### C. Membangun Ulang Voice-Over, Subtitle, Musik, SFX & Master Mix
```bash
python audio_pipeline/generate_naga_vo_v2.py
python audio_pipeline/compose_naga_music_v2.py
python audio_pipeline/build_naga_sfx_v2.py
python audio_pipeline/mix_master.py
```

### D. Inspeksi Still & Render Video Final Native 1080×1920 @ 30 FPS
```bash
# 1. Validasi TypeScript & render 13 still inspeksi
npm run typecheck
npm run stills

# 2. Render penuh native 1080x1920 @ 30 FPS (resumable per chunk)
node scripts/render_chunks.mjs --mode final --concurrency 3 --force

# 3. Rakit MP4 final + mux audio 48 kHz + QA otomatis
python scripts/assemble_final.py --mode final
```
