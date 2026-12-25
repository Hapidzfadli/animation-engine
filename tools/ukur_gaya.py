"""Ukur gaya sebuah video: python tools/ukur_gaya.py video.mp4 [...]

Keluar per video: ukuran, durasi, saturasi, terang, gerak gambar, porsi hampir diam, kenyaringan, dan detik
pergantian gambar besar (potongan keras, kibasan kamera, atau ledakan cahaya; bukan hitungan potongan murni).
"""
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

LANGKAH = 3  # satu contoh tiap 3 frame


def ukur(berkas):
    video = cv2.VideoCapture(berkas)
    if not video.isOpened():
        print(berkas, 'tidak bisa dibuka')
        return
    fps, lebar, tinggi = video.get(cv2.CAP_PROP_FPS), int(video.get(3)), int(video.get(4))
    saturasi, terang, gerak, ganti = [], [], [], []
    warna0 = abu0 = None
    i = 0
    while True:
        ada, frame = video.read()
        if not ada:
            break
        if i % LANGKAH == 0:
            kecil = cv2.resize(frame, (90, 160), interpolation=cv2.INTER_AREA)
            hsv = cv2.cvtColor(kecil, cv2.COLOR_BGR2HSV)
            abu = cv2.cvtColor(kecil, cv2.COLOR_BGR2GRAY)
            saturasi.append(hsv[..., 1].mean() / 2.55)
            terang.append(hsv[..., 2].mean() / 2.55)
            warna = cv2.calcHist([hsv], [0, 2], None, [24, 8], [0, 180, 0, 256])
            warna /= warna.sum()
            if warna0 is not None:
                beda_warna = np.abs(warna - warna0).sum() / 2
                beda_gambar = np.abs(abu.astype(float) - abu0).mean()
                if beda_warna > .45 and beda_gambar > 30:
                    ganti.append(round(i / fps, 1))
                else:
                    alir = cv2.calcOpticalFlowFarneback(abu0, abu, None, .5, 3, 15, 2, 5, 1.2, 0)
                    gerak.append(np.median(np.hypot(alir[..., 0], alir[..., 1])) / 90 * 100 * fps / LANGKAH)
            warna0, abu0 = warna, abu
        i += 1
    log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', berkas, '-af', 'ebur128', '-vn', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    lufs = re.findall(r'I:\s+(-[\d.]+) LUFS', log)
    print(f'{Path(berkas).name}: {lebar}x{tinggi} {fps:.0f} fps, {i / fps:.1f} dtk, saturasi {np.mean(saturasi):.0f}%, '
          f'terang {np.mean(terang):.0f}%, gerak {np.median(gerak):.0f}, hampir diam {100 * np.mean(np.array(gerak) < 2):.0f}%, '
          f'{lufs[-1] if lufs else "tanpa suara"} LUFS, pergantian besar {ganti}')


for berkas in sys.argv[1:]:
    ukur(berkas)
