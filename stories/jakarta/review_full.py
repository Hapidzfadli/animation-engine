"""Verify a downloaded cut and make frame references for editorial review."""
import json
from pathlib import Path
import sys
import cv2
import numpy as np
from engine.review import grid, save
from .film import scene

FOLDER=Path(__file__).parent/'out'/'full'
TIMES=[.16,1.79,3.59,4.87,5.86,7.48,8.27,9.92,10.67,11.04,12.47,12.89,13.78,14.21,
       15.39,16.86,17.56,19.4,20.75,22.01,23.93,24.38,25.89,27.96,30.08,32.78,34.99,36.17,
       38.48,40.3,41.43,42.77,43.98,44.75,45.89,46.32,47.65,49.65,50.87,52.57,
       53.32,54.39,55.97,57.41,59.53,60.48,61.11,61.55,62.22,62.3]


def verify(q):
    dest=FOLDER/q
    video=dest/(q+'.mp4')
    cap=cv2.VideoCapture(str(video))
    assert cap.isOpened() and cap.get(cv2.CAP_PROP_FPS)==30
    w=540 if q=='draft' else 1080
    frames={round(t*30):t for t in TIMES}
    items=[]
    cuts={round(shot.start*30) for shot in scene.shots}
    lum=[]
    flashes={}
    diffs=[]
    last=None
    try:
        for f in scene.frames():
            ok,im=cap.read()
            assert ok and im.shape==(w*16//9,w,3), f
            if f in frames:
                items.append((f'{f/30:.2f}',cv2.resize(im,(216,384),interpolation=cv2.INTER_AREA)))
            if f in [round(t*30) for t in (5.86,10.67,17.56,28.12,42.77,43.98,50.87,57.41,61.55)]:
                save(dest/f'foto-{f:04}.jpg',im)
            tiny=cv2.resize(im,(90,160),interpolation=cv2.INTER_AREA)
            gray=cv2.cvtColor(tiny,cv2.COLOR_BGR2GRAY)
            lum.append(float(gray.mean()))
            if f in (411,412,413,420,423):
                flashes[f]=round(float(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).mean()),2)
            if last is not None and f not in cuts:
                diffs.append((float(cv2.absdiff(gray,last).mean()),f))
            last=gray
        assert not cap.grab()
    finally:
        cap.release()
    assert 15<min(lum) and max(lum)<237
    for i in (0,25):
        grid(items[i:i+25],dest/f'adegan-{1+i//25}.jpg',5)
    print('Largest changes away from cuts')
    for d,f in sorted(diffs,reverse=True)[:8]:
        print(round(d,1),f,round(f/30,3),scene.shot(f).name)
    print('luma',min(lum),max(lum))
    print('spanduk',flashes)
    if q=='preview':
        assert max(flashes.values()) < 175
    (dest/'review.json').write_text(json.dumps(dict(
        frames=len(lum),fps=30,width=w,height=w*16//9,
        min_luma=round(min(lum),2),max_luma=round(max(lum),2),
        sign_luma=flashes,peak_changes=[dict(frame=f,mean_diff=round(d,2),shot=scene.shot(f).name)
                                       for d,f in sorted(diffs,reverse=True)[:8]]
    ),indent=2),encoding='utf-8')
    report=dest/'checks.json'
    if report.exists():
        data=json.loads(report.read_text())
        print(data['audio'],data['passed'])
        assert data['passed'] and len(data['camera'])==len(scene.shots)


if __name__=='__main__':
    verify(sys.argv[1])

