# Aturan repo animation-engine

## 1. Render selalu di Google Colab

- Semua render video (`python -m engine render`, kualitas `draft`, `preview`, maupun `final`) dijalankan di Colab GPU, bukan di laptop.
- Yang boleh lokal hanya `still`, `sheet`, `check`, dan `doctor`.
- Jika Colab tidak bisa dipakai, berhenti dan beri tahu pengguna. Jangan diam-diam render lokal.
- Alat: Colab CLI yang sudah login di `e:\animasi\samurai-thunder-shorts\.venv\Scripts\colab`. Catatan teknisnya ada di `samurai-thunder-shorts\rules\render-colab.md`. Set `PYTHONIOENCODING=utf-8` saat menjalankannya di Windows.
- Sebelum membuat runtime: jalankan `colab usage`, sebutkan saldo ke pengguna, dan minta persetujuan.
- Setelah hasil diunduh dan diverifikasi: `colab stop`, lalu pastikan `colab usage` menunjukkan `0.00/hr`.
- Colab tidak punya layar: renderer perlu `backend="egl"` di `gl.create_standalone_context` (`engine/renderer/__init__.py`). Pastikan log menampilkan GPU NVIDIA; kalau muncul `llvmpipe` (CPU), batalkan render.
- **Kualitas standar = `preview`** (keluaran 1080×1920, supersampling 1,25×). `final` merender 2160 dengan eksposur dua kali lipat, ±9× lebih lambat, padahal yang diunggah 1080. Pakai `final` hanya bila pengguna meminta 4K.
- **Runtime standar = T4 high-RAM** (`--gpu T4 --high-mem`, 8 vCPU, 6 proses paralel, ±2,17 unit/jam). Terbukti 23 Des 2026: 88 detik (2.649 frame) selesai ±12 menit, ±0,5–0,7 unit. T4 biasa hanya 2 vCPU, jadi jauh lebih lambat. Bila ditolak 503 (penuh), ulangi tiap ±40 detik; L4 boleh sebagai cadangan.
- Alur:
  1. Paketkan: `tar czf <scratchpad>/ae.tgz --exclude=__pycache__ --exclude=out --exclude=.cache engine colab requirements.txt pyproject.toml stories/<slug> <folder sfx yang dipakai cues>`, lalu tulis `<slug> preview` ke `job.txt`. Folder `sfx/` tidak ada di git, jadi harus disebut sendiri.
  2. `colab new -s ae-<slug> --gpu T4 --high-mem`, `colab upload` kedua berkas ke `/content/`, lalu `colab exec -f colab/start.py`.
  3. Pantau `colab download /content/render.log` tiap ±30 detik sampai `RENDER_SELESAI`. Berhenti bila sesi hilang (`not found` / `lost`): runtime yang menganggur diputus server dan isinya lenyap.
  4. Unduh `/content/ae/stories/<slug>/out/preview.mp4` begitu log memuat `<n> frames at 30 fps` (jangan menunggu `check`), uji putar utuh dengan `ffmpeg -f null -`, unduh `checks.json`, baru `colab stop`.
  5. Kompres untuk unggah (< 100 MB): `ffmpeg -c:v libx264 -preset fast -b:v 8000k -maxrate 12000k -bufsize 16000k -c:a copy -movflags +faststart`.
- Selesaikan semua perbaikan gambar **sebelum** membuat runtime; jangan memperbaiki adegan sambil runtime menyala.
- Di Git Bash, set `MSYS_NO_PATHCONV=1`; tanpa itu `/content/...` diubah menjadi path Windows dan upload gagal (500).
- Skrip `.sh` harus berakhir baris LF; `start.py` membersihkan CRLF sebelum menjalankannya.
- Jangan unggah `.env` atau kunci API ke Colab. Suara disiapkan lewat konektor sebelum render, Colab hanya menerima `voice.mp3` dan `words.json`.

## 2. Narasi selalu pakai ElevenLabs

- Pakai konektor (MCP) ElevenLabs yang sudah terhubung. Tidak perlu `ELEVENLABS_API_KEY`, dan jangan pakai `python -m engine voice` (perintah itu butuh kunci).
- Urutan:
  1. `creative_list_voices` (`languages: ["id"]`), pilih suara dan sebutkan namanya.
  2. `creative_generate_speech` dengan `generations_count: 1`, pantau dengan `creative_get_flow_run_status`.
  3. `creative_transcribe_audio` di `flow_id` yang sama, `connect_from` node suara tadi, untuk mendapat waktu tiap kata.
  4. Unduh audionya ke `stories/<slug>/voice.mp3`.
  5. Tulis `stories/<slug>/words.json` dengan format `[{"w":"Halo!","s":0.1,"e":0.39}]`; ejaan mengikuti naskah, waktu mengikuti transkrip.
- Pembuatan suara memakai kredit ElevenLabs: tunjukkan naskahnya dulu dan jangan mengulang generate tanpa alasan.
- Jika konektor gagal, beri tahu pengguna. Jangan menggantinya dengan suara hening atau mesin suara lain tanpa persetujuan.

## 3. Efek suara dari pustaka

- Sumber utama: Sonniss #GameAudioGDC Bundle (https://sonniss.com/gdc-bundle-license/). Gratis dan royalty-free; baca lisensi terbarunya sebelum dipakai.
- Cadangan untuk bunyi yang tidak ada: Pixabay Sound Effects (https://pixabay.com/sound-effects/), diunduh manual.
- Simpan berkas di `sfx/` (tidak di-commit; lisensi Sonniss melarang menyebarkannya lagi sebagai pustaka suara).
- Catat setiap berkas yang dipakai (nama, sumber, lisensi) di `stories/<slug>/sfx.md`.
- Minta persetujuan sebelum mengunduh: sebutkan nama berkas, sumber, dan ukurannya.
- Efek sintetis bawaan engine (`cues`) hanya dipakai jika pustaka tidak punya yang cocok.

## 4. Standar gambar dan kamera (acuan: `stories/pelurumu-ketinggalan`)

- **Gaya acuan video baru**: `series/gaya-kartun-tinta.md` (diukur dari 6 video referensi pengguna), contoh penerapan `stories/parkir-sejengkal`. Baca sebelum menulis naskah dan adegan; jalankan daftar periksanya sebelum render. Ambil gayanya saja, dan jangan menaruh video atau cuplikan referensi milik orang lain di repo ini (repo publik).
- **Label kanal wajib**: `Scene(..., mark='PZClip')`. Engine menggambarnya di kiri atas tiap frame.
- **Kamera jangan terlalu dekat.** Tokoh tampak setengah badan sampai seluruh badan, supaya tangan, senjata, dan latar ikut terlihat. Wajah penuh hanya untuk puncak emosi (1–2 kali per video), dan kepala tetap utuh di bingkai.
- Ukuran tokoh: pinggul ±1,36, kepala ±2,85, lebar kepala ±1 satuan. Bidikan setengah badan butuh jarak ±5–7 satuan pada fov 40–50.
- Atur jarak per bidikan lewat tabel `JAUH` di `scene.py` (1 = seperti ditulis di key). Kalau ada benda di belakang kamera, lebarkan `fov`, jangan dimundurkan.
- Wajah, papan, dan benda yang sedang diucapkan narasi tidak boleh tertutup tokoh lain, properti, atau subtitle. Geser subtitle dengan `caption_y`.
- **Hook**: sejak frame 0 wajah tokoh utuh dan bahayanya terlihat; tidak ada papan, properti, atau subtitle yang menutup wajah. Periksa frame 0, 3, 6, 9, 15, 30 satu per satu dalam ukuran besar, bukan di lembar kecil.
- Gambar penjelas harus benar secara fakta (contoh: di timbangan, benda yang lebih berat turun) dan labelnya utuh di bingkai.
- Tokoh yang berputar di tempat: `planted()` memakai arah akhir, bukan arah yang sedang berubah, supaya kaki tidak bergeser. Tubuh berputar bertahap (`lerp_yaw`), tidak dalam satu frame.
- **Subtitle** (otomatis di engine): 1–3 kata per tampilan, lubang huruf terisi, angka dan kata berakhiran "!" kuning. Isi `Scene(accents=(...))` dengan kata kunci cerita, kira-kira satu per kalimat.
- **Cahaya wajah** (otomatis, `Shot(face=.8)`): wajah tidak boleh abu-abu saat membelakangi cahaya. Turunkan `face` hanya untuk adegan yang sengaja gelap.
- **Bayangan kaki**: pakai `m.shade(posisi, rx, rz)`, bukan cakram hitam.
- **Adegan penjelasan** terjadi di dunia cerita dengan tokoh di dalamnya, bukan ruang kosong. Ada yang berubah tiap ±2 detik, dan benda serta labelnya utuh sejak awal bidikan.
- **Bawah air dan ruang satu warna**: kulit dan baju tetap berwarna beda dari latar, ada cahaya tepi, dan gelembung tidak lewat di depan mata.
- **Properti dekat kamera** (senjata, makanan, alat) bersudut halus dan punya detail; tidak ada kotak polos.

## 5. Pemeriksaan sebelum render dan sebelum kirim

1. **Sapuan gambar diam** seluruh video tiap 0,5 detik (tiap 0,1 detik di bagian yang kameranya lewat dekat benda):
   `xvfb-run -a .venv/bin/python -m engine still stories/<slug> --at $(seq -s' ' 0.2 0.5 <durasi>)`, lalu lihat `out/grid.jpg`. Cari layar gelap/polos, kepala terpotong, kamera di dalam benda, dan kaki saja tanpa tokoh.
2. `python -m engine check stories/<slug>`: kamera, kaki, rim, dan kepala harus lolos.
3. Setelah render: lembar kontak dari video asli, `blackdetect`, suara −14 LUFS dengan puncak di bawah −1 dBTP.
4. Pemeriksaan yang gagal dilaporkan apa adanya ke pengguna, beserta letak dan besarnya.
