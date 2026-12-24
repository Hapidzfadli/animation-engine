# Gaya kartun tinta (diukur dari 6 video referensi, 24 Des 2026)

Yang diambil hanya gayanya. Tokoh, cerita, dan aset tetap buatan sendiri.

| Unsur | Referensi | Di engine |
|---|---|---|
| Panjang cerita | 59–65 detik | target 60–65 detik |
| Potongan keras | 4 video 0–1 atau ±4 kali, satu ±14 kali | kamera menyambung; larut-gambar untuk lompat waktu |
| Garis | tinta hitam di tokoh dan benda | `Scene(ink=2.4)` |
| Tokoh | kepala putih datar, tangan-kaki hitam tipis, baju satu warna kuat | `portrait.glsl` + `finish` di `gang.glsl` |
| Warna | satu palet kuat per suasana: siang biru, senja jingga, malam biru + lampu hangat | `waktu()` di `gang.glsl` |
| Saturasi / terang rata-rata | 37–62% / 40–70% | bandingkan setelah render |
| Kamera | mulai dekat benda kunci, mundur membuka tempat, dorong ke wajah, lewat di depan benda | tabel adegan di `naskah.md` |
| Gerak tokoh | selalu mengerjakan sesuatu; latar ikut bereaksi | minimal satu aksi per kalimat |
| Alur | hook aneh, ejekan, usaha, "jadi gini", balikan di kalimat terakhir | sama |
