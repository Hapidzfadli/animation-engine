# Terus, Terus… Hop!

Film pendek komedi aksi fiktif di koridor Thamrin. Format vertikal 9:16, 30 gambar per detik, 1.870 gambar. Rekaman Hary berdurasi 62,32 detik. Durasi berkas 62,33 detik mengikuti batas frame terakhir. Semua angka di tabel mengacu pada rekaman utuh.

| Detik | Gambar dan suara |
|---|---|
| 0,00–4,88 | Kamera melihat polisi, uang dua ribu dan tangan Pak Udin yang menolak. Bak derek berada di belakang kamera. |
| 4,88–7,36 | Kamera turun dari Monas ke koridor Thamrin, lalu mengikuti taksi dari dekat aspal. Kendaraan bergerak di dua arah. |
| 7,36–10,64 | Jali dan Beni berlari keluar dari bank. Kamera mengikuti tangan Jali yang memegang koper. |
| 10,64–13,68 | Dua letusan dari Beni. Potong ke petugas di dekat mobil patroli untuk tembakan balasan. |
| 13,68–15,65 | Dua lubang di gambar ikan dan serpihan papan. Kamera mundur sampai tulisan PECEL LELE terbaca. |
| 15,65–17,32 | Kamera menahan kedua pelari dan mobil di satu bingkai. Jali menolak lebih dulu, disusul Beni. Keduanya melompati pintu dan mendarat di jok. |
| 17,32–19,49 | Atap menutup, mobil melesat dan mengerem saat palang DITUTUP muncul. |
| 19,49–22,80 | Tubuh terayun setelah pengereman. Mereka menoleh dan kamera mengarah ke koper. |
| 22,80–29,60 | Dari dalam kabin, Jali melihat Pak Udin mengetuk. Kamera memperlihatkan tawaran bantuan, emblem P dan seragamnya. |
| 29,60–34,08 | Beni curiga. Jali menanggapi dengan senyum percaya diri, lalu memindahkan tuas persneling. |
| 34,08–37,13 | Peluit dan aba-aba ke kiri. Lampu mundur menyala dan mobil mulai bergerak. |
| 37,13–40,24 | Dari atas terlihat mobil membelok mundur melewati marka dan menyenggol kerucut. Kamera turun sejajar roda. |
| 40,24–51,76 | Mobil naik, Beni bertanya soal bukit, Pak Udin menghentikan mobil, koper jatuh. Kamera menjauh sampai mobil di atas truk terbaca. |
| 51,76–55,36 | Kaca truk turun. Uang dua ribu kembali ke posisi pembuka. |
| 55,36–60,40 | Pak Udin menggeleng lalu mengangkat empat jari. Sopir melongo. |
| 60,40–62,33 | Pak Udin menunjuk ke atas. Dua kendaraan terlihat dalam satu bingkai. Akhiri pada tatapan Jali dan Beni. |

## Berkas dan pengujian

`stunt.py` menghitung lompatan, titik duduk, kecepatan, kemudi dan ayunan bodi. `motion.py` mengatur lalu lintas, percikan dan benda yang bereaksi terhadap gerak.

`film.py` menyatukan kamera, gerak dan suara. `action.py` mengatur bank, patroli dan spanduk ikan. `hook.py` menyimpan properti transaksi. `scene.py` menyediakan urutan truk derek dan pilihan adegan untuk CLI. `cabin.py` menghitung posisi lengan dan kaki dari jok, lantai, pedal dan setir. Berkas `voice.mp3` dan `words.json` adalah satu pengambilan suara yang sama.

Dari akar repo, perintah berikut menggunakan Python lokal untuk tes dan gambar diam.

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests
.venv/Scripts/python.exe -m unittest stories.jakarta.test_hook stories.jakarta.test_cabin stories.jakarta.test_film stories.jakarta.test_motion
.venv/Scripts/python.exe -m engine still stories/jakarta --at 1.8 10.68 15.6 24.6 42.6 50.8 57.4 61.6
```

Render video berjalan di Colab dengan GPU NVIDIA sesuai CLAUDE.md. Secara default CLI merender film penuh. Simpan draf aksi dan `checks.json` di `out/aksi/` lalu jalankan `.venv/Scripts/python.exe -m stories.jakarta.review_action`. Jika draf lama ada di `out/full/draft/draft.mp4`, modul ini juga membandingkan kedua versi di waktu yang sama.

