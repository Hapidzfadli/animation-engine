# Kamera uji • Hook "Polisi ini baru saja membayar…"

Narasi Hary, waktu dari words.json (indeks 0–10). Cuplikan 0,00–4,88 detik, satu shot `bayar`. Potong tepat di "Lima" (4,88).
Lokasi: sisi kiri (-X) kabin truk derek, jendela terbuka. Kamera berdiri di sisi kiri truk dan menghadap ke depan (-Z). Latar belakangnya Monas dan papan Thamrin. Bak truk dan mobil perampok ada di belakang kamera: digambar, tetapi **tidak boleh terlihat**.

| Waktu | Kata | Kamera dan aksi |
|---|---|---|
| 0,00 | Polisi | Close-up sopir derek (seragam biru tua, topi polisi, sarung tangan putih) bersandar keluar jendela. Lembaran 2000 terlihat di tangannya. Monas di belakang. |
| 1,40 | membayar | Tangan terulur, dua jari menjepit uang. Kamera bergeser ke uang. |
| 2,04 | orang | Kamera mundur dan melebar. Pak Udin masuk dari kiri (rompi jingga, peluit, tanda nama). |
| 2,56 | membantu | Pak Udin melirik ke atas ke arah mobil yang tidak terlihat. |
| 3,52 | perampok | Telapak Pak Udin mendorong uang kembali. Sopir menarik tangannya. |
| 3,92–4,60 | kabur | Sopir terkejut, uang masih terjepit. Kamera mundur dan turun sedikit sampai sepatu Udin masuk bingkai di bawah teks. |
| 4,88 | Lima | Potong ke adegan bank. |

Uji keberhasilan (`python -m unittest stories.jakarta.test_hook`):
- Tidak ada satu pun vertex bak, sasis di belakang kabin, mobil perampok, atau pantulannya di jalan yang masuk bingkai. Margin terdekat 1,42 (tepi bingkai = 1).
- Sopir bersandar jauh keluar jendela supaya sisi bayangan pipinya tidak tertutup pilar jendela. Pemeriksaan rim engine butuh tepi itu terlihat.
- Pada 1,80–3,52 seluruh uang ada di dalam bingkai dan di atas pita teks.
- Pada 3,92 telapak Udin berjarak kurang dari 0,3 dari uang, dan keduanya terlihat.

Render: `JAKARTA_PART=hook` membuat `scene.py` mengekspor bagian ini ke `out/hook/`. Adegan kabin tetap menjadi default.
