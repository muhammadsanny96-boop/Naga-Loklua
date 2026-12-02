# PHASE 2 & 3: STORYBOARD & ART DIRECTION BIBLE
## NAGA LOKLUA — Misteri Legenda Sungai Amandit

---

## 1. ART DIRECTION & IDENTITAS VISUAL

### A. Gaya Animasi: *"2D Expressive Folklore Characters in a Stylized 3D Painted Banua World + 3D Sculpted GLB Dragons"*
Menggabungkan dua kekuatan visual sinematik secara harmonis:
1. **Dunia 3D & Aset 3D GLB (Blender Python Trimesh + Three.js):**
   - **Tiga Model 3D GLB Beranimasi** (`public/assets/models/`):
     1. `naga_asli_amandit.glb`: Naga Asli penguasa lubuk Sungai Amandit. Memiliki siluet agung, sisik berlapis zamrud-indigo gelap (`#0D3B4C` & `#146B78`), tanduk mahkota bercabang bak akar Meratus, sirip punggung bercahaya *bioluminescent cyan-blue* (`#38E4FF`) yang melambangkan **Darah Biru** sang penguasa sungai.
     2. `naga_pasangan_jelmaan.glb`: Pasangan Naga jelmaan suami-istri. Memiliki lekuk tubuh yang lebih ramping dan organik, sisik putih-mutiara berpadu emas hangat dan aksen merah-terakota (`#F5E6C8`, `#D98A2B`, `#B83227`), melambangkan asal-usul manusia dan **Darah Merah** mereka.
     3. `telur_naga_loklua.glb`: Dua butir telur naga raksasa dengan tekstur urat kristal bercahaya emas-amber (`#FFB84D`) di atas anyaman tangguk bambu/rotan.
   - **Lingkungan 3D Sungai Amandit & Meratus (`NagaLokluaWorlds3D.tsx`):**
     - Shader air Sungai Amandit 3D yang dinamis: mampu berubah dari kabut malam zamrud (Scene 01), berkilau senja keemasan (Scene 02-03), memantulkan cahaya obor malam (Scene 04), bergolak dengan pusaran badai bawah air (Scene 05-06), hingga berubah warna menjadi **Merah Darah** pada klimaks Scene 06, dan kembali tenang saat fajar keemasan (Scene 07).
     - Rumah panggung kayu tepian sungai khas Banjar Kandangan, jembatan gantung tua di atas *liang naga*, hutan hujan tropis Pegunungan Meratus, dan perahu/jukung kayu tradisional.
2. **Karakter 2D Folklor Ekspresif (`FolkloreCharacterRig2D.tsx`):**
   - **Pencerita (Sani — Pemandu Folklor Kandangan):** Mengenakan Laung Banjar keemasan dan selendang Sasirangan, tampil di beberapa adegan transisi kunci dengan *lip-sync* 30fps yang terkunci presisi pada vokal Sani.
   - **Sang Suami (Penangguk Ikan):** Mengenakan topi purun/caping sungai dan pakaian kerja tepian sungai, memegang *tangguk* tradisional, memiliki animasi menangguk ikan, mengangkat dua telur bercahaya, memakan telur, hingga tubuhnya bersinar mengalami metamorfosis.
   - **Sang Istri:** Mengenakan busana tradisional sederhana tepian sungai, menemani suami di sungai, memasak telur di tungku dapur kayu, dan mengalami transformasi menjadi naga.
   - **Sang Anak:** Tokoh kunci emosional pada babak pertarungan—berdiri di tepian sungai sambil menangis dan memegang obor/tanduk kayu, menyaksikan pertarungan di lubuk sungai, menatap air yang memerah, dan mengenang kepergian kedua orang tuanya.

---

### B. Palet Warna Dinamis (7 Babak — Tidak Gelap Monoton!)
Sesuai arahan kreatif, film **tidak** dibuat gelap sepanjang durasi, melainkan menggunakan kontras dramatis seiring perkembangan emosi cerita:

| Scene | Suasana Waktu | Palet Dominan | Makna Naratif |
|---|---|---|---|
| **01. Misteri Lubuk Loklua** | Kabut Senja-Malam Zamrud | `#0B222C` (Deep River), `#26B6C6` (Mystic Cyan), `#F4C464` (Lantern Gold) | Misteri bawah air & pengenalan legenda Loklua |
| **02. Kehidupan Sungai Amandit** | Senja Keemasan (*Golden Hour*) | `#E88D38` (Sunset Amber), `#2D7A58` (Meratus Green), `#48B2C8` (Turquoise River) | Kehangatan keluarga nelayan & kesabaran mencari rezeki |
| **03. Dua Telur Misterius** | Senja Lembayung (*Twilight Magic*) | `#3A2852` (Violet Dusk), `#FFB842` (Glowing Egg Amber), `#1A5464` (River Whirlpool) | Keajaiban sekaligus pertanda gaib dari dasar lubuk |
| **04. Kutukan & Transformasi** | Malam Bara Tungku & Cahaya Gaib | `#4A1C12` (Hearth Terracotta), `#FF6A24` (Fire Ember), `#FCE8A6` (Dragon Scale Glow) | Panas tubuh, kepanikan, & metamorfosis menjadi naga |
| **05. Sumpah Darah Biru & Merah** | Malam Bulan Purnama & Kabut Biru | `#0E283B` (Moonlit Indigo), `#36D6F4` (Darah Biru Glow), `#E83838` (Darah Merah Glow) | Pertemuan megah dengan Naga Asli & pesan terakhir pada anak |
| **06. Pertarungan Lubuk Amandit** | Badai Petir -> Air Merah Darah | `#141E30` (Storm Slate), `#54E2FF` vs `#FF3B30` (Clash), `#9E1B1B` (Crimson River) | Klimaks pertarungan 3D & tragedi munculnya darah merah |
| **07. Kepergian & Warisan** | Fajar Keemasan Kandangan (*Dawn*) | `#3D8EB8` (Morning Sky), `#FAD47B` (Sunrise Gold), `#469E68` (Lush Banua) | Kepergian penuh haru & warisan legenda turun-temurun |

---

## 2. STORYBOARD LENGKAP 7 ADEGAN

### ADEGAN 01 — OPENING HOOK: MISTERI LUBUK LOKLUA
- **Tujuan Adegan:** Memikat penonton sejak detik pertama dengan suara asli Sani dan penampakan siluet naga raksasa di bawah permukaan Sungai Amandit.
- **Deskripsi Visual:** Kamera meluncur rendah di atas permukaan Sungai Amandit yang diselimuti kabut tipis di bawah jembatan gantung Kandangan. Di kedalaman air yang jernih kebiruan, siluet 3D `naga_asli_amandit.glb` melintas perlahan dengan mata dan sirip bercahaya *cyan*. Pencerita (Sani) muncul menyambut penonton dengan kartu ilustrasi peta Loklua, Kandangan.
- **Karakter:** Pencerita (Sani), Siluet 3D Naga Penguasa Sungai.
- **Lokasi:** Lubuk (*Lok*) Sungai Amandit, Desa Jambu Hilir / Loklua, Kandangan.
- **Gerakan Kamera:** *Low-angle gliding river skim* -> *dolly push-in* dengan efek *depth-of-field* dan *volumetric god-rays*.
- **Narasi (Suara Asli Muhammad Sani + Sambungan Mulus):**
  > *"Perkenalkan, saya Muhammad Sani, mahasiswa asal Kabupaten Hulu Sungai Selatan, tepatnya di Kota Kandangan. Nah, tahukah kalian? Di salah satu daerah di Kandangan, ada namanya Loklua. Di sana, ada beredar sebuah cerita rakyat bernama Naga Loklua. Konon, di balik tenangnya pusaran lubuk Sungai Amandit, bersemayam rahasia kuno tentang penguasa sungai dan kutukan dua telur naga."*
- **Musik & SFX:** Gesekan dawai misterius, gemericik air sungai dalam, denting genta bawah air, dan deru rendah (*sub-bass rumble*) langkah naga di dasar sungai.
- **Transisi:** *Mystic River Whirlpool Wipe* menuju suasana senja keemasan.

### ADEGAN 02 — KEHIDUPAN SUNGAI AMANDIT & TANGGUK KOSONG
- **Tujuan Adegan:** Memperkenalkan pasangan suami istri pencari ikan dan latar Sungai Amandit yang asri di kaki Pegunungan Meratus.
- **Deskripsi Visual:** Langit senja keemasan menyinari lembah Pegunungan Meratus dan rumah panggung kayu di tepian Sungai Amandit. Sang Suami dan Sang Istri berada di tepian sungai dangkal, berulang kali mencelupkan dan mengangkat *tangguk* anyaman rotan, namun tangguk selalu kosong sementara sang anak menunggu di beranda rumah panggung.
- **Karakter:** Sang Suami, Sang Istri, Sang Anak (di kejauhan beranda rumah).
- **Lokasi:** Tepian Sungai Amandit berlatar bukit hutan Meratus dan rumah panggung kayu.
- **Gerakan Kamera:** *Wide sweeping crane shot* dari puncak Meratus turun ke permukaan sungai.
- **Narasi:**
  > *"Kisah ini bermula pada zaman dahulu, dari sepasang suami istri pencari ikan yang hidup sederhana bersama anak mereka di tepian Sungai Amandit. Dari pagi hingga senja mereka menangguk ikan di sungai, namun hari itu, tak seekor ikan pun berhasil mereka dapatkan."*
- **Musik & SFX:** Petikan *panting* Banjar yang hangat namun sendu, tiupan *suling* bambu, suara cipratan air tangguk, dan kicau burung senja.
- **Transisi:** *Golden Ripple Dissolve*.

### ADEGAN 03 — DUA TELUR MISTERIUS DI DALAM TANGGUK
- **Tujuan Adegan:** Membangun ketegangan misteri saat ditemukannya dua telur raksasa bercahaya di dalam tangguk.
- **Deskripsi Visual:** Langit berubah lembayung senja. Saat Sang Suami mengangkat tangguknya dari pusaran lubuk (*lok*), muncul model 3D `telur_naga_loklua.glb`—dua butir telur besar bercahaya keemasan dengan urat kristal yang berdenyut. Sang Suami sempat melemparnya kembali ke sungai karena merasa ganjil, tetapi air berputar dan kedua telur itu masuk kembali ke dalam tangguk hingga akhirnya mereka bawa pulang.
- **Karakter:** Sang Suami, Sang Istri, Aset 3D Dua Telur Naga di dalam Tangguk.
- **Lokasi:** Lubuk Sungai Amandit saat senja lembayung.
- **Gerakan Kamera:** *Orbit close-up* mengelilingi dua telur 3D bercahaya di atas tangguk + *zoom-punch* pada ekspresi terkejut suami-istri.
- **Narasi:**
  > *"Saat tangguk kembali diangkat dari lubuk sungai yang dalam, mereka justru mendapati dua butir telur besar yang bercahaya aneh. Berkali-kali telur itu dibuang ke sungai karena takut, namun keduanya selalu kembali masuk ke dalam tangguk, hingga akhirnya mereka bawa pulang ke rumah."*
- **Musik & SFX:** Harmoni *chime* gamelan ganjil, dengung frekuensi kristal bercahaya, dan suara pusaran air magis.
- **Transisi:** *Ember & Scale Flash*.

### ADEGAN 04 — KUTUKAN MALAM & TRANSFORMASI NAGA
- **Tujuan Adegan:** Menampilkan klimaks babak pertama—perubahan dramatis suami istri menjadi sepasang naga setelah memakan telur.
- **Deskripsi Visual:** Di dalam dapur rumah panggung kayu yang diterangi api tungku, pasangan itu merebus dan memakan kedua telur tersebut saat anak mereka tertidur. Tiba-tiba partikel bara dan cahaya sisik keemasan menyelimuti tubuh mereka. Kulit mereka berubah bersisik, siluet tubuh mereka membesar menjadi model 3D `naga_pasangan_jelmaan.glb`, merobohkan dinding kayu rumah, lalu meluncur turun ke Sungai Amandit sementara Sang Anak terbangun dan berlari ke tepian sungai.
- **Karakter:** Sang Suami, Sang Istri, Sang Anak, Model 3D Pasangan Naga Jelmaan.
- **Lokasi:** Dapur rumah panggung kayu -> Tepian Sungai Amandit pada malam hari.
- **Gerakan Kamera:** *Dynamic handheld tremor* saat transformasi + *dramatic pullback* saat dua naga meluncur ke sungai.
- **Narasi:**
  > *"Malam harinya, karena lapar, pasangan itu merebus dan memakan kedua telur tersebut. Seketika tubuh mereka terasa panas terbakar! Kulit mereka ditumbuhi sisik berkilau, dan wujud mereka membesar menjadi sepasang naga hingga merobohkan dinding rumah, lalu meluncur ke Sungai Amandit."*
- **Musik & SFX:** Gemeretak bara api, deru jantung berdetak cepat, suara sisik tumbuh & kayu rumah berderak patah, disusul deburan besar air sungai.
- **Transisi:** *bioluminescent Deep-Water Dive*.

### ADEGAN 05 — SANG PENGUASA SUNGAI & SUMPAH DARAH BIRU-MERAH
- **Tujuan Adegan:** Memperkenalkan Naga Asli Penguasa Sungai serta menjelaskan kunci dramatis legenda: pertanda **Darah Biru vs Darah Merah**.
- **Deskripsi Visual:** Dari *liang* (lubang bawah jembatan Sungai Amandit), bangkitlah model 3D `naga_asli_amandit.glb` berukuran raksasa dengan sirip bercahaya biru-sian (*cyan*) berhadapan dengan Pasangan Naga Jelmaan (`naga_pasangan_jelmaan.glb`) yang memancarkan aura emas-merah. Di tepian sungai, Sang Anak menangis menatap kedua orang tuanya yang kini berwujud naga. Panel visual sinematik menampilkan kontras simbolis **Darah Biru (Naga Asli Kalah)** vs **Darah Merah (Pasangan Naga Kalah)**.
- **Karakter:** Model 3D Naga Asli, Model 3D Pasangan Naga, Sang Anak di tepian sungai.
- **Lokasi:** Permukaan & tepian Lubuk Sungai Amandit di bawah sinar bulan purnama.
- **Gerakan Kamera:** *Low-angle hero reveal* pada Naga Asli 3D -> *split dramatic focus* antara Sang Anak dan pasangan naga.
- **Narasi:**
  > *"Namun di lubuk Sungai Amandit, telah bersemayam Naga Asli penguasa sungai yang murka wilayahnya terusik. Sebelum menyelam untuk bertarung, pasangan naga itu berpesan penuh haru kepada anak mereka: jika darah biru yang naik ke permukaan air, berarti naga asli yang kalah. Namun jika darah merah yang muncul, berarti kamilah orang tuamu yang kalah."*
- **Musik & SFX:** Tiupan terompet rendah/gong besar, auman naga raksasa yang menggema di lembah sungai, serta melodi suling menyayat hati saat berpesan pada sang anak.
- **Transisi:** *Thunderbolt & Vortex Smash*.

### ADEGAN 06 — PERTARUNGAN LUBUK AMANDIT & TAKDIR DARAH MERAH
- **Tujuan Adegan:** Menghadirkan klimaks pertarungan spektakuler dan momen emosional saat air sungai berubah merah darah.
- **Deskripsi Visual:** Badai petir menyambar langit malam Kandangan. Di tengah pusaran air Sungai Amandit yang bergolak hebat, model 3D `naga_asli_amandit.glb` dan `naga_pasangan_jelmaan.glb` berputar dan berbenturan dalam koreografi pertarungan 3D diiringi kilatan partikel biru dan merah. Tiba-tiba pertarungan menyelam ke dasar lubuk yang gelap dan hening. Sang Anak menatap cemas dari tepian sungai—lalu dari pusat pusaran air, menyebarlah **semburat Darah Merah** yang mewarnai permukaan Sungai Amandit.
- **Karakter:** Model 3D Naga Asli, Model 3D Pasangan Naga, Sang Anak.
- **Lokasi:** Pusaran Lubuk Sungai Amandit di tengah badai malam.
- **Gerakan Kamera:** *360-degree vortex orbit camera* mengelilingi pertarungan naga 3D + *impact camera kicks* -> *slow dolly push-in* ke permukaan air yang memerah.
- **Narasi:**
  > *"Pertarungan dahsyat pun mengguncang kedalaman Sungai Amandit! Gelombang air bergolak hebat di tengah badai malam. Hingga akhirnya... suasana mendadak hening. Dari dasar lubuk yang dalam, perlahan menyebar semburat darah berwarna merah di permukaan sungai. Pertanda pasangan naga itu telah kalah dalam pertarungan."*
- **Musik & SFX:** Perkusi kendang/bedug badai bertempo cepat, sambaran petir, benturan gelombang air & auman naga, lalu berhenti mendadak menjadi denting kesunyian tragis dan gesekan biola/rebab yang pilu.
- **Transisi:** *Crimson-to-Golden Dawn Dissolve*.

### ADEGAN 07 — KEPERGIAN & WARISAN LEGENDA NAGA LOKLUA
- **Tujuan Adegan:** Memberikan penyelesaian emosional atas kepergian pasangan naga serta mengukuhkan warisan legenda Naga Loklua bagi masyarakat Kandangan.
- **Deskripsi Visual:** Fajar keemasan menyingsing di balik Pegunungan Meratus, mengusir kabut malam di Sungai Amandit. Di kejauhan hilir sungai, siluet 3D Pasangan Naga berenang menjauh meninggalkan Sungai Amandit untuk selama-lamanya sambil menoleh terakhir kali ke arah Sang Anak yang berdiri tegar di tepian sungai. Kamera bergerak naik (*crane pull-out*) menampilkan panorama megah lembah Sungai Amandit dan Pencerita (Sani) yang menutup kisah dengan judul sinematik **NAGA LOKLUA — Misteri Legenda Sungai Amandit**.
- **Karakter:** Sang Anak, Siluet 3D Pasangan Naga di kejauhan, Pencerita (Sani).
- **Lokasi:** Lembah Sungai Amandit & Pegunungan Meratus, Kandangan saat matahari terbit.
- **Gerakan Kamera:** *Majestic crane pull-back & upward tilt* menghadap matahari terbit Meratus.
- **Narasi:**
  > *"Sesuai perjanjian alam, pasangan naga yang kalah harus pergi meninggalkan Sungai Amandit untuk selama-lamanya, meninggalkan sang naga asli sebagai penjaga lubuk sungai. Meski berpisah raga, kisah kasih mereka dan anak keturunannya terus diwariskan dari generasi ke generasi, abadi sebagai legenda Naga Loklua dari Kandangan, Hulu Sungai Selatan."*
- **Musik & SFX:** Resolusi orkestra megah berpadu *panting* dan *suling* Banjar, kicau burung pagi, dan gemericik air Sungai Amandit yang kembali damai.
- **Transisi:** *Warm Golden Fade to Black*.
