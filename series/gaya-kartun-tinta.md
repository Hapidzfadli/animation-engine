# Gaya kartun tinta: acuan utama video baru

Diukur dari 6 video referensi pilihan pengguna (24–25 Des 2026). Contoh penerapan: `stories/parkir-sejengkal/`.

Yang diambil hanya gayanya: kamera, warna, cahaya, bentuk latar, gerak, dan susunan cerita. Tokoh, cerita, dialog, dan aset
selalu buatan sendiri. Video aslinya milik kreator lain, jadi berkas dan cuplikan gambarnya **tidak disimpan di repo publik ini**.

## 1. Hasil ukur

Alat: `python tools/ukur_gaya.py <video>`. Durasi termasuk kartu penutup TikTok (±2–3 detik) di sebagian video.

| Referensi | Isi | Durasi | Saturasi | Terang | Gerak | Hampir diam | LUFS |
|---|---|---|---|---|---|---|---|
| 33011 | penemu alat gempa di istana | 68,8 | 41% | 55% | 9 | 23% | −13,9 |
| 33012 | pegawai kantor "dibuang" ke gudang | 64,5 | 43% | 65% | 14 | 10% | −13,9 |
| 33013 | taruhan kuda dan cermin | 68,1 | 44% | 57% | 11 | 17% | −13,9 |
| 33015 | koki, sup, dan bajak laut | 68,6 | 62% | 65% | 10 | 11% | −13,9 |
| 33016 | bola peledak di kemah malam | 63,1 | 37% | 38% | 7 | 29% | −14,0 |
| 33017 | tambang emas palsu | 65,1 | 53% | 49% | 10 | 22% | −16,7 |
| **Parkir Sejengkal** | acuan buatan sendiri | 66,0 | 54% | 51% | 8 | 1% | −14,4 |

Gerak = pergeseran gambar median, persen lebar layar per detik. Hampir diam = porsi waktu di bawah 2%.

**Target video baru:** 60–68 detik, saturasi 40–62%, terang 40–65% (malam boleh 38%), gerak 7–14, −14 LUFS.
Referensi sengaja punya jeda diam 10–29%: kamera berhenti saat lelucon atau tatapan datar. Parkir Sejengkal hampir tidak punya (1%),
jadi video berikutnya perlu 3–5 jeda ±1–2 detik dengan kamera diam, sementara tokoh tetap hidup (kedip, napas, lirikan).

## 2. Warna dan cahaya

- Satu suasana = satu palet kuat, dan suasana berganti 3–5 kali per video.

| Suasana | Langit dan bayangan | Cahaya |
|---|---|---|
| Siang | biru cerah, awan putih bulat; bayangan biru-ungu | putih hangat |
| Senja | merah muda ke jingga, matahari rendah besar | jingga; tanah ungu |
| Malam luar | biru tua, bulan besar | api, obor, atau lampu jingga sebagai pusat adegan |
| Ruang mewah | merah dan emas | sorot hangat dari samping |
| Ruang membosankan | hijau atau biru rata | putih datar, satu bidang kuning dari jendela |
| Gua | cokelat-jingga | lentera; tepi gambar gelap |

- Malam tidak pernah kelabu: selalu ada pasangan biru + jingga.
- Wajah tetap putih dan terbaca di semua suasana. Baju satu warna kuat yang berbeda dari latar.
- Di engine: `waktu()` dan `pilih()` di `gang.glsl`, `portrait.glsl`, `Shot(rim=2.0)` (di bawah ±1 pemeriksaan rim gagal).

## 3. Garis dan bentuk

- Garis tinta hitam di tokoh, benda, dan bangunan: `Scene(ink=2.4)`. Latar jauh makin lembut dan pucat.
- Tokoh: kepala putih besar, badan kapsul pendek, tangan dan kaki garis hitam, wajah hanya mata, alis, mulut.
- Pembeda tokoh = penutup kepala + baju (topi koki, helm, peci, topi tinggi). Tiap tokoh bisa dikenali dari siluetnya.
- Latar satu tempat yang jelas dan padat: tiga lapis (benda dekat kamera, tempat kejadian, cakrawala), dan perspektif menuju satu titik.
- Tekstur sederhana seperti lukisan: bata, papan kayu, karpet bermotif. Tidak ada bidang polos besar di dekat kamera.

## 4. Kamera

- **Pembuka:** benda aneh sangat dekat (kepala naga, bola peledak, celengan pecah), lalu mundur membuka tokoh dan tempat.
- **Seimbang:** tokoh seluruh badan atau setengah badan di tengah, mata di sepertiga atas, ruang bawah untuk subtitle.
- **Lebar untuk tempat, dorong pelan untuk emosi.** Wajah penuh hanya 1–2 kali.
- **Sudut berganti menurut isi kalimat:** dari atas untuk peta masalah, rendah untuk benda berbahaya, dari dalam benda untuk penjelasan.
- **Miring** saat kacau (badai, benturan); lurus saat bicara.
- **Pindah adegan:** kibasan kamera, lewat di depan benda, atau larut-gambar untuk lompat waktu. Engine belum punya larut-gambar; pakai
  gerak ke langit atau titik kamera yang sama (contoh: malam ke pagi di Parkir Sejengkal).

## 5. Gerak tokoh

- Tokoh selalu mengerjakan sesuatu yang sedang diucapkan narasi; tidak ada yang berdiri menunggu.
- Tokoh lain di latar ikut bereaksi: tertawa, menutup telinga, bertaruh, melongo.
- Reaksi datar sesudah kejadian besar adalah lelucon utamanya: tahan ±1 detik.
- Benda punya berat: jongkok dulu, lontar, mendarat, debu, lalu goyang sisa.

## 6. Susunan cerita

1. **0–3 dtk:** kejadian mustahil sudah berlangsung.
2. **3–15 dtk:** aturan masalahnya, dengan angka atau benda yang mudah diingat.
3. **15–30 dtk:** diejek atau diragukan, usaha gagal, taruhan naik.
4. **30–50 dtk:** ide, lalu "jadi gini": penjelasan dengan benda besar yang bergerak, di dunia cerita.
5. **50–60 dtk:** berhasil, semua bereaksi.
6. **Kalimat terakhir:** balikan yang membuat keberhasilan itu jadi masalah baru.

Subtitle 1–3 kata, putih bergaris tepi hitam, di ±70–80% tinggi layar, tidak menutup wajah atau benda yang sedang dibahas.

## 7. Periksa sebelum render

- [ ] Frame 0: benda atau kejadian aneh terlihat, wajah tokoh utuh.
- [ ] Minimal 3 suasana warna, masing-masing langsung bisa disebut namanya.
- [ ] Malam punya sumber cahaya jingga di dalam adegan.
- [ ] Benda yang disebut narasi terlihat saat kata itu diucapkan, dengan jumlah yang benar ("tiga motor" = tiga).
- [ ] Ada 3–5 jeda kamera diam.
- [ ] Kalimat terakhir membalik cerita.
- [ ] Sesudah render: `tools/ukur_gaya.py`, bandingkan dengan target bagian 1.
