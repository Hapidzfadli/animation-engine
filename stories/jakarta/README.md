# Terus, Terus… Hop!

## Draf aksi untuk ditinjau

**[Tonton draf aksi](out/aksi/draft.mp4)** · [Sebelum dan sesudah](out/aksi/perbandingan.jpg) · [Urutan gerak](out/aksi/gerak.jpg) · [Pemeriksaan](out/aksi/checks.json)

Draf ini berdurasi 62,33 detik dengan 39 pengambilan gambar pada 540 × 960 dan 30 fps. Perhatikan lompatan ke jok pada 15,65–17,32 detik, start dan pengereman hingga 19,49 detik, lalu manuver mundur pada 36,20–42,08 detik. Narasi Hary tetap sama.

Kode setelah render menyelaraskan kemiringan sasis dengan posisi roda belakang di awal tanjakan pada frame 1204–1206. Selisih proyeksi pusat roda depan kurang dari 0,5 piksel pada ukuran draf.

## Versi sebelumnya

**[Tonton film penuh dalam 1080p](out/full/preview/preview.mp4)** · [Lembar adegan](out/full/preview/sheet.jpg) · [Laporan pengujian](out/full/preview/checks.json)

Durasi 62,33 detik, 1080 × 1920, 30 fps, MP4 dengan audio AAC stereo. Narator Hary membawakan semua dialog. Teks mengikuti kata dalam rekaman dan menyatu dengan gambar. Nama berkas `preview.mp4` mengikuti penamaan kualitas Full HD di engine.

[Draf film penuh](out/full/draft/draft.mp4) · [Sampul](preview/sampul.jpg) · [Naskah](script.txt) · [Daftar efek suara](sfx.md)

[Draf kabin](out/kabin/draft.mp4) · [Posisi duduk](out/kabin/posisi.jpg) · [Sebelum dan sesudah](out/kabin/perbandingan.jpg) · [Lembar gambar](out/kabin/sheet.jpg) · [Pemeriksaan Colab](out/kabin/checks.json)

[Panduan film penuh dan waktu adegan](film.md) · [Posisi duduk dari samping](preview/kabin-samping.jpg)

## Ruang lingkup cuplikan derek

Uji kabin memuat bagian 40,24–51,76 detik dari [narasi Hary](voice.mp3) sepanjang 62,32 detik. Cuplikan vertikal 540 × 960 berdurasi 346 frame pada 30 fps. Pembulatan ke frame terdekat menghasilkan 11,53 detik. Versi lengkap juga memuat pembuka, baku tembak dan adegan pembayaran sesuai [cerita](story.md).

## Penilaian visual

- Pada 0,65 detik, lihat tinggi sandaran, arah sabuk pengaman dan posisi tangan dari [depan mobil](preview/kabin-depan.png).
- Pada 1,84–3,52 detik, [Beni](preview/kabin-beni.png) menoleh sambil berpegangan ke pintu. Tangan lainnya berada di pangkuan.
- Pada 3,52–4,27 detik, [Jali](preview/kabin-jali.png) melirik Beni. Tangannya mengikuti kemudi.
- Pada 4,77 detik, emblem P dan tanda nama Udin terlihat di atas teks “Hop!”. Radio, peluit, dan rambu menandai perannya.
- Pada 6 detik koper jatuh di sela dua kepala. Ini bagian tersingkat untuk dinilai karena sebagian koper tertutup kedua penumpang.
- Pada 10,6 detik, tulisan POLISI dan posisi mobil di atas bak dapat dibaca bersamaan.

## Berkas produksi

`scene.py` mengatur waktu, karakter dan kamera. `derek.py` memuat kendaraan dan koper. `cabin.py` memuat jok, dasbor, setir, pedal, sabuk dan gerak anggota badan. Panggul mengikuti bantalan jok di ruang koordinat mobil. Lutut dan siku dihitung dari panjang anggota badan serta target tangan dan kaki. `wardrobe.py` menempatkan atribut sesuai rig. `portrait.glsl` mengaktifkan pencahayaan wajah lewat `ACTOR_LIGHTING`. Latar tersimpan dalam `city.py` dan `city.glsl`.

Gunakan Python dari .venv pada akar animation-engine untuk membuat ulang potret dan membandingkan hasil unduhan Colab.

```powershell
.venv/Scripts/python.exe -m stories.jakarta.portraits
.venv/Scripts/python.exe -m stories.jakarta.review
.venv/Scripts/python.exe -m unittest stories.jakarta.test_cabin
$env:JAKARTA_PART='kabin'
.venv/Scripts/python.exe -m engine check stories/jakarta --video stories/jakarta/out/kabin/draft.mp4
Remove-Item Env:JAKARTA_PART
```

Render video memakai GPU Colab. Sertakan modul Python adegan, kedua shader, voice.mp3, words.json, folder sfx, dan versi engine beserta perubahan mixer dan shader. Folder .cache, out, dan preview tidak diperlukan untuk render. Riwayat MCP di .cache harus tetap lokal.

