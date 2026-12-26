# Versi Blender (gambar lebih nyata)

Pengganti gambar versi ModernGL. Narasi, musik, dan urutan bidikan tetap dari folder induk. Berisi alat, tiga bingkai uji, dan tiga adegan bergerak (±10 detik); belum seluruh bidikan.

- Butuh `bpy` 5.3 dan folder kerja `BL_DIR` (bawaan `~/bl`) berisi `mpfb.zip`, `mhsys.zip`, `ph/`, dan `tk/`. Berkas itu tidak di-commit.
- `python ph.py nama:2k ...` mengunduh dari Poly Haven ke `ph/` (jalankan di `BL_DIR`).
- `python simpan.py m 3` membuat tokoh (`m` Mongol, `j` Jawa, `w` Raden Wijaya) ke `tk/`; bingkai uji memakai m3 m4 m5 w1 j2 j4 j6.
- `RES=1 SP=24 python uji_hook.py` (juga `uji_badai.py`, `uji_wijaya.py`) menulis ke `out/`.

Adegan bergerak:

1. `python f_hook.py` (juga `f_armada.py`, `f_wijaya.py`) menyimpan `siap/<nama>.blend`. Dengan waktu di belakangnya (`python f_hook.py 0 1.7`) hanya membuat gambar diam.
2. `python cek_gerak.py siap/hook.blend` mengukur hentakan kamera dan selip kaki; `CEK=1` pada `f_hook.py` memeriksa tombak yang menembus tubuh.
3. Colab: `SPP=32 blender -b hook.blend -P colab_render.py -- hook`. Batal sendiri bila OptiX tidak ada. Unggah `.blend` dalam potongan 14 MB; unggahan 177 MB sekaligus gagal.
4. `python rakit.py keluar.mp4` (dijalankan di `BL_DIR`) menggabungkan frame, suara, subtitle, dan label.

| Bahan | Sumber | Lisensi |
|---|---|---|
| Pembuat manusia MPFB 2.0.18 | extensions.blender.org | GPL (alat) |
| Kulit, rambut, mata | MakeHuman system assets | CC0 |
| dutch_ship_large_01 (lambung saja), fern_02, shrub_02, shrub_04, grass_medium_01, root_cluster_01, rock_moss_set_01, brown_mud_leaves_01, bark_brown_02, bark_willow_02, tree_small_02, HDRI kloofendal_overcast_puresky dan mossy_forest | Poly Haven | CC0 |
| Rekaman gerak tubuh (07_01, 35_01, 49_04, 77_02, 77_03, 127_05), versi BVH cgspeed | mocap.cs.cmu.edu | Bebas dipakai, termasuk proyek komersial; berkasnya tidak di-commit |

Catatan: lambung kapal memakai model kapal Belanda; tiang, layar berbilah, dan talinya dibuat sendiri. Kostum, senjata, dan perhiasan dibuat dari kode.
