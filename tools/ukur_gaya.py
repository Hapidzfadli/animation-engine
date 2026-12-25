"""Ukur gaya sebuah video: python tools/ukur_gaya.py video.mp4 [...]

Keluar per video: ukuran, durasi, saturasi, terang, gerak gambar, porsi hampir diam, kenyaringan, dan detik
pergantian gambar besar (potongan keras, kibasan kamera, atau ledakan cahaya; bukan hitungan potongan murni).
"""
import re
import subprocess
import sys

import cv2
import numpy as np


def ukur(f):
    S=[];V=[];cuts=[];flow=[];p=None;pg=None;i=0;hue=np.zeros(180)
    while 1:
        ok,x=c.read()
        if not ok:break
        if i%3==0:
            s=cv2.resize(x,(90,160),interpolation=3);h=cv2.cvtColor(s,40)
            S.append(h[...,1].mean()/2.55);V.append(h[...,2].mean()/2.55)
            g=cv2.cvtColor(s,6);H1=cv2.calcHist([h],[0,2],None,[24,8],[0,180,0,256]);H1/=H1.sum()
            if p is not None:
                d=np.abs(H1-p).sum()/2; q=np.abs(g.astype(float)-pg).mean()
                if d>.45 and q>30: cuts.append(round(i/fps,1))
                else:
                    fl=cv2.calcOpticalFlowFarneback(pg,g,None,.5,3,15,2,5,1.2,0);flow.append(np.median(np.hypot(fl[...,0],fl[...,1]))/90*100*fps/3)
            p,pg=H1,g
        i+=1
    a=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128','-vn','-f','null','-'],capture_output=True,text=True).stderr
    l=re.findall(r'I:\s+(-[\d.]+) LUFS',a)
    print(n,f'{W}x{H} {fps:.0f}fps {N/fps:.1f}s sat {np.mean(S):.0f} terang {np.mean(V):.0f} gerak-median {np.median(flow):.0f}%lebar/dtk diam(<2) {100*np.mean(np.array(flow)<2):.0f}% LUFS {l[-1]} potong {cuts}')


for f in sys.argv[1:]:
    ukur(f)
