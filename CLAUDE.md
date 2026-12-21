# Aturan repo animation-engine

## 1. Render selalu di Google Colab

- Semua render video (`python -m engine render`, kualitas `draft`, `preview`, maupun `final`) dijalankan di Colab GPU, bukan di laptop.
- Yang boleh lokal hanya `still`, `sheet`, `check`, dan `doctor`.
- Jika Colab tidak bisa dipakai, berhenti dan beri tahu pengguna. Jangan diam-diam render lokal.
- Alat: Colab CLI yang sudah login di `e:\animasi\samurai-thunder-shorts\.venv\Scripts\colab`. Catatan teknisnya ada di `samurai-thunder-shorts\rules\render-colab.md`. Set `PYTHONIOENCODING=utf-8` saat menjalankannya di Windows.
- Sebelum membuat runtime: jalankan `colab usage`, sebutkan saldo ke pengguna, dan minta persetujuan.
- Setelah hasil diunduh dan diverifikasi: `colab stop`, lalu pastikan `colab usage` menunjukkan `0.00/hr`.
- Colab tidak punya layar: renderer perlu `backend="egl"` di `gl.create_standalone_context` (`engine/renderer/__init__.py`). Pastikan log menampilkan GPU NVIDIA; kalau muncul `llvmpipe` (CPU), batalkan render.
- Alur yang sudah terbukti (20 Des 2026, T4 ±1,5 dtk/frame untuk dunia dengan 30 prajurit dan ±270 pinus):
  1. Paketkan: `tar czf <scratchpad>/ae.tgz --exclude=__pycache__ --exclude=out --exclude=.cache engine colab requirements.txt pyproject.toml stories/<slug>`, lalu tulis `<slug> <kualitas>` ke `job.txt`.
  2. `colab new -s ae-<slug> --gpu T4`, `colab upload` kedua berkas ke `/content/`, lalu `colab exec -f colab/start.py`.
  3. Pantau `colab download /content/render.log`; selesai bila ada `RENDER_SELESAI`. Unduh `/content/ae/stories/<slug>/out/<kualitas>.mp4`, `sheet.jpg`, `checks.json`.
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
