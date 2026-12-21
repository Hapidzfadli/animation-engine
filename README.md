# animation-engine · Shorts animasi bahasa Indonesia

<p align="center">
  <img src="stories/jakarta/preview/sampul.jpg" alt="Sampul Terus, Terus… Hop!: Jali dan Beni di dalam mobil kuning di koridor Thamrin" width="320">
</p>

Repo ini berisi Shorts animasi vertikal (9:16, 30 fps) yang dibuat dengan kode: tokoh kartun berbentuk biji kacang, dunia 3D, kamera yang bergerak mengikuti narasi, teks yang muncul per kata, dan efek suara. Semua gambar dibuat dengan Python dan ModernGL, tanpa Blender dan tanpa animasi tangan.

Engine-nya diambil dari [nocodehack/animation-engine](https://github.com/nocodehack/animation-engine) (Apache 2.0) lalu disesuaikan untuk cerita berbahasa Indonesia, render di Google Colab, dan narasi lewat ElevenLabs.

## Cerita

| Folder | Cerita | Status |
|---|---|---|
| [`stories/jakarta`](stories/jakarta) | **Terus, Terus… Hop!** Dua perampok kabur dari bank di Thamrin. Tukang parkir menawarkan bantuan mundur, dan mobil mereka naik tepat ke atas truk derek polisi. | Film penuh 62 dtk sudah dirender (draf dan 1080p), sedang dipoles. Lihat [film.md](stories/jakarta/film.md). |
| [`stories/pasukan-tanpa-napas`](stories/pasukan-tanpa-napas) | Komedi aksi di lembah salju antara Pasukan Utara dan Kekaisaran Ren. | Adegan dan suara |
| [`stories/perang-salju`](stories/perang-salju) | Perang bola salju: Pip dan Dew melawan Ren. | Adegan dan suara |
| [`stories/tukang-dorong`](stories/tukang-dorong) | Komedi balap di danau beku: Bobi yang dikira cuma pemberat. | Cerita dan naskah |

Semua tempat, tokoh dan peristiwa dalam cerita adalah rekaan.

## Cara kerja

Satu agen (Claude Code atau Codex dengan skill `animation-engine`) mengerjakan dua peran: sutradara dan programmer.

1. **Cerita** dalam delapan babak: `story.md` dan naskah `script.txt`.
2. **Suara** dibuat dengan ElevenLabs. Waktu tiap kata disimpan di `words.json`, dan sejak itu gambar mengikuti suara, bukan sebaliknya.
3. **Brief kamera** untuk shot tersulit: posisi kamera pada setiap kata penting.
4. **Adegan** ditulis di `scene.py`. Framing dicek dulu dengan still di laptop.
5. **Render** dijalankan di GPU Google Colab, lalu dicek dengan lembar satu gambar per detik dan pemeriksaan otomatis.

`python -m engine check` mengukur hal yang mudah salah:

| Cek | Yang diukur | Target |
|---|---|---|
| head | lebar kepala terhadap tingginya | sesuai spesifikasi tokoh |
| rim | tepi cahaya pinggir terhadap pipi di sebelahnya | minimal 20% lebih terang |
| feet | kaki yang berpijak saat kamera bergerak | geser kurang dari 2 px |
| camera | kecepatan, percepatan, sentakan dan rotasi per frame | tanpa lonjakan tunggal |

Tiap cerita bisa punya tes sendiri. Contohnya [`stories/jakarta/test_hook.py`](stories/jakarta/test_hook.py) memastikan truk derek, yang menjadi kejutan cerita, tidak pernah masuk bingkai di pembuka.

## Render di Google Colab

Render video tidak dijalankan di laptop. Di laptop cukup `still`, `sheet`, `check` dan `doctor`.

```
tar czf ae.tgz --exclude=__pycache__ --exclude=out --exclude=.cache engine colab requirements.txt pyproject.toml stories/<slug>
echo "<slug> draft" > job.txt          # kata ketiga opsional: bagian cerita, mis. "jakarta draft hook"
colab new -s ae-<slug> --gpu T4
colab upload -s ae-<slug> ae.tgz /content/ae.tgz
colab upload -s ae-<slug> job.txt /content/job.txt
colab exec -s ae-<slug> -f colab/start.py
```

[`colab/remote_render.sh`](colab/remote_render.sh) menyiapkan EGL NVIDIA, memasang dependensi, merender, lalu membuat sheet dan menjalankan pemeriksaan. Render dibatalkan kalau GPU yang terbaca bukan NVIDIA. Pantau `/content/render.log` sampai muncul `RENDER_SELESAI`, unduh hasilnya, lalu `colab stop`. Di T4, pembuka 4,9 detik selesai dirender dalam sekitar 40 detik.

Aturan lengkap repo (Colab, suara, efek suara) ada di [CLAUDE.md](CLAUDE.md).

## Perubahan dari engine asli

- `Scene(samples=...)`: mencampur rekaman efek suara lokal (waktu, berkas, gain, pan).
- Bunyi sintetis baru `whistle` (peluit).
- `Shot(caption_y=...)`: tinggi teks bisa diatur per shot. Pemeriksaan rim ikut melewati pita teks itu.
- `pose(hip_anchor=..., draw_limbs=False)` untuk tokoh yang duduk dengan lengan dan kaki buatan sendiri.
- Hook shader `ACTOR_LIGHTING` untuk pencahayaan wajah khusus per cerita.
- `ENGINE_GL=egl` untuk render tanpa layar di Colab.
- Pemeriksaan rim mendekode video secara berurutan, tidak lagi lompat per sampel.

## Perintah

```
python -m engine doctor                                   cek Python, GPU, FFmpeg
python -m engine still stories/<slug> --at 1.5 3 6        still cepat (lokal)
python -m engine render stories/<slug> --quality draft    draft 540p / preview 1080p / final 4K (di Colab)
python -m engine sheet stories/<slug>/out/draft.mp4       lembar satu gambar per detik
python -m engine check stories/<slug> --video <mp4>       head / rim / feet / camera
```

Pemasangan: `powershell -ExecutionPolicy Bypass -File install.ps1` (Windows) atau `bash install.sh` (macOS/Linux). Panduan engine ada di [`engine/SCENE_API.md`](engine/SCENE_API.md) dan [`docs/`](docs).

## Yang tidak ada di repo

- Hasil render (`out/`) dan cache (`.cache/`).
- Efek suara dari pustaka (`sfx/`). Lisensi Sonniss melarang menyebarkannya ulang sebagai pustaka suara. Berkas yang dipakai tiap cerita dicatat di `sfx.md`.
- Kunci API dan `.env`.

## Lisensi

Apache 2.0, lihat [`LICENSE`](LICENSE) dan [`NOTICE`](NOTICE). Engine asli dibuat oleh [NoCodeHack](https://www.youtube.com/@nocodehack). Font teks (Fredoka) memakai SIL Open Font License.
