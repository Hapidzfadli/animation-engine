# Efek suara: Merem Sebelah

Status (22 Des 2026): **tembakan dan bunyi benda memakai berkas pustaka Freesound (CC0)**. Efek sintetis bawaan engine
(`_SINTETIS` di `scene.py`) tetap dipakai untuk bunyi yang tidak ada di pustaka: `rumble`, `whistle`, `wind`, `click`,
`chime`, `step`, `pass`, `ski`, `thump` (benturan dan lompatan), serta popcorn tumpah.

Sonniss dan Pixabay tidak bisa diunduh dari lingkungan kerja (keduanya memblokir akses otomatis lewat Cloudflare), jadi
pengguna menyetujui Freesound CC0 sebagai pengganti. Yang dipakai adalah pratinjau HQ (MP3 128 kbps) karena berkas asli
Freesound butuh login. Berkas disimpan di `sfx/freesound/` (tidak di-commit) dan dipotong ke `sfx/freesound/klip/*.wav`
(48 kHz, puncak -1 dB).

Lisensi semua berkas: **Creative Commons 0** (https://creativecommons.org/publicdomain/zero/1.0/), tanpa kewajiban atribusi.

| Klip | Berkas sumber | Pengunggah | Freesound | Potongan | Dipakai untuk |
|---|---|---|---|---|---|
| `tembak1.wav` | 9mm pistol shot | michorvath | https://freesound.org/people/michorvath/sounds/427592/ | 0,12-1,42 dtk | tembakan (bergiliran) |
| `tembak2.wav` | AR15 pistol shot | michorvath | https://freesound.org/people/michorvath/sounds/427598/ | 0,03-0,83 dtk | tembakan (bergiliran) |
| `tembak3.wav` | Heathers Gunshot Effect2.wav | okieactor | https://freesound.org/people/okieactor/sounds/415912/ | 0-1,4 dtk | tembakan (bergiliran) |
| `pantul.wav` | Ricochet 2.wav | morganpurkis | https://freesound.org/people/morganpurkis/sounds/392975/ | utuh | peluru memantul (tiap 3 tembakan) |
| `selongsong.wav` | Brass bullet shell casing drop onto concrete, multiple takes | GrayJoy | https://freesound.org/people/GrayJoy/sounds/210102/ | 10,3-11,3 dtk | selongsong jatuh setelah tembakan Raka |
| `bohlam.wav` | Fluorescent Lightbulb Break.wav | sandb1ns | https://freesound.org/people/sandb1ns/sounds/558969/ | 0-2,0 dtk | bohlam dan lampu pecah |
| `kaca.wav` | Glass Break | unfa | https://freesound.org/people/unfa/sounds/221528/ | 0-1,9 dtk | rak kerupuk pecah (14,05 dtk) |
| `panci.wav` | HeavyBulletPing.mp3 | wilhellboy | https://freesound.org/people/wilhellboy/sounds/351371/ | utuh | panci, kaleng, koper, toren kena peluru |
| `motor_datang.wav` | scooters pass by slow and medium speed.flac | kyles | https://freesound.org/people/kyles/sounds/450702/ | 1,5-8,0 dtk | Sari datang (11,4 dtk) |
| `motor_kejar.wav` | (sama) | kyles | (sama) | 17,5-26,5 dtk | kejar-kejaran motor (27,6 dtk) |
| `cebur.wav` | Big Water Splash | qubodup | https://freesound.org/people/qubodup/sounds/442773/ | 0-2,2 dtk | anak buah dan Bos nyebur ke kolam |
| `tepuk.wav` | Pleased Crowd.flac | qubodup | https://freesound.org/people/qubodup/sounds/182825/ | 0-3,5 dtk | pedagang tepuk tangan (25,25 dtk) |

Penempatan dibuat otomatis oleh `_sfx()` di `scene.py` dari daftar tembakan `SHOTS` (`aksi.py`), jadi tembakan baru
otomatis ikut berbunyi. Mix: -14,4 LUFS, puncak -1,3 dBTP setelah AAC.
