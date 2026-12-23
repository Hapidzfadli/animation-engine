# Efek suara: Pelurumu Ketinggalan

Status (23 Des 2026): tidak ada unduhan baru. Cerita ini memakai ulang klip Freesound CC0 yang sudah disetujui dan
dicatat untuk Merem Sebelah (`stories/merem-sebelah/sfx.md`), plus bunyi sintetis buatan sendiri dari `musik.py`.

Lisensi klip Freesound: **Creative Commons 0** (https://creativecommons.org/publicdomain/zero/1.0/), tanpa atribusi.
Berkas ada di `sfx/freesound/klip/` dan `sfx/gen/pelurumu/` (keduanya tidak di-commit; jalankan
`python stories/pelurumu-ketinggalan/musik.py` untuk membuat ulang yang sintetis).

## Pustaka (Freesound CC0, dipakai ulang)

| Klip | Pengunggah | Freesound | Dipakai untuk |
|---|---|---|---|
| `tembak1.wav` | michorvath | https://freesound.org/people/michorvath/sounds/427592/ | tembakan (bergiliran) |
| `tembak2.wav` | michorvath | https://freesound.org/people/michorvath/sounds/427598/ | tembakan (bergiliran) |
| `tembak3.wav` | okieactor | https://freesound.org/people/okieactor/sounds/415912/ | tembakan (bergiliran) |
| `pantul.wav` | morganpurkis | https://freesound.org/people/morganpurkis/sounds/392975/ | peluru kena lantai, kue meledak |
| `selongsong.wav` | GrayJoy | https://freesound.org/people/GrayJoy/sounds/210102/ | selongsong jatuh setelah tembakan Bima |
| `kaca.wav` | unfa | https://freesound.org/people/unfa/sounds/221528/ | gelas di nampan pecah, kaca lift, piring pecah |
| `panci.wav` | wilhellboy | https://freesound.org/people/wilhellboy/sounds/351371/ | peluru memantul di nampan |
| `cebur.wav` | qubodup | https://freesound.org/people/qubodup/sounds/442773/ | Bima nyebur, muncul lagi, cerutu jatuh |
| `tepuk.wav` | qubodup | https://freesound.org/people/qubodup/sounds/182825/ | sorak penembak saat Bos tertawa |

## Sintetis (dibuat sendiri, `musik.py`)

| Berkas | Isi |
|---|---|
| `musik.wav` | trek musik penuh: drone gerak lambat, house pesta (berhenti dengan bunyi piringan di 17,45 dtk), aksi 150 bpm, pluck sains, detak jantung saat napas habis, funk penutup |
| `dering.wav` | nada dering dangdut dari speaker HP (suling + kendang dang-dut, disaring tipis) |
| `tembak_air.wav` | tembakan terdengar dari bawah air: `tembak1.wav` di-low-pass 450 Hz + gema |
| `ting.wav` | bel lift |
| `klik.wav` | pelatuk kosong |
| `gulung.wav` | desis gulung balik ("Tiga menit sebelumnya") |

Efek bawaan engine yang dipakai: `thump` (kue, timbangan, mobil nabrak kasur, mendarat), `pass` (masuk seluncuran),
`chime` (peluru masuk gelas), `click` (flashdisk ditangkap), `whistle` (peluit polisi).

Penempatan otomatis oleh `_sfx()` di `scene.py` dari daftar tembakan `shots_all()` (`aksi.py`).
