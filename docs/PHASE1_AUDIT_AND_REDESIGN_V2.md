# PHASE 1 AUDIT & PHASE 2 CREATIVE REDESIGN
## NAGA LOKLUA — The Legend of Sungai Amandit (V2 Cinematic Master)

---

## 1. AUDIT PROYEK V1 & EVALUASI DUA VIDEO

Evaluasi menyeluruh terhadap preview V1 (`Naga_Loklua_PREVIEW_540x960`) dibandingkan standar penyajian sinematik dari video referensi kedua menghasilkan pemetaan audit 5 kategori:

| Kategori Audit | Komponen / Aset | Keputusan Teknis |
|---|---|---|
| **1. Layak Dipertahankan** | Arsitektur Remotion + React + TypeScript, font offline (`Playfair Display` & `Plus Jakarta Sans`), sistem render lokal chunked + FFmpeg muxer + automated QA, serta fondasi riset folklor Akhmad Solihin & Kai Lihin. | Dipertahankan dan disempurnakan untuk native 1080×1920 @ 30 FPS. |
| **2. Wajib Diperbaiki** | Model 3D GLB naga & telur (`blender/generate_naga_assets.py`), dunia 3D Three.js (`NagaLokluaWorlds3D.tsx`), tata cahaya PBR, musik skor, dan sound design. | Ditingkatkan drastis: anatomi naga 3D lengkap (rahang terbuka, taring, sisik berrelief, cakar, sirip ekor, sisik perut berlapis) & 10 variasi lokasi/pencahayaan 3D berbeda. |
| **3. Dibuat Ulang Total** | Seluruh **Voice-Over & Naskah** (dibuat ulang dari nol dengan suara dewasa berwibawa), **Seluruh Karakter Manusia** (dari stickman menjadi karakter ilustratif folklor penuh proporsi), **Seluruh 10 Adegan**, dan **Tipografi & Subtitle Sinematik**. | Dihapus versi lama dan dibangun ulang dari awal dengan identitas visual original *Banua Mythic Chiaroscuro*. |
| **4. Dioptimalkan** | Satu persistent `<ThreeCanvas>` WebGL dengan ANGLE GPU (RTX 3050), custom GLSL shaders (air sungai, pusaran, hujan, petir, semburat darah merah, kabut atmosferik). | Dioptimalkan agar render native Full HD 1080×1920 @ 30 FPS berjalan stabil secara lokal. |
| **5. Dihapus Total** | `StickmanRig2D.tsx`, `StickmanFluidPoses.ts`, `BanjarAccessories.tsx`, `KandanganMapOverlay.tsx`, `VisualJuiceOverlay.tsx` (speedlines & panah komik), `FloatingCalloutCard`, `SidePopText` (stiker kotak teks), kartu ilustrasi lama, dan intro VO rekaman bising lama. | Dihapus sepenuhnya demi kebersihan komposisi sinematik tanpa nuansa presentasi/PowerPoint. |

---

## 2. IDENTITAS VISUAL ORIGINAL — *"BANUA MYTHIC CHIAROSCURO"*

Terinspirasi oleh kematangan storytelling, pencahayaan dramatis, dan kebersihan bingkai dari video referensi — **tanpa menyalin gaya Eropa/kerajaan maupun desain tokohnya** — Naga Loklua V2 mengusung identitas visual original:

1. **Karakter Ilustratif Folklor Kalimantan (2.5D Articulated Multi-Part Rig):**
   - Proporsi tubuh manusia ilustratif yang utuh, lembut, berkarakter (*painterly soft gradients + crisp warm dark-umber ink outlines*), kulit sawo matang hangat, mata ber-iris ekspresif, alis, hidung, rambut, telinga, pakaian tradisional tepian sungai yang berlapis (lengan baju, ikat pinggang, kain sarung/tapih, topi *tanggui*), serta lengan & tangan berjari yang hidup.
   - **Tiga Tokoh Inti (100% Konsisten Antar-Scene):**
     - **Sang Suami:** Penangguk ikan Sungai Amandit berbusana baju kerja warna indigo-tanah gelap, kain ikat pinggang terakota, topi anyaman *tanggui*, wajah teduh namun tegas, memegang *tangguk* rotan detail.
     - **Sang Istri:** Berbusana kebaya/baju kurung tradisional hangat warna merah-bata/okre & kain sarung tenun sederhana, rambut bersanggul rapi, ekspresi lembut penuh kasih.
     - **Sang Anak:** Bocah tepian sungai berambut gelap, baju tunik biru-telur asin gelap & kain pinggang, memegang obor bambu menyala saat menyaksikan pertarungan di lubuk sungai.
   - **Tanpa Karakter Host/Pencerita yang Memecah Imersi:** Film langsung membawa penonton masuk ke dunia Sungai Amandit sejak detik pertama.

2. **Tiga Aset 3D GLB Berkualitas Tinggi (`blender/generate_naga_assets.py` + `blender/naga_loklua_blender_master.py`):**
   - **`naga_asli_amandit.glb` (Naga Asli Penguasa Sungai — Darah Biru):** Anatomi naga sungai megah dengan kepala berahang terbuka & taring tajam, tanduk mahkota bercabang gaya akar Meratus, mata menyala biru-es, sungut panjang, sisik punggung zamrud-safir gelap dengan relief berlapis, pelat perut berkilau, empat tungkai bercakar, layar sirip punggung *bioluminescent cyan*, dan sirip ekor lebar.
   - **`naga_pasangan_jelmaan.glb` (Pasangan Naga Jelmaan — Darah Merah):** Siluet lebih luwes dan anggun, sisik mutiara-gading berpadu perunggu-emas hangat & aksen merah-vermilion di sirip punggung, mata emas menyala, dan pelat perut gading hangat.
   - **`telur_naga_loklua.glb` (Dua Telur Naga di dalam Tangguk Rotan):** Dua telur raksasa bertekstur urat cahaya emas-amber yang berdenyut di dalam anyaman tangguk rotan basah.
   - **`rumah_panggung_banjar.glb` & `jukung_amandit.glb`:** Aset 3D arsitektur rumah panggung kayu & perahu jukung Sungai Amandit.

3. **Variasi 10 Lokasi & Tata Cahaya Sinematik (Anti-Monoton):**
   - **Scene 01 (Opening Hook):** Permukaan berkabut *Lubuk Sungai Amandit* di bawah jembatan gantung & siluet naga raksasa di bawah air (Zamrud-Turquoise Gelap).
   - **Scene 02 (River Life):** Lembah luas Pegunungan Meratus saat *Golden Afternoon* hangat, perahu *jukung*, dan tepian dangkal tempat suami-istri menangguk ikan.
   - **Scene 03 (The Discovery):** Pusaran *taluk* senja lembayung keemasan + *close-up* dramatis 2 telur naga 3D bercahaya dalam tangguk.
   - **Scene 04 (Stilt House Interior):** Ruangan **dalam rumah panggung kayu** malam hari yang diterangi api tungku hangat, belanga tanah liat mengepul, dan sudut tikar tempat sang anak tertidur.
   - **Scene 05 (Metamorphosis):** Eksterior rumah panggung malam badai saat sisik naga tumbuh menyala, papan kayu rumah hancur berhamburan 3D, dan dua naga meluncur ke sungai.
   - **Scene 06 (The Sovereign):** Ngarai batu & *liang naga* berkabut di bawah bulan purnama biru-perak saat Naga Asli raksasa menjulang dari dasar sungai.
   - **Scene 07 (Blood Oath):** Tepian sungai intim di bawah sinar bulan & obor bambu: sang anak menangis menerima pesan **Darah Biru vs Darah Merah** dari orang tuanya yang berwujud naga.
   - **Scene 08 (Storm Battle Climax):** Hujan deras, sambaran petir, pusaran badai 360° dengan pertarungan 3 naga 3D dari berbagai sudut kamera (*wide aerial* -> *low-angle clash* -> *dive*).
   - **Scene 09 (Crimson Destiny):** Hening mencekam — *slow push-in* pada permukaan air gelap yang perlahan merekah **merah darah pekat**, memantul di wajah sang anak.
   - **Scene 10 (Dawn Departure & Legacy):** Fajar keemasan menyingsing di balik Pegunungan Meratus; pasangan naga berenang menjauh ke hilir dan menoleh sekali terakhir kepada sang anak di dermaga kayu.

---

## 3. NASKAH VOICE-OVER BARU (REDESIGN TOTAL — ~104 DETIK)

Dibawakan dengan karakter suara dewasa pria berwibawa (`id-ID-ArdiNeural` *baritone cinematic direction*, variasi tempo & nada emosional per adegan, disertai ruang jeda dramatis bagi musik & SFX):

1. **Babak 01 (Opening Hook — Misterius, Tenang):**
   *"Di bawah arus tenang Sungai Amandit... konon, ada penjaga tua yang tak pernah benar-benar tidur. Inilah legenda dari Kandangan... kisah Naga Loklua."*
2. **Babak 02 (Pengenalan — Hangat, Bersahaja):**
   *"Dahulu kala, hiduplah sepasang suami istri pencari ikan di tepian sungai ini. Dari pagi hingga senja, mereka menangguk tanpa lelah... namun tak seekor ikan pun singgah."*
3. **Babak 03 (Penemuan Telur — Penasaran, Menegangkan):**
   *"Hingga tangguk mereka tiba-tiba terasa berat. Bukan ikan... melainkan dua butir telur raksasa yang berpendar aneh. Sempat dibuang karena takut... namun keduanya selalu kembali. Akhirnya, mereka membawanya pulang."*
4. **Babak 04 (Malam di Rumah — Intim, Mengisyaratkan Bahaya):**
   *"Malam itu, di tengah rasa lapar dan letih, keduanya merebus lalu memakan telur misterius tersebut... tanpa mengetahui petaka yang menanti."*
5. **Babak 05 (Transformasi — Intens, Mengejutkan):**
   *"Seketika, panas membara membakar tubuh mereka! Sisik keras bermunculan... tubuh mereka membesar, menjebol dinding rumah, dan meluncur ke sungai sebagai sepasang naga!"*
6. **Babak 06 (Naga Asli — Berwibawa, Megah):**
   *"Namun Sungai Amandit telah memiliki penguasa. Dari dasar lubuk yang gelap, bangkitlah Naga Asli... murka melihat wilayahnya terusik."*
7. **Babak 07 (Sumpah Darah — Haru, Mendalam):**
   *"Sebelum menyelam ke pertarungan hidup dan mati, pasangan naga itu berpesan pilu kepada anak mereka. Jika darah biru yang naik ke permukaan... sang naga asli yang kalah. Namun jika darah merah yang muncul... kamilah yang kalah."*
8. **Babak 08 (Pertarungan — Kuat, Megah):**
   *"Badai pun pecah! Di kedalaman lubuk Sungai Amandit, pertempuran dahsyat mengguncang air dan langit malam!"*
9. **Babak 09 (Takdir Darah Merah — Hening, Menyayat):**
   *"Lalu... semuanya mendadak hening. Dari dasar lubuk, perlahan merekah warna merah darah di permukaan sungai. Pasangan naga itu... telah kalah."*
10. **Babak 10 (Kepergian & Warisan — Tenang, Membekas):**
   *"Mematuhi perjanjian sungai, mereka pergi meninggalkan Sungai Amandit untuk selama-lamanya. Namun kisah kasih mereka dan anak keturunannya tetap hidup... diwariskan dari generasi ke generasi, sebagai legenda Naga Loklua dari Kandangan."*
