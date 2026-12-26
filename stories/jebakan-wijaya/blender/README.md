# Versi Blender (gambar lebih nyata)

Pengganti gambar versi ModernGL. Narasi, musik, dan urutan bidikan tetap dari folder induk. Baru berisi alat dan tiga bingkai uji, belum seluruh bidikan.

- Butuh `bpy` 5.3 dan folder kerja `BL_DIR` (bawaan `~/bl`) berisi `mpfb.zip`, `mhsys.zip`, `ph/`, dan `tk/`. Berkas itu tidak di-commit.
- `python ph.py nama:2k ...` mengunduh dari Poly Haven ke `ph/` (jalankan di `BL_DIR`).
- `python simpan.py m 3` membuat tokoh (`m` Mongol, `j` Jawa, `w` Raden Wijaya) ke `tk/`; bingkai uji memakai m3 m4 m5 w1 j2 j4 j6.
- `RES=1 SP=24 python uji_hook.py` (juga `uji_badai.py`, `uji_wijaya.py`) menulis ke `out/`.

| Bahan | Sumber | Lisensi |
|---|---|---|
| Pembuat manusia MPFB 2.0.18 | extensions.blender.org | GPL (alat) |
| Kulit, rambut, mata | MakeHuman system assets | CC0 |
| dutch_ship_large_01 (lambung saja), fern_02, shrub_02, shrub_04, grass_medium_01, root_cluster_01, rock_moss_set_01, brown_mud_leaves_01, bark_brown_02, bark_willow_02, HDRI kloofendal_overcast_puresky dan mossy_forest | Poly Haven | CC0 |

Catatan: lambung kapal memakai model kapal Belanda; tiang, layar berbilah, dan talinya dibuat sendiri. Kostum, senjata, dan perhiasan dibuat dari kode.
